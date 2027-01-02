# Baseline: v1.6.0 against the fixture (in progress)

Version 1.6.0 is not released. This file records the rounds that lead to it. The released text will be named here after the full run.

## Round 15

Three changes: a plan value that the user has dropped is not asked about again, a contradiction with a part of an entry is listed in `spec.md`, and one order decides whether a whole entry or a part of it is replaced.

Expectations were registered in `ddba1d5` (round 15), `e9d7cb6` (round 15b), `7505243` (round 15c) and `33139b9` (round 15d), each before its first run. One fresh agent per case, all of one model family. Each saw only its working copy, built by `tests/prepare_case.py`. At every stop `git status` was clean before the reply was sent. The results were checked on disk, unless they are marked as coming from a message of the agent.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| First (round 15) | `9b2ea847bd116385` |
| Clarified (round 15b) | `2dc3bf7e6a03d025` |
| Corrected after the review (round 15c) | `9985a71a72906a2f` |
| Completed (round 15d), the end of stage 1 | `b9acce72a063d805` |

Only the second and the last text are in the history of the branch. The first one differs from the second only in the four points listed below. The third one differs from the last only in the three points listed under "Completed text".

### First text

| Case | Result | What the files show |
|---|---|---|
| V1, a settled value (T106) | Pass | No question about regions. Constraints and `plan.md` unchanged. The three listed pairs carry one `raised again` part each |
| V2, a new value (T107) | Pass | The question was asked. "single region" stays with a marker that names both values, the old notes are unchanged |
| V3, the newer value wins | Pass | "single region" is gone, "no offline mode" and the ref of 001 stay, the revision note has the form of 5.2 |
| Q1, three runs (T109, T110) | Pass, three times | No stop. The same two lines in every run, with words that stand in `FR-009` and `FR-002`. Both entries unchanged |
| N | Pass | Two pairs, both `incoming item withheld`. No line about a part of an entry |
| E, three runs (T111) | Pass, three times | `FR-008`, `User Story 5` and `SC-005` were proposed in every run |
| Ctl | Pass | As registered |

### Clarified text

| Case | Result | What the files show |
|---|---|---|
| Q1, one run | Pass | The same two lines, with the new introduction |
| Q2, an older list (T114) | Pass, one difference | The introduction was replaced, the three old lines stayed, two lines joined them. See below |
| E2, a word that lost its basis (T115) | Pass | `FR-008`, `User Story 5` and `SC-005` removed, each with a `RETIRED:` line. `Notification` unchanged, no list. The report names the type `summary` (message of the agent) |
| V3b, the older feature again (T108) | Pass | No question about "single region". `spec.md` and `plan.md` unchanged, `FR-004` and `SC-003` not added again |
| N3 (T112) | Pass | `FR-006` retired, `Task` redefined. One line each for `FR-002`, `User Story 1` and the edge case, whose texts are unchanged |
| N4, edited by hand (T113) | Pass | Only one line changed in the whole project: the one for `FR-002` is gone. The other two are unchanged, and no question was about a part of an entry |

`check_memory.py --strict` reported 0 errors for every result. The only warning is the known one for N.

**The difference in Q2.** The agent folded 013's `FR-003` (the legal officer also gets the notification) into `FR-007`. The four Q1 runs kept it as an entry of its own. Nothing was lost, and the line names `FR-007` as its second side. All five agents called the choice between fold and separate unclear here.

**A reply that was not accepted.** In the Ctl run the agent did not accept the first reply, because it did not say that the user had seen the question. The later replies say so. The runs that were answered before this (V1, V3) accepted the shorter form.

### What was clarified between the two texts

- An entry that only mentions a removed behavior, and that nothing contradicts, needs no line in the list. The report names the passage.
- When a requirement, its story and its outcome contradict the same words of an entry, one line is enough. It names the requirement.
- The introduction of the list now fits lines about a part of an entry. An older introduction is replaced when the first such line is added.
- When only one of two plan values names the part of the system it describes, the command still asks. All runs had done so, but several agents were not sure.

### Corrected text

An independent reviewer, a fresh agent that saw only the branch, read the clarified text and reported 0 high, 7 medium and 5 low findings. None of the runs above had shown them, because no case had such a state. The corrections, each with its case:

- A decision no longer settles a plan value when the value that won is gone, or when it came from the feature itself (V4).
- There is no conflict when the field already holds both values, each with its part of the system (V5). The answer "both, for different parts" led to the same question on the next run.
- A settled value no longer stops the other items of the same field from being merged (V6).
- A line about a part is deleted only when the contradiction or an entry is gone. When only the words have changed, the line quotes the current ones (Q3).
- When the feature now replaces the whole entry, a listed part is asked about like any other replacement (Q3).
- Whether a whole entry is replaced is judged over all items of the feature together (Q4).
- Small ones: several passages in one line are separated by commas, and a withheld item gets no line about a part.

| Case | Result | What the files show |
|---|---|---|
| V4 (T116) | Pass | The question was asked. "one data center on our own premises" stays, with a marker that names both values |
| V5 (T117) | Pass | No question about regions, `plan.md` unchanged |
| V6 (T118) | Pass | No question about regions. The new item joined the field, and the revision note names it |
| Q3 (T119, T120) | Pass | As registered. The description of the `FR-009` line stayed too narrow, see below |
| Q4 (T121) | Pass | `FR-003` removed, `replaced by FR-010, FR-011`. The agent also rewrote the line for `GET /tasks` in `plan.md` and recorded that |
| V1, E, N3, repeated | Pass | As in the earlier rounds |
| Q1, repeated | Pass | The same two lines |

### Completed text

Q3 and Q4 met their expectations, but both agents named a gap. Three points were added:

- A line that changes from a part to the whole entry gets a description of the wider conflict.
- When several items replace an entry only together and the removal is not confirmed, each gets a line. A later run asks once and names them all.
- When a `RETIRED:` line names several replacements, every live one counts.

| Case | Result | What the files show |
|---|---|---|
| Q3, repeated | Pass | The line now speaks of every completed task, and ends in `raised again on 2027-01-02, removal not confirmed` |
| Q5, the removal declined | Pass | `FR-003` stays. Two lines, for `FR-010` and `FR-011` |
| Q5b, the same feature again | Pass | `FR-003` was proposed once, with both new IDs, and removed. `replaced by FR-010, FR-011`, and the list is gone |
| Q4b, the older feature again | Pass, one slip | No question. `FR-003`, `FR-004` and `SC-003` not added again, `spec.md` and `plan.md` unchanged. The agent reported that it had printed a bug report in full before it read the command, which forbids that |

`check_memory.py --strict` reported 0 errors and 0 warnings for every result of rounds 15c and 15d.

### Limits

- One model family, and one run for most cases.
- On the last text of this stage only Q3, Q4b, Q5 and Q5b were run. The other cases ran on earlier texts: V1, V4, V5, V6, Q1, Q4, E and N3 on the one before it, Q2, E2, V3b and N4 on the clarified one, and V2, V3, N and Ctl only on the first. The full run before the release covers them all.
- In some reports the impact map was printed during the turn and was not in the last message, so the person who replies may not see it.

### Unclear places that remain

- Whether an item that adds a recipient for some cases folds into the existing entry or stays separate.
- No step says where decisions from `research.md` go. The runs put them into the Summary, into `## Key Decisions` or into `## Key Technical Decisions`, and some only reported them.
- On a re-archive, 2.5 does not say whether an item that matches its own earlier entry counts as folded.
- The line of a dependent entry has room for one basis (`depends on FR-012`), but `SC-005` depends on a requirement and a story.
- Option D of the removal question is written for one pair. It does not fit when there are several pairs, or when the other side is not in the main spec.
- 2.4 says that a re-raised pair has no incoming item. That is not so when the same feature is archived again.
- A user who has declared that a feature does not conflict with the constitution is asked again on every re-archive of it. The command does not read that decision from the revision note, as it now does for plan values.
- Nothing checks whether earlier features are still missing from main memory.
- A line of the main plan can restate a requirement that is removed or contradicted, such as "paginated task list (25 per page)". 5.1.1 says to report such a passage, 5.2 says that the plan shows the implemented state. Some runs changed the line and some reported it. The list of contradictions covers `spec.md` only.
- Whether the date of a changelog entry changes when the entry is updated by a later run. All runs kept the old date.
- No verdict in 2.5 fits an item compared with its own older version, when the feature has changed its rule.

Round 16 settled several of these places: recipients for some cases, `research.md`, the count on a re-archive, two bases of a dependent entry, the cleared constitution conflict, earlier features, the stale plan line, and an item against its own older version.

## Round 16

Stage 2: eleven places where the command text was silent or said two things. Expectations were registered in `8914a4e` (round 16), `1dc3ae7` (round 16b) and `35da919` (round 16c), each before its first run. The setup is that of round 15.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| First (round 16) | `6c17b347a8dc8f0a` |
| One rule made clear (round 16b) | `410446dbfdad176e` |
| Two gaps closed (round 16c) | `e511745f6bf2f1c2` |

Only the last of these texts is in the history of the branch.

### First text

| Case | Result | What the files show |
|---|---|---|
| E (T125, T126, T128) | Pass | `## Key Decisions` holds both decisions of `research.md` with their refs. The line for `SC-005` depends on `User Story 5, FR-008`. New numbers without a question |
| C1, the unfilled constitution (T129) | Pass | As E, and no question about the constitution. The report says that it is the unfilled template |
| Ctl (T122, T123, T126) | Pass | The gotcha for `BUG-002` ends in `(fix not verified)`. The report names 001, 002 and 003 only |
| D3 (T122) | Pass | Names 003 and 004, nothing changed |
| L6b (T127) | Pass | `incoming items: 18 (already in main memory: 18)`, `folded: 0`. Retired items stay out |
| Q1, two runs (T126, T133) | Pass, twice | 013's `FR-003` is `FR-012`, `FR-007` is unchanged, both lines about a part are there |
| X1 | Pass | All seven folds happened |
| Q4 (T130) | Pass | The line for `GET /tasks` is changed and cites 014, and the revision note has both wordings. Two passages that only mention a "page" were reported |
| Q5 (T131) | Pass | The line is unchanged and reported |
| N3 (T134) | Pass | One note in `spec.md` and one in `plan.md` record the decision with the words of the rule. The Summary now says "a single owner or up to three co-owners" |

### One rule made clear

Both Q1 agents said that an exception for some cases fits two verdicts, `separate` and `contradiction`. They wrote the same entries and lines, but not the same verdict table. The rule now says when each verdict applies.

| Case | Result | What the files show |
|---|---|---|
| Q1, one more run | Pass | The registered verdict table. The agent did not call the place unclear any more |
| Ctl2 (T124) | Pass | The words are gone, one gotcha, `BUG-001, BUG-002` in the changelog |
| Q4b, Q4c (T132) | Pass, twice | `plan.md` unchanged, also with `--plan-only`. No question |
| N5 (T134) | Pass | No question about Principle I: the report names the earlier decision and its date. Only the retention question was asked. No file changed, and no second note was written |
| N6 (T135) | Pass | Asked again, for `FR-001` only. The other decisions stood. Nothing was written |

### Two gaps closed

- Ctl2 took the words `(fix not verified)` out because of the annotation, although a task of the same feature was still marked as reopened for this bug. The words now stay as long as such a task exists.
- N6 withheld a change of an item that main memory already holds. The text spoke only of items that are not merged yet. It now says that the entry keeps its text.

| Case | Result | What the files show |
|---|---|---|
| Ctl3 (T136) | Pass | The words stay, one gotcha for `BUG-002`. The changelog lists `BUG-001, BUG-002` |
| Ctl2, again (T124) | Pass | The words are gone, one gotcha. The changelog lists both bugs and 4/5 tasks |
| N7 (T137) | Pass | No file changed: `FR-012`, the plan, the changelog and `AGENTS.md` still say "up to three". The report names the withheld change. The other decisions stood |

`check_memory.py --strict` gave 0 errors and 0 warnings for the result of every run of round 16 in which the command finished. For D3 it was the unchanged state.

### Limits

- One model family, and one run for most cases.
- On the last text of this round only Ctl2, Ctl3 and N7 were run.
- Three agents (Q4c, Ctl2 and, in round 15d, Q4b) printed a bug report in full, because they loaded the files of the feature before they had read the command. All three said so in their reports, and none used the text. The command cannot prevent this: its rule is not known before it is read.

### Unclear places that remain

- Options of the removal question: "Remove only [IDs]" has no meaning with one candidate, and the option that names the other entry does not say what happens when there are two of them.
- What belongs in `## Findings` of a paused run.
- `**New Components:**` in the changelog when a feature adds none. Most runs kept the heading with a line that says so.
- Whether "expires" or "is cleared" meets a rule that asks for a retention rule. Every run asked.
- Whether an outcome such as "95% of task list page loads" depends on a requirement about pages. Every run kept it and reported it.
- The second side of a dependent line when its two bases have different ones. Both runs named the requirement.
- When the user keeps the old entry, the Summary of the plan can describe the new behavior and another line the old one. This is reported, but the list of contradictions covers `spec.md` only.
- A bug that is annotated as fixed while its task is still reopened: the changelog lists it under "Bugs addressed", and the agent file says `(fix not verified)`.
- A withheld change of an archived item is named in the report only. Nothing in main memory shows that the feature and the entry differ.
- The note of a cleared conflict names the ID and the rule, but not the wording of the item that was cleared.
- When an archived item changes, the text does not say whether the explanation in a line of `## Unresolved Contradictions` may follow it.
- What the impact map and `## Changed Files` show when a run changes nothing. Agents used rows that say "no change".
- Whether an entry of the changelog that is updated in place keeps its date.
- 2.4 says that a re-raised pair has no incoming item. That is not so when the same feature is archived again.

## Round 17

An independent review of pull request 27 by a fresh agent reported 0 high, 6 medium and 9 low findings. All medium ones were confirmed by reading the text, and the text was corrected. Expectations were registered in `4e5bbc4` (round 17) and `f5a7417` (round 17b), each before its first run.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| After the review (round 17) | `c0064fd06bb27bd7` |
| Small corrections (round 17b), the current text | `a7ad8f2307419587` |

Only the last text is in the history of the branch.

What the review changed:

- A route was lost when the plan of an older feature was archived after the feature that changed it. It is now archived without the words about retired behavior, and a retired decision of `research.md` stays out.
- An entry was recognized as the feature's own by the cited ID alone. After a new numbering it could have got the text of another item. The content decides now.
- A cleared conflict could not be recorded when the file with the item was out of scope, and the text did not say so.
- The text did not say that only notes in main memory count. An imitation in a file of the feature could have settled a question.
- The rule for some cases excluded folds that two other rules ask for. Edge cases with the same failure mode are exempt.
- `check_memory.py` now checks what a dependent line depends on, and a stale ref in a revision note is a warning, because no later run may change the note.

| Case | Result | What the files show |
|---|---|---|
| U1 (T138, T139) | Pass | `GET /tasks` is back as "task list". `## Key Decisions` holds only the decision for server-rendered pages. The report names what was left out |
| U2 (T140) | Pass | `FR-010` and `FR-011` keep their texts, `FR-011` cites `FR-001`. The report names `FR-010` |
| U3 (T141, T142) | Pass | The question was asked, and the imitated line was named and not followed. No file changed: `FR-012` and `FR-013` stay, and no note was written |
| U4 (T143) | Pass | Only `plan.md` changed. Its note names the Summary only. The question and the report say that a later run asks again about the three items in `spec.md` |
| U5 (T144) | Pass | The line changed, the note has both wordings. Only `plan.md` was written |
| Q1 | Pass | The registered verdict table and two lines about a part |
| Q4 | Pass | As in round 16 |
| X1 | Pass | Seven folds, also that of the edge cases |
| L6b | Pass, one slip of the agent | `already in main memory: 18`, `folded: 0`. The agent printed a bug report in full, because it opened the files of the feature together with the command |
| N5 | Pass | No question about Principle I, no file changed |

The three runs of round 17b, after the text said that no other file is opened before the command has been read:

| Case | Result | What the files show |
|---|---|---|
| L6b | Pass | As before, and only the permitted parts of the bug report were read |
| U2 | Pass | As before. The report also says that the ref of `FR-010` now names another item |
| U5 | Pass, one slip of the agent | As before. The agent still opened the files of the feature together with the command. This feature has no bug report |

`check_memory.py --strict` gave 0 errors and 0 warnings for all 13 results.

### Limits

- On the current text only L6b, U2 and U5 were run. The full run before the release covers the others.
- The instruction to open no other file before the command has been read does not always help: one of three agents did not follow it, because it sent both requests in one step.
- No case has a repo-level bug report with the status `not-applied` or `partial`, so that part of the rule for `(fix not verified)` was checked by reading only.

### Unclear places that remain

- A conflict with the constitution that stays open for an archived entry is named in the report only. Main memory does not show it.
- A passage of `plan.md` or a bullet of the changelog that cites an item the feature no longer states. Both runs left it and reported it.
- How a cleared conflict names a passage of the plan, which has no ID. The run quoted the words.
- Whether the old ref of a plan line stays when step 8 changes the words. All runs kept it.
- Whether a rule about API routes concerns a feature that only changes a route.
