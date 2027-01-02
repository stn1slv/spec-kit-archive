#!/usr/bin/env python3
"""Check that this repository is consistent with itself. Exit code 1 on errors.

- the version is the same in extension.yml, CHANGELOG.md and the README install URLs;
- every step named in commands/archive.md and references/ exists as a heading;
- commands/archive.md is not larger than the limit;
- the command names every rule file in references/, each in a form that spec-kit
  rewrites on installation, and every named file exists;
- .extensionignore keeps none of the files out of an installation that a run needs.

A missing baseline is a warning: the behaviour check is needed before a release,
not for every commit.
"""
from __future__ import annotations

import hashlib
import re
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_COMMAND = 160_000  # characters; a larger file is often read only in part
# Spec-kit replaces these in the command file only, so a rule file must not use them.
INSTALL_TOKENS = ("{SCRIPT}", "$ARGUMENTS", "__SPECKIT_COMMAND_")
VERSION_WORDS = {"version", "versions", "spec-kit", "before", "from", "until", "since"}


def unknown_steps(text, steps):
    """Yield (line number, step) for each step that is named but has no heading."""
    for number, line in enumerate(text.splitlines(), 1):
        prose = re.sub(r"`[^`]*`|https?://\S+", "", line)
        # "step 9" in lower case is an item of a numbered list inside a step.
        named = re.findall(r"\bSteps? (\d+(?:\.\d+)*)|\bsteps? (\d+(?:\.\d+)+)", prose)
        # A bare "2.4" or "5.1.1" is a step unless the word before it marks a version.
        bare = re.findall(r"(?:(\S+) )?(?<![\w.$-])(\d(?:\.\d){1,2})(?![\w-]|\.\d)", prose)
        cited = {a or b for a, b in named}
        cited |= {step for word, step in bare if word.strip("(*").lower() not in VERSION_WORDS}
        for step in sorted(cited - steps):
            yield number, step


def ignores(pattern, name):
    """Say whether one line of .extensionignore matches a file or a folder above it."""
    if not pattern or pattern[0] in "#!":
        return False
    parts = name.split("/")
    paths = ["/".join(parts[:end]) for end in range(1, len(parts) + 1)]
    folder_only, pattern = pattern.endswith("/"), pattern.rstrip("/")
    if folder_only:
        paths.pop()
    if "/" not in pattern:  # matches at every level
        paths = [path.rsplit("/", 1)[-1] for path in paths]
    return any(fnmatch(path, pattern.lstrip("/").replace("**/", "*")) for path in paths)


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
    rule_files = {f"references/{path.name}": path.read_text(encoding="utf-8")
                  for path in sorted((root / "references").glob("*.md"))}
    for name, text in {"commands/archive.md": command, **rule_files}.items():
        for number, step in unknown_steps(text, steps):
            errors.append(f"{name}:{number}: step {step} does not exist")

    if len(command) > MAX_COMMAND:
        errors.append(f"commands/archive.md has {len(command)} characters, the limit is {MAX_COMMAND}")
    named = set(re.findall(r"references/[\w.-]+\.md", command))
    for name in sorted(named - set(rule_files)):
        errors.append(f"commands/archive.md names {name}, which does not exist")
    for name in sorted(set(rule_files) - named):
        errors.append(f"{name} is not named in commands/archive.md, so no run reads it")
    # Spec-kit rewrites "references/" only after a space, a quote, a backtick or "(".
    for number, line in enumerate(command.splitlines(), 1):
        if re.search(r"""[^\s`"'(]references/""", line):
            errors.append(f"commands/archive.md:{number}: spec-kit does not rewrite this path to references/")
    for name, text in rule_files.items():
        for token in INSTALL_TOKENS:
            if token in text:
                errors.append(f"{name} uses {token}, which is replaced only in the command file")

    for pattern in read(".extensionignore").splitlines():
        for name in ("extension.yml", "commands/archive.md", *rule_files):
            if ignores(pattern.strip(), name):
                errors.append(f".extensionignore: {pattern.strip()} keeps {name} out of an installation")

    baseline = root / f"tests/fixture/BASELINE-v{version}.md"
    digest = hashlib.sha256((command + "".join(rule_files.values())).encode("utf-8")).hexdigest()[:16]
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
