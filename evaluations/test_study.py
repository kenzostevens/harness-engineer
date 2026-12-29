"""Disposable study reader regression checks. No agents or user records."""
from pathlib import Path
import json
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Study(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        manifest = json.loads((ROOT / "he.json").read_text(encoding="utf8"))
        self.names = set(manifest["required"]) | {"he.json", ".gitignore"}
        for name in self.names:
            dst = self.root / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dst)

    def cli(self, *argv, ok=True):
        r = subprocess.run([sys.executable, "-I", "tools/study.py", *argv],
                           cwd=self.root, capture_output=True, check=False)
        self.assertEqual(r.returncode == 0, ok, r.stdout[-200:] + r.stderr)
        if not ok:
            self.assertNotIn(b"Traceback", r.stderr)
        return (r.stdout if ok else r.stderr).decode("utf8")

    def page(self, reader="unit"):
        result = self.cli("next", "--reader", reader)
        code = re.search(r"--- END \d+/\d+ ([a-f0-9]{16}) ---\n$", result)
        self.assertIsNotNone(code)
        self.assertLess(len(result), 14000)
        return code[1]

    def test_reconstruct_and_resume(self):
        self.reconstruct("maintainer", self.names)

    def test_version_policy_and_first_entry(self):
        verify = runpy.run_path(str(self.root / "evaluations/verify_release.py"))["check_version"]
        version = self.root / "VERSION"
        notes = self.root / "CHANGELOG.md"
        state = self.root / "state/NOW.md"
        review = self.root / "evaluations/review.md"
        for label in ("0.9.0", "1.0.0-rc.1", "1.0.0"):
            version.write_text(label + "\n")
            notes.write_text(f"# Changes\n\n## {label} · today\n", encoding="utf8")
            state.write_text(f"**2026-01-01 · {label} · Sample**\n", encoding="utf8")
            review.write_text(f"# Review · {label}\n", encoding="utf8")
            verify(self.root)
        for invalid in ("01.0.0", "1.0.0-rc.0", "1.0.0-rc.01", "v1.0.0", "1.0.0-pre"):
            version.write_text(invalid)
            with self.assertRaisesRegex(ValueError, "invalid release version"):
                verify(self.root)
        version.write_text("1.0.0")
        good_notes = notes.read_bytes()
        notes.write_bytes(b"# Changes\n## 2.0.0 - Newest\n" + good_notes)
        with self.assertRaisesRegex(ValueError, "version mismatch"):
            verify(self.root)
        notes.write_bytes(good_notes)
        for path in (notes, state, review):
            good = path.read_bytes()
            path.write_bytes(good.replace(b"1.0.0", b"0.9.0") + good)
            with self.assertRaisesRegex(ValueError, "version mismatch"):
                verify(self.root)
            path.write_bytes(good)

    def test_loop_guidance_is_reachable_from_both_procedures(self):
        visible = runpy.run_path(str(self.root / "evaluations/verify_release.py"))["visible"]
        target = "engineering/orchestration.md"

        def body(name):
            return re.sub(r"<!--.*?(?:-->|\Z)", "", visible(self.root / name), flags=re.S)

        page = body(target)
        section = re.search(r"^## Loop engineering[ \t]*$(.*?)(?=^##? |\Z)", page, re.M | re.S)
        self.assertIsNotNone(section)
        self.assertTrue(section[1].strip(), "empty loop guidance")
        for job in ("design", "build"):
            with self.subTest(job=job):
                page = body("workflows/" + job + ".md")
                links = re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)]+)\)", page)
                self.assertIn("../" + target + "#loop-engineering", links)

    def test_visible_navigation_and_ignore_rule(self):
        checks = runpy.run_path(str(self.root / "evaluations/verify_release.py"))
        spec = json.loads((self.root / "he.json").read_bytes())
        verify = checks["check_navigation"]
        verify(self.root, spec)
        entry = self.root / "AGENTS.md"
        before = entry.read_text(encoding="utf8")
        line = next(line for line in before.splitlines() if "(workflows/build.md)" in line)
        entry.write_text(before.replace(line, "~~~\n" + line + "\n~~~"), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "procedure"):
            verify(self.root, spec)
        entry.write_text(before, encoding="utf8")
        index = self.root / "engineering/README.md"
        text = index.read_text(encoding="utf8")
        index.write_text(text.replace("(requirements.md)", "(structure.md)"), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "discipline"):
            verify(self.root, spec)
        (self.root / ".gitignore").write_text("# /local/\n")
        with self.assertRaisesRegex(ValueError, "ignore rule"):
            checks["check_private_rule"](self.root)

    def reconstruct(self, mode, expected):
        option = ("--reader", "unit", "--mode", mode)
        pages = []
        for n in range(1, 100):
            s = self.cli("next", *option)
            if "Complete for this edition." in s.splitlines()[2]:
                break
            m = re.search(r"--- END (\d+)/(\d+) ([a-f0-9]{16}) ---\n$", s)
            self.assertIsNotNone(m)
            self.assertEqual(n, int(m[1]))
            pages.append(s.split("\n", 3)[3].rsplit("--- END ", 1)[0])
            self.assertLessEqual(len(pages[-1]), 12000)
            self.cli("ack", m[3], *option)
        else:
            self.fail("stalled")
        self.assertEqual(n - 1, int(m[2]))
        self.assertIn("Complete", self.cli("status", *option))
        # Reconstruct each source from the actual printed sections.
        joined = "".join(pages)
        recovered = {}
        pos = 0
        while pos < len(joined):
            row = re.match(r"--- (.+?) · characters (\d+)–(\d+) ---\n", joined[pos:])
            name, lo, hi = row[1], int(row[2]), int(row[3])
            pos += row.end()
            self.assertEqual(len(recovered.get(name, "")), lo-1)
            recovered[name] = recovered.get(name, "") + joined[pos:pos+hi-lo+1]
            pos += hi-lo+1
            self.assertEqual(joined[pos], "\n")
            pos += 1
        self.assertEqual(set(recovered), expected)
        for f in recovered:
            self.assertEqual(recovered[f].encode(), (self.root / f).read_bytes())
        return joined

    def test_engineering_bytes_and_exclusions(self):
        # Include a line spanning sections, marker-like text and mixed line endings.
        original = self.root / "core/method.md"
        original.write_bytes(("Ἑλλάς 🎙\r\n" + "🎭" * 24001 + "\n--- END 1/1 ---").encode())
        (self.root / "local").mkdir()
        (self.root / "local/operator.md").write_text("SENTINEL_PRIVATE")
        withheld = {n for n in self.names if n.startswith("evaluations/") or n == "docs/genesis.md"}
        for name in withheld:
            (self.root / name).write_text("SENTINEL_MAINTAINER")
        content = self.reconstruct("engineering", self.names - withheld)
        self.assertNotIn("SENTINEL_PRIVATE", content)
        self.assertNotIn("SENTINEL_MAINTAINER", content)

    def test_interrupt_reader_id_and_version(self):
        code = self.page()
        self.assertEqual(code, self.page())
        self.cli("ack", code, "--reader", "other", ok=False)
        self.assertIn("0 acknowledged.", self.cli("status", "--reader", "other"))
        self.cli("ack", code, "--reader", "unit")
        second = self.page()
        receipt = self.root / "local/reading/study-unit.json"
        old = receipt.read_bytes()
        version = self.root / "VERSION"
        value = version.read_bytes()
        version.write_text("99.0.0\n")
        self.cli("ack", second, "--reader", "unit", ok=False)
        self.assertEqual(receipt.read_bytes(), old)
        version.write_bytes(value)
        self.assertEqual(second, self.page())
        for damage in (old[:-5], json.dumps({**json.loads(old), "read": ["invented"]}).encode()):
            receipt.write_bytes(damage)
            self.cli("ack", second, "--reader", "unit", ok=False)
            self.assertEqual(receipt.read_bytes(), damage)

    def test_private_paths_and_duplicates_in_manifest(self):
        path = self.root / "he.json"
        spec = json.loads(path.read_bytes())
        for invalid in ("local/operator.md", "../outside.md", "docs/.private.md",
                        "docs/notes.local.md", "AGENTS.md", "/tmp/a", "docs//a.md"):
            with self.subTest(name=invalid):
                path.write_text(json.dumps({**spec, "required": spec["required"] + [invalid]}))
                self.cli("map", ok=False)
        spec["optional"]["examples"]["entry"] = "local/operator.md"
        path.write_text(json.dumps(spec))
        self.cli("map", ok=False)

    def test_declared_private_files_rejected_before_read(self):
        manifest = self.root / "he.json"
        spec = json.loads(manifest.read_bytes())
        for name, error in (("docs/notes.local.md", "Private or indirect"),
                            ("docs/test.key", "Unrecognized package type"),
                            ("docs/test.pem", "Unrecognized package type")):
            with self.subTest(name=name):
                file = self.root / name
                file.write_text("synthetic text")
                manifest.write_text(json.dumps({**spec, "required": spec["required"] + [name]}))
                self.assertIn(error, self.cli("map", ok=False))
                file.unlink()

    def test_module_drift_and_same_length_edit(self):
        self.cli("ack", self.page(), "--reader", "unit")
        source = self.root / "core/method.md"
        raw = source.read_bytes()
        source.write_bytes(b"!" + raw[1:])
        self.cli("status", "--reader", "unit", ok=False)
        source.write_bytes(raw)
        if (ROOT / "domains").exists():
            shutil.copytree(ROOT / "domains", self.root / "domains")
            self.cli("status", "--reader", "unit", ok=False)
            self.assertIn("domains/batch-delivery.md", self.cli("map"))

    def test_changed_or_repeated(self):
        code = self.page()
        self.assertFalse((self.root / "local").exists())
        self.cli("ack", "bad", "--reader", "unit", ok=False)
        self.cli("ack", code, "--reader", "unit")
        self.cli("ack", code, "--reader", "unit", ok=False)
        self.assertNotEqual(code, self.page())
        self.assertNotEqual(code, self.page("fresh"))
        self.cli("status", "--mode", "maintainer", "--reader", "unit", ok=False)
        (self.root / "workflows/build.md").write_text("changed")
        self.cli("next", "--reader", "unit", ok=False)

    def test_incomplete_and_unlisted(self):
        self.assertIn("Absent modules", self.cli("map"))
        (self.root / "stray.md").write_text("unlisted")
        self.cli("map", ok=False)
        (self.root / "stray.md").unlink()
        (self.root / "examples").mkdir()
        self.cli("map", ok=False)
        (self.root / "examples").rmdir()
        (self.root / "engineering/modeling.md").unlink()
        self.cli("map", ok=False)

    def test_withheld_edition(self):
        full = self.cli("map")
        (self.root / "docs/genesis.md").unlink()
        self.cli("map", ok=False)
        shutil.rmtree(self.root / "evaluations")
        # This is the synthetic copy of the suite, not the executing test file.
        self.assertEqual(self.cli("map"), full)
        self.assertIn("engineering/modeling.md", full)
        self.assertEqual({p.relative_to(self.root).as_posix()
                          for p in self.root.rglob("*") if p.is_file()},
                         {line.rsplit(" ", 2)[0] for line in full.splitlines()[2:]})
        self.cli("map", "--mode", "maintainer", ok=False)
        self.assertNotIn("Grader’s notes", self.cli("next", "--reader", "education"))

    def test_study_report_stays_with_maintainers(self):
        report = "evaluations/construction-studies.md"
        self.assertIn(report, self.names)
        title = (self.root / report).read_text(encoding="utf8").splitlines()[0]
        self.assertTrue(title.startswith("# "))
        for mode in ("engineering", "maintainer"):
            rows = self.cli("map", "--mode", mode).splitlines()[2:]
            files = [row.rsplit(" ", 2)[0] for row in rows]
            self.assertEqual(report in files, mode == "maintainer")
            if mode == "engineering":
                for name in files:
                    self.assertNotIn(title, (self.root / name).read_text(encoding="utf8"))
        manifest = json.loads((self.root / "he.json").read_bytes())
        self.assertEqual(len(manifest["routes"]["full"]["read"]), 12)

    def test_unlisted_checkout_fails_before_distribution(self):
        (self.root / "engineering/extra.md").write_text("undeclared")
        result = subprocess.run([sys.executable, "-I", "evaluations/verify_release.py"],
                                cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Undeclared", result.stderr)

    def test_private_and_indirect(self):
        (self.root / "local").mkdir()
        (self.root / "local/sentinel.md").write_text("not course material")
        self.assertNotIn("sentinel", self.cli("map"))
        self.cli("next", "--reader", "../x", ok=False)
        code = self.page()
        destination = self.root / "tools"
        before = set(destination.iterdir())
        (self.root / "local/reading").symlink_to(destination, target_is_directory=True)
        error = self.cli("ack", code, "--reader", "unit", ok=False)
        self.assertIn("checkpoint location", error)
        self.assertEqual(set(destination.iterdir()), before)
        (self.root / "link.md").symlink_to(self.root / "AGENTS.md")
        self.cli("map", ok=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
