"""Offline fixtures only. Invokes isolated processes, never a real user's registry."""

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "conversation-archival"
sys.path.insert(0, str(KIT))
import storage
from records import envelope

PNG = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jZioAAAAASUVORK5CYII="
)
ITEM = dict(id="a", role="user", text="  Hi 👋 e\u0301!\r\n## Assistant\n\n```\n  \n```\n")
ANSWER = dict(id="b", role="assistant", text="**One**\n", phase="commentary", time=7)
LATER = dict(id="c", role="assistant", text="Done", phase="final_answer")


def doc(*rows):
    return {"format": "conversation.v1", "thread": "A", "complete": True, "messages": rows}


def put(p, value):
    p.write_bytes(json.dumps(value, ensure_ascii=False).encode())
    return p


def lines(*items):
    return b"".join(json.dumps(i).encode() + b"\n" for i in items)


def hashes(folder):
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob("*")
        if p.is_file()
    }


def claude(i, role, text, parent=None, **extra):
    return dict(
        type=role,
        uuid=i,
        parentUuid=parent,
        sessionId="session",
        message=dict(content=text),
        **extra,
    )


def cx(sid, **kw):
    return dict(type="session_meta", payload=dict(id=sid, **kw))


def message(i, role, text, **fields):
    return {
        "type": "response_item",
        "payload": dict(
            type="message",
            role=role,
            id=i,
            content=[dict(type="input_text" if role == "user" else "output_text", text=text)],
            **fields,
        ),
    }


class Archival(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name).resolve()
        self.source = put(self.d / "export.json", doc(ITEM, ANSWER))
        self.out = self.d / "capture"
        self.registry = self.d / "adapters"

    def call(self, *args, fail=False):
        r = subprocess.run(
            [sys.executable, "-I", str(KIT / "archive.py"), *map(str, args)],
            env={**os.environ, "CONVERSATION_ARCHIVAL_HOME": str(self.registry)},
            cwd=self.d,
            capture_output=True,
        )
        self.assertEqual(bool(r.returncode), fail, r.stderr[:350])
        self.assertNotIn(b"private-content", r.stdout + r.stderr)
        return json.loads(r.stderr if fail else r.stdout)

    def save(self, *args, fail=False, dest=None):
        return self.call("save", self.source, "--out", dest or self.out, *args, fail=fail)

    def rows(self, folder=None):
        return storage.load(folder or self.out)[1]

    def integrity(self, fail=False):
        return self.call("verify", self.out, fail=fail)

    def external(self):
        subprocess.run(
            [
                sys.executable,
                "-I",
                str(ROOT / "tools/verify_capture.py"),
                "--chain",
                str(self.out / "chain.json"),
            ],
            capture_output=True,
            check=True,
        )

    def test_exact_order_and_equal_messages(self):
        put(self.source, doc(ITEM, ANSWER, dict(ITEM, id="copy")))
        self.assertEqual(self.save()["messages"], 3)
        self.assertEqual(
            [r["text"] for r in self.rows()], [ITEM["text"], ANSWER["text"], ITEM["text"]]
        )
        self.assertEqual(self.rows()[1]["phase"], "commentary")
        self.external()
        self.assertEqual(self.integrity()["check"], "integrity-only")

    def test_incremental_resume_and_idempotence(self):
        self.save("--until", "a")
        part = next(self.out.glob("part-*"))
        before = hashes(part)
        result = self.save()
        self.assertEqual((result["added"], result["parts"]), (1, 2))
        self.assertEqual(before, hashes(part))
        snapshot = hashes(self.out)
        self.assertEqual(self.save()["added"], 0)
        self.assertEqual(snapshot, hashes(self.out))
        self.external()
        self.call("verify", self.out, "--source", self.source)
        put(self.source, doc(ITEM, ANSWER, LATER))
        self.call("verify", self.out, "--source", self.source, fail=True)
        self.call("verify", self.out, "--source", self.source, "--until", "b")

    def test_prefix_edit_and_source_identity(self):
        self.save()
        before = hashes(self.out)
        for obj in [
            doc(ITEM),
            doc(dict(ITEM, text="edit"), ANSWER),
            doc(ANSWER, ITEM),
            dict(doc(ITEM, ANSWER), thread="else"),
            doc(ITEM, dict(ANSWER, phase="final_answer")),
        ]:
            put(self.source, obj)
            self.save(fail=True)
            self.assertEqual(before, hashes(self.out))

    def test_fork_later_parent_growth_and_parent_tamper(self):
        self.save()
        child = self.d / "fork"
        put(self.source, dict(doc(ITEM, LATER), thread="B"))
        self.assertEqual(self.save("--fork-from", self.out, dest=child)["shared"], 1)
        self.assertNotIn(ITEM["text"].encode(), next(child.glob("*/transcript.md")).read_bytes())
        put(self.source, doc(ITEM, ANSWER, LATER))
        self.save()
        self.assertEqual(len(self.rows(child)), 2)
        next(self.out.glob("*/transcript.md")).write_text("edit")
        self.call("verify", child, fail=True)

    def test_branch_exact_duplicate_no_spurious_copy(self):
        self.save()
        child = self.d / "child"
        put(self.source, dict(doc(ITEM, ANSWER), thread="clone"))
        self.assertEqual(self.save("--fork-from", self.out, dest=child)["parts"], 0)
        self.assertEqual(len(self.rows(child)), 2)
        put(self.source, dict(doc(dict(ITEM, id="other"), ANSWER), thread="other"))
        self.save("--fork-from", self.out, dest=self.d / "other", fail=True)

    def test_corrupt_receipt_and_chain(self):
        self.save()
        for f in [
            next(self.out.glob("*/verification.json")),
            self.out / "chain.json",
            self.out / "INDEX.md",
        ]:
            before = f.read_bytes()
            f.write_bytes(
                before.replace(b'"thread":"A"', b'"thread":"B"')
                if f.name == "chain.json"
                else b"bad"
            )
            self.integrity(True)
            f.write_bytes(before)
        self.integrity()

    def test_image_only_and_tamper(self):
        put(
            self.source,
            doc(
                dict(ITEM, text="", assets=[dict(mime="image/png", base64=PNG, name="../../bad")])
            ),
        )
        self.assertEqual(self.save()["attachments"], 1)
        self.external()
        a = next(self.out.glob("*/assets/*.png"))
        self.assertEqual(a.read_bytes(), base64.b64decode(PNG))
        self.assertEqual(self.rows()[0]["text"], "")
        a.write_bytes(b"edit")
        self.integrity(True)
        self.save(fail=True)

    def test_secret_never_published_or_echoed(self):
        put(self.source, doc(dict(ITEM, text="password=" + "private-content")))
        self.save(fail=True)
        self.assertFalse(self.out.exists())

    def test_truncation_duplicates_and_schema_drift(self):
        for bad in [
            dict(doc(ITEM), complete=False),
            dict(doc(ITEM), count=2),
            doc(ITEM, ITEM),
            doc(dict(ITEM, role="system")),
            doc(dict(ITEM, unexpected="private-content")),
            doc(dict(ITEM, assets=[dict(mime="image/png", base64="broken")])),
        ]:
            put(self.source, bad)
            self.save(fail=True)
        for b in [b'{"a":1,"a":2}', b'{"a":1', b"{}\ninvalid"]:
            self.source.write_bytes(b)
            self.save(fail=True)
        self.assertFalse(self.out.exists())

    def test_cutoff_and_reference_coverage(self):
        put(self.source, doc(dict(ITEM, notice="# Files pasted by the user:\n- example")))
        self.save("--until", "missing", fail=True)
        self.save(fail=True)
        asset = self.d / "copy"
        asset.write_bytes(b"file body")
        mapping = put(
            self.d / "assets.json",
            {
                "a": [
                    dict(
                        path=str(asset),
                        mime="text/plain",
                        sha256=hashlib.sha256(asset.read_bytes()).hexdigest(),
                    )
                ]
            },
        )
        self.assertEqual(self.save("--assets", mapping)["attachments"], 1)
        asset.write_bytes(b"edited")
        self.save("--assets", mapping, fail=True)
        self.assertEqual(self.save("--references-only", dest=self.d / "ref")["references_only"], 1)

    def test_symlinks_and_unmanaged_output(self):
        self.out.mkdir()
        (self.out / "INDEX.md").write_text("owner file")
        self.save(fail=True)
        self.assertEqual((self.out / "INDEX.md").read_text(), "owner file")
        if os.name != "nt":
            link = self.d / "indirect"
            link.symlink_to(self.out)
            self.save(dest=link, fail=True)

    def test_recover_both_publication_boundaries(self):
        self.save("--until", "a")
        for crash in ("chain.json", "INDEX.md"):
            data = doc(ITEM, ANSWER) if crash == "chain.json" else doc(ITEM, ANSWER, LATER)
            put(self.source, data)
            _, rows = envelope(json.loads(self.source.read_bytes()))
            info = dict(
                thread="A",
                adapter="generic",
                mapping=None,
                scope={},
                cutoff=rows[-1]["id"],
                source_sha256=storage.sha(self.source.read_bytes()),
            )
            original = storage.replace

            def fail(p, b):
                if p.name == crash:
                    raise OSError("simulated interruption")
                original(p, b)

            with patch.object(storage, "replace", fail), self.assertRaises(OSError):
                storage.save(
                    self.out,
                    info,
                    rows,
                    dict(user="User", assistant="Assistant", coordinator="Coordinator"),
                )
            self.save()
            self.assertEqual(len(self.rows()), len(rows))
            self.external()

    def test_claude_zip_queued_and_compaction(self):
        rows = [
            claude("a", "user", "  raw\n"),
            claude("b", "assistant", [dict(type="thinking", thinking="private-content")], "a"),
            dict(
                type="attachment",
                uuid="c",
                parentUuid="b",
                attachment=dict(
                    type="queued_command",
                    origin=dict(kind="human"),
                    prompt=[
                        dict(type="text", text="stop"),
                        dict(
                            type="image",
                            source=dict(type="base64", media_type="image/png", data=PNG),
                        ),
                    ],
                ),
            ),
            dict(type="system", uuid="d", logicalParentUuid="c", parentUuid=None),
            claude("e", "user", "summary", "d", isCompactSummary=True),
            claude("f", "assistant", "OK", "e"),
        ]
        with zipfile.ZipFile(self.source, "w") as z:
            z.writestr("transcript.jsonl", lines(*rows))
            z.writestr("subagents/second.jsonl", "invalid")
        self.assertEqual(self.save()["attachments"], 1)
        self.assertEqual([x["text"] for x in self.rows()], ["  raw\n", "stop", "OK"])
        self.external()
        self.source.write_bytes(lines(*rows))
        self.assertEqual(self.save()["added"], 0)

    def test_claude_rewind_and_branch_selection(self):
        self.source.write_bytes(
            lines(
                claude("a", "user", "hi"),
                claude("b", "assistant", "other", "a"),
                claude("c", "assistant", "selected", "a"),
            )
        )
        self.save(fail=True)
        self.assertEqual(self.call("probe", self.source)["leaf_count"], 2)
        self.assertEqual(self.save("--leaf", "c")["excluded_branches_items"], 1)
        self.assertEqual(self.rows()[-1]["text"], "selected")

    def test_claude_incomplete_and_cycle(self):
        for parent in ["a", "unknown"]:
            self.source.write_bytes(lines(claude("a", "user", "hi", parent)))
            self.save(fail=True)
        with zipfile.ZipFile(self.source, "w") as z:
            for f in ("a", "b"):
                z.writestr(f + ".jsonl", lines(claude(f, "assistant", "hello")))
        self.save(fail=True)

    def test_codex_metadata_tools_and_compaction(self):
        self.source.write_bytes(
            lines(
                cx("host"),
                message("a", "user", "same"),
                dict(type="compacted", payload=dict(message="private-content")),
                message("s", "developer", "private-content"),
                dict(
                    type="response_item",
                    payload=dict(type="function_call_output", output="private-content"),
                ),
                message("b", "assistant", "progress", phase="commentary"),
                message("c", "assistant", "done", phase="final_answer"),
            )
        )
        self.save()
        self.assertEqual([r["phase"] for r in self.rows()], ["user", "commentary", "final_answer"])
        self.assertFalse(
            any(b"private-content" in p.read_bytes() for p in self.out.rglob("*") if p.is_file())
        )

    def test_codex_parent_slice_and_missing_parent(self):
        prefix = lines(cx("original"), message("q", "user", "question"))
        p = self.d / "sessions/rollout-test-original.jsonl"
        p.parent.mkdir()
        self.source.write_bytes(
            lines(
                cx("branch", history_base=dict(thread_id="original", end_byte_offset=len(prefix))),
                message("a", "assistant", "answer"),
            )
        )
        self.save("--sessions", self.d, fail=True)
        p.write_bytes(prefix + lines(message("x", "assistant", "wrong")))
        self.save("--sessions", self.d)
        self.assertEqual([x["id"] for x in self.rows()], ["q", "a"])
        p.write_bytes(prefix[:-2])
        self.save("--sessions", self.d, fail=True)

    def test_registered_mapping_reused_by_fresh_process(self):
        m = put(
            self.d / "schema",
            dict(
                name="custom",
                format="other-1",
                thread="chat",
                rows="turns",
                role="who",
                id="key",
                roles=dict(u="user", a="assistant"),
                text="value",
            ),
        )
        f = put(
            self.d / "sample",
            {
                "format": "other-1",
                "complete": True,
                "chat": "X",
                "turns": [dict(who="u", key="q", value="Q"), dict(who="a", key="r", value="R")],
            },
        )
        truth = put(
            self.d / "answer",
            dict(
                doc(dict(role="user", id="q", text="Q"), dict(role="assistant", id="r", text="R")),
                thread="X",
            ),
        )
        self.call("register", m, "--sample", f, "--expect", self.source, fail=True)
        self.call("register", m, "--sample", f, "--expect", truth)
        self.assertTrue((self.registry / "custom/SKILL.md").is_file())
        registered = self.call("adapters")["registered"][0]
        self.assertTrue(registered["tested_at"].endswith("+00:00"))
        self.assertEqual(registered["phases"], ["assistant", "user"])
        content = json.loads(f.read_bytes())
        content["chat"] = "Y"
        content["turns"][0]["value"] = "Different"
        put(self.source, content)
        self.assertTrue(self.save()["mapping_reused"])
        self.assertEqual(self.rows()[0]["text"], "Different")
        content["format"] = "other-2"
        put(self.source, content)
        self.save(fail=True)
        (self.registry / "custom/adapter.json").write_text("{}")
        self.call("adapters", fail=True)

    def test_unfinished_staging_and_unmanaged_folder(self):
        self.out.mkdir()
        user_file = self.out / "owner.txt"
        user_file.write_text("kept")
        self.save(fail=True)
        self.assertEqual(list(self.out.iterdir()), [user_file])
        user_file.unlink()
        partial = self.out / ".writing-simulated"
        partial.mkdir()
        (partial / "incomplete").write_bytes(b"partial")
        self.assertEqual(self.save()["messages"], 2)
        self.assertEqual(len(self.rows()), 2)

    def test_interrupt_before_commit_is_resumable(self):
        command = """import os,sys
sys.path.insert(0,sys.argv.pop(1))
import storage,archive
orig=storage.write_new
def interrupted(p,data):
    orig(p,data)
    if p.name=='transcript.md':os._exit(47)
storage.write_new=interrupted
sys.exit(archive.main())"""
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-c",
                command,
                str(KIT),
                "save",
                str(self.source),
                "--out",
                str(self.out),
            ],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 47)
        self.assertFalse((self.out / "chain.json").exists())
        self.assertEqual(self.save()["messages"], 2)
        self.integrity()

    def test_desktop_reordered_pages_and_truncation(self):
        if not shutil.which("node"):
            self.skipTest("optional desktop bridge check needs Node")
        code = r"""
const capture=eval(require("fs").readFileSync(process.argv[1],"utf8"))
const message=(id)=>({id,type:"agentMessage",phase:"commentary",text:id})
async function trial(fault){
 const reader=async opts=>{
  let data
  if(opts.itemCursor) data={threadId:"t",turnId:fault==="cross"?"other":"n",
             items:[message("second")],nextItemCursor:fault==="loop"?"item":null}
  else if(opts.cursor)data={thread:{id:"t"},turns:[{id:"o",startedAt:1,items:[
          {id:"first",type:"userMessage",content:[{type:"text",text:" hi "}]}]}],
          page:{order:"newest_first",nextCursor:null,hasMore:false}}
  else data={thread:{id:"t"},turns:[{id:"n",startedAt:2,nextItemCursor:"item",
       items:[{...message(fault==="duplicate"?"first":"third"),truncated:fault==="truncated"}]}],
       page:{order:"newest_first",hasMore:true,nextCursor:"prior"}}
  return {content:[{text:JSON.stringify(data)}]}
 }
 return (await capture({thread:"t",read:reader})).source
}
;(async()=>{
 const x=await trial()
 if (x.messages.map(m=>m.id).join(",")!=="first,second,third" || x.messages[0].text!==" hi ") throw Error("order")
 for (const bad of ["cross","loop","duplicate","truncated"]){
  let failed=false
  try {await trial(bad)}catch{failed=true}
  if (!failed) throw Error(bad)
 }
})().catch(e=>{console.error(e.message);process.exitCode=1})
"""
        subprocess.run(["node", "-e", code, str(KIT / "desktop.js")], check=True, timeout=12)

    def test_claude_slash_command_and_wrapper(self):
        original = "<command-name>/example</command-name><command-args>hello</command-args>"
        self.source.write_bytes(
            lines(claude("q", "user", original), claude("a", "assistant", "ok", "q"))
        )
        self.save()
        event = self.rows()[0]
        self.assertEqual((event["text"], event["source_form"]), ("/example hello", original))

    def test_codex_truncated_message(self):
        self.source.write_bytes(
            lines(cx("sample"), message("q", "user", "hidden", truncated=True))
        )
        self.save(fail=True)
        self.assertFalse(self.out.exists())

    def test_async_delivery_without_tool_body(self):
        delivery = dict(
            type="event_msg",
            payload=dict(
                type="item_completed",
                turn_id="t",
                item=dict(
                    type="AgentMessage",
                    delivery="async",
                    id="status",
                    phase="final_answer",
                    content=[dict(type="Text", text="visible reply")],
                ),
            ),
        )
        self.source.write_bytes(
            lines(
                cx("t"),
                message("q", "user", "hi"),
                dict(
                    type="response_item",
                    payload=dict(type="function_call", arguments="private-content"),
                ),
                delivery,
                message("r", "assistant", "next"),
            )
        )
        self.save()
        self.assertEqual([row["text"] for row in self.rows()], ["hi", "visible reply", "next"])

    def test_earlier_fork_ancestor_and_ordinal(self):
        parent = lines(cx("first"), message("q", "user", "Hi"))
        p = self.d / "sessions/rollout-test-first.jsonl"
        p.parent.mkdir()
        p.write_bytes(parent)
        for n in (1, 2):
            h = cx(
                "leaf",
                forked_from_id="middle",
                forked_from_ordinal_exclusive=2,
                history_base=dict(
                    thread_id="first", end_byte_offset=len(parent), end_ordinal_exclusive=n
                ),
            )
            self.source.write_bytes(lines(h, message("a", "assistant", "done")))
            self.save("--sessions", self.d, fail=n != 2)
        self.assertEqual(len(self.rows()), 2)


    def test_current_claude_uses_bound_id_and_resumes(self):
        home = self.d / "claude"
        project = home / "projects" / "project"
        project.mkdir(parents=True)
        selected = project / "session.jsonl"
        selected.write_bytes(lines(claude("a", "user", "keep this")))
        (project / "newer.jsonl").write_bytes(b"not selected")
        sub = project / "session" / "subagents"
        sub.mkdir(parents=True)
        (sub / "session.jsonl").write_bytes(b"not selected either")
        env = {"CLAUDE_CONFIG_DIR": str(home), "CLAUDE_CODE_SESSION_ID": "session",
               "CODEX_THREAD_ID": ""}
        with patch.dict(os.environ, env):
            self.assertEqual(self.call("probe", "current")["last_message"], "a")
            self.call("save", "current", "--out", self.out)
            with selected.open("ab") as f:
                f.write(lines(claude("b", "assistant", "new", "a")))
            self.call("verify", self.out, "--source", "current", "--until", "a")
            self.assertEqual(self.call("save", "current", "--out", self.out)["added"], 1)
            self.assertEqual(self.call("save", "current", "--out", self.out)["added"], 0)
            self.call("verify", self.out, "--source", "current")
        self.assertEqual([r["text"] for r in self.rows()], ["keep this", "new"])

    def test_current_claude_refuses_wrong_missing_or_ambiguous_id(self):
        folder = self.d / "projects" / "one"
        folder.mkdir(parents=True)
        p = folder / "session.jsonl"
        request = ["save", "current", "--out", self.out, "--sessions", self.d,
                   "--expect", "claude", "--thread", "session"]
        self.call(*request, fail=True)
        row = claude("a", "user", "private-content")
        row["sessionId"] = "other"
        p.write_bytes(lines(row))
        self.call(*request, fail=True)
        row.pop("sessionId")
        p.write_bytes(lines(row))
        self.call(*request, fail=True)
        p.write_bytes(lines(claude("a", "user", "first")))
        second = self.d / "projects" / "two" / "session"
        second.mkdir(parents=True)
        (second / "transcript.jsonl").write_bytes(lines(claude("b", "user", "second")))
        self.call(*request, fail=True)
        self.assertFalse(self.out.exists())
        p.unlink()
        self.call(*request)
        self.assertEqual(self.rows()[0]["text"], "second")

    def test_current_host_conflict_never_guesses(self):
        folder = self.d / "sessions"
        folder.mkdir()
        (folder / "rollout-sample-current-id.jsonl").write_bytes(
            lines(cx("current-id"), message("a", "user", "hello")))
        spec = ["save", "current", "--sessions", self.d, "--out", self.out]
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "", "CODEX_THREAD_ID": ""}):
            self.call(*spec, fail=True)
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "other", "CODEX_THREAD_ID": "current-id"}):
            self.call(*spec, fail=True)
            self.assertFalse(self.out.exists())
            self.assertEqual(self.call(*spec, "--expect", "codex")["adapter"], "codex")
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "", "CODEX_THREAD_ID": "current-id"}):
            self.assertEqual(self.call("probe", "current", "--sessions", self.d)["thread"], "current-id")
            self.assertEqual(self.call(*spec)["added"], 0)

    def test_project_milestones_keep_late_reply_and_stop_on_thread_change(self):
        folder = self.d / "sessions"
        folder.mkdir()
        selected = folder / "rollout-fixture-first.jsonl"
        selected.write_bytes(lines(cx("first"), message("q", "user", "Review this edition"),
                                   message("p", "assistant", "Checking", phase="commentary")))
        other = folder / "rollout-fixture-other.jsonl"
        other.write_bytes(lines(cx("other"), message("f", "user", "private-content")))
        options = ("--sessions", self.d, "--expect", "codex")
        save = ("save", "current", "--out", self.out, *options)
        verify = ("verify", self.out, "--source", "current", *options)
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "first"}):
            first = self.call(*save)
            self.assertEqual(first["cutoff"], "p")
            part = next(self.out.glob("part-*"))
            before = hashes(part)
            with selected.open("ab") as stream:
                stream.write(lines(message("a", "assistant", "Verified", phase="final_answer"),
                                   dict(type="compacted", payload={}),
                                   message("q2", "user", "Next revision")))
            self.assertEqual(self.call(*verify, "--until", "p")["messages"], 2)
            self.assertEqual(self.call(*save)["added"], 2)
            self.assertEqual(self.call(*save)["added"], 0)
            self.assertEqual(self.call(*verify, "--until", "q2")["messages"], 4)
            self.assertEqual(hashes(part), before)
            self.assertEqual([r["id"] for r in self.rows()], ["q", "p", "a", "q2"])
        saved = hashes(self.out)
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "other"}):
            self.call(*save, fail=True)
        self.assertEqual(hashes(self.out), saved)


if __name__ == "__main__":
    unittest.main()
