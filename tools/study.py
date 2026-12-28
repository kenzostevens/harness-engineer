"""Read an installed teaching or maintainer edition in order. Only ack writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 12000  # characters excluding display markers
ORDER = ("AGENTS.md", "README.md", "GETTING-STARTED.md", "CLAUDE.md", "GEMINI.md",
         "VERSION", "LICENSE", "state", "CHANGELOG.md", "core", "engineering", "workflows",
         "patterns", "templates", "research", "intelligence", "domains", "examples",
         "tools", "he.json", ".gitignore", "docs", "evaluations")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def package_name(name, *, directory=False):
    """Reject aliases and private paths before probing a manifest entry."""
    check(isinstance(name, str) and name and name.isprintable() and "\\" not in name and ":" not in name,
          "Invalid package name")
    path = Path(name)
    check(path.parts and not path.is_absolute() and path.as_posix() == name,
          "Expected a relative package name")
    if not directory:
        check(path.suffix in {".py", ".md", ".json"} or name in {"VERSION", "LICENSE", ".gitignore", "conversation-archival/desktop.js"},
              "Unrecognized package type")
    if directory or name != ".gitignore":
        for part in path.parts:
            check(not part.startswith(".") and part.casefold() not in {
                "local", "private", "results", "transcripts", "secrets", "archive",
                "credentials", "__pycache__",
            } and not part.casefold().endswith(".local.md"), "Private or indirect package path")
    return path


def source(name):
    path = ROOT / package_name(name)
    check(path.resolve() == path and path.is_file(), "Missing or indirect source " + name)
    raw = path.read_bytes()
    check(raw.strip() and b"\x00" not in raw, "Empty or binary source " + name)
    return raw.decode("utf8")


def inventory(mode):
    spec = json.loads(source("he.json"))
    check(isinstance(spec["required"], list) and isinstance(spec["optional"], dict),
          "Expected required files and optional modules")
    names = ["he.json", ".gitignore", *spec["required"]]
    for name in names:
        package_name(name)
    absent = []
    for folder, module in spec["optional"].items():
        path = ROOT / package_name(folder, directory=True)
        check(path.resolve() == path, "Invalid optional location")
        check(isinstance(module["required"], list), "Expected module file list")
        members = [module["entry"], *module["required"]]
        for name in members:
            check(Path(folder) in package_name(name).parents, "Source outside optional module")
        if not path.exists():
            absent.append(folder)
            continue
        check(path.is_dir(), "Expected module directory " + folder)
        names.extend(members)
    check(len(names) == len(set(names)), "Duplicate source")
    reserved = {n for n in names if n.startswith("evaluations/") or n == "docs/genesis.md"}
    # Inspect names only. Never descend into private storage, Git or symlinks.
    def walk(directory):
        for p in directory.iterdir():
            if p.name in {".DS_Store", "__pycache__"} or (
                directory == ROOT and p.name in {".git", "local", ".venv", ".cache", ".ruff_cache"}
            ):
                continue
            check(not p.is_symlink(), "Unexpected link in package")
            if p.is_dir():
                check(not p.name.startswith(".") and
                      any(n.startswith(p.relative_to(ROOT).as_posix() + "/") for n in names),
                      "Unexpected directory in package")
                yield from walk(p)
            else:
                yield p.relative_to(ROOT).as_posix()
    actual = set(walk(ROOT))
    check(not actual - set(names), "Undeclared package files. Reconcile the distribution first.")
    missing = set(names) - actual
    # Allow a deliberately withheld complete maintainer set, never a partial one.
    check(not missing or (mode == "engineering" and missing == reserved),
          "Missing files " + str(sorted(missing)))
    def priority(name):
        top = name.split("/")[0]
        return (ORDER.index(top) if top in ORDER else len(ORDER), not name.endswith("/README.md"), name)
    chosen = [n for n in sorted(names, key=priority) if mode == "maintainer" or n not in reserved]
    return {n: source(n) for n in chosen}, absent, sorted(set(names) - set(chosen))


def pages(files):
    body = ""
    for name, value in files.items():
        start = 0
        while start < len(value):
            stop = min(start + LIMIT - 200, len(value))
            if stop < len(value):
                boundary = value.rfind("\n", start, stop)
                if boundary > start + 1000:
                    stop = boundary + 1
            piece = f"--- {name} · characters {start+1}–{stop} ---\n{value[start:stop]}\n"
            check(len(piece) <= LIMIT, "Long source name")
            if body and len(body) + len(piece) > LIMIT:
                yield body
                body = ""
            body += piece
            start = stop
    if body:
        yield body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("map", "status", "next", "ack"))
    parser.add_argument("key", nargs="?")
    parser.add_argument("--mode", choices=("engineering", "maintainer"), default="engineering")
    parser.add_argument("--reader", help="New private reading ID for this person or session")
    args = parser.parse_args()
    check((args.action == "ack") == (args.key is not None), "Supply the displayed end code only for ack")
    files, absent, excluded = inventory(args.mode)
    parts = list(pages(files))
    meta = dict(format=1, mode=args.mode, version=files["VERSION"].strip(), absent=absent,
                sources={n: digest(v.encode()) for n, v in files.items()})
    edition = digest(json.dumps(meta, sort_keys=True).encode())
    codes = [digest(f"{args.reader}:{edition}:{i}:{s}".encode()) for i, s in enumerate(parts, 1)]
    print(args.mode, meta["version"], edition[:16], len(files), "files,", len(parts), "sections")
    print("Absent modules", absent, "Outside this route", excluded)
    if args.action == "map":
        for n, v in files.items():
            print(n, len(v), meta["sources"][n])
        return
    check(args.reader and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", args.reader),
          "Use --reader with a short fresh ID")
    path = ROOT / "local" / "reading" / ("study-" + args.reader + ".json")
    check(path.resolve() == path and not path.is_symlink()
          and (not path.exists() or path.is_file()), "Indirect or invalid checkpoint location")
    marks = []
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf8"))
        marks = saved["read"]
        check(saved["reader"] == args.reader and saved["edition"] == meta and
              isinstance(marks, list) and marks == codes[:len(marks)],
              "Edition or checkpoint changed. Inspect the differences before starting a new record.")
    i = len(marks)
    if args.action == "ack":
        check(i < len(parts) and args.key == codes[i][:16], "Wrong or repeated end code")
        os.umask(0o077)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        record = dict(reader=args.reader, edition=meta, read=marks + [codes[i]])
        f = tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf8")
        tmp = Path(f.name)
        try:
            with f as stream:
                json.dump(record, stream, indent=2)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
        check(json.loads(path.read_text(encoding="utf8")) == record, "Checkpoint did not persist")
        i += 1
    print(i, "acknowledged.", "Next " + str(i + 1) if i < len(parts) else "Complete for this edition.")
    if args.action == "next" and i < len(parts):
        print(parts[i], end="")
        print(f"--- END {i+1}/{len(parts)} {codes[i][:16]} ---")


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
        sys.exit("Study stopped. " + str(exc))
