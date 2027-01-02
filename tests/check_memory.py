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
import os
import re
import sys
from collections import namedtuple
from pathlib import Path

ID = r"[A-Z][A-Za-z]*(?:-[A-Z]+)*-?\d+[a-z]?"
STORY = r"User\ Story\ \d+"
ID_RE = re.compile(rf"\b(?:{STORY}|{ID})(?!\w)")
# "Flow1" is an ID where requirements are listed. Elsewhere it may be a product, like "S3".
NUMBERED_RE = re.compile(r"\b(?:stor(?:y|ies)|requirement|scenario|flow|criteria|outcome)", re.I)
ENTITY_RE = re.compile(r"\bentit(?:y|ies)", re.I)
ARROW_RE = re.compile(r"\s*(?:->|\u2192)\s*")
DEFINITION_RE = re.compile(rf"^\s{{0,3}}[-*]\s+(?:~~)?\*\*({ID})\b")
# Plans and research files define decisions in headings ("### D-001: ...").
DECISION_RE = re.compile(rf"^#{{2,5}}\s+({ID})\s*(?::|[-\u2013\u2014]\s|$)")
STORY_RE = re.compile(rf"^#{{2,5}}\s+({STORY})\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
REF_RE = re.compile(r'\[Source:\s*((?:"[^"]*"|[^"\]])*)\]')
FEATURE_PATH_RE = re.compile(r"(?<!\w)specs(?:[/\\](?=[A-Za-z0-9.])[\w.-]+)+")
SPEC_LINE_RE = re.compile(r"^\*\*Spec:\*\*\s*(?:\[[^\]]+\]\(([^)]+)\)|`?([^\s`]+))")
ORIGIN_RE = re.compile(r'\(from\s+((?:"[^"]*"|[^")])*)\)')
# The words of an entry that a contradiction concerns, when it does not concern the whole entry.
PART = r'\s*\("(?:(?!"\)).)*"\)'
PART_RE = re.compile(rf"(\**(?:{STORY}|{ID})\**)({PART})$")
KIND_PART_RE = re.compile(r'\((entity|edge case),\s*(".*")\)$')
# The entries that a dependent line names: "depends on FR-012, User Story 3; ...".
DEPENDS_RE = re.compile(rf"\bdepends on ((?:{STORY}|{ID})(?:(?:,| and|, and) (?:{STORY}|{ID}))*)")
PART_ENDING_RE = re.compile(r"part of the entry, edit by hand\W*$")
# A side of a contradiction: a quoted ref, a story, a bare ref, or any text up to a separator.
SIDES_RE = re.compile(rf"""^\s*[-*]\s+(\**(?:{STORY}|{ID})\**{PART}|.+?)\s+vs\.?\s+
    (`[^`]*`|\**(?:{STORY}|{ID})\**{PART}|\**{STORY}|\**{ID}\b|\S+\s*(?:->|\u2192)\s*(?:"[^"]*"|{STORY}|\S+)|.+?(?=\s+[-\u2013\u2014]\s|[:;]\s|$))""", re.X)
# Scaffolding of the feature templates that a project document must not inherit.
SCAFFOLDING = (
    (re.compile(r"\*\((?:mandatory|optional|include if)[^)]*\)\*"), "a template annotation"),
    (re.compile(r"\[(?:Brief Title|FEATURE NAME|FEATURE|Entity \d|DATE)\]"), "a template placeholder"),
    (re.compile(r"ACTION REQUIRED"), "a template instruction"),
    (re.compile(r"^\*\*Feature Branch\*\*:"), "a per-feature header line"),
    (re.compile(r"^#{2,4}\s+(?:Clarifications|Constitution Check)\b"), "a per-feature section"),
    (re.compile(r"\*\*Bugfix\*\*:"), "a bugfix annotation"),
)

CONTRADICTIONS = "Unresolved Contradictions"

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
            if marker and marker.group(1).startswith(fence) and line.strip() == marker.group(1):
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


def split_ref(text):
    """Split "path -> item". The arrow may have been rewritten by a tool."""
    path, *item = ARROW_RE.split(re.sub(r"\s+", " ", text).strip(), maxsplit=1)
    return path.strip("` "), item[0].strip() if item else None


def split_sources(text):
    """Split at semicolons that are outside quotes."""
    return [split_ref(part) for part in re.findall(r'(?:"[^"]*"|[^";])+', text)]


def parse_refs(lines):
    """Yield the refs of numbered lines. A ref may wrap, and may hold several sources."""
    text, starts = "", []
    for number, line in lines:
        starts.append((len(text), number))
        text += line + "\n"
    for match in REF_RE.finditer(text):
        number = next(n for start, n in reversed(starts) if start <= match.start())
        for path, item in split_sources(match.group(1)):
            if re.search(r"\w", path):
                yield Ref(path, item, number, f"[Source: {path} -> {item}]" if item else f"[Source: {path}]")


def without_refs(lines):
    """Return the numbered lines with every ref removed, also a wrapped one."""
    lines = list(lines)
    text = "\n".join(line for _, line in lines)
    text = REF_RE.sub(lambda match: "\n" * match.group(0).count("\n"), text)
    return [(number, line) for (number, _), line in zip(lines, text.split("\n"))]


def lists_numbered_items(headings):
    path = " / ".join(headings.values())
    return bool(NUMBERED_RE.search(path)) and not ENTITY_RE.search(path)


def outside_list(lines):
    """Drop the lines of the contradictions list: they name entries, they are not entries."""
    inside = False
    for number, line in lines:
        heading = HEADING_RE.match(line)
        if heading and len(heading.group(1)) <= 2:
            inside = heading.group(2) == CONTRADICTIONS
        if not inside:
            yield number, line


def parse_entries(text):
    """Return the entries of a spec: numbered bullets, and stories as whole blocks."""
    entries, current, story, depth, headings = [], None, None, 0, {}
    for number, line in outside_list(visible_lines(text)):
        heading = HEADING_RE.match(line)
        bullet = DEFINITION_RE.match(line)
        if heading:
            current, level = None, len(heading.group(1))
            headings = {k: v for k, v in headings.items() if k < level}
            headings[level] = heading.group(2)
            name = STORY_RE.match(line)
            if name:
                current = story = Entry(name.group(1), number, [], [])
                entries.append(story)
                depth = level
            elif level <= depth:
                story = None
        elif bullet and ("-" in bullet.group(1) or lists_numbered_items(headings)):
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


def canonical(name):
    """"US3" in a ref is the short form of "User Story 3"."""
    return re.sub(r"^US(\d+)$", r"User Story \1", name)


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
        """Return the text of a memory file, with every feature path written with "/"."""
        path = self.memory / name
        if not path.is_file():
            return None
        text = path.read_text(encoding="utf-8")
        for number, line in visible_lines(text):
            for match in FEATURE_PATH_RE.findall(line):
                if "\\" in match:
                    self.add("warning", "backslash-path", name, number, f"{match} is written with a backslash")
        return FEATURE_PATH_RE.sub(lambda match: match.group(0).replace("\\", "/"), text)

    def inside(self, path):
        """Return the normalized path relative to the root, or None when it leads outside."""
        path = os.path.normpath(path)
        return None if os.path.isabs(path) or path.split(os.sep)[0] == ".." else Path(path).as_posix()

    def feature(self, line):
        """Return the spec.md path that a changelog **Spec:** line names, or None."""
        match = SPEC_LINE_RE.match(line)
        if not match:
            return None
        href, bare = match.groups()
        path = self.inside(os.path.join(".specify/memory", href.split("#")[0]) if href else bare)
        return path if path is None or path.endswith(".md") else f"{path}/spec.md"

    def source(self, path):
        """Return (plain text, defined ids) of a source file, or None."""
        if path not in self.sources:
            file = self.root / path
            value = None
            if file.is_file():
                text = file.read_text(encoding="utf-8")
                decisions = filter(None, (DECISION_RE.match(line) for _, line in visible_lines(text)))
                value = plain(text), {entry.id for entry in parse_entries(text)} | {m[1] for m in decisions}
            self.sources[path] = value
        return self.sources[path]

    def run(self):
        spec, plan, log = (self.read(n) for n in ("spec.md", "plan.md", "changelog.md"))
        if spec is None and plan is None and log is None:
            raise FileNotFoundError(f"no memory files in {self.memory}")
        entries = parse_entries(spec or "")
        live = {entry.id: plain(" ".join(line for _, line in entry.text)) for entry in entries}
        retired = self.check_changelog(log, live, spec is not None) if log is not None else {}
        if spec is not None:
            self.check_spec(spec, entries, retired)
            self.check_list("spec.md", spec, live, True)
        if log is not None:
            self.check_list("changelog.md", log, live, spec is not None)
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
        for number, line in without_refs(outside_list(visible_lines(text))):
            if line.strip().startswith(">"):
                continue  # a revision note may name a retired ID
            for name in sorted(set(ID_RE.findall(line)) & set(retired)):
                if name not in seen:
                    self.add("warning", "dangling-id", "spec.md", number, f"refers to the retired {name}")

    def check_scaffolding(self, file, text):
        for number, line in visible_lines(text):
            for pattern, label in SCAFFOLDING:
                if pattern.search(line):
                    self.add("warning", "scaffolding", file, number, f"carries {label}: {line.strip()[:70]}")

    def check_refs(self, file, text):
        lines = list(visible_lines(text))
        # A note records what was true on its date, and no later run may change it.
        notes = {number for number, line in lines if line.startswith("> **Revision**")}
        for ref in parse_refs(lines):
            self.check_ref(file, ref, "warning" if ref.line in notes else "error")

    def check_ref(self, file, ref, level="error"):
        if "/" not in ref.path or " " in ref.path:
            self.add("warning", "legacy-ref", file, ref.line, f"{ref.text} names no path")
            return
        target = self.root / ref.path
        if self.inside(ref.path) is None:
            self.add("error", "missing-source", file, ref.line, f"{ref.path} is outside the project")
            return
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
            names = ID_RE.findall(ref.item)
            if not names:
                self.add("warning", "missing-item", file, ref.line, f"{ref.text} names neither an ID nor a quoted phrase")
            for name in names:
                # Tasks ("T008") and research decisions ("R1") are cited by labels that
                # are not memory IDs, so a label without a hyphen only has to occur there.
                label = "-" not in name and re.search(rf"\b{name.lower()}\b", text)
                if name not in ids and canonical(name) not in ids and not label:
                    self.add(level, "missing-item", file, ref.line, f"{ref.path} does not define {name}")

    # --- changelog.md ------------------------------------------------------

    def check_changelog(self, text, live, has_spec):
        retired, features = {}, {}
        lines = list(visible_lines(text))
        replacements = []
        for number, line in lines:
            if "<pending>" in line:
                self.add("error", "pending", "changelog.md", number, "a <pending> marker was left behind")
            spec_line = SPEC_LINE_RE.match(line)
            if spec_line:
                href = spec_line.group(1)
                if href and not (self.memory / href.split("#")[0]).is_file():
                    self.add("error", "broken-link", "changelog.md", number, f"{href} does not exist")
                feature = self.feature(line) or line
                if feature in features:
                    self.add("error", "duplicate-feature", "changelog.md", number,
                             f"{feature} already has an entry (line {features[feature]})")
                features.setdefault(feature, number)
            if "RETIRED:" in line and not line.lstrip().startswith(">"):
                self.check_retired(number, line, retired, replacements)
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
        if replaced and re.search(r"\w", replaced.group(1)):
            replacements.extend((number, i) for i in ID_RE.findall(replaced.group(1)))
        elif not re.search(r"no replacement|replacement withheld", before_reason):
            self.add("error", "bad-retired-line", "changelog.md", number, "does not say what replaced the entry")
        if not reason:
            self.add("error", "bad-retired-line", "changelog.md", number, "gives no Reason")

    # --- the contradictions list: in spec.md, or in changelog.md before 1.5.0 ---

    def check_list(self, file, text, live, has_spec):
        section = None
        for number, line in visible_lines(text):
            heading = HEADING_RE.match(line)
            if heading and len(heading.group(1)) <= 2:
                if section == CONTRADICTIONS:
                    self.add("error", "contradictions-not-last", file, number,
                             f"a section follows ## {CONTRADICTIONS}")
                section = heading.group(2)
                if section == CONTRADICTIONS and file == "changelog.md":
                    self.add("warning", "old-contradictions-list", file, number,
                             "since 1.5.0 this list is in spec.md; the next full run moves it")
            elif section == CONTRADICTIONS and re.match(r"^\s*[-*]\s", line):
                self.check_contradiction(file, number, line, live, has_spec)

    def check_contradiction(self, file, number, line, live, has_spec):
        sides = SIDES_RE.match(line)
        if sides:
            # "FR-006 (main)" and "**FR-006**" name the same entry as "FR-006".
            whole = [re.sub(r"\s*\((?:entity, )?main\)$", "", side.strip("*`,.:; ")) for side in sides.groups()]
            pair, quoted, has_part = [], [], False
            for side in whole:
                part, kind = PART_RE.match(side), KIND_PART_RE.search(side)
                # The words of an entity or an edge case are not compared: only entries with an ID are in live.
                name = part.group(1).strip("*") if part else KIND_PART_RE.sub(r"(\1)", side)
                pair.append(name)
                has_part = has_part or bool(part)
                quoted += [kind.group(2).strip('"')] if kind and not part else []
                passages = re.split(r'"\s*(?:[;,]|and)\s*"', part.group(2).strip()[2:-2]) if part else []
                quoted += passages
                for words in passages:
                    if has_spec and name in live and plain(words).strip(".,;\u2026 ") not in live[name]:
                        self.add("warning", "bad-contradiction-line", file, number,
                                 f"{name} does not contain the quoted words, so the line may be resolved")
                if has_spec and re.fullmatch(rf"{STORY}|{ID}", name) and name not in live:
                    self.add("error", "resolved-contradiction", file, number,
                             f"{name} is no longer in spec.md, so the line must be deleted")
            # Two scenarios of one story can contradict each other: then only the words differ.
            first = self.pairs.setdefault(frozenset(pair if pair[0] != pair[1] else whole), (file, number))
            if first != (file, number):
                self.add("error", "duplicate-contradiction", file, number,
                         f"the pair is already listed in {first[0]} on line {first[1]}")
            if PART_ENDING_RE.search(line) and not any(quoted) or "" in quoted:
                self.add("warning", "bad-contradiction-line", file, number,
                         "is about a part of an entry but does not quote the words")
            elif has_part and not PART_ENDING_RE.search(line):
                self.add("warning", "bad-contradiction-line", file, number,
                         "quotes a part of an entry but does not end in 'part of the entry, edit by hand'")
        basis = DEPENDS_RE.search(line)
        for name in ID_RE.findall(basis.group(1)) if basis and has_spec else []:
            if name not in live:
                self.add("warning", "bad-contradiction-line", file, number,
                         f"depends on {name}, which is not in spec.md")
        if "Raised by" not in line:
            self.add("warning", "bad-contradiction-line", file, number, "does not say who raised it")

    # --- nothing lost ------------------------------------------------------

    def check_coverage(self, entries, log):
        """Every numbered item of an archived feature is cited in spec.md or retired."""
        cited = {(ref.path, canonical(name)) for entry in entries for ref in entry.refs if ref.item
                 for name in ID_RE.findall(ref.item)}
        legacy = {ref.path.rstrip("/") for entry in entries for ref in entry.refs if ref.item is None}
        for _, line in visible_lines(log):
            if "RETIRED:" not in line or line.lstrip().startswith(">"):
                continue
            old = re.match(rf"\s*\**({STORY}|{ID})\b", line.split("RETIRED:", 1)[1])
            for origin in ORIGIN_RE.findall(line):
                for path, item in split_sources(origin):
                    names = ID_RE.findall(item) if item else [old.group(1)] if old else []
                    path = path if path.endswith(".md") else f"{path.rstrip('/')}/spec.md"
                    cited.update((path, canonical(name)) for name in names)
        for number, line in visible_lines(log):
            link = SPEC_LINE_RE.match(line)
            path = self.feature(line) if link and link.group(1) else None
            if path is None or not self.source(path):
                continue
            if path in legacy or path.rsplit("/", 1)[0] in legacy:
                continue  # directory-level refs cannot show which items arrived
            missing = sorted(n for n in self.source(path)[1] if (path, canonical(n)) not in cited)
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
