#!/usr/bin/env python3
"""Check that this repository is consistent with itself. Exit code 1 on errors.

- the version is the same in extension.yml, CHANGELOG.md and the README install URLs;
- every step named in commands/archive.md exists as a heading.

A missing baseline is a warning: the behaviour check is needed before a release,
not for every commit.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_WORDS = {"version", "versions", "spec-kit", "before", "from", "until", "since"}


def check(root=ROOT):
    errors, warnings = [], []
    read = lambda name: (root / name).read_text(encoding="utf-8")
    found = re.search(r'^\s+version:\s*"([^"]+)"', read("extension.yml"), re.M)
    if not found:
        return ["extension.yml has no version"], warnings
    version = found.group(1)
    latest = re.search(r"^## \[(\d[^\]]*)\]", read("CHANGELOG.md"), re.M)
    if not latest:
        errors.append("CHANGELOG.md has no version heading")
    elif latest.group(1) != version:
        errors.append(f"CHANGELOG.md starts with {latest.group(1)}, extension.yml has {version}")
    urls = re.findall(r"archive/refs/tags/v([\d.]+)\.zip", read("README.md"))
    if not urls:
        errors.append("README.md has no install URL with a version")
    for url in urls:
        if url != version:
            errors.append(f"README.md has an install URL for v{url}, extension.yml has {version}")

    command = read("commands/archive.md")
    steps = set(re.findall(r"^#{2,4} (?:Step )?(\d+(?:\.\d+)*)[ :]", command, re.M))
    for number, line in enumerate(command.splitlines(), 1):
        prose = re.sub(r"`[^`]*`|https?://\S+", "", line)
        # "step 9" in lower case is an item of a numbered list inside a step.
        named = re.findall(r"\bSteps? (\d+(?:\.\d+)*)|\bsteps? (\d+(?:\.\d+)+)", prose)
        # A bare "2.4" or "5.1.1" is a step unless the word before it marks a version.
        bare = re.findall(r"(?:(\S+) )?(?<![\w.$-])(\d(?:\.\d){1,2})(?![\w-]|\.\d)", prose)
        cited = {a or b for a, b in named}
        cited |= {step for word, step in bare if word.strip("(*").lower() not in VERSION_WORDS}
        for step in sorted(cited - steps):
            errors.append(f"commands/archive.md:{number}: step {step} does not exist")

    baseline = root / f"tests/fixture/BASELINE-v{version}.md"
    digest = hashlib.sha256((root / "commands/archive.md").read_bytes()).hexdigest()[:16]
    if not baseline.is_file() or digest not in baseline.read_text(encoding="utf-8"):
        warnings.append(f"{baseline.name} does not record the command text {digest}: "
                        "run the behaviour check before the release (tests/README.md)")
    return errors, warnings


if __name__ == "__main__":
    found, notes = check()
    for message in found:
        print(f"error: {message}")
    for message in notes:
        print(f"warning: {message}")
    print(f"{len(found)} errors, {len(notes)} warnings")
    sys.exit(bool(found))
