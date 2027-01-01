"""Tests for the checks themselves. Run: python3 -m unittest discover -s tests -v

Each mutation damages a valid memory in one way and must be reported under
exactly the named code, so that a check that stops working is noticed.
"""
import contextlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import check_memory  # noqa: E402
import check_repo  # noqa: E402
import prepare_case  # noqa: E402

SPEC, PLAN, LOG = "spec.md", "plan.md", "changelog.md"
FR9 = "- **FR-009**: Completed tasks older than 90 days"
RETIRED = "- RETIRED: FR-004 (from specs/001-task-manager/spec.md) → replaced by FR-009."
LINK = "[specs/002-notifications/spec.md](../../specs/002-notifications/spec.md)"
PAIR = "- FR-008 vs FR-011 — "

# state, file, old text, new text, expected level, expected code
MUTATIONS = [
    ("archived", SPEC, FR9, "- **FR-008**: Completed tasks older than 90 days", "error", "duplicate-id"),
    ("archived", SPEC, FR9, "- **FR-004**: Completed tasks older than 90 days", "error", "retired-id-reused"),
    ("archived", SPEC, "### User Story 5 - ", "### User Story 4 - ", "error", "duplicate-id"),
    ("archived", SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs/002-notification/spec.md -> FR-004]",
     "error", "missing-source"),
    ("archived", SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs/002-notifications/spec.md -> FR-044]",
     "error", "missing-item"),
    ("archived", SPEC, '-> "Teams are small"]', '-> "Teams are large"]', "warning", "missing-item"),
    ("archived", SPEC, "[Source: specs/002-notifications/spec.md -> FR-004]", "[Source: specs/002-notifications]",
     "warning", "legacy-ref"),
    ("archived", SPEC, " [Source: specs/002-notifications/spec.md -> FR-004]", "", "warning", "no-source"),
    ("archived", SPEC, " [Source: specs/002-notifications/spec.md -> FR-004]", "", "warning", "item-not-cited"),
    ("archived", SPEC, "[Source: specs/002-notifications/spec.md -> FR-004]",
     "[Source: specs/002-notifications/spec.md -> FR-004] [Source: specs/002-notifications/spec.md -> FR-004]",
     "warning", "duplicate-ref"),
    ("archived", SPEC, FR9, FR9.replace("older", "(see FR-004) older"), "warning", "dangling-id"),
    ("archived", SPEC, "## Requirements", "## Requirements *(mandatory)*", "warning", "scaffolding"),
    ("archived", PLAN, "## Summary", "## Constitution Check\n\nNo violations.\n\n## Summary", "warning", "scaffolding"),
    ("archived", LOG, "replaced by FR-009", "replaced by <pending>", "error", "pending"),
    ("archived", LOG, "replaced by FR-009", "replaced by FR-099", "error", "unknown-replacement"),
    ("archived", LOG, RETIRED, "- RETIRED: FR-004 (from specs/001-task-manager/spec.md).", "error", "bad-retired-line"),
    ("archived", LOG, RETIRED, RETIRED + " Reason: x.\n" + RETIRED, "error", "retired-twice"),
    ("archived", LOG, LINK, "[specs/002-notifications/spec.md](../specs/002-notifications/spec.md)",
     "error", "broken-link"),
    ("archived", LOG, LINK, "[specs/001-task-manager/spec.md](../../specs/001-task-manager/spec.md)",
     "error", "duplicate-feature"),
    ("declined", LOG, PAIR, "- FR-004 vs FR-011 — ", "error", "resolved-contradiction"),
    ("declined", LOG, PAIR, "- FR-004 vs `specs/003-reporting/spec.md -> FR-002` — ", "error",
     "resolved-contradiction"),
    ("declined", LOG, PAIR, PAIR + "again. Raised by specs/003-reporting.\n" + PAIR, "error", "duplicate-contradiction"),
    ("declined", LOG, PAIR, "- FR-008 vs FR-011, no origin\n" + "- FR-008 vs FR-010 — ", "warning",
     "bad-contradiction-line"),
    ("declined", LOG, "## Merged Features Log", "## Unresolved Contradictions\n\n## Merged Features Log",
     "error", "contradictions-not-last"),
]
STATES = {"archived": ("archived-state",), "declined": ("declined-line-state",), "legacy": ("legacy-state",)}


class Memory(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name) / "project"

    def state(self, name):
        shutil.copytree(prepare_case.FIXTURE / "project", self.root)
        for overlay in STATES[name]:
            prepare_case.apply_overlay(overlay, self.root)

    def replace(self, file, old, new):
        path = self.root / ".specify" / "memory" / file
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, "the mutation no longer applies")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_saved_states_are_clean(self):
        for name in ("archived", "declined"):
            with self.subTest(name):
                self.state(name)
                self.assertEqual(check_memory.check(self.root), [])
                shutil.rmtree(self.root)

    def test_legacy_state_has_warnings_only(self):
        self.state("legacy")
        findings = check_memory.check(self.root)
        self.assertEqual({f.level for f in findings}, {"warning"})
        self.assertLessEqual({"legacy-ref", "scaffolding"}, {f.code for f in findings})

    def test_mutations(self):
        for state, file, old, new, level, code in MUTATIONS:
            with self.subTest(code=code, new=new[:60]):
                self.state(state)
                try:
                    self.replace(file, old, new)
                    found = {(f.level, f.code) for f in check_memory.check(self.root)}
                    self.assertIn((level, code), found)
                finally:
                    shutil.rmtree(self.root)

    def test_every_code_has_a_mutation(self):
        source = (TESTS / "check_memory.py").read_text(encoding="utf-8")
        codes = set(re.findall(r'self\.add\("(?:error|warning)", "([a-z-]+)"', source))
        self.assertEqual(codes, {mutation[5] for mutation in MUTATIONS})

    def test_wrapped_and_combined_refs(self):
        self.state("archived")
        self.replace(SPEC, "[Source: specs/002-notifications/spec.md -> FR-004]",
                     "[Source: specs/002-notifications/spec.md\n  -> FR-004; specs/001-task-manager/spec.md -> FR-004]")
        self.assertEqual(check_memory.check(self.root), [])

    def test_code_blocks_and_comments_are_ignored(self):
        self.state("archived")
        block = "- **FR-001**: a copy [Source: specs/none/spec.md -> FR-001]"
        self.replace(SPEC, "## Requirements", f"```text\n{block}\n```\n\n<!--\n{block}\n-->\n\n## Requirements")
        self.assertEqual(check_memory.check(self.root), [])

    def test_exit_codes(self):
        self.state("legacy")
        for arguments, expected in (([], 0), (["--strict"], 1), (["--json", "--strict"], 1)):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check_memory.main([str(self.root), *arguments]), expected)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check_memory.main([str(self.root / "specs")]), 2)


class Cases(unittest.TestCase):
    def test_every_case_can_be_built(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, case in prepare_case.CASES.items():
                with self.subTest(name):
                    target = Path(folder) / name
                    prepare_case.prepare(name, target)
                    self.assertTrue((target / case.arguments / "spec.md").is_file())
                    self.assertTrue((target / prepare_case.SCRIPTS[case.script].split(" --")[0].split()[-1]).is_file())
                    self.assertNotIn("{SCRIPT}", (target / ".cmd/archive.md").read_text(encoding="utf-8"))


class Repository(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("extension.yml", "CHANGELOG.md", "README.md", "commands/archive.md"):
            (self.root / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(TESTS.parent / name, self.root / name)

    def damage(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return check_repo.check(self.root)[0]

    def test_copy_is_consistent(self):
        self.assertEqual(check_repo.check(self.root)[0], [])

    def test_version_mismatch(self):
        self.assertTrue(self.damage("extension.yml", '  version: "', '  version: "9'))

    def test_unknown_bare_step(self):
        self.assertTrue(self.damage("commands/archive.md", "because 2.0 matches", "because 2.7 matches"))

    def test_unknown_named_step(self):
        self.assertTrue(self.damage("commands/archive.md", "Step 6 report", "Step 9 report"))


if __name__ == "__main__":
    unittest.main()
