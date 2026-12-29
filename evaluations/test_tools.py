"""Disposable acceptance fixtures. Run with python3 -I evaluations/test_tools.py."""

import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools/he.py"
DEMO = ROOT / "examples/dispatch"


class Cases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.p = self.tmp / "case"
        self.p.mkdir()
        (self.p / "AGENTS.md").write_text(
            "# Entry\n\n[Now](NOW.md) [Procedure](reconcile.md)\n"
        )
        (self.p / "NOW.md").write_text("# Current work\n")
        (self.p / "reconcile.md").write_text("# Procedure\n")
        self.spec(
            {
                "entry": "AGENTS.md",
                "required": ["NOW.md", "reconcile.md"],
                "routes": {
                    "resume": {
                        "read": ["AGENTS.md", "NOW.md", "reconcile.md"],
                        "check": "Read named record.",
                    }
                },
            }
        )

    def run_cli(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-I", str(CLI), *map(str, args), "--json"],
            capture_output=True,
            text=True,
            cwd=self.tmp,
            check=False,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return json.loads(result.stdout or result.stderr)

    def fixture(self):
        return json.loads((self.p / "he.json").read_text())

    def spec(self, contract):
        (self.p / "he.json").write_text(json.dumps(contract))

    def test_copied_workspace_valid(self):
        report = self.run_cli("validate", self.p)
        self.assertEqual(report["counts"], {})
        self.assertEqual(report["summary"]["reachable_markdown"], 3)

    def test_deleted_reference(self):
        (self.p / "NOW.md").unlink()
        r = self.run_cli("links", self.p, status=1)
        self.assertTrue(any("NOW.md" in x["issue"] for x in r["findings"]))

    def test_missing_required_file(self):
        c = self.fixture()
        c["required"].append("blank.txt")
        (self.p / "blank.txt").touch()
        self.spec(c)
        self.run_cli("validate", self.p, status=1)

    def test_unreachable_route(self):
        c = self.fixture()
        c["routes"]["resume"]["read"].append("hidden.md")
        self.spec(c)
        (self.p / "hidden.md").write_text("must be reachable")
        r = self.run_cli("validate", self.p, status=1)
        self.assertTrue(any("no supported link" in n["issue"] for n in r["findings"]))

    def test_route_budget(self):
        c = self.fixture()
        c["routes"]["resume"]["max_words"] = 5
        self.spec(c)
        r = self.run_cli("validate", self.p, status=1)
        self.assertTrue(any("budget" in n["issue"] for n in r["findings"]))

    def test_no_unrelated_reads_for_context(self):
        (self.p / "one.md").write_text("zero\none two\nthree\n")
        r = self.run_cli("context", self.p, "one.md#L2-L3", "one.md#L2-L3")
        self.assertEqual(3, r["summary"]["words"])
        self.run_cli("context", self.p, "one.md#L2-L5", status=1)

    def test_symlink_and_parent_escape(self):
        secret = self.tmp / "outside.md"
        secret.write_text("unit-test-only")
        (self.p / "alias.md").symlink_to(secret)
        r = self.run_cli(
            "context", self.p, "alias.md", "../outside.md", str(secret), status=1
        )
        self.assertEqual(len(r["findings"]), 3)
        self.assertNotIn("unit-test-only", json.dumps(r))

    def test_skip_private_and_nested_repo(self):
        for name in ("private", "nested", ".git", "data", "node_modules", "archive"):
            d = self.p / name
            d.mkdir()
            if name == "nested":
                (d / ".git").touch()
            (d / "test.md").write_text("[bad](absent.md)")
        self.assertEqual(self.run_cli("links", self.p)["summary"]["markdown_files"], 3)
        self.run_cli("context", self.p, "nested/test.md", "private/test.md", status=1)

    def test_case_and_anchor(self):
        (self.p / "space here.md").write_text("# Two words\n")
        (self.p / "sample.md").write_text(
            "[x](space%20here.md#two-words)\n[second](<space here.md>)\n"
        )
        self.assertFalse(self.run_cli("links", self.p)["findings"])
        (self.p / "sample.md").write_text("[x](space%20here.md#L20)\n")
        self.run_cli("links", self.p, status=1)

    def test_ignore_samples_and_code(self):
        (self.p / "foo.md").write_text(
            "~~~\n[x](absent.md)\n~~~\n\x60[x](absent.md)\x60\n[remote](https://invalid.example/)\n"
        )
        r = self.run_cli("links", self.p)
        self.assertEqual(r["summary"]["external_links_not_fetched"], 1)
        (self.p / "CLAUDE.md").write_text("@absent.md\n")
        self.run_cli("links", self.p, status=1)

    def test_nested_portable_paths(self):
        folder = self.p / "workflows"
        folder.mkdir()
        (folder / "visit.md").write_text("# Visit\n[Current](../NOW.md)\n")
        entry = self.p / "AGENTS.md"
        entry.write_text("# Entry\n[Visit](workflows/visit.md)\n")
        self.assertEqual(self.run_cli("links", self.p)["findings"], [])
        self.assertEqual(self.run_cli("skills", self.p)["summary"]["portable_skills"],
                         ["workflows/visit.md"])
        entry.write_text("# Entry\n[Visit](workflows%5Cvisit.md)\n")
        self.assertEqual(self.run_cli("links", self.p)["counts"], {"review": 1})

    def test_skill_links_relative_to_their_index(self):
        folder = self.p / "workflows"
        folder.mkdir()
        (folder / "visit here.md").write_text("# Visit\n")
        index = folder / "README.md"
        index.write_text("[Visit](visit%20here.md?mode=1#visit)\n"
                         "[Remote](https://example.invalid/workflows/foo.md)\n"
                         "[Outside](../NOW.md)\n")
        r = self.run_cli("skills", self.p)
        self.assertEqual(r["summary"]["portable_skills"], ["workflows/visit here.md"])
        self.assertFalse(r["findings"])
        index.write_text("[Missing](send.md)\n")
        self.run_cli("skills", self.p, status=1)

    def test_instruction_review(self):
        (self.p / "CLAUDE.md").write_text(
            "Never copy the draft.\nAlways copy the draft.\n"
        )
        r = self.run_cli("instructions", self.p)
        self.assertTrue(any("opposite" in x["issue"] for x in r["findings"]))

    def test_skills(self):
        for name in ("review", "brief"):
            d = self.p / ".agents" / "skills" / name
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text(
                "---\nname: " + name + "\ndescription: Give a status report.\n---\n"
            )
        r = self.run_cli("skills", self.p)
        self.assertEqual(r["counts"], {"review": 1})
        (d / "SKILL.md").write_text("no trigger")
        self.run_cli("skills", self.p, status=1)

    def test_portable_table_and_manual(self):
        (self.p / "skills").mkdir()
        (self.p / "skills/log.md").write_text("# Log one event\n")
        (self.p / "skills/review.md").write_text("# Review\n")
        (self.p / "AGENTS.md").write_text(
            "| A | [Log](skills/log.md) |\n| A | [Review](skills/review.md) |\n"
        )
        r = self.run_cli("skills", self.p, "--manual", "reconcile.md")
        self.assertEqual(r["summary"]["skills"], 3)
        self.assertEqual(r["counts"], {"review": 1})
        (self.p / "skills/log.md").unlink()
        self.run_cli("skills", self.p, status=1)

    def test_due_does_not_retire(self):
        folder = self.p / "intelligence"
        folder.mkdir()
        f = folder / "timed.md"
        f.write_text(
            "Evidence: sample\nReviewed: 2020-01-01\nReview-after: 2020-03-01\nRevisit-if: API changes\n"
        )
        b = f.read_bytes()
        r = self.run_cli("freshness", self.p, "--as-of", "2020-05-01")
        self.assertEqual(r["counts"], {"review": 1})
        self.assertEqual(b, f.read_bytes())
        f.write_text("Reviewed: wrong\n")
        self.run_cli("freshness", self.p, status=1)

    def test_dependents_with_cycle(self):
        (self.p / "NOW.md").write_text("[x](AGENTS.md)")
        (self.p / "other.md").write_text("[e](AGENTS.md)")
        r = self.run_cli("dependents", self.p, "NOW.md")
        self.assertEqual(r["summary"]["direct"], ["AGENTS.md"])
        self.assertEqual(r["summary"]["indirect"], ["other.md"])

    def test_private_configuration_ignored(self):
        (self.p / "local").mkdir()
        (self.p / "local/operator.md").write_text("DO_NOT_INCLUDE [x](absent.md)")
        r = self.run_cli("validate", self.p)
        self.assertNotIn("DO_NOT_INCLUDE", json.dumps(r))
        self.assertEqual(3, r["summary"]["markdown_files"])

    def test_private_folders_are_pruned_before_any_content_read(self):
        tool = runpy.run_path(str(CLI))
        inspector = tool["Inspector"]
        roots = ["history/conversations", "notes/Room One", "notes/café"]
        self.spec({**self.fixture(), "private_roots": roots[1:]})
        for folder in ("HiStory/Conversations", "notes/room one", "notes/cafe\u0301"):
            target = self.p / folder
            target.mkdir(parents=True)
            (target / "transcript.md").write_text("[private](should-never-appear.md)")
        control = self.p / "notes/Room One Other/transcript.md"
        control.parent.mkdir()
        control.write_text("[ordinary](check-this.md)")
        opened = []
        walked = []
        read_text, scandir = Path.read_text, os.scandir

        def observe(path, *args, **kwargs):
            opened.append(path)
            return read_text(path, *args, **kwargs)

        def visit(path):
            walked.append(Path(path))
            return scandir(path)

        with patch.object(Path, "read_text", observe), patch.object(os, "scandir", visit):
            r = inspector(self.p)
            r.scan()
            r.links()
            r.validate()
        self.assertIn(control.resolve(), opened)
        for name in ("HiStory/Conversations", "notes/room one", "notes/cafe\u0301"):
            self.assertNotIn(self.p.resolve() / name, walked)
            self.assertNotIn(self.p.resolve() / name / "transcript.md", opened)
        self.assertTrue(any("check-this" in n["issue"] for n in r.notes))
        self.assertNotIn("should-never-appear", json.dumps(r.notes))
        self.assertEqual(r.summary["markdown_files"], 4)

    def test_private_policy_applies_to_explicit_and_indirect_reads(self):
        self.spec({**self.fixture(), "private_roots": ["notes/tapes"]})
        folder = self.p / "notes/tapes"
        folder.mkdir(parents=True)
        (folder / "log.md").write_text("# PRIVATE\n[secret](bad.md)")
        (self.p / "NOW.md").write_text("[evidence](notes%2Ftapes/log.md)")
        for mode in ("inspect", "links", "instructions", "skills", "validate", "freshness"):
            r = self.run_cli(mode, self.p)
            self.assertEqual(3, r["summary"]["markdown_files"])
            self.assertNotIn("bad.md", json.dumps(r))
        self.run_cli("context", self.p, "notes/./tapes/log.md", status=1)
        self.run_cli("dependents", self.p, "notes/tapes/log.md", status=2)
        self.run_cli("skills", self.p, "--manual", "notes/tapes/log.md", status=2)
        (self.p / "he.json").unlink()
        (self.p / "history/conversations").mkdir(parents=True)
        (self.p / "history/conversations/log.md").write_text("# PRIVATE")
        # The undeclared custom directory is ordinary again. The built-in stays excluded.
        self.assertEqual(4, self.run_cli("inspect", self.p)["summary"]["markdown_files"])
        self.run_cli("context", self.p, "history/conversations/log.md", status=1)

    def test_private_roots_fail_closed_before_scan(self):
        spec = self.fixture()
        (self.p / "shortcut").symlink_to(self.tmp, target_is_directory=True)
        for bad in (None, "folder", [0], [""], ["."], ["../x"], ["a/../b"], ["a//b"],
                    ["a/"], ["a\\b"], ["C:/x"], ["/tmp"], ["a*"], [".git"], ["shortcut"],
                    ["NOW.md"], ["NOW.md/nested"], ["logs", "Logs"], ["logs", "logs/raw"],
                    ["logs/raw", "logs"], ["history/conversations/sub"]):
            with self.subTest(bad=bad):
                self.spec({**spec, "private_roots": bad})
                self.run_cli("inspect", self.p, status=2)
        for raw in ('{"private_roots":["x"],"private_roots":[]}', '{"private_roots":'):
            (self.p / "he.json").write_text(raw)
            self.run_cli("inspect", self.p, status=2)

    def test_exclusion_cannot_hide_a_public_contract(self):
        spec = {**self.fixture(), "private_roots": ["box/stash"]}
        for change in (
            {"entry": "box/stash/AGENTS.md"},
            {"required": ["box/other/../stash/notes.md"]},
            {"routes": {"job": {"read": ["AGENTS.md", "BOX/stash/r.md#L1"]}}},
            {"optional": {"box": {"entry": "box/README.md", "required": ["box/stash/a.md"]}}},
        ):
            self.spec({**spec, **change})
            self.run_cli("inspect", self.p, status=2)
        self.spec(spec)
        self.run_cli("validate", self.p)

    def test_nested_inspection_respects_child_policies(self):
        child = self.p / "shelf/desk"
        child.mkdir(parents=True)
        (child / "he.json").write_text('{"private_roots":["notes/drafts"]}')
        for folder in ("history/conversations", "notes/drafts", "notes/drafts-extra"):
            (child / folder).mkdir(parents=True)
            (child / folder / "transcript.md").write_text("[fixture](missing.md)")
        for base in (child, self.p):
            result = self.run_cli("links", base, status=1)
            self.assertEqual(result["counts"], {"error": 1})
            self.assertIn("drafts-extra", result["findings"][0]["location"])
            for folder in ("history/conversations", "notes/drafts"):
                name = (child / folder / "transcript.md").relative_to(base)
                self.run_cli("context", base, name, status=1)
        (child / "he.json").write_text('{"private_roots":"bad"}')
        self.run_cli("inspect", self.p, status=2)
        self.run_cli("context", self.p, "shelf/desk/notes/drafts/transcript.md", status=1)

    def test_misspelled_private_roots_and_indirect_policy(self):
        for bad in ("private-roots", "Private_Roots", "private_roots ", "privateRoots"):
            self.spec({bad: ["papers"]})
            self.run_cli("links", self.p, status=2)
        file = self.p / "he.json"
        file.rename(self.tmp / "policy.json")
        file.symlink_to(self.tmp / "policy.json")
        self.run_cli("inspect", self.p, status=2)

    def test_start_only_and_reserved_legacy_paths(self):
        spec = self.fixture()
        spec["routes"]["start"] = spec["routes"].pop("resume")
        self.spec(spec)
        self.run_cli("validate", self.p)
        spec["required"].append("history/conversations/topics.md")
        self.spec(spec)
        self.run_cli("validate", self.p, status=2)

    def test_partial_optional_module_fails(self):
        c = self.fixture()
        c["optional"] = {
            "box": {"entry": "box/README.md", "required": ["box/record.md"]}
        }
        self.spec(c)
        self.run_cli("validate", self.p)
        (self.p / "box").mkdir()
        (self.p / "box/README.md").write_text("# Optional\n")
        self.run_cli("validate", self.p, status=1)
        (self.p / "box/record.md").write_text("# Record\n")
        (self.p / "box/README.md").write_text("[first](record.md)\n")
        self.assertFalse(self.run_cli("validate", self.p)["counts"])

    def test_malformed_or_absent_contract(self):
        (self.p / "he.json").unlink()
        self.run_cli("validate", self.p, status=2)
        (self.p / "he.json").write_text("{}")
        self.run_cli("validate", self.p, status=2)

    def test_optional_module_owns_its_files(self):
        c = self.fixture()
        (self.p / "sample").mkdir()
        (self.p / "sample/README.md").write_text("# Sample\n")
        c["optional"] = {"sample": {"entry": "sample/README.md", "required": []}}
        self.spec(c)
        self.run_cli("validate", self.p)
        for name in ("NOW.md", "sample/../NOW.md"):
            c["optional"]["sample"]["required"] = [name]
            self.spec(c)
            self.run_cli("validate", self.p, status=2)

    def test_capture_receipt(self):
        def digest(data):
            return hashlib.sha256(data).hexdigest()

        txt = self.p / "log.md"
        receipt = self.p / "receipt.json"
        img = self.p / "one.txt"
        body = "The actual words — repeated, repeated".encode()
        raw = b"# Log\n" + body
        txt.write_bytes(raw)
        img.write_bytes(b"example")
        evidence = {
            "transcript_sha256": digest(raw),
            "messages": [
                {
                    "message": 1,
                    "role": "User",
                    "start": 6,
                    "end": len(raw),
                    "sha256": digest(body),
                }
            ],
            "assets": {"one.txt": digest(b"example")},
        }

        def check(expected):
            receipt.write_text(json.dumps(evidence))
            r = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(ROOT / "tools/verify_capture.py"),
                    str(txt),
                    str(receipt),
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(r.returncode, expected, r.stderr)

        check(0)
        txt.write_bytes(raw + b"extra")
        check(1)
        txt.write_bytes(raw)
        img.write_bytes(b"changed")
        check(1)
        evidence["assets"] = {"../one.txt": digest(b"example")}
        check(1)
        evidence["assets"] = {}
        evidence["messages"][0]["start"] = 7
        check(1)

    def test_archive_continuation(self):
        chain = self.tmp / "chain.json"
        parts = []
        parent = None
        for i in range(3):
            d = self.tmp / str(i)
            d.mkdir()
            raw = f"## User\n\nSame text\n\n{i}".encode()
            (d / "transcript.md").write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            parts.append(
                {"folder": str(i), "start": i + 1, "end": i + 1, "sha256": digest}
            )
            msg = {
                "message": 1,
                "role": "User",
                "start": 9,
                "end": 18,
                "sha256": hashlib.sha256(raw[9:18]).hexdigest(),
                "source_id": str(i),
                "global_message": i + 1,
            }
            receipt = {
                "messages": [msg],
                "transcript_sha256": digest,
                "thread_id": "case",
                "previous_transcript_sha256": parent,
                "anchor_source_id": str(i - 1),
            }
            (d / "verification.json").write_text(json.dumps(receipt))
            parent = digest

        def check(data, expected):
            chain.write_text(json.dumps({"parts": data}))
            r = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(ROOT / "tools/verify_capture.py"),
                    "--chain",
                    str(chain),
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(r.returncode, expected, r.stderr)

        check(parts, 0)
        first = self.tmp / "0/verification.json"
        original = json.loads(first.read_bytes())
        for number in (99, True, 1.0):
            damaged = json.loads(first.read_bytes())
            damaged["messages"][0]["global_message"] = number
            first.write_text(json.dumps(damaged))
            check(parts, 1)
        legacy = json.loads(json.dumps(original))
        for key in ("global_message", "source_id"):
            del legacy["messages"][0][key]
        first.write_text(json.dumps(legacy))
        check(parts, 0)
        first.write_text(json.dumps(original))
        last = d / "verification.json"
        for field in ("source_id", "anchor_source_id", "thread_id"):
            invalid = json.loads(json.dumps(receipt))
            row = invalid["messages"][0] if field == "source_id" else invalid
            row[field] = "  "
            last.write_text(json.dumps(invalid))
            check(parts, 1)
        last.write_text(json.dumps(receipt))
        check([parts[0], parts[2]], 1)
        check(parts[::-1], 1)
        for key in ("anchor_source_id", "thread_id", "previous_transcript_sha256"):
            (d / "verification.json").write_text(json.dumps({**receipt, key: "wrong"}))
            check(parts, 1)
        receipt["messages"][0]["source_id"] = "0"
        (d / "verification.json").write_text(json.dumps(receipt))
        check(parts, 1)

    def test_onboarding_and_handoff_routes(self):
        src = (ROOT / "AGENTS.md").read_text()
        spec = json.loads((ROOT / "he.json").read_text())
        for name in ("onboard", "handoff"):
            path = "workflows/" + name + ".md"
            self.assertIn("(" + path + ")", src)
            self.assertEqual(spec["routes"][name]["read"], ["AGENTS.md", path])
        self.assertIn("GETTING-STARTED.md", (ROOT / "README.md").read_text())

    @staticmethod
    def workspace_args(target):
        return (
            "new", target, "--shape", "workspace", "--title", "Studio",
            "--goal", "Keep revision notes", "--boundary", "Local files only",
            "--check", "Recover the last decision",
        )

    def test_new_workspace_bundles_only_the_archival_distribution(self):
        target = self.tmp / "studio"
        args = self.workspace_args(target)
        preview = self.run_cli(*args)["summary"]
        self.assertTrue(preview["conversation_archival"])
        self.assertFalse(target.exists())
        built = self.run_cli(*args, "--create")["summary"]
        self.assertEqual(preview["files"], built["files"])
        self.assertTrue(built["created"])
        self.assertEqual(
            set(built["files"]),
            {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()},
        )
        self.assertFalse((target / "local").exists())
        spec = json.loads((target / "he.json").read_bytes())
        kit = "conversation-archival"
        self.assertEqual(spec["routes"]["start"]["read"], ["AGENTS.md", "NOW.md"])
        self.assertEqual(spec["routes"]["archive"]["read"], ["AGENTS.md", kit + "/SKILL.md"])
        self.assertIn("Save this conversation", (target / "AGENTS.md").read_text())
        dist = json.loads((ROOT / "he.json").read_bytes())
        declared = {n for n in dist["required"] if n.startswith(kit + "/")}
        expected = declared | {kit + "/LICENSE"}
        self.assertEqual({p.name for p in (target / kit).iterdir()}, {Path(f).name for f in expected})
        receipt = spec["conversation_archival"]
        self.assertEqual(receipt["version"], (ROOT / "VERSION").read_text().strip())
        self.assertEqual(set(receipt["sha256"]), expected)
        for name in expected:
            source = ROOT / (name if name in declared else "LICENSE")
            data = (target / name).read_bytes()
            self.assertEqual(data, source.read_bytes())
            self.assertEqual(receipt["sha256"][name], hashlib.sha256(data).hexdigest())
        self.assertFalse(self.run_cli("validate", target)["findings"])

    def test_archival_opt_out_keeps_minimal_workspace(self):
        dest = self.tmp / "no-retention"
        args = (*self.workspace_args(dest), "--no-archival")
        self.assertFalse(self.run_cli(*args)["summary"]["conversation_archival"])
        self.assertFalse(dest.exists())
        self.run_cli(*args, "--create")
        self.assertEqual(
            {p.name for p in dest.iterdir()},
            {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "NOW.md", "he.json"},
        )
        self.assertNotIn("archiv", (dest / "AGENTS.md").read_text().lower())
        self.assertEqual(set(json.loads((dest / "he.json").read_bytes())["routes"]), {"start", "resume"})
        self.assertFalse(self.run_cli("validate", dest)["findings"])
        self.run_cli(*self.workspace_args(dest), "--create", status=2)
        self.assertFalse((dest / "conversation-archival").exists())

    def test_recovery_without_the_builder_or_chat(self):
        for suffix, flags in (("with-kit", []), ("without-kit", ["--no-archival"])):
            target = self.tmp / suffix
            self.run_cli(*self.workspace_args(target), *flags, "--create")
            spec = json.loads((target / "he.json").read_bytes())
            resume = spec["routes"]["resume"]
            self.assertEqual(resume["read"], ["AGENTS.md", "NOW.md"])
            self.assertEqual(resume["read"], spec["routes"]["start"]["read"])
            self.assertIn("hold", resume["check"])
            entry = (target / "AGENTS.md").read_text()
            note = target / "NOW.md"
            for cue in ("status question", "receipts", "correction", "review trigger"):
                self.assertIn(cue, entry)
            self.assertIn("first job has not run", note.read_text())
            if not flags:
                self.assertIn("Never capture automatically", entry)
            note.write_text("# Held\n\n[Issue 7](seven.md) already sent. Review pending.\n")
            (target / "seven.md").write_text("# Issue 7\n")
            before = {p: p.read_bytes() for p in target.rglob("*") if p.is_file()}
            check = self.run_cli("validate", target)
            counts = check["summary"]["route_words"]
            self.assertEqual(counts["start"], counts["resume"])
            self.assertEqual(before, {p: p.read_bytes() for p in target.rglob("*") if p.is_file()})
            self.assertFalse((target / "local").exists())

    def test_starter_rejects_damage_and_leaves_existing_files_alone(self):
        target = self.tmp / "damaged"
        self.run_cli(*self.workspace_args(target), "--create")
        tool = target / "conversation-archival" / "archive.py"
        original = tool.read_bytes()
        tool.write_text("raise RuntimeError('must not execute target code')\n")
        result = self.run_cli("validate", target, status=1)
        self.assertTrue(any("changed or missing" in f["issue"] for f in result["findings"]))
        tool.write_bytes(original)
        (target / ".gitignore").unlink()
        self.run_cli("validate", target, status=1)
        tool.unlink()
        self.run_cli("validate", target, status=1)
        self.run_cli(*self.workspace_args(target), "--create", status=2)
        self.assertFalse(tool.exists())

    def standalone_builder(self):
        builder = self.tmp / "builder"
        (builder / "tools").mkdir(parents=True)
        shutil.copyfile(CLI, builder / "tools/he.py")
        for f in ("he.json", "VERSION", "LICENSE"):
            shutil.copyfile(ROOT / f, builder / f)
        kit = builder / "conversation-archival"
        kit.mkdir()
        for f in json.loads((ROOT / "he.json").read_bytes())["required"]:
            if f.startswith("conversation-archival/"):
                shutil.copyfile(ROOT / f, builder / f)
        (kit / "private.json").write_text("do not ship")
        (kit / "registry").mkdir()
        (kit / "registry" / "SKILL.md").write_text("do not ship")
        return builder

    def test_incomplete_builder_fails_before_creating_destination(self):
        builder = self.standalone_builder()
        source = builder / "conversation-archival/sources.py"
        source.unlink()
        target = self.tmp / "no-partial"
        args = [sys.executable, "-I", "tools/he.py", *self.workspace_args(target), "--create"]
        self.assertEqual(subprocess.run(args, cwd=builder, capture_output=True).returncode, 2)
        self.assertFalse(target.exists())
        if os.name != "nt":
            source.symlink_to(ROOT / "conversation-archival/sources.py")
            self.assertEqual(subprocess.run(args, cwd=builder, capture_output=True).returncode, 2)
            self.assertFalse(target.exists())
        subprocess.run(args + ["--no-archival"], cwd=builder, capture_output=True, check=True)
        self.assertFalse((target / "conversation-archival").exists())

    def test_archival_independent_after_builder_removal(self):
        builder = self.standalone_builder()
        target = self.tmp / "first build"
        subprocess.run(
            [sys.executable, "-I", "tools/he.py", *self.workspace_args(target), "--create"],
            cwd=builder, capture_output=True, check=True,
        )
        shutil.rmtree(builder)
        target = target.rename(self.tmp / "moved workspace")
        kit = target / "conversation-archival"
        self.assertFalse((kit / "private.json").exists() or (kit / "registry").exists())
        self.assertTrue(all(not f.is_symlink() for f in target.rglob("*")))
        source = self.tmp / "source.json"
        user = "  Keep the exact line.\n"
        records = [
            {"id": "a", "role": "user", "text": user},
            {"id": "b", "role": "assistant", "text": "Recorded."},
        ]
        source.write_text(json.dumps({
            "format": "conversation.v1", "thread": "sample",
            "complete": True, "messages": records,
        }))
        out = target / "local/conversations/sample"

        def invoke(*args):
            result = subprocess.run(
                [sys.executable, "-I", "conversation-archival/archive.py", *args],
                cwd=target, check=True, capture_output=True,
                env={**os.environ, "CONVERSATION_ARCHIVAL_HOME": str(self.tmp / "registry")},
            )
            self.assertNotIn(user.strip().encode(), result.stdout)
            return json.loads(result.stdout)

        save = ("save", source, "--out", out)
        self.assertEqual(invoke(*save, "--until", "a")["added"], 1)
        self.assertEqual(invoke(*save)["added"], 1)
        self.assertEqual(invoke(*save)["added"], 0)
        self.assertEqual(invoke("verify", out, "--source", source)["check"], "source")
        self.assertEqual(invoke("verify", out)["messages"], 2)
        first = sorted(out.glob("part-*"))[0]
        raw = (first / "transcript.md").read_bytes()
        message = json.loads((first / "verification.json").read_bytes())["messages"][0]
        self.assertEqual(raw[message["start"]:message["end"]], user.encode())
        result = self.run_cli("validate", target)
        self.assertFalse(result["findings"])
        self.assertNotIn(user.strip(), json.dumps(result))
        self.assertIn("/local/conversations/", (target / ".gitignore").read_text().splitlines())

    def test_generated_workspace_survives_move(self):
        target = self.tmp / "first"
        self.run_cli(
            "new",
            target,
            "--shape",
            "workspace",
            "--title",
            "Requests",
            "--goal",
            "Track replies",
            "--check",
            "Check distinct IDs",
            "--boundary",
            "No sending",
            "--create",
        )
        moved = target.rename(self.tmp / "moved")
        for f in moved.glob("*.md"):
            self.assertNotIn(str(ROOT), f.read_text())
        self.assertFalse(self.run_cli("validate", moved)["findings"])

    def test_portfolio_routes(self):
        r = self.run_cli("skills", ROOT)
        for file in ("audit", "portfolio", "contribute"):
            self.assertIn("workflows/" + file + ".md", r["summary"]["portable_skills"])
        self.assertTrue((ROOT / "templates/assignment.md").is_file())
        self.assertTrue((ROOT / "templates/contribution.md").is_file())

    def test_campaign_overview(self):
        unit = self.tmp / "assessments" / "sample"
        unit.mkdir(parents=True)
        hashes = {}
        for name in ["audit.md", "contributions.md", "implementation.md"]:
            f = unit / name
            f.write_text("# Report\nsensitive-body\n")
            hashes[name] = hashlib.sha256(f.read_bytes()).hexdigest()

        def check(code):
            cmd = [sys.executable, "-I", str(ROOT / "tools/reviews.py"), str(self.tmp)]
            body = subprocess.check_output(cmd, text=True)
            self.assertNotIn("sensitive-body", body)
            (self.tmp / "overview.md").write_text(body)
            r = subprocess.run([*cmd, "--check"], capture_output=True, check=False)
            self.assertEqual(code, r.returncode, r.stderr)

        check(1)
        (unit / "review.json").write_text(json.dumps({"sha256": hashes}))
        check(0)
        (unit / "audit.md").write_text("# Edited")
        check(1)
        (unit / "implementation.md").unlink()
        check(1)

    def test_campaign_outcome_requires_current_review(self):
        folder = self.tmp / "assessments" / "sample"
        folder.mkdir(parents=True)
        hashes = {}
        for name in ("audit.md", "contributions.md", "implementation.md"):
            p = folder / name
            p.write_bytes(b"# Reviewed\n")
            hashes[name] = hashlib.sha256(p.read_bytes()).hexdigest()
        cmd = [sys.executable, "-I", str(ROOT / "tools/reviews.py"), str(self.tmp)]
        saved = self.tmp / "overview.md"
        outcome = folder / "outcome.md"
        for phase in ("implemented", "verified"):
            with self.subTest(phase=phase):
                def record():
                    (folder / "review.json").write_text(json.dumps(
                        {"sha256": hashes, "disposition": phase, "next": "Review required next season"}
                    ))

                def check(code):
                    result = subprocess.run(cmd + ["--check"], capture_output=True)
                    self.assertEqual(result.returncode, code, result.stderr)

                record()
                outcome.write_bytes(b"# Initial acceptance\n")
                saved.write_bytes(subprocess.check_output(cmd))
                self.assertIn(b"unsealed outcome", saved.read_bytes())
                check(1)
                hashes["outcome.md"] = hashlib.sha256(outcome.read_bytes()).hexdigest()
                record()
                saved.write_bytes(subprocess.check_output(cmd))
                self.assertIn(f"[{phase}]".encode(), saved.read_bytes())
                check(0)
                outcome.write_bytes(b"# Rolled back after regression\n")
                check(1)
                saved.write_bytes(subprocess.check_output(cmd))
                self.assertIn(b"changed outcome", saved.read_bytes())
                self.assertNotIn(b"Rolled back", saved.read_bytes())
                check(1)
                outcome.unlink()
                self.assertIn(b"missing outcome", subprocess.check_output(cmd))
                del hashes["outcome.md"]

    def test_campaign_does_not_follow_links(self):
        path = self.tmp / "assessments"
        path.mkdir()
        (path / "sample").symlink_to(self.p, target_is_directory=True)
        r = subprocess.run(
            [sys.executable, "-I", str(ROOT / "tools/reviews.py"), str(self.tmp)],
            capture_output=True,
            check=False,
        )
        self.assertEqual(r.returncode, 2)

    def test_create_only_on_request(self):
        for shape in ("workspace", "note"):
            p = self.tmp / shape
            args = (
                "new",
                p,
                "--shape",
                shape,
                "--title",
                "Bakery",
                "--goal",
                "Compare drafts.",
                "--boundary",
                "No sending.",
                "--check",
                "Both prices readable.",
            )
            self.run_cli(*args)
            self.assertFalse(p.exists())
            self.run_cli(*args, "--create")
            self.run_cli(*args, "--create", status=2)
            if shape == "workspace":
                self.run_cli("validate", p)
            else:
                self.assertEqual([x.name for x in p.iterdir()], ["BRIEF.md"])
            self.assertFalse((p / ".git").exists())

    def test_copy_has_no_external_reading_dependencies(self):
        other = self.tmp / "standalone"
        for name in json.loads((ROOT / "he.json").read_text())["required"]:
            src = ROOT / name
            self.assertTrue(src.resolve().is_relative_to(ROOT))
            self.assertEqual(src, src.resolve())
            target = other / name
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(src, target)
        shutil.copyfile(ROOT / "he.json", other / "he.json")
        r = subprocess.run(
            [
                sys.executable,
                "-I",
                str(other / "tools/he.py"),
                "validate",
                str(other),
                "--json",
            ],
            cwd=self.tmp,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["counts"], {})
        self.assertEqual(
            result["summary"]["reachable_markdown"], result["summary"]["markdown_files"]
        )

    def test_separate_actor_from_grader(self):
        for key in "ABCDEFGHIJKLMN":
            args = [sys.executable, "-I", str(ROOT / "evaluations/packet.py"), key]
            plain = subprocess.check_output(args, text=True)
            guided = subprocess.check_output([*args, "--teaching"], text=True)
            self.assertTrue(guided.endswith(plain.split("## Owner request")[1]))
            self.assertEqual(plain.count("## Owner request"), 1)
            self.assertIn("Designing a harness around the work", guided)
            for forbidden in [
                "Grader’s notes",
                "Ferry dispatch",
                "A call answering service from first dial",
                "INTERNAL_ONLY",
            ]:
                self.assertNotIn(forbidden, guided)

    def dispatch(self, changes, state):
        if not DEMO.parent.exists():
            self.skipTest("optional demonstration absent")
        shutil.copyfile(DEMO / "reconcile.py", self.p / "reconcile.py")
        data = json.loads((DEMO / "batch.json").read_text())
        data.update(changes)
        path = self.p / "batch.json"
        path.write_text(json.dumps(data))
        before = path.read_bytes()
        r = subprocess.run(
            [sys.executable, "-I", str(self.p / "reconcile.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(before, path.read_bytes())
        self.assertEqual(r.returncode, int(state == "BLOCK"), r.stderr + r.stdout)
        if state == "BLOCK":
            self.assertIn("BLOCK", r.stdout)
        else:
            self.assertEqual(json.loads(r.stdout)["state"], state)

    def test_incomplete_receipt(self):
        self.dispatch({}, "RECONCILE")

    def test_unattempted(self):
        self.dispatch({"attempted": [], "receipts": []}, "READY")

    def test_match(self):
        ids = ["F01", "F02", "F03"]
        self.dispatch(
            {
                "attempted": ids,
                "receipts": [{"dispatch": "17", "item": k} for k in ids],
            },
            "COMPLETE",
        )

    def test_duplicates_and_conflicts(self):
        for change in [
            {"approved": []},
            {"prepared": ["F01", "F01", "F03"]},
            {"receipts": [{"dispatch": "16", "item": "F01"}]},
            {"receipts": [{"dispatch": "17", "item": "F03"}]},
            {"attempted": ["F05"]},
            {"receipts": None},
        ]:
            with self.subTest(change=change):
                self.dispatch(change, "BLOCK")


if __name__ == "__main__":
    unittest.main(verbosity=2)
