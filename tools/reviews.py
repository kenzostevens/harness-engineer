"""Read a private campaign and render Markdown to stdout. Never opens a target."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

LABELS = {
    "audit.md": "Audit",
    "contributions.md": "Lessons",
    "implementation.md": "Handoff",
}
PHASES = {
    "deferred",
    "historical",
    "in progress",
    "implemented",
    "verified",
    "declined",
    "paused",
}
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")


def field(value):
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 220
        or any(c in value for c in "\r\n|[]<>\\\x60")
    ):
        raise ValueError("Expected a short, plain text label")
    return value


def load_file(root, name):
    p = root / name
    if not p.is_file():
        return None
    if p.resolve() != p or p.stat().st_size > 2_000_000:
        raise ValueError("Unsafe path or oversized record")
    return p.read_bytes()


def inspect_campaign(root):
    root = root.resolve()
    if (root / "assessments").is_symlink() or not (root / "assessments").is_dir():
        raise ValueError("Missing local assessments directory")
    rows = []
    needs_review = False
    for p in sorted((root / "assessments").iterdir()):
        if p.name.startswith("."):
            continue
        if not SLUG.fullmatch(p.name) or not p.is_dir() or p.is_symlink():
            raise ValueError("Expected a review folder with a lowercase slug")
        raw = load_file(p, "review.json")
        meta = json.loads(raw) if raw else {}
        name = field(meta.get("title", p.name))
        priority = meta.get("order", 999)
        if type(priority) is not int or priority < 0:
            raise ValueError("Invalid order")
        phase = meta.get("disposition", "deferred")
        if phase not in PHASES:
            raise ValueError("Unknown disposition")
        label = field(meta.get("next", "Revalidate the evidence before action."))
        links = []
        marks = []
        for f, description in LABELS.items():
            data = load_file(p, f)
            if not data or not data.strip():
                marks.append("missing " + description.lower())
                links.append("—")
                continue
            if not data.decode("utf-8").lstrip().startswith("# "):
                marks.append("inspect " + description.lower())
            expected = meta.get("sha256", {}).get(f)
            if not expected:
                marks.append("unsealed")
            elif expected != hashlib.sha256(data).hexdigest():
                marks.append("changed " + description.lower())
            links.append(f"[{description}](assessments/{p.name}/{f})")
        if phase in {"implemented", "verified"}:
            evidence = load_file(p, "outcome.md")
            expected = meta.get("sha256", {}).get("outcome.md")
            if not evidence or not evidence.strip():
                marks.append("missing outcome")
            elif not expected:
                marks.append("unsealed outcome")
            elif expected != hashlib.sha256(evidence).hexdigest():
                marks.append("changed outcome")
            else:
                phase = f"[{phase}](assessments/{p.name}/outcome.md)"
        if marks:
            needs_review = True
            phase = "Review required — " + ", ".join(dict.fromkeys(marks))
        rows.append(
            (priority, name, "| " + " | ".join([name, phase, label, *links]) + " |")
        )
    if not rows:
        raise ValueError("No review folders")
    header = [
        "# Deferred workspace reviews",
        "",
        f"{len(rows)} targets. These records are advice. Nothing in this index grants permission to act. Recheck the actual workspace and its current owner first.",
        "",
        "Open the audit for evidence or the handoff for a future assignment. Lessons concern the shared method. The order reflects the review plan, not a schedule. Status is derived from local records and report hashes. It cannot establish that a target is still unchanged.",
        "",
        "| Target | Disposition | When to revisit | Evidence | Transfer | Later action |",
        "|---|---|---|---|---|---|",
    ]
    return "\n".join(header + [item[2] for item in sorted(rows)]) + "\n", needs_review


def render(root):
    return inspect_campaign(root)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare with saved overview.md, without writing",
    )
    args = parser.parse_args()
    try:
        body, needs_review = inspect_campaign(args.campaign)
        if args.check:
            if load_file(args.campaign.resolve(), "overview.md") != body.encode():
                print("Overview differs from current records", file=sys.stderr)
                return 1
            if needs_review:
                print("Reports need review", file=sys.stderr)
                return 1
            print("Overview matches campaign records. No target was opened.")
        else:
            print(body, end="")
    except (
        OSError,
        KeyError,
        ValueError,
        TypeError,
        AttributeError,
        RuntimeError,
    ) as exc:
        print("Cannot render campaign: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
