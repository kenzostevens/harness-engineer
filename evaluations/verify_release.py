"""Verify a trusted local checkout in disposable folders. Python 3.9+."""

import hashlib
import json
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-rc\.[1-9][0-9]*)?")
PROSE = runpy.run_path(str(ROOT / "tools/he.py"))["prose"]
DISCIPLINES = (
    "requirements", "structure", "coordination", "human-factors", "instructions",
    "context", "knowledge", "state", "models", "capabilities", "skills",
    "orchestration", "verification", "reliability", "observability", "access",
    "security", "performance", "lifecycle",
)
VARIANTS = {
    "full": (),
    "without-examples": ("examples",),
    "without-profiles": ("intelligence/models",),
    "without-intelligence": ("intelligence",),
    "without-domains": ("domains",),
    "core-only": ("examples", "intelligence", "domains"),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def visible(path):
    return "\n".join(line for _, line in PROSE(path.read_text(encoding="utf8")))


def check_version(root):
    """A historical changelog entry cannot verify the installed edition."""
    version = (root / "VERSION").read_text(encoding="utf8").strip()
    require(VERSION.fullmatch(version), "invalid release version")
    records = (
        ("CHANGELOG.md", r"^##\s+(\S+)"),
        ("state/NOW.md", r"^\*\*\d{4}-\d{2}-\d{2} · (\S+) · "),
        ("evaluations/review.md", r"^# [^\n]+ · (\S+)$"),
    )
    for name, pattern in records:
        text = visible(root / name)
        match = re.search(pattern, text, re.MULTILINE)
        require(match and match[1] == version, "version mismatch in " + name)


def check_navigation(root, spec):
    """Check the two documented entrances, independently of indirect reachability."""
    expected = {n for n in spec["required"] if n.startswith("workflows/") and n.endswith(".md")}
    linked = re.findall(
        r"^\| [^|\n]+ \| \[[^]\n]+\]\((workflows/[^)]+\.md)\) \|$",
        visible(root / spec["entry"]), re.M,
    )
    require(len(linked) == len(expected) == 17 and set(linked) == expected,
            "missing or duplicate procedure in the shared entry")
    rows = re.findall(
        r"^\| [^|\n]+ \| [^|\n]+ \| (\d\d) \[[^]\n]+\]\(([^)]+)\) \|$",
        visible(root / "engineering/README.md"), re.M,
    )
    require(rows == [(f"{i:02}", name + ".md") for i, name in enumerate(DISCIPLINES, 1)],
            "discipline index changed")
    return expected


def check_private_rule(root):
    rules = (root / ".gitignore").read_text(encoding="utf8").splitlines()
    require("/local/" in rules, "missing /local/ ignore rule")


def copy_files(target, names):
    for name in sorted(set(names)):
        p = Path(name)
        require(not p.is_absolute() and ".." not in p.parts, "nonlocal package path")
        require(
            not any(
                part.lower()
                in {"private", "local", "transcripts", "results", "archive", "secrets"}
                or part.startswith(".")
                for part in p.parts
            )
            or name == ".gitignore",
            "private or hidden package path",
        )
        require(
            p.suffix in {".py", ".md", ".json"} or name in {"VERSION", "LICENSE", ".gitignore", "conversation-archival/desktop.js"},
            "unrecognized package type",
        )
        src = ROOT / p
        require(
            src.resolve() == src and src.is_file(),
            "missing package file or symlink: " + name,
        )
        dst = target / p
        dst.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(src, dst)


def run(root, *args):
    c = subprocess.run(
        [sys.executable, "-I", str(root / "tools/he.py"), *args, "--json"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    require(c.returncode == 0, c.stdout or c.stderr)
    result = json.loads(c.stdout)
    require(not result["findings"], str(result["findings"]))
    return result["summary"]


def check_study(root, mode, expected):
    cmd = [sys.executable, "-I", str(root / "tools/study.py"), "map", "--mode", mode]
    result = subprocess.run(cmd, cwd=root, capture_output=True, encoding="utf8")
    require(result.returncode == 0, result.stderr)
    rows = [line.rsplit(" ", 2) for line in result.stdout.splitlines()[2:]]
    require(len(rows) == len(expected) and {row[0] for row in rows} == expected,
            "study population mismatch in " + mode)
    for name, length, checksum in rows:
        raw = (root / name).read_bytes()
        require(len(raw.decode("utf8")) == int(length)
                and hashlib.sha256(raw).hexdigest() == checksum, "bad study entry " + name)
    return result.stdout


def main():
    spec = json.loads((ROOT / "he.json").read_bytes())
    check_version(ROOT)
    check_private_rule(ROOT)
    require("LICENSE" in spec["required"], "missing license in package manifest")
    expected = check_navigation(ROOT, spec)
    check = subprocess.run([sys.executable, "-I", str(ROOT / "tools/study.py"),
                            "map", "--mode", "maintainer"], cwd=ROOT, capture_output=True, encoding="utf8")
    require(check.returncode == 0, check.stderr)
    for prefix in spec["optional"]:
        require((ROOT / prefix).is_dir(), "Release verification requires a full source checkout. Missing " + prefix)
    with tempfile.TemporaryDirectory() as tmp:
        for label, excludes in VARIANTS.items():
            root = Path(tmp) / label
            root.mkdir()
            names = ["he.json", ".gitignore", *spec["required"]]
            for prefix, group in spec["optional"].items():
                if (
                    any(prefix == n or prefix.startswith(n + "/") for n in excludes)
                    or not (ROOT / prefix).exists()
                ):
                    continue
                names.extend([group["entry"], *group["required"]])
            if label == "core-only":
                require(not any(Path(n).parts[0] in spec["optional"] for n in names), "optional material in the core")
            copy_files(root, names)
            require(not (root / "local").exists(), "local material included")
            v = run(root, "validate", ".")
            workspace = Path(tmp) / (label + "-workspace")
            created = run(root, "new", str(workspace), "--shape", "workspace",
                          "--title", "Review", "--goal", "Keep decisions",
                          "--boundary", "Local only", "--check", "Recover one decision",
                          "--create")
            require(created["conversation_archival"], "missing workspace default")
            routes = run(root, "validate", str(workspace))["route_words"]
            require("archive" in routes, "missing archive route in new workspace")
            require("resume" in routes and routes["resume"] == routes["start"],
                    "missing or divergent recovery route in new workspace")
            require(not (workspace / "local").exists(), "unexpected private state")
            teaching = {n for n in names if not n.startswith("evaluations/") and n != "docs/genesis.md"}
            check_study(root, "maintainer", set(names))
            study_map = check_study(root, "engineering", teaching)
            # Compare a filtered view with a teaching copy that cannot supply the withheld files.
            builder = Path(tmp) / (label + "-builder")
            copy_files(builder, teaching)
            require({p.relative_to(builder).as_posix() for p in builder.rglob("*") if p.is_file()}
                    == teaching, "unexpected teaching copy contents")
            require(check_study(builder, "engineering", teaching) == study_map,
                    "different engineering edition after withholding the maintainer set")
            require(v["reachable_markdown"] == v["markdown_files"], "detached page")
            require(set(v["portable_skills"]) == expected, "portable route mismatch")
            for procedure in expected:
                name = Path(procedure).stem
                require(
                    spec["routes"][name]["read"] == ["AGENTS.md", procedure],
                    "unmeasured entry path: " + name,
                )
            if (root / "examples/dispatch").is_dir():
                run(root, "validate", "examples/dispatch")
            (root / "local").mkdir()
            (root / "local/operator.md").write_text(
                "Private sentinel [x](not-shared.md)"
            )
            require(
                run(root, "validate", ".")
                == {**v, "skipped_directories": v["skipped_directories"] + 1},
                "private configuration affected validation",
            )
            print(
                label,
                "OK",
                len(set(names)),
                "files",
                len(teaching),
                "teaching",
                v["markdown_files"],
                "pages",
                v["skills"],
                "routes",
            )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit("Verification failed: " + str(e))
