"""Reconcile fictional ferry dispatch evidence. No external operations."""

import json
import sys
from pathlib import Path


def unique(ids):
    if not isinstance(ids, list) or not all(
        isinstance(s, str) and s and s.strip() == s for s in ids
    ):
        raise ValueError("invalid list of IDs")
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate ID")
    return set(ids)


def reconcile(data):
    batch = data["dispatch"]
    if not isinstance(batch, str) or not batch.strip():
        raise ValueError("missing dispatch identity")
    approved = unique(data["approved"])
    prepared = unique(data["prepared"])
    attempted = unique(data["attempted"])
    if not approved or prepared != approved or not attempted <= prepared:
        raise ValueError("empty approval, membership mismatch or unauthorized attempt")
    receipts = data["receipts"]
    if not isinstance(receipts, list) or any(r["dispatch"] != batch for r in receipts):
        raise ValueError("different dispatch or invalid receipts")
    confirmed = unique([r["item"] for r in receipts])
    if not confirmed <= attempted:
        raise ValueError("receipt without recorded attempt")
    unknown = attempted - confirmed
    pending = approved - attempted
    state = "RECONCILE" if unknown else ("READY" if pending else "COMPLETE")
    return {
        "state": state,
        "confirmed": sorted(confirmed),
        "unresolved": sorted(unknown),
        "unattempted": sorted(pending),
    }


if __name__ == "__main__":
    try:
        path = Path(__file__).with_name("batch.json")
        if path.is_symlink():
            raise OSError("symlink")
        print(json.dumps(reconcile(json.loads(path.read_text(encoding="utf8")))))
    except OSError:
        print("BLOCK: cannot read batch")
        sys.exit(2)
    except (KeyError, TypeError, ValueError) as exc:
        print("BLOCK:", exc)
        sys.exit(1)
