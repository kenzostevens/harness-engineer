"""Conversation Archival. Use python3 -I archive.py --help."""

import argparse
import json
import os
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME))
import registry
import sources
import storage
from records import Problem, require


def parser():
    ap = argparse.ArgumentParser(
        description="Preserve selected visible conversations. No network."
    )
    commands = ap.add_subparsers(dest="action", required=True)
    for name in ("save", "verify", "register", "adapters", "probe"):
        p = commands.add_parser(name)
        if name in ("save", "verify", "register", "adapters"):
            p.add_argument(
                "--registry",
                default=os.environ.get(
                    "CONVERSATION_ARCHIVAL_HOME",
                    str(Path.home() / ".conversation-archival" / "adapters"),
                ),
            )
        if name == "register":
            p.add_argument("spec")
            p.add_argument("--sample", required=True)
            p.add_argument("--expect", required=True)
        if name == "save":
            p.add_argument("source", help="export file or current for this Claude Code or Codex session")
            p.add_argument("--out", required=True, help="one dedicated directory per branch")
            p.add_argument("--fork-from", help="already verified sibling archive")
            p.add_argument("--user", default="User")
            p.add_argument("--assistant", default="Assistant")
        if name == "probe":
            p.add_argument("source")
        if name == "verify":
            p.add_argument("out")
            p.add_argument("--source", help="also compare with an original export")
        if name in ("save", "verify", "probe"):
            p.add_argument("--expect", help="select the host for current or require an adapter")
            p.add_argument("--thread", help="select or require an exact session ID")
            p.add_argument("--sessions", help="Claude Code or Codex data root for local lookup")
        if name in ("save", "verify"):
            p.add_argument("--leaf", help="select a Claude branch by visible message UUID")
            p.add_argument("--until", help="stop at this inclusive source message ID")
            p.add_argument("--assets", help="explicit local attachment map")
            p.add_argument(
                "--references-only",
                action="store_true",
                help="acknowledge unembedded references without copying their targets",
            )
    return ap


def run(o):
    if o.action == "probe":
        return sources.probe(o)
    if o.action == "adapters":
        return dict(
            builtins=["claude", "codex", "generic"],
            registered=[
                dict(
                    name=s["name"],
                    format=s["format"],
                    sample_messages=m["items"],
                    tested_at=m.get("tested_at"),
                    phases=m["capabilities"],
                    assets=m["assets"],
                )
                for s, m in registry.records(o.registry)
            ],
        )
    if o.action == "register":
        path = registry.folder(o.registry)
        require(path != HOME and HOME not in path.parents, "keep the registry outside the toolkit")
        return registry.register(path, o.spec, o.sample, o.expect)
    dest = storage.location(o.out)
    if o.action == "verify":
        doc, rows, _ = storage.load(dest)
        if o.source:
            info, fresh = sources.read_source(o)
            storage.compare(doc, rows, info, fresh)
            require(
                len(rows) == len(fresh),
                "new items after cutoff, repeat save or verify with --until",
            )
            return storage.summary(doc, rows, "source")
        require(
            not any(
                (o.until, o.thread, o.leaf, o.assets, o.expect, o.references_only, o.sessions)
            ),
            "source options require --source",
        )
        return storage.summary(doc, rows, "integrity-only")
    info, rows = sources.read_source(o)
    labels = dict(user=o.user, assistant=o.assistant, coordinator="Coordinator")
    parent = storage.location(o.fork_from) if o.fork_from else None
    require(dest != HOME and HOME not in dest.parents, "save outside the toolkit")
    return storage.save(dest, info, rows, labels, parent)


def main():
    os.umask(0o077)
    try:
        result = run(parser().parse_args())
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    except Problem as e:
        print(json.dumps(dict(check="stopped", reason=str(e))), file=sys.stderr)
        return 2
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        UnicodeError,
        RuntimeError,
        AttributeError,
        zipfile.BadZipFile,
        EOFError,
        OverflowError,
    ) as e:
        # Keep snippets, identifiers embedded in invalid values, and filenames out of the model.
        print(
            json.dumps(
                dict(
                    check="stopped",
                    reason=type(e).__name__,
                    remedy="check export schema, file access and archive integrity",
                )
            ),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
