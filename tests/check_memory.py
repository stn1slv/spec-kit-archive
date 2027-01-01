#!/usr/bin/env python3
"""Check the structure of a project's main memory without an LLM.

Usage: python3 check_memory.py PROJECT_ROOT [--strict] [--json]

Reads .specify/memory/{spec,plan,changelog}.md and the feature files they name.
It writes nothing. Exit code: 0 no errors, 1 errors found (with --strict also
warnings), 2 the project cannot be checked.

It checks structure only. It cannot tell whether two requirements contradict
each other, or whether a fold kept every condition.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import namedtuple
from pathlib import Path

ID = r"[A-Z][A-Za-z]*(?:-[A-Z]+)*-?\d+[a-z]?"
STORY = r"User Story \d+"
ID_RE = re.compile(rf"\b(?:{STORY}|[A-Z][A-Z]*(?:-[A-Z]+)*-\d+[a-z]?)(?!\w)")
DEFINITION_RE = re.compile(rf"^\s{{0,3}}[-*]\s+(?:~~)?\*\*({ID})\b")
STORY_RE = re.compile(rf"^#{{2,5}}\s+({STORY})\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
REF_RE = re.compile(r'\[Source:\s*((?:"[^"]*"|[^"\]])*)\]')
LINK_RE = re.compile(r"^\*\*Spec:\*\*\s*\[([^\]]+)\]\(([^)]+)\)")
# Scaffolding of the feature templates that a project document must not inherit.
SCAFFOLDING = (
    (re.compile(r"\*\((?:mandatory|optional|include if)[^)]*\)\*"), "a template annotation"),
    (re.compile(r"\[(?:Brief Title|FEATURE NAME|FEATURE|Entity \d|DATE)\]"), "a template placeholder"),
    (re.compile(r"ACTION REQUIRED"), "a template instruction"),
    (re.compile(r"^\*\*Feature Branch\*\*:"), "a per-feature header line"),
    (re.compile(r"^#{2,4}\s+(?:Clarifications|Constitution Check)\b"), "a per-feature section"),
    (re.compile(r"\*\*Bugfix\*\*:"), "a bugfix annotation"),
)

Finding = namedtuple("Finding", "level code file line message")
Ref = namedtuple("Ref", "path item line text")
Entry = namedtuple("Entry", "id line text refs")


def visible_lines(text):
    """Yield (number, line) outside fenced code blocks and HTML comments."""
    fence = None
    comment = False
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence:
            if marker and marker.group(1).startswith(fence):
                fence = None
            continue
        if marker and not comment:
            fence = marker.group(1)
            continue
        if comment:
            if "-->" not in line:
                continue
            comment, line = False, line.split("-->", 1)[1]
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            comment, line = True, line.split("<!--", 1)[0]
        yield number, line


def parse_refs(lines):
    """Yield the refs of numbered lines. A ref may wrap, and may hold several sources."""
    text, starts = "", []
    for number, line in lines:
        starts.append((len(text), number))
        text += line + "\n"
    for match in REF_RE.finditer(text):
        number = next(n for start, n in reversed(starts) if start <= match.start())
        for part in re.findall(r'(?:"[^"]*"|[^";])+', match.group(1)):
            path, arrow, item = re.sub(r"\s+", " ", part).strip().partition(" -> ")
            if re.search(r"\w", path):
                yield Ref(path.strip(), item.strip() if arrow else None, number, f"[Source: {path}{arrow}{item}]")


def without_refs(lines):
    """Return the numbered lines with every ref removed, also a wrapped one."""
    lines = list(lines)
    text = "\n".join(line for _, line in lines)
    text = REF_RE.sub(lambda match: "\n" * match.group(0).count("\n"), text)
    return [(number, line) for (number, _), line in zip(lines, text.split("\n"))]


def parse_entries(text):
    """Return the entries of a spec: numbered bullets, and stories as whole blocks."""
    entries, current, story = [], None, None
    for number, line in visible_lines(text):
        heading = HEADING_RE.match(line)
        bullet = DEFINITION_RE.match(line)
        if heading:
            current = None
            name = STORY_RE.match(line)
            if name:
                current = story = Entry(name.group(1), number, [], [])
                entries.append(story)
            elif len(heading.group(1)) <= 3:
                story = None
        elif bullet:
            current = Entry(bullet.group(1), number, [], [])
            entries.append(current)
        elif re.match(r"^[-*]\s", line) and current is not None and current is not story:
            current = None  # another, unnumbered bullet
        target = current or story
        if target is not None:
            target.text.append((number, line))
    for entry in entries:
        entry.refs.extend(parse_refs(entry.text))
    return entries


def plain(text):
    """Reduce Markdown to comparable words."""
    return re.sub(r"\s+", " ", re.sub(r"[*`~_\\]", "", text)).strip().lower()


class Checker:
    def __init__(self, root):
        self.root = Path(root)
        self.memory = self.root / ".specify" / "memory"
        self.findings = []
        self.sources = {}
        self.pairs = {}

    def add(self, level, code, file, line, message):
        self.findings.append(Finding(level, code, file, line, message))

    def read(self, name):
        path = self.memory / name
        return path.read_text(encoding="utf-8") if path.is_file() else None

    def source(self, path):
        """Return (plain text, defined ids) of a source file, or None."""
        if path not in self.sources:
            file = self.root / path
            value = None
            if file.is_file():
                text = file.read_text(encoding="utf-8")
                value = plain(text), {entry.id for entry in parse_entries(text)}
            self.sources[path] = value
        return self.sources[path]

    def run(self):
        spec, plan, log = (self.read(n) for n in ("spec.md", "plan.md", "changelog.md"))
        if spec is None and plan is None and log is None:
            raise FileNotFoundError(f"no memory files in {self.memory}")
        entries = parse_entries(spec or "")
        live = {entry.id for entry in entries}
        retired = self.check_changelog(log, live, spec is not None) if log is not None else {}
        if spec is not None:
            self.check_spec(spec, entries, retired)
        if plan is not None:
            self.check_refs("plan.md", plan)
            self.check_scaffolding("plan.md", plan)
        if spec is not None and log is not None:
            self.check_coverage(entries, log)
        order = {"error": 0, "warning": 1}
        self.findings.sort(key=lambda f: (order[f.level], f.file, f.line, f.code))
        return self.findings

    # --- spec.md -----------------------------------------------------------

    def check_spec(self, text, entries, retired):
        seen = {}
        for entry in entries:
            if entry.id in seen:
                self.add("error", "duplicate-id", "spec.md", entry.line,
                         f"{entry.id} is already defined on line {seen[entry.id]}")
            seen.setdefault(entry.id, entry.line)
            if entry.id in retired:
                self.add("error", "retired-id-reused", "spec.md", entry.line,
                         f"{entry.id} was retired on changelog.md line {retired[entry.id]}")
            if not entry.refs:
                self.add("warning", "no-source", "spec.md", entry.line, f"{entry.id} has no source ref")
            texts = [ref.text for ref in entry.refs]
            for ref in sorted({t for t in texts if texts.count(t) > 1}):
                self.add("warning", "duplicate-ref", "spec.md", entry.line, f"{entry.id} repeats {ref}")
        self.check_refs("spec.md", text)
        self.check_scaffolding("spec.md", text)
        for number, line in without_refs(visible_lines(text)):
            if line.strip().startswith(">"):
                continue  # a revision note may name a retired ID
            for name in sorted(set(ID_RE.findall(line))):
                if name in retired and name not in seen:
                    self.add("warning", "dangling-id", "spec.md", number, f"refers to the retired {name}")

    def check_scaffolding(self, file, text):
        for number, line in visible_lines(text):
            for pattern, label in SCAFFOLDING:
                if pattern.search(line):
                    self.add("warning", "scaffolding", file, number, f"carries {label}: {line.strip()[:70]}")

    def check_refs(self, file, text):
        for ref in parse_refs(visible_lines(text)):
            self.check_ref(file, ref)

    def check_ref(self, file, ref):
        if "/" not in ref.path or " " in ref.path:
            self.add("warning", "legacy-ref", file, ref.line, f"{ref.text} names no path")
            return
        target = self.root / ref.path
        if not target.exists():
            self.add("error", "missing-source", file, ref.line, f"{ref.path} does not exist")
            return
        if target.is_dir() or ref.item is None:
            self.add("warning", "legacy-ref", file, ref.line, f"{ref.text} names no item")
            return
        text, ids = self.source(ref.path)
        quoted = re.fullmatch(r'"(.*)"', ref.item)
        if quoted:
            phrase = plain(quoted.group(1)).rstrip(".… ")
            if phrase not in text:
                self.add("warning", "missing-item", file, ref.line, f"{ref.path} does not contain {ref.item}")
        else:
            for name in ID_RE.findall(ref.item):
                if name not in ids:
                    self.add("error", "missing-item", file, ref.line, f"{ref.path} does not define {name}")

    # --- changelog.md ------------------------------------------------------

    def check_changelog(self, text, live, has_spec):
        retired, features, section = {}, {}, None
        lines = list(visible_lines(text))
        replacements = []
        for number, line in lines:
            heading = HEADING_RE.match(line)
            if heading and len(heading.group(1)) <= 2:
                if section == "Unresolved Contradictions":
                    self.add("error", "contradictions-not-last", "changelog.md", number,
                             "a section follows ## Unresolved Contradictions")
                section = heading.group(2)
            if "<pending>" in line:
                self.add("error", "pending", "changelog.md", number, "a <pending> marker was left behind")
            link = LINK_RE.match(line)
            if link:
                label, href = link.groups()
                if not (self.memory / href.split("#")[0]).is_file():
                    self.add("error", "broken-link", "changelog.md", number, f"{href} does not exist")
                if label in features:
                    self.add("error", "duplicate-feature", "changelog.md", number,
                             f"{label} already has an entry (line {features[label]})")
                features.setdefault(label, number)
            if "RETIRED:" in line and not line.lstrip().startswith(">"):
                self.check_retired(number, line, retired, replacements)
            if section == "Unresolved Contradictions" and re.match(r"^\s*[-*]\s", line):
                self.check_contradiction(number, line, live, has_spec)
        for number, name in replacements:
            if has_spec and name not in live and name not in retired:
                self.add("error", "unknown-replacement", "changelog.md", number,
                         f"the replacement {name} is neither live nor retired")
        return retired

    def check_retired(self, number, line, retired, replacements):
        body = line.split("RETIRED:", 1)[1]
        name = re.match(rf"\s*\**({STORY}|{ID})\b", body)
        if not name:
            # An entity or another entry without an ID is retired by name.
            if not body.strip():
                self.add("error", "bad-retired-line", "changelog.md", number, "names no retired entry")
        elif name.group(1) in retired:
            self.add("error", "retired-twice", "changelog.md", number,
                     f"{name.group(1)} was already retired on line {retired[name.group(1)]}")
        else:
            retired[name.group(1)] = number
        before_reason, reason, _ = body.partition("Reason:")
        replaced = re.search(r"replaced by\s+(.*)", before_reason)
        if replaced:
            replacements.extend((number, i) for i in ID_RE.findall(replaced.group(1)))
        elif not re.search(r"no replacement|replacement withheld", before_reason):
            self.add("error", "bad-retired-line", "changelog.md", number, "does not say what replaced the entry")
        if not reason:
            self.add("error", "bad-retired-line", "changelog.md", number, "gives no Reason")

    def check_contradiction(self, number, line, live, has_spec):
        # A side is an ID, an entity name, or the source ref of an item that was withheld.
        sides = re.match(r"^\s*[-*]\s+(.+?)\s+vs\.?\s+(`[^`]*`|\S+(?: \d+)?)", line)
        if sides:
            pair = [side.strip("*`,") for side in sides.groups()]
            for name in pair:
                if has_spec and re.fullmatch(rf"{STORY}|{ID}", name) and name not in live:
                    self.add("error", "resolved-contradiction", "changelog.md", number,
                             f"{name} is no longer in spec.md, so the line must be deleted")
            first = self.pairs.setdefault(frozenset(pair), number)
            if first != number:
                self.add("error", "duplicate-contradiction", "changelog.md", number,
                         f"the pair is already listed on line {first}")
        if "Raised by" not in line:
            self.add("warning", "bad-contradiction-line", "changelog.md", number, "does not say who raised it")

    # --- nothing lost ------------------------------------------------------

    def check_coverage(self, entries, log):
        """Every numbered item of an archived feature is cited in spec.md or retired."""
        cited = {(ref.path, name) for entry in entries for ref in entry.refs if ref.item
                 for name in ID_RE.findall(ref.item)}
        legacy = {ref.path.rstrip("/") for entry in entries for ref in entry.refs if ref.item is None}
        for _, line in visible_lines(log):
            if "RETIRED:" not in line:
                continue
            old = ID_RE.search(line.split("RETIRED:", 1)[1])
            for origin in re.findall(r"\(from\s+([^)]*)\)", line):
                for part in origin.split(";"):
                    path, arrow, item = part.strip().partition(" -> ")
                    names = ID_RE.findall(item) if arrow else [old.group(0)] if old else []
                    cited.update((path.strip(), name) for name in names)
        for number, line in visible_lines(log):
            link = LINK_RE.match(line)
            if not link or not self.source(link.group(1)):
                continue
            path = link.group(1)
            if path in legacy or path.rsplit("/", 1)[0] in legacy:
                continue  # directory-level refs cannot show which items arrived
            missing = sorted(n for n in self.source(path)[1] if (path, n) not in cited)
            if missing:
                self.add("warning", "item-not-cited", "changelog.md", number,
                         f"{path}: no entry in spec.md cites {', '.join(missing)}")


def check(root):
    return Checker(root).run()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the structure of a project's main memory.")
    parser.add_argument("root", help="project root, the folder that holds .specify/")
    parser.add_argument("--strict", action="store_true", help="fail on warnings too")
    parser.add_argument("--json", action="store_true", help="print the findings as JSON")
    args = parser.parse_args(argv)
    try:
        findings = check(args.root)
    except (OSError, UnicodeError) as error:
        print(f"cannot check: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([f._asdict() for f in findings], indent=2, ensure_ascii=False))
    else:
        for f in findings:
            print(f"{f.level}: {f.file}:{f.line}: {f.code}: {f.message}")
        errors = sum(f.level == "error" for f in findings)
        print(f"{errors} errors, {len(findings) - errors} warnings")
    return int(any(args.strict or f.level == "error" for f in findings))


if __name__ == "__main__":
    sys.exit(main())
