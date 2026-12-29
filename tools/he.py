"""Harness Engineer workspace tools. Python 3.9 or newer. No target code is run."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

PACKAGE = Path(__file__).resolve().parents[1]
# Only these distribution files may cross from the builder into a new project.
ARCHIVE_KIT = "conversation-archival"
ARCHIVE_FILES = (
    "SKILL.md",
    "adapters.md",
    "archive.py",
    "capture.md",
    "desktop.js",
    "records.py",
    "registry.py",
    "sources.py",
    "storage.py",
)
ARCHIVE_ENTRY = f"{ARCHIVE_KIT}/SKILL.md"
ARCHIVE_PRIVATE = "/local/conversations/"
SKIP = {
    "node_modules",
    "vendor",
    "venv",
    "__pycache__",
    "private",
    "local",
    "transcripts",
    "results",
    "secrets",
    "credentials",
    "archive",
    "archives",
    "99_archive",
    "_archive",
    "dist",
    "build",
    "data",
    "raw",
    "runs",
    "exports",
    "leads",
    "02-leads",
    "06_references",
    "originals",
}
DOT = {".agents", ".claude", ".codex", ".gemini"}
ENTRY = {"agents.md", "agents.override.md", "claude.md", "gemini.md"}
LINK = re.compile(
    r'(?<!!)\[[^\]\n]*\]\(\s*(?:<([^>]+)>|([^()\s]+))(?:\s+"[^"]*")?\s*\)'
)
RULE = re.compile(
    r"\b(always|every (time|session|task|edit)|never|must|read all|before (any|every))\b",
    re.IGNORECASE,
)


def excluded(name):
    n = name.casefold()
    return (
        n in SKIP
        or "credentials" in n
        or n.endswith((".local.md", ".pem", ".key"))
        or (n.startswith(".") and n not in DOT)
    )


def vocabulary():
    """Use a local, hash-checked vocabulary only. Do not fetch it or send text."""
    try:
        import tiktoken
    except ImportError as e:
        raise ValueError("optional --o200k requires tiktoken") from e
    cache = (
        os.getenv("TIKTOKEN_CACHE_DIR")
        or os.getenv("DATA_GYM_CACHE_DIR")
        or str(Path(tempfile.gettempdir()) / "data-gym-cache")
    )
    url = "https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken"
    file = Path(cache) / hashlib.sha1(url.encode()).hexdigest()
    if not file.is_file() or file.is_symlink() or file.stat().st_size > 5000000:
        raise ValueError("optional o200k_base vocabulary is not cached")
    data = file.read_bytes()
    if (
        hashlib.sha256(data).hexdigest()
        != "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"
    ):
        raise ValueError("unexpected vocabulary version")
    return tiktoken.get_encoding("o200k_base")


def guard(path):
    root = Path(path).resolve()
    # /private/var is the system temporary directory on macOS.
    if (
        root.parent == root
        or root == Path.home()
        or (root == PACKAGE.parent and (root / "AGENTS.md").exists())
        or any(n.casefold() == "private" for n in root.parts[2:])
    ):
        raise ValueError("choose one non-private project, not a mixed root")
    return root


def path_key(path):
    """Compare whole components conservatively across case and normalization variants."""
    return tuple(unicodedata.normalize("NFC", part.casefold()) for part in path.parts)


def private_path(relative, roots):
    key = path_key(relative)
    return any(key[:len(prefix)] == prefix for prefix in roots)


def local(root, raw, blocked=None):
    if not raw or Path(raw).is_absolute() or "\\" in raw:
        raise ValueError("empty, absolute or nonportable path")
    p = Path(os.path.abspath(root / raw))
    here = root
    for part in p.relative_to(root).parts:
        here /= part
        if (
            excluded(part)
            or (blocked and blocked(here))
            or here.is_symlink()
            or (here.is_dir() and (here / ".git").exists())
        ):
            raise ValueError("excluded path, symlink or nested repository")
    if not p.resolve().is_relative_to(root):
        raise ValueError("outside workspace")
    return p


def read(p):
    if not p.is_file() or p.stat().st_size > 4 * 1024 * 1024:
        raise ValueError("missing, non-file or over 4 MiB")
    s = p.read_text(encoding="utf-8-sig")
    if "\x00" in s:
        raise ValueError("binary input")
    return s


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate manifest field")
        result[key] = value
    return result


def inspection_policy(root):
    """Load exclusions before reading any project Markdown, even for a direct lookup."""
    roots = {("history", "conversations")}
    file = root / "he.json"
    if file.is_symlink():
        raise ValueError("indirect workspace manifest")
    if not file.exists():
        return None, set()
    spec = json.loads(read(file), object_pairs_hook=unique_fields)
    if not isinstance(spec, dict):
        raise ValueError("expected a workspace manifest")
    for field in spec:
        if field != "private_roots" and re.sub(r"[-_\s]", "", field.casefold()) == "privateroots":
            raise ValueError("use the exact manifest field private_roots")
    extra = spec.get("private_roots", [])
    if not isinstance(extra, list):
        raise ValueError("private_roots must be a list of directories")
    for raw in extra:
        if not isinstance(raw, str) or not raw or not raw.isprintable():
            raise ValueError("invalid private directory")
        parts = raw.split("/")
        if any(not part or part.startswith(".") or part.endswith(".")
               or part.strip() != part or re.search(r'[\\:*?"<>|#%\[\]]', part)
               for part in parts):
            raise ValueError("use plain relative directory names in private_roots")
        path = Path(raw)
        key = path_key(path)
        if any(key[:len(old)] == old or old[:len(key)] == key for old in roots):
            raise ValueError("overlapping private directories")
        dest = local(root, raw)
        while dest != root:
            if dest.exists() and not dest.is_dir():
                raise ValueError("private root must be a directory")
            dest = dest.parent
        roots.add(key)

    # A private declaration cannot silently hide part of the public contract.
    public = ["he.json", spec.get("entry", "AGENTS.md"), *spec.get("required", [])]
    for group in spec.get("optional", {}).values():
        public.extend([group["entry"], *group["required"]])
    for route in spec.get("routes", {}).values():
        public.extend(name.partition("#")[0] for name in route["read"])
    for name in public:
        relative = Path(os.path.abspath(root / name)).relative_to(root)
        if private_path(relative, roots):
            raise ValueError("private root conflicts with public workspace files")
    return spec, roots


def prose(md):
    fence = ""
    for number, line in enumerate(md.splitlines(), 1):
        m = re.match(r"^ {0,3}(\x60{3,}|~{3,})", line)
        if fence:
            if m and m[1].startswith(fence):
                fence = ""
        elif m:
            fence = m[1]
        else:
            yield number, re.sub(r"\x60[^\x60]*\x60", "", line)


def section(md, spec):
    if not spec:
        return md
    rows = md.splitlines(keepends=True)
    m = re.fullmatch(r"L(\d+)(?:-L?(\d+))?", spec)
    if m:
        a, b = int(m[1]), int(m[2] or m[1])
        if 1 <= a <= b <= len(rows):
            return "".join(rows[a - 1 : b])
    raise ValueError("invalid range, use #L4-L12")


def link_target(root, owner, ref, blocked=None):
    """Resolve a Markdown link relative to its page, keeping external URLs out."""
    if re.match(r"^[a-z][\w+.-]*:|^//", ref, re.IGNORECASE):
        return None
    raw = ref.partition("#")[0].partition("?")[0]
    page = PurePosixPath(owner)
    # Literal backslashes remain visible to the portable path guard on every host.
    return local(root, str(page.parent / unquote(raw) if raw else page), blocked)


class Inspector:
    def __init__(self, root):
        self.root = guard(root)
        if not self.root.is_dir():
            raise ValueError("missing workspace")
        self.spec, roots = inspection_policy(self.root)
        self.private_roots = set(roots)
        self.checked = {self.root}
        self.files = {}
        self.edges = defaultdict(set)
        self.summary = {}
        self.notes = []

    def blocked(self, path):
        """Both traversal and direct reads visit each parent before its children."""
        parent = path.parent
        if parent not in self.checked:
            _, roots = inspection_policy(parent)
            base = path_key(parent.relative_to(self.root))
            self.private_roots.update(base + key for key in roots)
            self.checked.add(parent)
        key = path_key(path.relative_to(self.root))
        return key[-2:] == ("history", "conversations") or key in self.private_roots

    def local(self, name):
        return local(self.root, name, self.blocked)

    def flag(self, place, issue, level="review"):
        self.notes.append({"level": level, "location": place, "issue": issue})

    def scan(self):
        skipped = 0
        for parent, dirs, names in os.walk(
            self.root,
            onerror=lambda _: self.flag(".", "directory not readable", "error"),
        ):
            folder = Path(parent)
            for name in dirs[:]:
                p = folder / name
                if (excluded(name) or self.blocked(p)
                        or p.is_symlink() or (p / ".git").exists()):
                    skipped += 1
                    dirs.remove(name)
            dirs.sort()
            for name in sorted(names):
                p = folder / name
                if (excluded(name) or self.blocked(p)
                        or p.is_symlink() or p.suffix.casefold() != ".md"):
                    continue
                key = p.relative_to(self.root).as_posix()
                try:
                    self.files[key] = read(p)
                except (ValueError, OSError):
                    self.flag(key, "omitted due to encoding, size or permissions")
        sizes = sorted(
            ((len(v.split()), k) for k, v in self.files.items()), reverse=True
        )
        self.summary.update(
            markdown_files=len(sizes),
            words=sum(x[0] for x in sizes),
            largest_by_words=sizes[:5],
            skipped_directories=skipped,
            entrances=[k for k in self.files if Path(k).name.lower() in ENTRY],
        )

    def links(self):
        count = web = 0
        for f, body in self.files.items():
            for n, line in prose(body):
                refs = [a or b for a, b in LINK.findall(line)]
                if re.fullmatch(r"@\S+\.md", line.strip(), re.IGNORECASE):
                    refs.append(line.strip()[1:])
                for ref in refs:
                    loc = f"{f}:{n}"
                    fragment = ref.partition("#")[2]
                    try:
                        p = link_target(self.root, f, ref, self.blocked)
                    except (OSError, ValueError):
                        self.flag(loc, "outside or excluded link, unverified")
                        continue
                    if p is None:
                        web += 1
                        continue
                    dest = p.relative_to(self.root).as_posix()
                    count += 1
                    if not p.exists():
                        self.flag(loc, "missing target " + dest, "error")
                        continue
                    self.edges[f].add(dest)
                    if not fragment or dest not in self.files:
                        continue
                    if re.fullmatch(r"L\d+(-L?\d+)?", fragment):
                        try:
                            section(self.files[dest], fragment)
                        except ValueError:
                            self.flag(loc, "line range outside " + dest, "error")
                    else:
                        ids = {
                            re.sub(
                                r"[^\w\s-]", "", s.lstrip("# ").strip().lower()
                            ).replace(" ", "-")
                            for _, s in prose(self.files[dest])
                            if re.match(r"^#{1,6} ", s)
                        }
                        if unquote(fragment) not in ids:
                            self.flag(loc, "anchor needs review in " + dest)
        self.summary.update(local_links=count, external_links_not_fetched=web)

    def context(self, paths, enc=None):
        rows = {}
        for raw in dict.fromkeys(paths):
            f, _, part = raw.partition("#")
            try:
                s = section(read(self.local(f)), part)
                rows[raw] = {
                    "words": len(s.split()),
                    "characters": len(s),
                    "bytes": len(s.encode()),
                }
                if enc:
                    rows[raw]["o200k_tokens"] = len(enc.encode_ordinary(s))
            except (OSError, ValueError):
                self.flag(
                    raw, "missing, excluded, invalid range or unreadable text", "error"
                )
        return {
            "words": sum(r["words"] for r in rows.values()),
            "characters": sum(r["characters"] for r in rows.values()),
            "files": rows,
        }

    def instructions(self):
        copies = defaultdict(list)
        actions = defaultdict(dict)
        for f, body in self.files.items():
            if Path(f).name.lower() not in ENTRY | {
                "skill.md",
                "context.md",
            } and not set(Path(f).parts[:-1]) & {"workflows", "procedures", "skills"}:
                continue
            for n, line in prose(body):
                loc = f"{f}:{n}"
                if RULE.search(line):
                    self.flag(
                        loc,
                        "check applicability and reason for categorical instruction",
                    )
                norm = " ".join(line.lower().split())
                if len(norm) >= 70:
                    copies[norm].append(loc)
                m = re.match(
                    r"^(?:[-*] |\d+\. )?(never|do not|always|must) (.+)$", norm
                )
                if m:
                    actions[m[2].rstrip(".")][m[1] in ("always", "must")] = loc
        for pair in actions.values():
            if len(pair) == 2:
                self.flag(pair[True], "possible opposite directive at " + pair[False])
        for locations in copies.values():
            if len(locations) > 1:
                self.flag(
                    locations[0], "repeated line also at " + ", ".join(locations[1:5])
                )

    def freshness(self, as_of=None):
        today = date.fromisoformat(as_of) if as_of else date.today()
        evidence = 0
        for f, body in self.files.items():
            if not f.startswith("intelligence/") or f.endswith("/README.md"):
                continue
            fields = dict(
                re.findall(
                    r"^(Evidence|Reviewed|Review-after|Revisit-if):[ \t]*(.+)$",
                    body,
                    re.MULTILINE,
                )
            )
            evidence += 1
            try:
                start = date.fromisoformat(fields["Reviewed"])
                end = date.fromisoformat(fields["Review-after"])
                if (
                    start > end
                    or not fields["Evidence"].strip()
                    or not fields["Revisit-if"].strip()
                ):
                    raise ValueError
            except (KeyError, ValueError):
                self.flag(f, "invalid or incomplete evidence header", "error")
                continue
            if start > today:
                self.flag(f, "review date in the future")
            if end <= today:
                self.flag(f, "review due, no automatic retirement")
        self.summary.update(as_of=today.isoformat(), dated_notes=evidence)

    def dependents(self, item):
        path = self.local(item)
        if not path.exists():
            raise ValueError("target missing")
        target = path.relative_to(self.root).as_posix()
        reverse = defaultdict(set)
        for name, dests in self.edges.items():
            for d in dests:
                reverse[d].add(name)
        visited = {target}
        queue = [target]
        while queue:
            for src in reverse[queue.pop()]:
                if src not in visited:
                    visited.add(src)
                    queue.append(src)
        self.summary.update(
            target=target,
            direct=sorted(reverse[target] - {target}),
            indirect=sorted(visited - reverse[target] - {target}),
        )

    def skills(self, manual=()):
        portable = set()
        routed = {}
        for f, body in self.files.items():
            if Path(f).name.lower() not in ENTRY | {"index.md", "readme.md"}:
                continue
            for number, line in prose(body):
                for a, b in LINK.findall(line):
                    loc = f"{f}:{number}"
                    try:
                        target = link_target(self.root, f, a or b, self.blocked)
                    except (OSError, ValueError):
                        self.flag(loc, "unverified route outside scan")
                        continue
                    if target is None or target.suffix.lower() != ".md" or target.name.lower() in {
                        "skill.md",
                        "readme.md",
                        "index.md",
                    }:
                        continue
                    relative = target.relative_to(self.root)
                    if not set(relative.parts[:-1]) & {
                        "skills",
                        "workflows",
                        "procedures",
                    }:
                        continue
                    key = relative.as_posix()
                    if key not in self.files or not self.files[key].strip():
                        self.flag(loc, "unavailable portable skill " + key, "error")
                        continue
                    portable.add(key)
                    cells = line.strip().strip("|").split("|")
                    if len(cells) >= 2:
                        trigger = " ".join(cells[0].casefold().split())
                        if trigger in routed and routed[trigger] != key:
                            self.flag(
                                loc, "same situation routes to different procedures"
                            )
                        routed[trigger] = key
        for item in manual:
            key = self.local(item).relative_to(self.root).as_posix()
            if key not in self.files:
                self.flag(item, "unreadable manual procedure", "error")
            else:
                portable.add(key)
        for key in sorted(portable):
            if not self.files[key].strip():
                self.flag(key, "empty procedure", "error")
            elif not re.search("^# ", self.files[key], re.MULTILINE):
                self.flag(key, "no top-level purpose heading")
        self.summary["portable_skills"] = sorted(portable)

        names, triggers = {}, {}
        total = 0
        for f, body in self.files.items():
            if f in portable or Path(f).name != "SKILL.md":
                continue
            total += 1
            m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", body, re.DOTALL)
            data = (
                dict(re.findall(r"^(name|description):[ \t]*(.+)$", m[1], re.MULTILINE))
                if m
                else {}
            )
            name, desc = [
                data.get(k, "").strip().strip("\"'") for k in ["name", "description"]
            ]
            if not name or not desc:
                self.flag(
                    f, "missing name or description in simple front matter", "error"
                )
                continue
            if name != Path(f).parent.name:
                self.flag(f, "name differs from folder")
            if desc.startswith((">", "|")):
                self.flag(f, "multiline description requires manual review")
                desc = ""
            for value, index, kind in [
                (name, names, "name"),
                (" ".join(desc.lower().split()), triggers, "description"),
            ]:
                if value and value in index:
                    self.flag(f, "same " + kind + " as " + index[value])
                index[value] = f
        self.summary["skills"] = total + len(portable)
        self.summary["native_skills"] = total

    def validate(self):
        spec = self.spec
        if spec is None:
            raise ValueError(
                "validate requires he.json. For an existing workspace try inspect or links."
            )
        entry = spec["entry"]
        if entry not in self.files or not self.files[entry].strip():
            self.flag("he.json", "entry missing or empty", "error")
        seen = set()
        todo = [entry]
        if not isinstance(spec["required"], list):
            raise ValueError("required must be a list of files")
        required = list(spec["required"])
        active = []
        for directory, group in spec.get("optional", {}).items():
            module = self.local(directory)
            if module.exists():
                if not module.is_dir() or not isinstance(group["required"], list):
                    raise ValueError("expected module directory and list of files")
                for name in [group["entry"], *group["required"]]:
                    if not self.local(name).is_relative_to(module):
                        raise ValueError("optional file outside its module")
                active.append(directory)
                todo.append(group["entry"])
                required.extend([group["entry"], *group["required"]])
        self.summary["active_modules"] = active
        while todo:
            name = todo.pop()
            if name not in seen:
                seen.add(name)
                todo.extend(self.edges.get(name, ()))
        for f in set(required):
            p = self.local(f)
            if (
                not p.is_file()
                or not p.stat().st_size
                or (f.endswith(".md") and not self.files.get(f, "").strip())
            ):
                self.flag(f, "required file missing or empty", "error")
        if "conversation_archival" in spec:
            self.check_archival(spec)
        sizes = {}
        for job, r in spec["routes"].items():
            paths = r["read"]
            if (
                not isinstance(paths, list)
                or not paths
                or paths[0] != entry
                or not r["check"].strip()
            ):
                raise ValueError(
                    "each route needs the entry first and an observable check"
                )
            sizes[job] = self.context(paths)["words"]
            for raw in paths:
                f = raw.partition("#")[0]
                if f.endswith(".md") and f not in seen:
                    self.flag(job, "no supported link from entry to " + f, "error")
            if "max_words" in r and sizes[job] > r["max_words"]:
                self.flag(job, "declared word budget exceeded", "error")
        if not sizes:
            raise ValueError("no routes")
        self.summary.update(
            route_words=sizes, reachable_markdown=len(set(self.files) & seen)
        )
        for f in sorted(set(self.files) - seen):
            self.flag(f, "not reachable from entry by supported links")

    def check_archival(self, spec):
        # Compare with the workspace's own receipt, never a newer builder checkout.
        receipt = spec["conversation_archival"]
        hashes = receipt["sha256"]
        required = {n for n in spec["required"] if n.startswith(ARCHIVE_KIT + "/")}
        if not isinstance(hashes, dict) or not hashes or set(hashes) != required:
            raise ValueError("incomplete Conversation Archival inventory")
        for name, digest in hashes.items():
            path = self.local(name)
            if (
                not path.is_file() or path.stat().st_size > 4 * 1024 * 1024
                or hashlib.sha256(path.read_bytes()).hexdigest() != digest
            ):
                self.flag(name, "bundled archival file changed or missing", "error")
        route = spec["routes"].get("archive", {})
        if ARCHIVE_ENTRY not in hashes or ARCHIVE_ENTRY not in route.get("read", []):
            self.flag("he.json", "missing conversation save route", "error")
        ignore = self.root / ".gitignore"
        if (
            ignore.is_symlink()
            or not ignore.is_file()
            or not {ARCHIVE_PRIVATE, "/local/"} & set(read(ignore).splitlines())
        ):
            self.flag(".gitignore", "check private conversation storage exclusion", "error")


def add_archival(files, contract):
    """Prepare an independent, allowlisted snapshot before touching the destination."""
    names = {f"{ARCHIVE_KIT}/{name}" for name in ARCHIVE_FILES}
    manifest = json.loads(read(local(PACKAGE, "he.json")))
    declared = {n for n in manifest["required"] if n.startswith(ARCHIVE_KIT + "/")}
    if names != declared or "LICENSE" not in manifest["required"]:
        raise ValueError("reconcile the archival distribution and starter inventory")
    hashes = {}
    for source in (*sorted(names), "LICENSE"):
        path = local(PACKAGE, source)
        if not path.is_file() or not 0 < path.stat().st_size <= 4 * 1024 * 1024:
            raise ValueError("missing archival dependency: " + source)
        data = path.read_bytes()
        name = f"{ARCHIVE_KIT}/LICENSE" if source == "LICENSE" else source
        files[name] = data
        hashes[name] = hashlib.sha256(data).hexdigest()
    files[".gitignore"] = ARCHIVE_PRIVATE + "\n"
    files["AGENTS.md"] += (
        "\n## Save a conversation\n\n"
        "On “Save this conversation” or “Can you save this conversation?”, follow "
        f"[Conversation Archival]({ARCHIVE_ENTRY}). Never capture automatically. "
        "Capability questions need only an answer. Saving progress updates the work record only.\n\n"
        "Reuse one private `local/conversations/<thread-id>/` per branch. For shared or synced projects "
        "use approved private storage outside the project. Verify against the source and report cutoff and gaps.\n"
    )
    contract["required"].extend(hashes)
    contract["routes"]["archive"] = {
        "read": ["AGENTS.md", ARCHIVE_ENTRY],
        "check": "Verify the saved messages and attachments against the selected source.",
    }
    version = read(local(PACKAGE, "VERSION")).strip()
    if not version:
        raise ValueError("missing archival package version")
    contract["conversation_archival"] = {
        "version": version,
        "sha256": hashes,
    }


def starter(args):
    dest = guard(args.folder)
    if (
        Path(args.folder).is_symlink()
        or dest.exists()
        or not dest.parent.is_dir()
        or excluded(dest.name)
    ):
        raise ValueError("choose a new directory under an existing parent")
    if any(
        not v.strip() or len(v.splitlines()) != 1 or "\n" in v
        for v in (args.title, args.goal, args.boundary, args.check)
    ):
        raise ValueError("supply four nonempty single-line values")
    text = f"# {args.title}\n\n{args.goal}\n\n## Boundary\n\n{args.boundary}\n\n## Acceptance\n\n{args.check}\n"
    bundled = args.shape == "workspace" and not args.no_archival
    files = {}
    if args.shape == "note":
        files["BRIEF.md"] = text
    else:
        files["AGENTS.md"] = (
            text
            + "\n## Start\n\nRead [current work](NOW.md). For a status question, check the facts and change nothing.\n\n"
            "After interruption, compaction or handoff, check the current request, pauses and writer. "
            "Reconcile drafts with approvals, actual revisions and receipts. Confirm uncertain effects at the "
            "destination before retrying. Resume only authorized, unfinished work.\n\n"
            "Update the dated position when authorized work changes a result, decision or stopping point. "
            "Keep corrections scoped and preserve required formats. Follow relevant evidence unless full study is requested.\n\n"
            "For lasting workarounds record the failure, assumption, review trigger, test without it and reversible removal path.\n\n"
            "The [Claude](CLAUDE.md) and [Gemini](GEMINI.md) entry files route back here.\n"
        )
        files["NOW.md"] = (
            "# Current work\n\nThe first job has not run. Check the input and destination before starting.\n\n"
            "Replace this note with the task, owner and status, last verified revision and evidence link, "
            "open questions, actions to avoid repeating and next safe step.\n"
        )
        files["CLAUDE.md"] = "@AGENTS.md\n"
        files["GEMINI.md"] = "Read [the shared manual](AGENTS.md).\n"
        contract = {
            "entry": "AGENTS.md",
            "required": list(files),
            "routes": {
                "start": {"read": ["AGENTS.md", "NOW.md"], "check": args.check},
                "resume": {
                    "read": ["AGENTS.md", "NOW.md"],
                    "check": "Verify the last result and identify the next permitted step or hold.",
                },
            },
        }
        if bundled:
            add_archival(files, contract)
        files["he.json"] = json.dumps(contract, indent=2) + "\n"
    if args.create:
        dest.mkdir()
        if bundled:
            (dest / ARCHIVE_KIT).mkdir()
        for name, body in files.items():
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            with (dest / name).open("xb") as out:
                out.write(data)
    return {
        "destination": str(dest),
        "created": args.create,
        "files": list(files),
        "conversation_archival": bundled,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    for mode in (
        "inspect",
        "context",
        "links",
        "dependents",
        "freshness",
        "instructions",
        "skills",
        "validate",
        "new",
    ):
        cmd = subs.add_parser(mode)
        cmd.add_argument("folder")
        cmd.add_argument("--json", action="store_true")
        if mode == "context":
            cmd.add_argument("read", nargs="+")
            cmd.add_argument("--o200k", action="store_true")
        if mode == "dependents":
            cmd.add_argument("item")
        if mode == "freshness":
            cmd.add_argument("--as-of")
        if mode == "skills":
            cmd.add_argument("--manual", action="append", default=[])
        if mode == "new":
            cmd.add_argument("--shape", choices=["note", "workspace"], required=True)
            for key in ("title", "goal", "boundary", "check"):
                cmd.add_argument("--" + key, required=True)
            cmd.add_argument(
                "--no-archival", action="store_true",
                help="omit the local Conversation Archival kit from a new workspace",
            )
            cmd.add_argument("--create", action="store_true")
    args = parser.parse_args()
    try:
        if args.mode == "new":
            summary, notes = starter(args), []
        else:
            r = Inspector(args.folder)
            if args.mode == "context":
                r.summary = r.context(args.read, vocabulary() if args.o200k else None)
                if args.o200k:
                    r.summary["o200k_tokens"] = sum(
                        f["o200k_tokens"] for f in r.summary["files"].values()
                    )
            else:
                r.scan()
                if args.mode in ("links", "dependents", "validate"):
                    r.links()
                if args.mode in ("skills", "validate"):
                    r.skills(getattr(args, "manual", []))
                if args.mode == "dependents":
                    r.dependents(args.item)
                if args.mode == "freshness":
                    r.freshness(args.as_of)
                if args.mode == "instructions":
                    r.instructions()
                if args.mode == "validate":
                    r.validate()
            summary, notes = r.summary, r.notes
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        RuntimeError,
    ) as e:
        print(
            json.dumps({"error": str(e)})
            if args.json
            else "Cannot complete: " + str(e),
            file=sys.stderr,
        )
        return 2
    counts = dict(Counter(x["level"] for x in notes))
    if args.json:
        print(
            json.dumps(
                {"summary": summary, "findings": notes, "counts": counts}, indent=2
            )
        )
    else:
        for k, v in summary.items():
            print(k, json.dumps(v, ensure_ascii=False))
        for x in notes[:24]:
            print(x["level"], x["location"], x["issue"])
        if len(notes) > 24:
            print("Use --json to view all findings.")
        print("Findings", counts)
    return int(bool(counts.get("error")))


if __name__ == "__main__":
    sys.exit(main())
