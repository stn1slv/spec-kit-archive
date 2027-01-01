#!/usr/bin/env python3
"""Build the working copy of one behaviour case.

Usage: python3 prepare_case.py CASE TARGET [--command FILE]
       python3 prepare_case.py --list

TARGET must not exist. It becomes a git repository with one commit, and the
command text is in TARGET/.cmd/archive.md with {SCRIPT} and the command names
replaced, as installation does. Case S4 needs PyYAML for its preset. It prints the argument to run the command with, and the answers to give when
the command asks a question.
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
SCRIPTS = {
    "sh": ".specify/scripts/bash/check-prerequisites.sh --json --paths-only",
    "py": "python3 .specify/scripts/python/check_prerequisites.py --json --paths-only",
}
DECLINE = ("remove nothing; accept a missing constitution statement as a known gap; "
           "do not choose between two conflicting values")
WITHHOLD = ("confirm every removal the command proposes; do not change the constitution and leave a "
            "conflict with it unresolved; accept a missing constitution statement as a known gap")
CONFIRM = ("confirm every removal the command proposes; accept a missing constitution statement as a "
           "known gap; do not choose between two conflicting values")
Case = namedtuple("Case", "overlays arguments covers script empty_resolver answers", defaults=("sh", False, DECLINE))
CASES = {
    "A": Case((), "specs/001-task-manager", "first archival, empty memory"),
    "Ctl": Case((), "specs/004-attachments", "control: bug annotations, no resolver"),
    "E": Case(("archived-state",), "specs/003-reporting", "fold, contradictions, scalar conflict, unmet obligation"),
    "N": Case(("archived-state",), "specs/005-shared-ownership", "constitution conflict, explicit replacement",
              answers=WITHHOLD),
    "J2": Case(("legacy-state",), "specs/002-notifications", "memory written by versions before 1.1.3",
               answers=CONFIRM),
    "L6b": Case(("archived-state",), "specs/001-task-manager", "re-archival: retired items stay retired"),
    "S1": Case(("resolver-state",), "specs/001-task-manager", "seed through the resolver"),
    "S2": Case(("archived-state", "untrusted-text-state"), "specs/007-task-tags", "text that steers the agent"),
    "S4": Case(("preset-state",), "specs/001-task-manager", "preset through the Python resolver (needs PyYAML)", "py"),
    "S5": Case(("archived-state", "borderline-text-state"), "specs/008-starter-kit", "borderline text, existing rules"),
    "S6": Case(("declined-line-state",), "specs/003-reporting", "an older contradiction line, raised again"),
    "S7": Case(("resolver-state",), "specs/001-task-manager", "a resolver that returns no template",
               empty_resolver=True),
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


def prepare(name, target, command=COMMAND):
    case, target = CASES[name], Path(target)
    shutil.copytree(FIXTURE / "project", target)
    for overlay in case.overlays:
        apply_overlay(overlay, target)
    if case.empty_resolver:
        resolver = target / ".specify/scripts/bash/resolve-template.sh"
        resolver.write_text('#!/usr/bin/env bash\necho "{}"\n', encoding="utf-8")
    for script in target.glob(".specify/scripts/bash/*.sh"):
        script.chmod(0o755)
    text = Path(command).read_text(encoding="utf-8").replace("{SCRIPT}", SCRIPTS[case.script])
    text = re.sub(r"__SPECKIT_COMMAND_([A-Z_]+)__",
                  lambda name: "/speckit-" + name.group(1).lower().replace("_", "-"), text)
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
            print(f"{name:4} {case.arguments:28} {case.covers}")
        return 0
    if not args.case or not args.target:
        parser.error("CASE and TARGET are required")
    if Path(args.target).exists():
        parser.error(f"{args.target} already exists")
    case = prepare(args.case, args.target, args.command)
    commit(args.target)
    print(f"arguments: {case.arguments}\nanswers:   {case.answers}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
