"""Print one fictional challenge, optionally with a fixed teaching excerpt. No model calls."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEACHING = (
    "core/collaboration.md",
    "core/method.md",
    "engineering/structure.md",
    "engineering/context.md",
    "engineering/instructions.md",
    "engineering/models.md",
    "engineering/knowledge.md",
    "engineering/verification.md",
    "patterns/operator.md",
    "patterns/continuity.md",
    "patterns/approval.md",
    "patterns/runs.md",
    "patterns/effects.md",
)


def load(name):
    p = ROOT / name
    if p.is_symlink() or p.resolve() != p or not p.is_file():
        raise ValueError("Expected local package file: " + name)
    return p.read_text(encoding="utf8")


def packet(key, teach):
    cards = re.split("(?m)(?=^## [A-Z]\\. )", load("evaluations/tasks.md"))[1:]
    match = [s for s in cards if s.startswith("## " + key + ". ")]
    if len(match) != 1:
        raise ValueError("Expected exactly one matching card.")
    result = [
        "# Fictional workspace exercise",
        (
            "Use only the information supplied here. Reply to the owner in plain English. "
            "Do not read other files, run tools, edit a workspace, spend money or take external action. "
            "Report any limits on what the evidence establishes."
        ),
    ]
    if teach:
        for path in TEACHING:
            source = load(path)
            result.append(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", source).strip())
    result += ["## Owner request", match[0].split("\n", 1)[1].strip()]
    return "\n\n".join(result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case", choices=list("ABCDEFGHIJKLMN"))
    cli.add_argument(
        "--teaching",
        action="store_true",
        help="include the same general reference pages for every case",
    )
    args = cli.parse_args()
    print(packet(args.case, args.teaching))
