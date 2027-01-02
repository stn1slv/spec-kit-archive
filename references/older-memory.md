# Memory Written by Older Versions

These are rules of the archive command, and they bind like the rules in its main file. Step numbers (2.0, 5.2) mean the steps of the main file. **Read this file to its end before Step 2.** Then use the sections whose old form this project has.

**Refs, paths, Recent Changes bullets and changelog headings are upgraded only when this run touches their entry for another reason.** An entry that this run does not touch keeps them as they are. Assumptions without an ID and the old contradictions list are different: they are brought up to date on every run that has the files in scope, also when nothing else in them changes.

## Paths With `\` (all steps)

Versions before 1.5.0 could write `specs\007-invoice\spec.md` into main memory on Windows. Read `\` as `/` wherever the command compares a path in main memory with `FEATURE_ID` or with a source ref: refs, `RETIRED:` lines, changelog entries, and agent file bullets. When this run changes the text or the refs of such an entry, write its paths with `/`. Do not change an entry only for this reason, and leave old `RETIRED:` lines as they are.

## Directory-Level Source Refs (Edit Rules)

An old ref names a feature directory with no artifact and no item after it: `[Source: specs/003-reporting]`, `[Source: specs/20260814-101500-export]`, `[Source: specs/billing/006-invoice-settings]`. Recognize it by this **shape**, not by a three-digit prefix.

When you touch an entry with such a ref, upgrade the ref with the ladder of the Edit Rules: the originating item's ID, else its heading or opening phrase in quotes, citing the artifact where you found it. When the item cannot be identified in any artifact that you may open, **keep the directory-level ref unchanged** and name it under `## Outstanding Items`. Never upgrade it to a file-level form that names an artifact the item was not found in. Do not modify old refs on entries this run does not touch.

**What you may open for this.** Solely to identify the item that an old ref points at, you may open the **corresponding artifacts** of the feature it names: `spec.md` for an entry in the main spec, also `data-model.md` for an entity, and `plan.md` for an entry in the main plan. You may copy that item's ID, or its heading or opening phrase, into the ref itself. Take nothing else from those files, and never anything into the entry's own text. The same permission covers the refs of old plan blocks (below).

## Old `RETIRED:` Lines (2.0, 5.1.1)

Two older forms of the `from` part also make an incoming item a candidate in 2.0:

- **File-only ref**, written before 1.4.0 (`from specs/001-task-manager/spec.md`): this feature's artifact, with the retired ID equal to the item's feature-local ID.
- **Directory-level ref** (`from specs/001-task-manager`): treated like a file-only ref for any artifact of that directory.

Confirm the candidate by its content, as 2.0 says.

Versions before 1.5.0 removed an entry also when its replacement was withheld, and closed the line as `→ replacement withheld (unresolved constitution conflict)`. Never write this closure in a new line, and leave an old one as it stands, because the block is append-only. A run that archives the withheld item later records it in its **own** changelog entry and says there which retirement it completes (`completes the withheld replacement for FR-005`).

When this run retires an entry that carries a directory-level ref, copy that path into the `from` part of the new line (`from specs/003-reporting`), so that a later run can match it.

## Revision Notes in Another Place (Edit Rules)

Where `spec.md` or `plan.md` carries revision notes in some other place, such as a `## Revision History` section or comment lines at the end, leave them exactly where they are. Start the block directly under the title anyway, and name the split under `## Outstanding Items`, so that a reader looks in both places. Notes that stand directly under the title in an older wording are no split: add the new note below them. Do not rewrite old notes into the new form.

A memory file that opens with one feature's metadata, or that holds an archived `## Clarifications` section, keeps them. The seed rules of 0.4 are for new files only.

## Assumptions Without an ID (5.1 step 8)

On every run with `spec.md` in scope, also when it adds no assumption, first number those that have **no ID at all**, in their current order, above the highest `AS` ID found in **either** the section or the changelog's retired list. Never renumber an assumption that already carries an ID. New assumptions continue above the highest `AS` ID after this. Numbering adds a label and changes nothing else. It is **not** "touching" the entry, so it never by itself triggers an upgrade of its ref.

## The Contradictions List in `changelog.md` (2.4, Step 3, 5.1.2, 5.4)

Versions before 1.5.0 kept the `## Unresolved Contradictions` section at the end of `.specify/memory/changelog.md`.

- **In 2.4**, read it there too, and re-raise its pairs like those of `spec.md`. A pair listed in both files counts once.
- **When both files are in scope, move it** in 5.1.2: copy each line whose pair is still open to `spec.md` with its text unchanged, also an older ending such as `user declined removal`, apply the rules of 5.1.2 to it there, and delete the section, and nothing else, from `changelog.md` in 5.4. Do this also when the current feature contradicts nothing. Say in the Revision note of `spec.md` that the list moved here, or that its pairs are resolved.
- **When `changelog.md` is out of scope**, leave the old list alone, do not add a pair to `spec.md` that the old list already holds, and say under `## Outstanding Items` that a full-scope run will move it.
- **When `spec.md` is out of scope**, leave the old list as it is.

## Recent Changes Bullets Without `specs/` (5.3)

Versions before 1.3.0 wrote the agent file's Recent Changes bullet as a bare final segment (`- 001-task-manager: ...`). Treat a bullet naming this feature's **final segment** as its existing entry, and when you touch it, **rewrite it in place to the `FEATURE_ID` form**. Do not add a second bullet. Match the bare form only when the final segment is unambiguous across the features already named in that file. When two scopes share a basename, leave the ambiguous old bullet alone, add the `FEATURE_ID` entry, and name the collision under `## Outstanding Items`.

## Old Changelog Entries (5.4)

When you update a changelog entry an older version wrote, bring **that entry's own** heading and `**Spec:**` line to the current format, with the word `archived` and the file link. Never reorder old entries.

## Blocks for Single Features in `plan.md` (2.2, 5.2)

An older version could fill `plan.md` with per-feature blocks such as `## 003 Workstreams` or `### 001 Routing`. Do **not** reorganize them: fold this run's content into the shared sections, creating them if the file has none, leave the old blocks as they are, and note the mixed layout in the report.

**Which values to compose.** A reader takes a shared Technical Context field for the whole current state. So whenever this run writes such a field, whether it creates the field or an earlier run did, check the old blocks for the same field and compose **all** their values with this run's value, with one source ref per contributing feature.

- **Technical Context fields only, judged by structure.** This covers the **labelled fields** of a block's Technical Context, a `**Field name**: value` line that appears once (`**Language/Version**`, `**Primary Dependencies**`, `**Storage**`, `**Constraints**`, `**Scale/Scope**`, `**Project Type**`, `**Performance Goals**`), whether the value is one phrase or several items in one line. Everything else in an old block, such as the bullets of `### 001 Routing`, the tree of `### 001 Structure` or a table of test cases, **stays where it is**. So does a labelled field **outside** Technical Context, such as a `**Structure Decision**:` line; when its shared counterpart reads as incomplete without it, name that under `## Outstanding Items`.
- **How the values combine** is the rule of 5.2. Only a direct disagreement about the same thing is a conflict, and only for **that item**: the rest of the field still composes.
- **A settled value is not composed again.** When an earlier run's revision note in `plan.md` records a value as the **losing side of a resolved conflict**, leave that value alone. Read **all** the revision notes of the file. Apply this **per item, not per line**: in `**Constraints**: single region, no offline mode` only the item named in the note is settled, and the rest still composes.

**Conflicts must be found in 2.2**, because Step 3 runs before the writing. For each shared field that this feature states a value for, compare also this feature's value with each old block's value, and each old block's value with the shared field and with the other old blocks' values. **A field this feature says nothing about is not compared and not asked about**, because this run does not write it. When the old values of such a field disagree with the shared field or with each other, name that **stranded** disagreement under `## Outstanding Items` with the recommendation to archive a feature that touches the field, or to reconcile the block by hand.

**When a conflict stays open** (5.2) and the field is new, the value of the old block is the one that the field keeps, beside the marker.

**Which ref the old block's value gets.** Take the block's own ref as the starting point and apply the ladder for directory-level refs (above): identify the field in the originating feature's `plan.md` if you can, otherwise keep the directory-level form. When the old line carries **no ref at all**, compose the value, attach no ref for that contributor, and say so in the report. Never invent a ref. The old block's own ref is left exactly as it is.

**The old blocks are never modified**: do not move, delete or strike a line in them.

- When the values **compose**, the value now appears twice, in the shared field and in the old block.
- When they **conflict**, the conflict rule of 5.2 applies in full, with the question when it is consequential and with the revision note. Write only the value that won into the shared field, and **do not carry the losing value or its ref into it**. When an earlier run already wrote the losing value into the shared field, drop it there, and drop its ref only when nothing else of that feature survives in the field.

Name every field written this way under `## Outstanding Items`, and say for each old line whether it is now a **duplicate** (composed) or a **superseded statement that still carries its own ref** (conflict). Recommend pruning it by hand. The second kind matters more, because the shared field contradicts it.

**An archived `## Constitution Check`.** If an older version put this section into the main plan, leave it alone, and name it once under `## Outstanding Items` when a supersession of this run has made it stale.

## What the Report Must Say (Step 6)

- Under `## Sources`: the files of other features that you opened to identify an old ref, and that nothing but ref text was taken from them.
- Under `## Outstanding Items`: each directory-level ref that was left unchanged because its item could not be identified, the mixed layout of `plan.md` with the fields named above, an old contradictions list that stays in `changelog.md` because of the scope, and the split of revision notes.
