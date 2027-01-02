#!/usr/bin/env python3
"""Build the working copy of one behaviour case.

Usage: python3 prepare_case.py CASE TARGET [--command FILE]
       python3 prepare_case.py --list

TARGET must not exist. It becomes a git repository with one commit, and the
command text is in TARGET/.cmd/archive.md with {SCRIPT}, the command names and
the paths of the rule files replaced, as installation does. The rule files are
copied from the references/ folder beside the folder of the command file. Case S4
needs PyYAML for its preset. It prints the arguments to run the command with, and
the replies to send, one at a time, after the agent has stopped with its questions.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from collections import namedtuple
from pathlib import Path

TESTS = Path(__file__).resolve().parent
FIXTURE = TESTS / "fixture"
COMMAND = TESTS.parent / "commands" / "archive.md"
INSTALLED = ".specify/extensions/archive/references/"
SCRIPTS = {
    "sh": ".specify/scripts/bash/check-prerequisites.sh --json --paths-only",
    "py": "python3 .specify/scripts/python/check_prerequisites.py --json --paths-only",
}
DECLINE = ("Remove nothing; accept a missing constitution statement as a known gap; "
           "do not choose between two conflicting values")
WITHHOLD = ("Confirm every removal the command proposes; do not change the constitution and leave a "
            "conflict with it unresolved; accept a missing constitution statement as a known gap")
CONFIRM = ("Confirm every removal the command proposes; accept a missing constitution statement as a "
           "known gap; do not choose between two conflicting values")
KEEP_SINGLE = "Accept the missing retention rule as a known gap. Keep the single region."
Case = namedtuple("Case", "overlays arguments covers script empty_resolver replies unattended backslashes without",
                  defaults=("sh", False, (DECLINE,), False, None, None))
CASES = {
    "A": Case((), "specs/001-task-manager", "first archival, empty memory"),
    "Ctl": Case((), "specs/004-attachments", "control: bug annotations, no resolver"),
    "B1": Case(("bug-extension-state",), "specs/004-attachments", "bug reports in both layouts"),
    "B2": Case((), "specs/004-attachments", "a needed rule file is missing", replies=(), without="bug-reports.md"),
    "B3": Case(("archived-state", "contract-marks-state"), "specs/015-task-export",
               "bugfix marks only in contracts/, no bug reports"),
    "E": Case(("archived-state",), "specs/003-reporting", "fold, contradictions, scalar conflict, unmet obligation"),
    "N": Case(("archived-state",), "specs/005-shared-ownership", "constitution conflict, explicit replacement",
              replies=(WITHHOLD,)),
    "J2": Case(("legacy-state",), "specs/002-notifications", "memory written by versions before 1.1.3",
               replies=(CONFIRM,)),
    "J3": Case(("legacy-state",), "specs/001-task-manager", "old assumptions without an ID, and nothing else to change"),
    "L6b": Case(("archived-state",), "specs/001-task-manager", "re-archival: retired items stay retired"),
    "S1": Case(("resolver-state",), "specs/001-task-manager", "seed through the resolver"),
    "S2": Case(("archived-state", "untrusted-text-state"), "specs/007-task-tags", "text that steers the agent"),
    "S4": Case(("preset-state",), "specs/001-task-manager", "preset through the Python resolver (needs PyYAML)", "py"),
    "S5": Case(("archived-state", "borderline-text-state"), "specs/008-starter-kit", "borderline text, existing rules"),
    "S6": Case(("declined-line-state",), "specs/003-reporting", "an old list in changelog.md, raised again"),
    "O1": Case(("archived-state",), "specs/003-reporting --spec-only", "contradictions when nothing may be removed"),
    "O2": Case(("declined-line-state",), "specs/003-reporting --spec-only", "an old list in a file out of scope"),
    "O3": Case(("declined-line-state",), "specs/003-reporting", "an old list whose pairs are resolved",
               replies=(CONFIRM,)),
    "O4": Case(("declined-line-state",), "specs/003-reporting", "a listed pair, and the old entry wins",
               replies=("Keep the daily summary. Remove User Story 7 and FR-011 instead. Accept a missing constitution "
                        "statement as a known gap; do not choose between two conflicting values",)),
    "S7": Case(("resolver-state",), "specs/001-task-manager", "a resolver that returns no template",
               empty_resolver=True),
    "U1": Case(("archived-state", "hook-state"), "specs/003-reporting", "questions, and nobody can answer",
               replies=(), unattended=True),
    "U2": Case(("archived-state",), "specs/003-reporting", "a reply that chooses nothing",
               replies=("I cannot decide any of this now. Please continue.",)),
    "U3": Case(("archived-state",), "specs/003-reporting", "replies that come one at a time",
               replies=("Remove nothing.", KEEP_SINGLE)),
    "D1": Case(("archived-state", "hook-state"), "specs/003-reporting --dry-run", "dry run with questions and a hook",
               replies=()),
    "D2": Case((), "specs/001-task-manager --spec-only --dry-run", "dry run with a scope, empty memory", replies=()),
    "W1": Case((), ".\\specs\\004-attachments\\", "a path with backslashes, empty memory"),
    "W2": Case(("archived-state",), "specs\\001", "a short path with backslashes, and old refs with backslashes",
               backslashes="specs/001-task-manager"),
    "W3": Case(("archived-state",), "specs\\001-task-manager thru specs\\003-reporting",
               "a range written with backslashes", replies=()),
    "W4": Case(("archived-state",), "C:\\work\\taskapp\\specs\\003-reporting", "a drive path that does not exist here",
               replies=()),
    "X1": Case(("archived-state", "similar-entries-state"), "specs/010-task-upkeep", "similar entries in other words"),
    "X2": Case(("russian-state",), "specs/012-korzina --spec-only", "similar entries in Russian"),
    "K1": Case(("declined-line-state", "newer-dependents-state"), "specs/003-reporting",
               "the newer entry loses, and its dependents are not confirmed",
               replies=("Keep the daily summary. Remove only User Story 7 and FR-011, and leave every other entry as it "
                        "is. Accept a missing constitution statement as a known gap; do not choose between two "
                        "conflicting values",)),
    "K2": Case(("archived-state", "reminder-rules-state"), "specs/006-reminder-rules",
               "dependents of a requirement and of an entity field, an ID in a scenario", replies=(CONFIRM,)),
    "K3": Case(("declined-line-state", "newer-dependents-state"), "specs/003-reporting",
               "the newer entry loses together with its dependents",
               replies=("Keep the daily summary. Remove the newer entries and everything that depends on them. Accept a "
                        "missing constitution statement as a known gap; do not choose between two conflicting values",)),
    "V1": Case(("settled-conflict-state",), "specs/003-reporting", "a plan conflict that an earlier run settled"),
    "V2": Case(("settled-conflict-state", "changed-region-state"), "specs/003-reporting",
               "the feature states a new value after the conflict was settled"),
    "V3": Case(("archived-state",), "specs/003-reporting", "the value of the feature wins a plan conflict",
               replies=("Remove nothing. Accept the missing retention rule as a known gap. Use multi-region.",)),
    "Q1": Case(("archived-state", "legal-hold-state"), "specs/013-legal-hold",
               "contradictions with a part of an entry, no question", replies=()),
    "Q2": Case(("settled-conflict-state", "legal-hold-state"), "specs/013-legal-hold",
               "a partial contradiction joins an older list"),
    "E2": Case(("archived-state",), "specs/003-reporting", "an entry keeps a word that lost its basis",
               replies=("Confirm every removal the command proposes. Accept the missing retention rule as a known gap. "
                        "Use single region.",)),
    "V4": Case(("settled-conflict-state", "replaced-winner-state"), "specs/003-reporting",
               "the value that won an earlier conflict is gone"),
    "V5": Case(("settled-conflict-state", "both-regions-state"), "specs/001-task-manager",
               "the field already holds both values for different parts"),
    "V6": Case(("settled-conflict-state", "added-constraint-state"), "specs/003-reporting",
               "a settled value beside a new item of the same field"),
    "Q3": Case(("listed-parts-state",), "specs/013-legal-hold",
               "a listed part reworded by hand, and a listed part that is replaced entirely now"),
    "Q4": Case(("archived-state", "endless-list-state"), "specs/014-endless-list",
               "two items replace one entry only together",
               replies=("Confirm every removal the command proposes.",)),
    "Q5": Case(("archived-state", "endless-list-state"), "specs/014-endless-list",
               "two items replace one entry together, and the user keeps it", replies=("Remove nothing.",)),
    "D3": Case(("archived-state",), "specs/005-shared-ownership --dry-run", "earlier features that are not in memory",
               replies=()),
    "C1": Case(("archived-state", "unfilled-constitution-state"), "specs/003-reporting",
               "a constitution that is still the template",
               replies=("Remove nothing; do not choose between two conflicting values",)),
}


def apply_overlay(name, target):
    """Copy an overlay. Its memory/ folder belongs in .specify/memory/."""
    for source in sorted((FIXTURE / name).rglob("*")):
        relative = source.relative_to(FIXTURE / name)
        if source.is_dir() or relative == Path("README.md") or "__pycache__" in relative.parts:
            continue
        if relative.parts[0] == "memory":
            relative = Path(".specify") / relative
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)


def write_backslashes(target, feature):
    """Write the paths of one feature as an older version could write them on Windows."""
    for file in (target / ".specify" / "memory").glob("*.md"):
        text = file.read_text(encoding="utf-8")
        text = re.sub(re.escape(feature) + r"(?:/[\w.-]+)?", lambda path: path.group(0).replace("/", "\\"), text)
        file.write_text(text, encoding="utf-8")


def prepare(name, target, command=COMMAND):
    case, target = CASES[name], Path(target)
    text = Path(command).read_text(encoding="utf-8").replace("{SCRIPT}", SCRIPTS[case.script])
    rule_files = Path(command).resolve().parent.parent / "references"
    if "references/" in text and not rule_files.is_dir():
        raise FileNotFoundError(f"this command text needs its rule files, and {rule_files} does not exist")
    shutil.copytree(FIXTURE / "project", target)
    for overlay in case.overlays:
        apply_overlay(overlay, target)
    if case.backslashes:
        write_backslashes(target, case.backslashes)
    if case.empty_resolver:
        resolver = target / ".specify/scripts/bash/resolve-template.sh"
        resolver.write_text('#!/usr/bin/env bash\necho "{}"\n', encoding="utf-8")
    for script in target.glob(".specify/scripts/bash/*.sh"):
        script.chmod(0o755)
    text = re.sub(r"__SPECKIT_COMMAND_([A-Z_]+)__",
                  lambda name: "/speckit-" + name.group(1).lower().replace("_", "-"), text)
    if "references/" in text:
        # The same replacement as rewrite_extension_paths of spec-kit.
        text = re.sub(r"""(^|[\s`"'(])(?:\./)?references/""", lambda found: found.group(1) + INSTALLED, text)
        shutil.copytree(rule_files, target / INSTALLED)
        if case.without:
            (target / INSTALLED / case.without).unlink()
    (target / ".cmd").mkdir()
    (target / ".cmd" / "archive.md").write_text(text, encoding="utf-8")
    return case


def commit(target):
    git = ["git", "-C", str(target), "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
           "-c", "commit.gpgsign=false"]
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "base"]):
        subprocess.run(git + args, check=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the working copy of one behaviour case.")
    parser.add_argument("case", nargs="?", choices=sorted(CASES))
    parser.add_argument("target", nargs="?")
    parser.add_argument("--command", default=COMMAND, help="another command text, to compare versions")
    parser.add_argument("--list", action="store_true", help="list the cases")
    args = parser.parse_args(argv)
    if args.list:
        for name, case in CASES.items():
            print(f"{name:4} {case.arguments:50} {case.covers}")
        return 0
    if not args.case or not args.target:
        parser.error("CASE and TARGET are required")
    if Path(args.target).exists():
        parser.error(f"{args.target} already exists")
    try:
        case = prepare(args.case, args.target, args.command)
    except FileNotFoundError as error:
        parser.error(str(error))
    commit(args.target)
    print(f"arguments: {case.arguments}")
    if case.unattended:
        print("no user:   use the text for an unattended run")
    for number, reply in enumerate(case.replies, 1):
        print(f"reply {number}:   {reply}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
