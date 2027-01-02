# Bug Reports and Bugfix Marks

These are rules of the archive command, and they bind like the rules in its main file. Step numbers (0.3, 5.3) mean the steps of the main file. **Read this file to its end before you open any report and before you extract an item from the feature's files.** If no report exists, the parts about the marks, the changelog line and the report of the run still apply.

## The Two Layouts

- **feature-scoped** — `FEATURE_DIR/bugs/BUG-###.md`, written by third-party bugfix extensions such as `spec-kit-bugfix`. Location is attribution: a report here belongs to this feature.
- **repo-level** — `REPO_ROOT/.specify/bugs/<slug>/` holding `assessment.md`, `fix.md` and `test.md`, written by the first-party `bug` extension. These are **not** feature-scoped, so they require attribution (below).

Both layouts can be present in one run. Every step treats the attributed reports as one combined set.

A report is **not a source of requirement text**. Never merge its amendments into main memory, and never let it alter the text of an item being archived: in test runs this produced requirements silently rewritten from bug files.

## Attribution of Repo-Level Reports

A report under `.specify/bugs/` belongs to this feature only when a `**Bugfix**:` annotation inside **this feature's own artifacts** names it, by slug or by ID. A report's slug is its directory name, so compare the annotations with the directory listing and open no file for this.

**Never attribute by anything else**: not by the slug resembling the feature's name, not by dates, not by which files a fix touched, and not by a report being the only one present. A report no annotation names is **not this feature's**: do not open it, do not classify it, do not name it or describe it. Record two counts, all slugs and attributed slugs.

Settle the attribution first, and then read the attributed reports.

## The Two Bounded Reads

Exactly **two bounded reads** are allowed, in either layout, and only for attributed reports. Use the exact headings and field names below. When a report does not carry the named heading, treat it as absent, and do not look for a similar one.

1. **Header fields** — only from the report's **header region**, meaning the lines before its first `##` heading.
   - *Feature-scoped*: the bug ID and title from the first line, plus Type, Severity and `**Status**` where that extension writes them.
   - *Repo-level*: `**Slug**`, `**Created**`, `**Source**`, `**Verdict**` and `**Severity**` from `assessment.md`. It has no Type and no Status; record them as absent. When `fix.md` exists, read **its header region too**, for one field: `**Status**: applied | partial | not-applied`.
   - The identifier of a repo-level report is its slug. Never synthesize a `BUG-###` number for it, in the changelog or anywhere else.
   - A field may be missing. Record it as absent, and never infer it.
2. **The root-cause section** — only for the agent file's Known Issues (5.3). It may not exist.
   - *Feature-scoped*: `## Root Cause Analysis`.
   - *Repo-level*: `## Root Cause Hypothesis`, **only from `assessment.md`**.

**Nothing else is ever read.** The body of `fix.md` is never read, because it describes a change in words that look like a requirement. `test.md` is never opened.

**Print only these two parts**, for example the lines before the first `##`, and then the lines from the root-cause heading to the next `##`. Do not open the whole file to pick them out.

## Classification

Classify each attributed report, and use this classification in every later step:

- **addressed** — the report's ID or slug appears in a `**Bugfix**:` annotation inside the feature artifacts, so the patch demonstrably happened.
- **unverified** — everything else, *regardless of what its Status claims*. A status is a claim, never a proof.

Every attributed repo-level report is therefore addressed. When its own `**Status**` says `not-applied` or `partial`, archive it as addressed on the annotation's authority and **name the discrepancy** under `## Outstanding Items`.

## Marks Inside the Feature Artifacts (Step 1)

A bugfix extension's patch step amends the feature's own files, normally `spec.md`, `plan.md` and `tasks.md`, and leaves marks:

- Text struck through with `~~...~~` counts as **superseded by a patch** only when a `**Bugfix**:` marker or a live replacement wording sits in or beside the same entry: then extract the replacement only, and never archive the struck text as current content. Struck text with neither marker nor replacement is carried as it stands, with its `~~`, and named under `## Outstanding Items`; do not drop it silently.
- `**Bugfix**: [DATE] — [BUG-NNN] ...` lines are patch metadata, not requirements: do not archive them as content; collect the bug identifiers they name for the changelog entry (5.4). An annotation may name a repo-level report by its **slug**; collect it exactly as written.
- A task annotated `(reopened — BUG-NNN)` is an incomplete task, even when its checkbox still shows `[x]`.

## Known Issues Entries (5.3)

Turn each root-cause section of an attributed report into an entry under `## Known Issues & Gotchas`, in the format that 5.3 gives. Derive a missing Prevention Rule from the root cause, and from no other part of the report. The title is the bug's identifier, its `BUG-###` ID or its slug, and a short title.

When the report is **unverified**, or its own status is `not-applied` or `partial`, or a task of the feature is still marked as reopened for this bug, end the title with `(fix not verified)`: `### ⚠️ BUG-002: Scan misses nested archives (fix not verified)`. Without it, a reader takes the rule for one that the code already follows. Take the words out when a later run finds that none of this holds any more, and add them to an older entry that lacks them. Ignore these words when you compare titles to find duplicates.

## Changelog Line (5.4)

`**Bugs addressed:**` lists the identifiers that the `**Bugfix**:` annotations name. The annotation is the proof, so the line is written also when a named bug has no report file. An unverified report never appears in it.

## What the Report Must Say (Step 6)

Under `## Sources`:

- Declare both reads when they happened, the header-field audit and any root-cause section taken for Known Issues, and name the layouts.
- When `.specify/bugs/` exists, state how many slugs it holds and how many an annotation attributed. Confirm that no `test.md` was opened and that nothing beyond the `**Status**` header field was taken from any `fix.md`.

Under `## Outstanding Items`:

- List each attributed report with its classification, its claimed Status and its layout. State plainly that every **unverified** report may not be reflected in the archived spec, whatever its Status claims, and that no requirement text was taken from the reports.
- When 0.6 found a bugfix extension installed and unverified reports exist, recommend running that extension's own fix and verification steps before archiving again. When reports exist but no bugfix extension is installed, note that they may be stale. When the installed state is "unknown", say so and make neither recommendation.
- State the two counts of `.specify/bugs/` here too, all slugs and attributed slugs. Do not name or describe the others.
- Name any struck-through text that was carried as it stands.
