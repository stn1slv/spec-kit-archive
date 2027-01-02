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
PARTLY = '- FR-002 ("exactly one owner") vs FR-012 — x. Raised by specs/003-reporting; part of the entry, edit by hand.\n'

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
    ("archived", SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs\\002-notifications\\spec.md -> FR-004]",
     "warning", "backslash-path"),
    ("archived", LOG, "**Spec:** " + LINK, "**Spec:** specs\\002-notifications", "warning", "backslash-path"),
    ("archived", LOG, LINK, "[Notifications](../../specs\\001-task-manager\\spec.md)", "error", "duplicate-feature"),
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
    ("declined", LOG, "vs User Story 7", "vs User Story 99", "error", "resolved-contradiction"),
    ("declined", LOG, PAIR, PAIR + "depends on FR-007, User Story 99; ", "warning", "bad-contradiction-line"),
    ("declined", LOG, PAIR, PAIR + "depends on User Story 5, FR-004; ", "warning", "bad-contradiction-line"),
    ("archived", SPEC, "## User Scenarios", "> **Revision**: 2026-09-01 — Constitution: FR-002 "
     "[Source: specs/001-task-manager/spec.md -> FR-099] does not conflict with Principle I.\n\n## User Scenarios",
     "warning", "missing-item"),
    ("declined", LOG, PAIR, "- FR-008 vs FR-099: ", "error", "resolved-contradiction"),
    ("declined", LOG, PAIR, "- FR-099 (main) vs FR-011 — ", "error", "resolved-contradiction"),
    ("archived", SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs/002-notifications/spec.md -> Flow99]",
     "error", "missing-item"),
    ("archived", PLAN, "## Summary", "## Summary\n\nx [Source: specs/002-notifications/tasks.md -> T099]",
     "error", "missing-item"),
    ("archived", SPEC, "specs/002-notifications/spec.md -> User Story 1]", "specs/002-notifications/spec.md -> US9]",
     "error", "missing-item"),
    ("archived", SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs/002-notifications/spec.md -> Edge Cases]",
     "warning", "missing-item"),
    ("archived", SPEC, "[Source: specs/002-notifications/spec.md -> FR-004]", '[Source: /etc/hosts -> "localhost"]',
     "error", "missing-source"),
    ("archived", SPEC, "specs/002-notifications/spec.md -> FR-004]", "../project/specs/002-notifications/spec.md -> FR-004]",
     "error", "missing-source"),
    ("archived", LOG, "replaced by FR-009.", "replaced by .", "error", "bad-retired-line"),
    ("archived", LOG, LINK, "[Notifications](../../specs/001-task-manager/spec.md)", "error", "duplicate-feature"),
    ("archived", LOG, "**Spec:** " + LINK, "**Spec:** specs/001-task-manager", "error", "duplicate-feature"),
    ("declined", LOG, "## Merged Features Log", "## Unresolved Contradictions\n\n## Merged Features Log",
     "error", "contradictions-not-last"),
    ("declined", LOG, PAIR, PAIR, "warning", "old-contradictions-list"),
    ("moved", SPEC, PAIR, "- FR-004 vs FR-011 — ", "error", "resolved-contradiction"),
    ("moved", SPEC, PAIR, PAIR + "again. Raised by specs/003-reporting.\n" + PAIR, "error", "duplicate-contradiction"),
    ("moved", SPEC, "## Assumptions", "## Unresolved Contradictions\n\n## Assumptions",
     "error", "contradictions-not-last"),
    ("moved", LOG, "## Merged Features Log", "## Merged Features Log\n\n## Unresolved Contradictions\n\n"
     + PAIR + "x. Raised by specs/003-reporting.", "error", "duplicate-contradiction"),
    ("moved", SPEC, PAIR, PARTLY.replace("exactly one owner", "up to three owners") + PAIR,
     "warning", "bad-contradiction-line"),
    ("moved", SPEC, PAIR, PARTLY.replace("FR-002", "FR-004") + PAIR, "error", "resolved-contradiction"),
    ("moved", SPEC, PAIR, PARTLY + PARTLY.replace("exactly one owner", "a single owner") + PAIR,
     "error", "duplicate-contradiction"),
    ("moved", SPEC, PAIR, PARTLY.replace(' ("exactly one owner")', "") + PAIR, "warning", "bad-contradiction-line"),
    ("moved", SPEC, PAIR, PARTLY.replace("exactly one owner", "") + PAIR, "warning", "bad-contradiction-line"),
    ("moved", SPEC, PAIR, PARTLY.replace("part of the entry, edit by hand", "removal not confirmed") + PAIR,
     "warning", "bad-contradiction-line"),
    ("moved", SPEC, PAIR, PARTLY.replace('FR-002 ("exactly one owner")', 'FR-004 ("shows "Done" to all")') + PAIR,
     "error", "resolved-contradiction"),
    ("moved", SPEC, PAIR, PARTLY.replace('FR-002 ("exactly one owner")', 'FR-004 ("a" and "b")') + PAIR,
     "error", "resolved-contradiction"),
    ("moved", SPEC, PAIR, PARTLY.replace('FR-002 ("exactly one owner")', 'FR-004 ("old vs new")') + PAIR,
     "error", "resolved-contradiction"),
    ("moved", SPEC, PAIR, PARTLY.replace('FR-002 ("exactly', 'Task (entity, "exactly')
     + PARTLY.replace('FR-002 ("exactly one', 'Task (entity, "only one') + PAIR, "error", "duplicate-contradiction"),
]
STATES = {"archived": ("archived-state",), "declined": ("declined-line-state",),
          "moved": ("declined-line-state",), "legacy": ("legacy-state",),
          "similar": ("archived-state", "similar-entries-state"), "russian": ("russian-state",),
          "newer-dependents": ("declined-line-state", "newer-dependents-state"),
          "reminder-rules": ("archived-state", "reminder-rules-state"),
          "settled-conflict": ("settled-conflict-state", "changed-region-state"),
          "legal-hold": ("archived-state", "legal-hold-state"),
          "replaced-winner": ("settled-conflict-state", "replaced-winner-state"),
          "both-regions": ("settled-conflict-state", "both-regions-state"),
          "added-constraint": ("settled-conflict-state", "added-constraint-state"),
          "listed-parts": ("listed-parts-state",), "endless-list": ("archived-state", "endless-list-state")}


class Memory(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name) / "project"

    def state(self, name):
        shutil.copytree(prepare_case.FIXTURE / "project", self.root)
        for overlay in STATES[name]:
            prepare_case.apply_overlay(overlay, self.root)
        if name == "moved":  # the same state after the list went to spec.md
            spec, log = (self.root / ".specify" / "memory" / file for file in (SPEC, LOG))
            before, heading, pairs = log.read_text(encoding="utf-8").partition("## Unresolved Contradictions")
            log.write_text(before.rstrip() + "\n", encoding="utf-8")
            spec.write_text(spec.read_text(encoding="utf-8").rstrip() + "\n\n" + heading + pairs, encoding="utf-8")

    def replace(self, file, old, new):
        path = self.root / ".specify" / "memory" / file
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, "the mutation no longer applies")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_saved_states_are_clean(self):
        for name, codes in (("archived", []), ("moved", []), ("declined", ["old-contradictions-list"]),
                            ("similar", []), ("russian", []), ("reminder-rules", []),
                            ("settled-conflict", []), ("legal-hold", []),
                            ("replaced-winner", []), ("both-regions", []), ("added-constraint", []),
                            ("listed-parts", ["bad-contradiction-line"]), ("endless-list", []),
                            ("newer-dependents", ["old-contradictions-list"])):
            with self.subTest(name):
                self.state(name)
                self.assertEqual([f.code for f in check_memory.check(self.root)], codes)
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

    def test_valid_forms_are_accepted(self):
        ref = "specs/002-notifications/spec.md -> FR-004"
        item = "- **%s**: x [Source: specs/002-notifications/spec.md -> %s]\n"
        source = "(from specs/001-task-manager/spec.md)"
        withheld = "- FR-006 vs specs/a/spec.md -> FR-004 — x. Raised by specs/a; incoming item withheld.\n"
        for state, file, old, new in (
            ("moved", SPEC, PAIR, withheld + PAIR),  # the feature's own FR-004 is not the retired one
            ("moved", SPEC, PAIR, "- **FR-008** vs **FR-011** — "),
            ("moved", SPEC, PAIR, PARTLY + PAIR),
            # Two scenarios of one story, twice: one line for each pair of scenarios.
            ("moved", SPEC, PAIR, "".join(f'- User Story 1 ("{one}") vs User Story 1 ("{two}") — x. Raised by specs/a; part of the entry, edit by hand.\n'
                                          for one, two in (("within 2 seconds", "a validation error"),
                                                           ("a title and a deadline", "no task is created"))) + PAIR),
            ("moved", SPEC, PAIR, "- User Story 5 vs User Story 4 — x. Raised by specs/003-reporting.\n" + PAIR),
            ("moved", SPEC, PAIR, "- FR-006 vs specs/a/spec.md -> FR-001 — x. Raised by specs/a.\n"
                                    "- FR-006 vs specs/a/spec.md -> FR-002 — x. Raised by specs/a.\n" + PAIR),
            ("archived", SPEC, ref, ref.replace("->", "\u2192")),
            ("archived", SPEC, "specs/002-notifications/spec.md -> User Story 1]",
             "specs/002-notifications/spec.md -> US1]"),
            ("archived", PLAN, "## Summary", "## Summary\n\nx [Source: specs/002-notifications/tasks.md -> T001]"),
            ("archived", LOG, source, "(from specs/001-task-manager)"),
            ("archived", LOG, source, "(from specs/001-task-manager/spec.md \u2192 FR-004)"),
            ("archived", LOG, source, '(from specs/a/data-model.md -> "Task (extension)"; '
                                      "specs/001-task-manager/spec.md -> FR-004)"),
            ("archived", LOG, LINK, LINK.replace("[specs/002-notifications/spec.md]", "[Notifications]")),
            ("archived", SPEC, "### Key Entities",
             "### Key Entities\n\n- **S3**: a store [Source: " + ref + "]\n- **S3**: again [Source: " + ref + "]\n"),
            ("archived", SPEC, "## Requirements", "```text\n- **FR-001**: x\n```python\n- **FR-001**: x\n```\n\n## Requirements"),
        ):
            with self.subTest(new=new[:70]):
                self.state(state)
                try:
                    self.replace(file, old, new)
                    self.assertEqual(check_memory.check(self.root), [])
                finally:
                    shutil.rmtree(self.root)

    def test_ids_without_a_hyphen(self):
        self.state("archived")
        source = self.root / "specs/002-notifications/spec.md"
        text = source.read_text(encoding="utf-8")
        source.write_text(text.replace("- **FR-004**:", "- **Flow1**:", 1), encoding="utf-8")
        ref = "specs/002-notifications/spec.md -> "
        self.replace(SPEC, ref + "FR-004]", ref + "Flow1]")
        self.assertEqual(check_memory.check(self.root), [])
        self.replace(SPEC, ref + "Flow1]", ref + "FR-003]")
        self.assertIn("item-not-cited", {f.code for f in check_memory.check(self.root)})

    def test_a_decision_is_defined_by_its_heading(self):
        self.state("archived")
        source = self.root / "specs/002-notifications/plan.md"
        text = source.read_text(encoding="utf-8")
        source.write_text(text + "\n### D-001: One queue\n\nSee D-002.\n\n```text\n### D-003: x\n```\n", encoding="utf-8")
        ref = "x [Source: specs/002-notifications/plan.md -> %s]"
        self.replace(PLAN, "## Summary", "## Summary\n\n" + ref % "D-001")
        self.assertEqual(check_memory.check(self.root), [])
        for name in ("D-002", "D-003"):  # only mentioned, and only in a code block
            self.replace(PLAN, "## Summary", "## Summary\n\n" + ref % name)
        self.assertEqual([f.code for f in check_memory.check(self.root)], ["missing-item"] * 2)

    def test_coverage_follows_the_link_target(self):
        self.state("archived")
        self.replace(LOG, LINK, LINK.replace("[specs/002-notifications/spec.md]", "[Notifications]"))
        self.replace(SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs/002-notifications/spec.md -> FR-003]")
        self.assertIn("item-not-cited", {f.code for f in check_memory.check(self.root)})

    def test_quoted_retirement_is_not_a_record(self):
        self.state("archived")
        self.replace(SPEC, "specs/002-notifications/spec.md -> FR-004]", "specs/002-notifications/spec.md -> FR-003]")
        self.replace(LOG, "## Merged Features Log",
                     "> RETIRED: FR-001 (from specs/002-notifications/spec.md -> FR-004)\n\n## Merged Features Log")
        self.assertIn("item-not-cited", {f.code for f in check_memory.check(self.root)})

    def test_an_entry_without_an_id_is_named_by_a_phrase(self):
        phrase = '"A card expires" (edge case)'
        self.state("archived")
        self.replace(LOG, RETIRED, f'- RETIRED: {phrase} (from specs/001-task-manager/spec.md -> "A card expires") '
                                   "\u2192 no replacement. Reason: x.\n" + RETIRED)
        self.assertEqual(check_memory.check(self.root), [])
        spec = self.root / ".specify/memory/spec.md"
        pair = f"- {phrase} vs FR-008 \u2014 x. Raised by specs/002-notifications on 2027-01-01; removal not confirmed.\n"
        text = spec.read_text(encoding="utf-8").rstrip("\n") + "\n\n## Unresolved Contradictions\n\n" + pair
        spec.write_text(text, encoding="utf-8")
        self.assertEqual(check_memory.check(self.root), [])
        spec.write_text(text.replace("vs FR-008", "vs FR-004"), encoding="utf-8")
        self.assertEqual({f.code for f in check_memory.check(self.root)}, {"resolved-contradiction"})

    def test_a_deeper_story_ends_at_the_next_heading(self):
        text = "#### User Story 1 - a\ntext\n#### Edge Cases\n- x [Source: specs/a/spec.md -> FR-001]\n"
        self.assertEqual(check_memory.parse_entries(text)[0].refs, [])

    def test_section_names_are_matched_as_words(self):
        for heading, count in (("## Brand Identity\n### User Stories", 1), ("## Key Entities", 0), ("## History", 0)):
            with self.subTest(heading):
                self.assertEqual(len(check_memory.parse_entries(f"{heading}\n- **US1**: a\n")), count)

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
                    feature = case.arguments.split()[0].replace("\\", "/").rstrip("/")
                    found = [] if ":" in feature else list(target.glob(feature + "*/spec.md"))
                    self.assertEqual(len(found), 0 if name == "W4" else 1)
                    self.assertTrue((target / prepare_case.SCRIPTS[case.script].split(" --")[0].split()[-1]).is_file())
                    self.assertNotRegex((target / ".cmd/archive.md").read_text(encoding="utf-8"),
                                        r"\{SCRIPT\}|__SPECKIT_COMMAND_")
                    command = (target / ".cmd/archive.md").read_text(encoding="utf-8")
                    paths = set(re.findall(r"[\w./-]*references/[\w.-]+\.md", command))
                    self.assertEqual(len(paths), len(list((TESTS.parent / "references").glob("*.md"))))
                    for path in paths:
                        self.assertEqual((target / path).is_file(), Path(path).name != case.without, path)

    def test_command_text_without_its_rule_files(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "commands" / "archive.md"
            copy.parent.mkdir()
            shutil.copyfile(prepare_case.COMMAND, copy)
            with self.assertRaises(FileNotFoundError):
                prepare_case.prepare("E", Path(folder) / "E", copy)
            self.assertFalse((Path(folder) / "E").exists())


class Repository(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("extension.yml", "CHANGELOG.md", "README.md", ".extensionignore", "commands/archive.md"):
            (self.root / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(TESTS.parent / name, self.root / name)
        shutil.copytree(TESTS.parent / "references", self.root / "references")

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
        for text in ("Step 9 report", "**Step 9** report", "(Step 9) report", "Step 10 report", "step 6.9 report"):
            with self.subTest(text):
                shutil.copyfile(TESTS.parent / "commands/archive.md", self.root / "commands/archive.md")
                self.assertTrue(self.damage("commands/archive.md", "Step 6 report", text))

    def test_unknown_step_in_a_rule_file(self):
        self.assertTrue(self.damage("references/bug-reports.md", "(5.3)", "(5.9)"))

    def test_command_over_the_limit(self):
        path = self.root / "commands/archive.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "x" * (check_repo.MAX_COMMAND - len(text)), encoding="utf-8")
        self.assertEqual(check_repo.check(self.root)[0], [])
        path.write_text(text + "x" * (check_repo.MAX_COMMAND - len(text) + 1), encoding="utf-8")
        self.assertIn("the limit is", check_repo.check(self.root)[0][0])

    def test_rule_files_and_their_names(self):
        (self.root / "references/extra.md").write_text("A rule.\n", encoding="utf-8")
        self.assertIn("references/extra.md is not named", check_repo.check(self.root)[0][0])
        (self.root / "references/extra.md").unlink()
        (self.root / "references/bug-reports.md").unlink()
        self.assertIn("names references/bug-reports.md", check_repo.check(self.root)[0][0])

    def test_path_that_installation_does_not_rewrite(self):
        errors = self.damage("commands/archive.md", "`references/older-memory.md`", "[references/older-memory.md]")
        self.assertIn("does not rewrite", errors[0])

    def test_extensionignore_keeps_the_needed_files(self):
        path = self.root / ".extensionignore"
        text = path.read_text(encoding="utf-8")
        for line in ("references/", "/references", "*.md", "references/*.md", "**/older-memory.md", "commands"):
            with self.subTest(line):
                path.write_text(f"{text}{line}\n", encoding="utf-8")
                self.assertIn("out of an installation", check_repo.check(self.root)[0][0])
        path.write_text(text + "# references/\nolder-memory.md/\n", encoding="utf-8")
        self.assertEqual(check_repo.check(self.root)[0], [])

    def test_token_in_a_rule_file(self):
        self.assertIn("replaced only", self.damage("references/bug-reports.md", "no file", "no {SCRIPT}")[0])

    def test_missing_versions_are_reported(self):
        for name, old in (("extension.yml", "  version: "), ("CHANGELOG.md", "## ["), ("README.md", "archive/refs/tags/")):
            with self.subTest(name):
                path = self.root / name
                path.write_text(path.read_text(encoding="utf-8").replace(old, "x"), encoding="utf-8")
                self.assertTrue(any(name in error for error in check_repo.check(self.root)[0]))
                shutil.copyfile(TESTS.parent / name, path)


if __name__ == "__main__":
    unittest.main()
