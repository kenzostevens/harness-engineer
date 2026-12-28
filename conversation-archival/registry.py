"""Data-only, tested mappings for unfamiliar JSON exports. No dynamic plug-in code."""

import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from records import (
    decode,
    encode,
    envelope,
    event,
    exact,
    inline,
    read_file,
    require,
    sha,
    token,
    validate,
)


def folder(directory):
    base = Path(directory).expanduser()
    require(not base.is_symlink(), "registry cannot be a link")
    return base.resolve()


def parse_spec(spec):
    exact(
        spec,
        ("name", "format", "thread", "rows", "id", "role", "text", "roles"),
        ("time", "phase", "assets"),
    )
    name = token(spec["name"])
    require(
        re.fullmatch(r"[a-z][a-z0-9-]{0,50}", name)
        and name not in {"codex", "claude", "generic", "auto", "current"},
        "reserved adapter name",
    )
    token(spec["format"])
    require(spec["format"] != "conversation.v1", "reserved format")
    fields = [token(v) for k, v in spec.items() if k not in {"name", "format", "roles"}]
    require(
        len(set(fields)) == len(fields) and not set(fields) & {"format", "complete", "count"},
        "ambiguous mapping",
    )
    require(
        isinstance(spec["roles"], dict)
        and set(spec["roles"].values()) <= {"user", "assistant", "coordinator"},
        "unsupported roles",
    )
    for key in spec["roles"]:
        token(key)
    return name


def adapt(spec, obj):
    parse_spec(spec)
    exact(obj, ("format", "complete", spec["thread"], spec["rows"]), ("count",))
    require(
        obj["format"] == spec["format"] and obj["complete"] is True,
        "adapter version or completeness changed",
    )
    rows = obj[spec["rows"]]
    require(
        isinstance(rows, list) and obj.get("count", len(rows)) == len(rows), "incomplete row set"
    )
    events = []
    for item in rows:
        exact(
            item,
            [spec[k] for k in ("id", "role", "text")],
            [spec[k] for k in ("time", "phase", "assets") if k in spec],
        )

        def field(k, default=None):
            return item.get(spec[k], default) if k in spec else default

        require(field("role") in spec["roles"], "unknown role, adapter needs review")
        events.append(
            event(
                field("id"),
                spec["roles"][field("role")],
                field("text"),
                field("phase"),
                field("time"),
                [inline(x) for x in field("assets", [])],
            )
        )
    validate(events)
    return token(obj[spec["thread"]]), events


def records(directory):
    base = folder(directory)
    if not base.exists():
        return []
    require(base.is_dir(), "registry not a directory")
    result = []
    for p in sorted(base.iterdir()):
        if p.name.startswith("."):
            continue
        require(p.is_dir() and not p.is_symlink(), "unexpected registry entry")
        raw = read_file(p / "adapter.json")
        manifest = decode(read_file(p / "verified.json"))
        spec = decode(raw)
        require(
            parse_spec(spec) == p.name
            and manifest["schema"] == 1
            and sha(raw) == manifest["digest"]
            and manifest["tested"] is True
            and manifest["skill"] == sha(read_file(p / "SKILL.md")),
            "registered adapter changed, revalidate it",
        )
        result.append((spec, manifest))
    return result


def match(directory, obj):
    candidates = [(s, m) for s, m in records(directory) if s["format"] == obj.get("format")]
    require(len(candidates) == 1, "unknown or ambiguous format, use probe and adapter guidance")
    spec, stamp = candidates[0]
    return (*adapt(spec, obj), spec["name"], stamp["digest"])


def register(directory, mapping, sample, expected):
    spec = decode(read_file(mapping))
    name = parse_spec(spec)
    source = read_file(sample)
    answer = read_file(expected)
    a, rows = adapt(spec, decode(source))
    b, truth = envelope(decode(answer))
    require(a == b and rows == truth, "independent known answer did not match")
    require({"user", "assistant"} <= {e["role"] for e in rows}, "sample needs both speakers")
    base = folder(directory)
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    data = encode(spec)
    for prior, manifest in records(base):
        if prior == spec:
            return dict(adapter=name, registered=False, reused=True, tested=len(rows))
        require(
            prior["format"] != spec["format"] and prior["name"] != name,
            "adapter already exists, use a new version or review the existing mapping",
        )
    skill = f"""---
name: {name}
description: Archive a {spec["format"]} export with the verified local mapping.
---
# Archive a {spec["format"]} session

Use the trusted Conversation Archival toolkit. Pass this folder's parent as
`--registry` to `save` and `verify`. The format selects the mapping automatically.
Keep the source and destination private. Stop on schema drift or a failed check.
The example verified this mapping only. Confirm the export's coverage with its provider.
"""
    receipt = dict(
        schema=1,
        tested=True,
        tested_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        digest=sha(data),
        sample=sha(source),
        answer=sha(answer),
        skill=sha(skill.encode()),
        items=len(rows),
        capabilities=sorted({x["phase"] for x in rows}),
        assets=sum(len(x["assets"]) for x in rows),
    )
    with tempfile.TemporaryDirectory(dir=base) as temp:
        stage = Path(temp) / name
        stage.mkdir()
        for f, v in [
            ("adapter.json", data),
            ("verified.json", encode(receipt)),
            ("SKILL.md", skill.encode()),
        ]:
            (stage / f).write_bytes(v)
        require(not (base / name).exists(), "adapter collision")
        stage.rename(base / name)
    return dict(adapter=name, registered=True, tested=len(rows), digest=receipt["digest"])
