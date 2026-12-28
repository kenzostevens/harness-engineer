"""Check UTF-8 transcript and attachment hashes against an independent capture receipt."""

import argparse
import hashlib
import json
import sys
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid_id(value):
    return isinstance(value, str) and bool(value) and value.strip() == value


def verify(transcript, receipt):
    if transcript.is_symlink() or receipt.is_symlink():
        raise ValueError("Use the actual capture files")
    raw = transcript.read_bytes()
    raw.decode("utf-8")
    m = json.loads(receipt.read_text(encoding="utf8"))
    if digest(raw) != m["transcript_sha256"]:
        raise ValueError("Transcript bytes differ from the receipt")
    end = 0
    if not isinstance(m["messages"], list) or not m["messages"]:
        raise ValueError("Expected at least one message")
    for i, item in enumerate(m["messages"], 1):
        a, b = item["start"], item["end"]
        if (
            type(a) is not int
            or type(b) is not int
            or not end <= a < b <= len(raw)
            or type(item["message"]) is not int
            or item["message"] != i
            or ("source_id" in item and not valid_id(item["source_id"]))
            or not item["role"].strip()
        ):
            raise ValueError(f"Invalid order, range or role for message {i}")
        raw[a:b].decode("utf-8")
        if digest(raw[a:b]) != item["sha256"]:
            raise ValueError(f"Message {i} differs from the captured body")
        end = b
    root = transcript.parent.resolve()
    assets = m.get("assets", {})
    for path, expected in assets.items():
        p = Path(path)
        if (
            p.is_absolute()
            or ".." in p.parts
            or (root / p).resolve() != root / p
            or not (root / p).is_file()
        ):
            raise ValueError("Unsafe or missing attachment")
        if digest((root / p).read_bytes()) != expected:
            raise ValueError("An attachment differs from the capture")
    return len(m["messages"]), len(assets)


def verify_chain(index):
    """Verify consecutive saved artifacts. Export completeness is a separate check."""
    if index.is_symlink():
        raise ValueError("Use the original index")
    root = index.parent.resolve()
    parts = json.loads(index.read_text(encoding="utf8"))["parts"]
    if not isinstance(parts, list) or not parts:
        raise ValueError("No parts")
    total = assets = 0
    seen = set()
    previous = thread = last = None
    for part in parts:
        path = Path(part["folder"])
        folder = root / path
        if path.is_absolute() or ".." in path.parts or folder.resolve() != folder:
            raise ValueError("Invalid segment path")
        receipt = folder / "verification.json"
        count, n = verify(folder / "transcript.md", receipt)
        record = json.loads(receipt.read_text(encoding="utf8"))
        if (
            type(part["start"]) is not int
            or type(part["end"]) is not int
            or part["start"] != total + 1
            or part["end"] != total + count
            or record["transcript_sha256"] != part["sha256"]
            or record.get("previous_transcript_sha256") != previous
        ):
            raise ValueError("Gap, wrong order or unlinked segment")
        if thread is not None and thread != record.get("thread_id"):
            raise ValueError("Thread changed")
        thread = record.get("thread_id")
        if "thread_id" in record and not valid_id(thread):
            raise ValueError("Invalid thread ID")
        if previous is not None:
            anchor = record["anchor_source_id"]
            if not thread or not valid_id(anchor) or (last is not None and anchor != last):
                raise ValueError("Boundary identity mismatch")
            seen.add(anchor)
        for item in record["messages"]:
            total += 1
            last = item.get("source_id")
            if previous is not None or "global_message" in item:
                number = item.get("global_message")
                if type(number) is not int or number != total:
                    raise ValueError("Invalid global number")
            if previous is not None and last is None:
                raise ValueError("Missing continuation source ID")
            if last is not None:
                if last in seen:
                    raise ValueError("Repeated source ID")
                seen.add(last)
        previous = part["sha256"]
        assets += n
    return total, assets


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path, nargs="?")
    parser.add_argument("--chain", type=Path)
    parser.add_argument("receipt", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        if args.chain and not args.transcript and not args.receipt:
            messages, assets = verify_chain(args.chain)
        elif not args.chain and args.transcript and args.receipt:
            messages, assets = verify(args.transcript, args.receipt)
        else:
            parser.error("Supply a transcript and receipt, or --chain INDEX")
        print(
            f"Matched {messages} messages and {assets} attachments against the receipt"
        )
    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OSError,
        RuntimeError,
    ) as e:
        print(f"Capture check failed: {e}", file=sys.stderr)
        sys.exit(1)
