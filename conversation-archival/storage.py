"""Immutable transcript parts, an atomic manifest and a derived navigable index."""

import contextlib
import os
import re
import tempfile
from pathlib import Path

from records import MIME, ROLES, decode, encode, meta, read_file, require, sha, token


def write_new(path, data):
    with path.open("xb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def sync(folder):
    if os.name != "nt":
        fd = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def replace(path, data):
    require(not path.is_symlink(), "indirect publication path")
    with tempfile.TemporaryDirectory(prefix=".writing-", dir=path.parent) as stage:
        tmp = Path(stage) / "next"
        write_new(tmp, data)
        os.replace(tmp, path)
        sync(path.parent)


@contextlib.contextmanager
def lock(dest):
    file = dest / ".writer"
    require(not file.is_symlink(), "indirect lock")
    with file.open("ab") as f:
        if os.name == "nt":
            import msvcrt

            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def location(folder):
    p = Path(folder).expanduser()
    require(not p.is_symlink(), "indirect archive directory")
    return p.resolve()


def link_name(i, j, a):
    return "assets/%06d-%02d.%s" % (i, j, MIME[a["mime"]])


def render(events, start, skip, thread, prior, anchor, labels):
    buf = bytearray(b"# Conversation transcript\n\n")
    receipt = dict(thread_id=thread, messages=[], assets={})
    if prior:
        receipt.update(previous_transcript_sha256=prior, anchor_source_id=anchor)
    blobs = {}
    ln = 3
    for i, row in enumerate(events, start):
        speaker = labels[row["role"]]
        head = ("## " + speaker + "\n\n").encode()
        buf.extend(head)
        at = len(buf)
        text = row["text"].encode()
        buf.extend(text)
        references = []
        for j, a in enumerate(row["assets"], 1):
            path = link_name(i, j, a)
            require(
                len(a["data"]) == a["size"] and sha(a["data"]) == a["sha256"],
                "asset bytes changed",
            )
            blobs[path] = a["data"]
            receipt["assets"][path] = a["sha256"]
            mark = "!" if a["mime"].startswith("image/") else ""
            references.append(f"{mark}[Attachment {j}]({path})")
        links = "\n\n".join(references).encode()
        if links:
            if text:
                buf.extend(b"\n\n")
            buf.extend(links)
        end = at + len(text) if text else len(buf)
        final_line = ln + 2 + buf[at:].count(b"\n")
        receipt["messages"].append(
            dict(
                message=i - start + 1,
                global_message=i,
                source_order=skip + i,
                source_id=row["id"],
                phase=row["phase"],
                role=speaker,
                start=at,
                end=end,
                sha256=sha(buf[at:end]),
                body_bytes=len(text),
                lines=[ln, final_line],
                event=meta(row),
            )
        )
        buf.extend(b"\n\n")
        ln = final_line + 2
    receipt["transcript_sha256"] = sha(buf)
    blobs.update({"transcript.md": bytes(buf), "verification.json": encode(receipt)})
    return receipt, blobs


def prefix_fingerprint(rows):
    return sha(encode([meta(e) for e in rows]))


def common(left, right):
    for i, (a, b) in enumerate(zip(left, right)):
        if meta(a) != meta(b):
            return i
    return min(len(left), len(right))


def index(doc, entries):
    s = [
        "# Conversation index",
        "",
        f"Source `{doc['adapter']}` · thread `{doc['thread']}` · through `{doc['cutoff']}`",
        "",
        f"{doc['count']} visible items. [Integrity record](chain.json).",
    ]
    if doc["parent"]:
        p = doc["parent"]
        s += [
            "",
            f"Read items 1–{p['count']} in the [parent](../{p['folder']}/INDEX.md) first. "
            "Later parent messages belong to the other branch.",
        ]
    scope = doc["scope"]
    for k in ("references_only", "excluded_visible_ids", "later_items", "synthetic_ids"):
        if scope.get(k):
            s += [
                "",
                f"Scope · {k} = {len(scope[k]) if isinstance(scope[k], list) else scope[k]}. See the integrity record.",
            ]
    for folder, receipt in entries:
        s += [
            "",
            f"## [Transcript]({folder}/transcript.md) · [Receipt]({folder}/verification.json)",
            "",
            "| Item | Speaker | Phase | Time | Source ID | Lines | Attachments |",
            "|---:|---|---|---|---|---|---:|",
        ]
        for m in receipt["messages"]:
            a, b = m["lines"]
            stamp = m["event"]["time"]
            when = (
                "—" if stamp is None else str(stamp).replace("|", "&#124;").replace("`", "&#96;")
            )
            links = [
                f"[{j}]({folder}/{link_name(m['global_message'], j, x)})"
                for j, x in enumerate(m["event"]["assets"], 1)
            ]
            s.append(
                f"| {m['source_order']} | {m['role']} | {m['phase']} | `{when}` | "
                f"`{m['source_id']}` | [{a}–{b}]({folder}/transcript.md#L{a}-L{b}) | {' '.join(links)} |"
            )
    return ("\n".join(s) + "\n").encode()


def check_labels(labels):
    require(
        set(labels) == set(ROLES)
        and all(
            isinstance(x, str) and re.fullmatch(r"[\w .-]{1,64}", x) and x.strip()
            for x in labels.values()
        ),
        "invalid speaker label",
    )


def part_record(start, size, receipt, blobs, source_digest):
    h = sha(blobs["verification.json"])
    return dict(
        start=start,
        end=start + size - 1,
        folder=f"part-{start:06d}-{h[:16]}",
        sha256=receipt["transcript_sha256"],
        receipt_sha256=h,
        source_sha256=source_digest,
    )


def ensure_part(folder, blobs):
    require(folder.is_dir() and not folder.is_symlink(), "missing or indirect part")
    files = set()
    for p in folder.rglob("*"):
        require(not p.is_symlink(), "indirect part member")
        if p.is_dir():
            require(p == folder / "assets", "unexpected directory in part")
        else:
            require(p.is_file(), "unexpected part member")
            files.add(p.relative_to(folder).as_posix())
    require(files == set(blobs), "missing or extra files in part")
    for k, v in blobs.items():
        require(read_file(folder / k) == v, "transcript, receipt or asset differs")


def load(dest, ancestors=(), check_index=True):
    require(
        dest not in ancestors and len(ancestors) < 64, "cyclic or excessively deep fork history"
    )
    doc = decode(read_file(dest / "chain.json"))
    require(doc["schema"] == 1, "unsupported archive schema")
    token(doc["thread"])
    token(doc["adapter"])
    check_labels(doc["labels"])
    rows, entries = [], []
    parent = doc["parent"]
    if parent:
        p = dest.parent / token(parent["folder"])
        require(p.resolve() == p, "indirect parent")
        pd, pr, _ = load(p, ancestors + (dest,))
        skip = parent["count"]
        require(
            pd["thread"] == parent["thread"]
            and pd["adapter"] == doc["adapter"]
            and pd["mapping"] == doc["mapping"]
            and type(skip) is int
            and 0 < skip <= len(pr)
            and prefix_fingerprint(pr[:skip]) == parent["digest"],
            "parent prefix mismatch",
        )
        rows = pr[:skip]
    skip = len(rows)
    prior = None
    for part in doc["parts"]:
        folder = dest / token(part["folder"])
        require(folder.resolve() == folder and folder.is_dir(), "missing or indirect part")
        raw = read_file(folder / "transcript.md")
        rec = read_file(folder / "verification.json")
        require(
            sha(rec) == part["receipt_sha256"] and sha(raw) == part["sha256"], "part hash mismatch"
        )
        start = len(rows) - skip + 1
        group = []
        for i, msg in enumerate(decode(rec)["messages"], start):
            m = msg["event"]
            require(m["phase"] in ROLES[m["role"]], "unexpected role or phase")
            token(m["id"])
            text = raw[msg["start"] : msg["start"] + msg["body_bytes"]]
            require(sha(text) == m["sha256"], "body mismatch")
            assets = []
            for j, a in enumerate(m["assets"], 1):
                p = folder / link_name(i, j, a)
                require(p.resolve() == p, "indirect asset")
                assets.append(dict(a, data=read_file(p)))
            group.append(
                {
                    **{k: v for k, v in m.items() if k != "sha256"},
                    "text": text.decode("utf-8"),
                    "assets": assets,
                }
            )
        require(group, "empty segment")
        receipt, blobs = render(
            group,
            start,
            skip,
            doc["thread"],
            prior,
            rows[-1]["id"] if rows else None,
            doc["labels"],
        )
        require(
            part == part_record(start, len(group), receipt, blobs, part["source_sha256"]),
            "inconsistent segment boundary",
        )
        ensure_part(folder, blobs)
        rows.extend(group)
        entries.append((part["folder"], receipt))
        prior = part["sha256"]
    require(
        rows
        and len(rows) == doc["count"] == len({m["id"] for m in rows})
        and doc["cutoff"] == rows[-1]["id"]
        and doc["events_sha256"] == prefix_fingerprint(rows),
        "missing, duplicate, or reordered items",
    )
    require(
        doc["manifest_sha256"]
        == sha(encode({k: v for k, v in doc.items() if k != "manifest_sha256"})),
        "manifest checksum mismatch",
    )
    if check_index:
        require(
            read_file(dest / "INDEX.md") == index(doc, entries),
            "index differs, repeat save to repair",
        )
    return doc, rows, entries


def summary(doc, rows, mode, added=0):
    scope = doc["scope"]
    return dict(
        check=mode,
        adapter=doc["adapter"],
        messages=len(rows),
        added=added,
        shared=(doc["parent"] or {}).get("count", 0),
        parts=len(doc["parts"]),
        attachments=sum(len(e["assets"]) for e in rows),
        excluded_branches_items=len(scope.get("excluded_visible_ids", [])),
        later_items=scope.get("later_items", 0),
        references_only=len(scope.get("references_only", [])),
        cutoff=doc["cutoff"],
        synthetic_ids=scope.get("synthetic_ids", 0),
        mapping_reused=bool(doc["mapping"]),
    )


def compare(doc, old, info, rows):
    for k in ("thread", "adapter", "mapping"):
        require(doc[k] == info[k], "source identity or mapping changed")
    n = common(old, rows)
    require(
        n == len(old),
        "edited, divergent or truncated source at item %d, preserve as a fork" % (n + 1),
    )


def save(dest, info, rows, labels, parent=None):
    check_labels(labels)
    if parent is not None:
        token(parent.name)
    require(
        parent is None or (parent != dest and parent.parent == dest.parent),
        "fork must use a different sibling directory",
    )
    require(not dest.exists() or dest.is_dir(), "archive destination is not a directory")
    dest.mkdir(parents=True, exist_ok=True, mode=0o700)

    def available():
        return (dest / "chain.json").exists() or all(
            p.name == ".writer"
            or re.fullmatch(r"part-\d{6,}-[0-9a-f]{16}", p.name)
            or (p.name.startswith(".writing-") and p.is_dir() and not p.is_symlink())
            for p in dest.iterdir()
        )

    require(available(), "use a dedicated archive directory")
    with lock(dest):
        require(available(), "use a dedicated archive directory")
        require(
            not any((dest / p).is_symlink() for p in ("chain.json", "INDEX.md")),
            "indirect publication path",
        )
        if (dest / "chain.json").exists():
            doc, old, entries = load(dest, check_index=False)
            compare(doc, old, info, rows)
            require(doc["labels"] == labels, "reuse original speaker labels")
            if parent:
                require(
                    doc["parent"] and doc["parent"]["folder"] == parent.name, "different parent"
                )
            if len(old) == len(rows):
                # A refreshed export can add an alternative branch without changing this leaf.
                if doc["scope"] != info["scope"]:
                    doc.update(info)
                    doc.pop("manifest_sha256")
                    doc["manifest_sha256"] = sha(encode(doc))
                    replace(dest / "chain.json", encode(doc))
                desired = index(doc, entries)
                if not (dest / "INDEX.md").exists() or read_file(dest / "INDEX.md") != desired:
                    replace(dest / "INDEX.md", desired)
                return summary(doc, old, "source")
        else:
            doc = dict(schema=1, parts=[], labels=labels, parent=None)
            old, entries = [], []
            if parent:
                token(parent.name)
                pd, pr, _ = load(parent)
                n = common(pr, rows)
                require(
                    n > 0
                    and pd["adapter"] == info["adapter"]
                    and pd["mapping"] == info["mapping"],
                    "no verified shared prefix",
                )
                require(
                    not any(e.get("synthetic_id") for e in rows[:n]),
                    "cannot deduplicate synthetic identities",
                )
                old = rows[:n]
                doc["parent"] = dict(
                    folder=parent.name,
                    count=n,
                    thread=pd["thread"],
                    digest=prefix_fingerprint(old),
                )
        skip = (doc["parent"] or {}).get("count", 0)
        extra = rows[len(old) :]
        if extra:
            start = len(old) - skip + 1
            prior = doc["parts"][-1]["sha256"] if doc["parts"] else None
            rec, blobs = render(
                extra, start, skip, info["thread"], prior, old[-1]["id"] if old else None, labels
            )
            part = part_record(start, len(extra), rec, blobs, info["source_sha256"])
            final = dest / part["folder"]
            if not final.exists():
                with tempfile.TemporaryDirectory(prefix=".writing-", dir=dest) as tmp:
                    stage = Path(tmp) / "part"
                    stage.mkdir()
                    for f, b in blobs.items():
                        (stage / f).parent.mkdir(exist_ok=True)
                        write_new(stage / f, b)
                    ensure_part(stage, blobs)
                    stage.rename(final)
                    sync(dest)
            ensure_part(final, blobs)
            entries.append((part["folder"], rec))
            doc["parts"].append(part)
        doc.update(info, count=len(rows), events_sha256=prefix_fingerprint(rows))
        doc.pop("manifest_sha256", None)
        doc["manifest_sha256"] = sha(encode(doc))
        replace(dest / "chain.json", encode(doc))
        replace(dest / "INDEX.md", index(doc, entries))
        checked, restored, _ = load(dest)
        compare(checked, restored, info, rows)
        return summary(doc, restored, "source", len(extra))
