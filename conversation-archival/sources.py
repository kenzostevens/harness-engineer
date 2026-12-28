"""Local visible-message readers. No model requests, network or execution of exports."""

import base64
import io
import os
import re
import zipfile
from pathlib import Path

import registry
from records import (
    attachment,
    decode,
    envelope,
    event,
    read_file,
    require,
    sha,
    token,
    validate,
)


def jsonlines(raw):
    for i, line in enumerate(io.BytesIO(raw), 1):
        if line.strip():
            try:
                x = decode(line)
                require(isinstance(x, dict), "expected JSON object")
                yield x
            except (ValueError, TypeError):
                require(False, "invalid or partial JSONL row %d" % i)


def claude_zip(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        choices = [
            x
            for x in z.infolist()
            if x.filename.endswith(".jsonl") and "subagents" not in Path(x.filename).parts
        ]
        roots = [x for x in choices if x.filename == "transcript.jsonl"]
        candidates = roots or choices
        require(len(candidates) == 1, "ambiguous export, select one JSONL explicitly")
        f = candidates[0]
        require(0 < f.file_size <= 512 * 1024**2, "unpack the selected transcript separately")
        return z.read(f)


def clean_command(body):
    # Retain the original wrapper in the receipt for reversibility.
    if body.lstrip().startswith(("<command-name>", "<command-message>")):
        name = re.search(r"<command-name>(.*?)</command-name>", body, re.S)
        args = re.search(r"<command-args>(.*?)</command-args>", body, re.S)
        if name:
            return name[1] + (" " + args[1] if args and args[1] else "")
    return body


def claude(raw, opts, probing=False):
    records = {}
    for x in jsonlines(raw):
        uid = x.get("uuid")
        if x.get("type") in ("user", "assistant") or (
            x.get("type") == "attachment"
            and (x.get("attachment") or {}).get("type") == "queued_command"
        ):
            token(uid)
        if uid:
            require(uid not in records, "duplicate Claude node")
            records[uid] = x

    def visible(x):
        role = x.get("type")
        if role == "attachment":
            a = x.get("attachment", {})
            if a.get("type") != "queued_command" or (a.get("origin") or {}).get("kind") != "human":
                return None
            require(isinstance(a.get("prompt"), (list, str)), "unsupported queued message")
            text = a["prompt"]
            role = "user"
            parts = text if isinstance(text, list) else [{"type": "text", "text": text}]
        elif role in ("user", "assistant"):
            if x.get("isMeta") or x.get("isCompactSummary"):
                return None
            content = x["message"]["content"]
            parts = [{"type": "text", "text": content}] if isinstance(content, str) else content
        else:
            return None
        texts, files, order = [], [], []
        for p in parts:
            typ = p["type"]
            if typ in {
                "tool_use",
                "tool_result",
                "thinking",
                "redacted_thinking",
                "server_tool_use",
                "web_search_tool_result",
                "web_fetch_tool_result",
                "tool_reference",
            }:
                continue
            if typ == "text":
                require(isinstance(p["text"], str), "invalid text block")
                texts.append(p["text"])
                order.append(["text", len(p["text"].encode())])
            elif typ in ("image", "document"):
                a = p["source"]
                require(a["type"] == "base64", "attachment not embedded")
                files.append(
                    attachment(a["media_type"], base64.b64decode(a["data"], validate=True))
                )
                order.append(["asset", len(files)])
            else:
                require(False, "unknown visible Claude block")
        if not texts and not files:
            return None
        original = "\n\n".join(texts)
        body, notice = original, {}
        if role == "user":
            if original.lstrip().startswith(
                (
                    "<task-notification>",
                    "[SYSTEM NOTIFICATION",
                    "Tool loaded.",
                    "<local-command-stdout>",
                    "Caveat: The messages below were generated",
                )
            ):
                require(not files, "ambiguous Claude notification with files")
                return None
            # Only a leading harness reminder is metadata. Never store its contents.
            body = re.sub(
                r"^<system-reminder>.*?</system-reminder>(?:\r?\n){0,2}", "", body, flags=re.S
            )
            if body != original:
                notice["reminder_removed"] = True
                original = body
            if files:
                body = re.sub(r"(?m)^\[Image: source: [^\n]+\]$", "", body)
                body = re.sub(
                    r"(?m)^The (?:attached image is|\d+ attached images, in display order, are) also saved at [^\n]*$",
                    "",
                    body,
                )
            body = clean_command(body)
            if original != body:
                notice["source_form"] = original
        if not body and not files:
            return None
        return event(
            x["uuid"], role, body, stamp=x.get("timestamp"), files=files, blocks=order, **notice
        )

    all_rows = {}
    for uid, x in records.items():
        v = visible(x)
        if v:
            all_rows[uid] = v
    require(all_rows, "no visible Claude messages")
    if probing:
        # Some terminal nodes contain tools. Find the last visible node on each path.
        parents = {
            r.get("parentUuid") if r.get("parentUuid") in records else r.get("logicalParentUuid")
            for r in records.values()
        }
        leaves = set()
        for node in records.keys() - parents:
            visited = set()
            while node in records and node not in visited:
                if node in all_rows:
                    leaves.add(node)
                    break
                visited.add(node)
                r = records[node]
                node = (
                    r.get("parentUuid")
                    if r.get("parentUuid") in records
                    else r.get("logicalParentUuid")
                )
        return dict(
            adapter="claude",
            last_message=next(reversed(all_rows)),
            leaf_count=len(leaves),
            possible_leaves=sorted(leaves)[:24],
        )
    leaf = opts.leaf or next(reversed(all_rows))
    require(leaf in all_rows, "unknown visible leaf")
    seen, result = set(), []
    cur = leaf
    while cur is not None:
        require(cur in records and cur not in seen, "missing or cyclic Claude parent")
        seen.add(cur)
        r = records[cur]
        if cur in all_rows:
            result.append(all_rows[cur])
        parent = r.get("parentUuid")
        if parent not in records and r.get("logicalParentUuid"):
            parent = r["logicalParentUuid"]
        cur = parent
    result.reverse()
    off = [k for k in all_rows if k not in seen]
    require(not off or opts.leaf, "other visible branches detected, use probe and select --leaf")
    sid = records[leaf].get("sessionId")
    if opts.source != "current":
        sid = sid or opts.thread
    require(sid, "Claude export lacks session ID, supply --thread")
    return token(sid), result, dict(leaf=leaf, excluded_visible_ids=off)


def codex_home(opts):
    return Path(opts.sessions or os.getenv("CODEX_HOME", "~/.codex")).expanduser().resolve()


def locate(opts, sid):
    token(sid)
    home = codex_home(opts)
    choices = [
        p
        for section in ("sessions", "archived_sessions")
        for p in (home / section).glob("**/rollout-*-" + sid + ".jsonl")
    ]
    require(len(choices) == 1, "missing or ambiguous Codex session, select an export")
    require(choices[0].resolve() == choices[0], "indirect session paths refused")
    return choices[0]


def data_image(uri):
    m = re.match(r"data:(image/[a-z]+);base64,", uri)
    require(m, "image is not embedded, recover original bytes first")
    return attachment(m[1], base64.b64decode(uri[m.end() :], validate=True))


def user_form(body):
    marker = "## My request:\n"
    if (
        body.lstrip().startswith(("# Files mentioned by the user:", "# Files pasted by the user:"))
        and marker in body
    ):
        i = body.index(marker) + len(marker)
        return body[i:], {"notice": body[:i]}
    return body, {}


def codex_event(b, turn, stamp, number):
    t = b["type"]
    details = b.get("internal_chat_message_metadata_passthrough") or {}
    turn = details.get("turn_id") or turn
    time = details.get("create_time") or stamp
    extra = {"turn_id": token(turn)} if turn else {}
    uid = b.get("id")
    if (
        t == "function_call_output"
        and b.get("namespace") == "codex_app"
        and b.get("name") in ("create_thread", "send_message_to_thread")
    ):
        s = b.get("output")
        if not isinstance(s, str) or not s.startswith("<codex_delegation>"):
            return None
        m = re.fullmatch(
            r"<codex_delegation>\n  <source_thread_id>([^<]+)</source_thread_id>\n  <input>(.*)</input>\n</codex_delegation>",
            s,
            re.S,
        )
        require(m, "incomplete coordinator prompt")
        return event(uid, "coordinator", m[2], stamp=time, origin=token(m[1]), **extra)
    if t != "message" or b.get("role") in ("developer", "system", "tool"):
        return None
    role = b["role"]
    require(role in ("user", "assistant"), "unsupported message role")
    require(
        not b.get("truncated") and b.get("status") not in ("incomplete", "failed"),
        "incomplete message",
    )
    parts = b["content"]
    kinds = details.get("content_item_kinds")
    require(kinds is None or len(parts) == len(kinds), "invalid Codex content metadata")
    texts, files, order = [], [], []
    for i, p in enumerate(parts):
        kind = kinds[i] if kinds else None
        if role == "user" and kinds:
            if kind in (
                "agents_md.instructions",
                "environments.environment_context",
                "images.wrapper",
                "turn_aborted",
                "turn_aborted.notice",
                "instructions",
                "skill.instructions",
            ):
                continue
            require(kind in ("user.text", "user.image"), "unknown user content kind")
        if p["type"] in ("input_text", "output_text"):
            s = p["text"]
            if (
                role == "user"
                and not kinds
                and s.startswith(
                    (
                        "# AGENTS.md instructions for ",
                        "<environment_context>",
                        "<turn_aborted>",
                        "<permissions instructions>",
                    )
                )
            ):
                continue
            texts.append(s)
            order.append(["text", len(s.encode())])
        elif p["type"] == "input_image":
            files.append(data_image(p["image_url"]))
            order.append(["asset", len(files)])
        else:
            require(False, "unsupported Codex content block")
    if not texts and not files:
        return None
    body = "\n\n".join(texts)
    if role == "user":
        body, notice = user_form(body)
        extra.update(notice)
    if not uid:
        require(not kinds, "missing Codex message ID")
        uid = "ordinal-" + str(number)
        extra["synthetic_id"] = True
    return event(uid, role, body, b.get("phase"), time, files, blocks=order, **extra)


def codex(raw, opts, seen=None):
    seen = set() if seen is None else seen
    it = iter(jsonlines(raw))
    first = next(it, None)
    require(first and first.get("type") == "session_meta", "missing session metadata")
    head = first["payload"]
    sid = token(head["id"])
    require(sid not in seen and len(seen) < 64, "cyclic or excessively deep session ancestry")
    seen.add(sid)
    base = head.get("history_base")
    rows, info = [], {"ancestors": []}
    if base:
        parent = token(base["thread_id"])
        stop = base["end_byte_offset"]
        require(
            type(stop) is int and stop > 0,
            "invalid Codex parent boundary",
        )
        p = locate(opts, parent)
        with p.open("rb") as f:
            require(stop <= p.stat().st_size, "truncated Codex parent")
            prefix = f.read(stop)
        require(prefix.endswith(b"\n"), "partial Codex parent row")
        # A fork made before its parent's split can refer directly to an older
        # ancestor. history_base identifies the byte owner. Bind both cutoffs.
        ordinal = base.get("end_ordinal_exclusive")
        if ordinal is not None:
            owner = decode(io.BytesIO(prefix).readline())["payload"]
            prior = (owner.get("history_base") or {}).get("end_ordinal_exclusive", 0)
            require(
                type(ordinal) is int
                and type(prior) is int
                and prior + prefix.count(b"\n") == ordinal
                and ordinal == head.get("forked_from_ordinal_exclusive", ordinal),
                "Codex ordinal and byte boundaries disagree",
            )
        got, rows, info = codex(prefix, opts, seen)
        require(got == parent, "wrong parent session")
        info["ancestors"].append([parent, len(rows), stop, sha(prefix)])
    elif head.get("forked_from_id"):
        require(False, "fork has no parent boundary, use paginated export")
    turn = None
    async_ids = {}
    for n, x in enumerate(it, 2):
        t = x["type"]
        if t == "event_msg":
            payload = x["payload"]
            if payload["type"] == "task_started":
                turn = payload.get("turn_id")
            # These visible status replies can lack a response_item. Do not
            # infer delivery from a tool invocation or include its arguments.
            if payload["type"] == "item_completed":
                item = payload["item"]
                if item["type"] == "AgentMessage" and item.get("delivery") == "async":
                    require(
                        not item.get("truncated")
                        and all(c["type"] == "Text" for c in item["content"]),
                        "incomplete asynchronous message",
                    )
                    body = "".join(c["text"] for c in item["content"])
                    delivered = event(
                        item["id"],
                        "assistant",
                        body,
                        item["phase"],
                        x.get("timestamp"),
                        turn_id=token(payload["turn_id"]),
                    )
                    require(item["id"] not in async_ids, "repeated delivery")
                    async_ids[item["id"]] = delivered
                    rows.append(delivered)
            require(
                payload["type"] != "thread_rolled_back", "rollback detected, use paginated export"
            )
        elif t == "response_item":
            v = codex_event(x["payload"], turn, x.get("timestamp"), n)
            if v and v["id"] in async_ids:
                prior = async_ids[v["id"]]
                require(
                    all(prior[k] == v[k] for k in ("role", "text", "phase")) and not v["assets"],
                    "conflicting asynchronous delivery",
                )
            elif v:
                rows.append(v)
        else:
            require(
                t
                in (
                    "compacted",
                    "turn_context",
                    "token_usage_record",
                    "world_state",
                    "inter_agent_communication_metadata",
                ),
                "unsupported Codex record",
            )
    return sid, rows, info


def locate_claude(opts, sid):
    """Only a named main transcript can be current. Never infer by mtime or cwd."""
    token(sid)
    home = Path(opts.sessions or os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude")
    projects = home.expanduser().resolve() / "projects"
    require(
        projects.is_dir() and not projects.is_symlink(),
        "Claude projects unavailable, select an export",
    )
    choices = [
        p
        for pattern in ("*/" + sid + ".jsonl", "*/" + sid + "/transcript.jsonl")
        for p in projects.glob(pattern)
    ]
    require(len(choices) == 1, "missing or ambiguous Claude session, select one transcript")
    path = choices[0]
    require(path.resolve() == path and path.is_file(), "indirect Claude transcript refused")
    return path


def current_source(opts):
    ids = {
        "codex": os.environ.get("CODEX_THREAD_ID"),
        "claude": os.environ.get("CLAUDE_CODE_SESSION_ID"),
    }
    kind = opts.expect
    if kind is None:
        active = [name for name, value in ids.items() if value]
        require(
            len(active) <= 1, "multiple active hosts, select --expect claude or --expect codex"
        )
        # An explicit thread without an active host retains the Codex lookup convention.
        kind = active[0] if active else "codex"
    require(kind in ids, "current supports Claude Code or Codex, otherwise select an export")
    sid = opts.thread or ids[kind]
    require(sid, "session ID unavailable, supply an exact thread ID or an export file")
    path = locate_claude(opts, sid) if kind == "claude" else locate(opts, sid)
    return kind, sid, path


def read_source(opts):
    current = opts.source == "current"
    if current:
        host, wanted, path = current_source(opts)
    else:
        path = Path(opts.source).expanduser()
    raw = read_file(path)
    digest = sha(raw)
    kind, adapter, info = None, None, {}
    if raw.startswith(b"PK\x03\x04"):
        raw = claude_zip(raw)
        kind = "claude"
    first = io.BytesIO(raw.lstrip()).readline()
    try:
        initial = decode(first)
    except ValueError:
        initial = None
    if (
        kind is None
        and isinstance(initial, dict)
        and "type" in initial
        and "format" not in initial
    ):
        kind = "codex" if initial["type"] == "session_meta" else "claude"
    if kind == "codex":
        sid, rows, info = codex(raw, opts)
    elif kind == "claude":
        sid, rows, info = claude(raw, opts)
    else:
        doc = decode(raw)
        require(isinstance(doc, dict), "expected one complete JSON envelope")
        if doc.get("format") == "conversation.v1":
            kind = "generic"
            sid, rows = envelope(doc)
        else:
            sid, rows, kind, adapter = registry.match(opts.registry, doc)
    require(not current or (kind == host and sid == wanted), "wrong local session")
    require(not opts.thread or opts.thread == sid, "wrong thread")
    require(not opts.leaf or kind == "claude", "leaf is Claude-only")
    if any(r.get("synthetic_id") for r in rows):
        info["synthetic_ids"] = sum(bool(r.get("synthetic_id")) for r in rows)
    require(not opts.expect or opts.expect == kind, "unexpected adapter")
    require(rows, "no visible messages")
    if opts.until:
        selected = next((i + 1 for i, r in enumerate(rows) if r["id"] == opts.until), None)
        require(selected, "requested cutoff absent")
        info["later_items"] = len(rows) - selected
        rows = rows[:selected]
    # A path in text is never permission to open it. Embed only explicitly mapped copies.
    mapping = decode(read_file(opts.assets)) if opts.assets else {}
    require(isinstance(mapping, dict), "expected attachment map")
    for row in rows:
        notice = row.get("notice", "")
        listed = len(re.findall(r"(?m)^- ", notice))
        missing = max(listed - len(row["assets"]), int("# Files pasted by the user:" in notice))
        if row["id"] in mapping:
            additions = mapping.pop(row["id"])
            require(
                isinstance(additions, list) and additions and len(additions) >= missing,
                "incomplete attachment mapping",
            )
            for a in additions:
                supplied = Path(a["path"])
                data = read_file(supplied)
                require(sha(data) == a["sha256"], "supplemental attachment digest mismatch")
                row["assets"].append(attachment(a["mime"], data, a.get("name", supplied.name)))
        elif missing:
            require(
                opts.references_only,
                "item %s has file references, use --assets or explicit --references-only"
                % row["id"],
            )
            info.setdefault("references_only", []).append(row["id"])
    require(not mapping, "unused attachment mapping")
    validate(rows)
    return dict(
        thread=sid,
        adapter=kind,
        mapping=adapter,
        source_sha256=digest,
        scope=info,
        cutoff=rows[-1]["id"],
    ), rows


def probe(opts):
    path = opts.source
    if path == "current":
        host, sid, path = current_source(opts)
    raw = read_file(path)
    if raw.startswith(b"PK\x03\x04"):
        raw = claude_zip(raw)
    first = io.BytesIO(raw.lstrip()).readline()
    try:
        doc = decode(first)
    except ValueError:
        doc = decode(raw)
    require(isinstance(doc, dict), "convert the export to an object with an ordered message list")
    if doc.get("type") == "session_meta":
        actual = token(doc["payload"]["id"])
        require(opts.source != "current" or (host == "codex" and sid == actual), "wrong local session")
        require(not opts.thread or opts.thread == actual, "wrong thread")
        require(not opts.expect or opts.expect == "codex", "unexpected adapter")
        return dict(adapter="codex", thread=actual)
    if "type" in doc and "format" not in doc:
        require(not opts.expect or opts.expect == "claude", "unexpected adapter")
        expected = sid if opts.source == "current" else opts.thread
        if expected:
            require(
                any(
                    x.get("sessionId") == expected and x.get("type") in ("user", "assistant")
                    for x in jsonlines(raw)
                ),
                "wrong local session",
            )
        return claude(raw, None, probing=True)
    require(opts.source != "current", "wrong local session")

    def fields(x):
        return {
            k: type(v).__name__
            for k, v in list(x.items())[:32]
            if re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]{0,47}", k)
        }

    fmt = doc.get("format")
    return dict(
        format=token(fmt) if fmt else None,
        fields=fields(doc),
        lists={
            k: fields(doc[k][0])
            for k in fields(doc)
            if isinstance(doc[k], list) and doc[k] and isinstance(doc[k][0], dict)
        },
    )
