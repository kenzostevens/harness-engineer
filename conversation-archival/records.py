"""Common, lossless visible-event contract. No I/O outside selected inputs."""

import base64
import hashlib
import json
import re
from pathlib import Path


class Problem(ValueError):
    """Only use fixed diagnostics and ordinals. Never include source text."""


def require(test, error):
    if not test:
        raise Problem(error)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        + "\n"
    ).encode("utf-8")


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result

    return json.loads(
        raw, object_pairs_hook=unique, parse_constant=lambda _: require(False, "invalid number")
    )


def token(s):
    require(
        isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:@+-]{0,255}", s),
        "missing or unsafe identifier",
    )
    return s


def safe_file(p):
    p = Path(p).expanduser()
    require(p.is_file() and not p.is_symlink(), "expected a regular source file")
    return p


def read_file(p):
    """Read a fixed byte boundary. A partial JSON line never counts as an event."""
    with safe_file(p).open("rb") as f:
        n = f.seek(0, 2)
        f.seek(0)
        data = f.read(n)
        require(len(data) == n, "source changed while reading")
        return data


def exact(obj, required, optional=()):
    require(
        isinstance(obj, dict) and set(required) <= set(obj) <= set(required) | set(optional),
        "missing or unrecognized fields",
    )


SECRET = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|\b(?:sk-[\w-]{20,}|gh[pousr]_[\w]{25,}|"
    r"github_pat_[\w]{35,}|AKIA[A-Z0-9]{16}|xox[abprs]-[\w-]{10,}|AIza[\w-]{35}|"
    r"vercel_blob_rw_[\w-]{10,})\b|(?i:\bbearer\s+[\w.-]{30,}|\bpassword\s*[:=]\s*\S{6,})"
)
MIME = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/webp": "webp",
    "image/gif": "gif",
    "application/pdf": "pdf",
    "text/plain": "txt",
    "text/markdown": "md",
    "application/octet-stream": "bin",
    "audio/mpeg": "mp3",
    "audio/mp4": "m4a",
}
ROLES = {
    "user": {"user"},
    "assistant": {"commentary", "final_answer", "assistant"},
    "coordinator": {"coordinator"},
}


def attachment(mime, data, name=None):
    require(mime in MIME and isinstance(data, bytes) and data, "missing or unsupported attachment")
    if name is None:
        name = "attachment." + MIME[mime]
    require(isinstance(name, str) and name.isprintable() and name.strip(), "invalid asset name")
    if mime.startswith("image/"):
        signatures = {
            "image/png": b"\x89PNG\r\n\x1a\n",
            "image/jpeg": b"\xff\xd8",
            "image/gif": b"GIF8",
            "image/webp": b"RIFF",
        }
        require(
            data.startswith(signatures[mime]) and (mime != "image/webp" or data[8:12] == b"WEBP"),
            "image type mismatch",
        )
    return dict(mime=mime, name=name, size=len(data), sha256=sha(data), data=data)


def inline(obj):
    exact(obj, ("mime", "base64"), ("name",))
    return attachment(obj["mime"], base64.b64decode(obj["base64"], validate=True), obj.get("name"))


def event(uid, role, text, phase=None, stamp=None, files=None, **info):
    token(uid)
    p = phase if phase is not None else role
    require(role in ROLES and p in ROLES[role], "unknown speaker or phase")
    require(isinstance(text, str) and (text or files), "missing message body")
    require(
        stamp is None or (isinstance(stamp, (float, int, str)) and not isinstance(stamp, bool)),
        "invalid timestamp",
    )
    if isinstance(stamp, str):
        require(stamp.isprintable() and len(stamp) <= 128, "invalid timestamp")
    return dict(id=uid, role=role, text=text, phase=p, time=stamp, assets=files or [], **info)


def generic_event(x):
    exact(x, ("id", "role", "text"), ("phase", "time", "assets", "turn_id", "notice"))
    assets = x.get("assets", [])
    require(isinstance(assets, list), "expected ordered attachments")
    extra = {}
    if "turn_id" in x:
        extra["turn_id"] = token(x["turn_id"])
    if "notice" in x:
        require(isinstance(x["notice"], str), "invalid attachment notice")
        extra["notice"] = x["notice"]
    return event(
        x["id"],
        x["role"],
        x["text"],
        x.get("phase"),
        x.get("time"),
        [inline(a) for a in assets],
        **extra,
    )


def meta(row):
    return {
        **{k: v for k, v in row.items() if k not in ("text", "assets")},
        "sha256": sha(row["text"].encode()),
        "assets": [{k: v for k, v in a.items() if k != "data"} for a in row["assets"]],
    }


def validate(rows):
    require(rows, "no visible messages")
    ids = set()
    for i, row in enumerate(rows, 1):
        require(row["id"] not in ids, "duplicate message ID at item %d" % i)
        ids.add(row["id"])
        if (
            SECRET.search(row["text"])
            or SECRET.search(encode(meta(row)).decode())
            or any(
                a["mime"].startswith("text/") and SECRET.search(a["data"].decode())
                for a in row["assets"]
            )
        ):
            raise Problem("potential secret at item %d, review source privately" % i)


def envelope(obj):
    exact(obj, ("format", "thread", "messages", "complete"), ("count",))
    require(
        obj["format"] == "conversation.v1" and obj["complete"] is True,
        "unrecognized or incomplete export",
    )
    rows = obj["messages"]
    require(
        isinstance(rows, list) and obj.get("count", len(rows)) == len(rows),
        "declared count differs",
    )
    events = [generic_event(x) for x in rows]
    validate(events)
    return token(obj["thread"]), events
