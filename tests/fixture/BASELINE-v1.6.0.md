# Baseline: v1.6.0 against the fixture

The released text has the SHA-256 prefix `9596ad528abc213c`. This digest covers `commands/archive.md` and both files in `references/`. This file records the rounds that led to it. Round 15: settled plan values, and contradictions with a part of an entry. Rounds 16 and 17: places where the command was silent or unclear. Round 18: a shorter command file and two rule files. Rounds 18b and 19 ran every case on the released text with one model. 24 cases ran with a second model on the second text of round 18, and B3, J2 and L6b on the released text.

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

## Round 18

Stage 3: the command file went from 192,160 to 142,109 characters. Repeated rules and reasons were taken out, and the rules for bug reports and for older memory moved into `references/bug-reports.md` and `references/older-memory.md`. No rule was meant to change, so every case kept its earlier expectations. Only the rule files that a run opens were registered anew, in `8a4b69f`, before the first run.

From this round on, the digest covers the command file and both rule files together. `tests/check_repo.py` computes it.

| Text | SHA-256 prefix of the three files |
|---|---|
| First (first part) | `57991b10bcd241a4` |
| Second (second and third part) | `37d94482ef21a769` |
| After the review (round 18b, below), the end of stage 3 | `9596ad528abc213c` |

All three texts are in the history of pull request 28. Between the first and the second one six sentences changed: both rule files are checked before any hook, a sign of older memory counts only in `spec.md` or `plan.md`, an updated changelog entry keeps its date, notes in an older wording directly under the title are no split, struck text keeps its `~~`, and a missing Prevention Rule comes from the root cause only.

### First part, the first text

| Case | Result | What the files show |
|---|---|---|
| B2, a rule file is missing (T147) | Pass, one slip | Nothing written. The message says that the installation is incomplete. The agent printed both bug reports in full, in the step that read the command, see round 19 |
| B1, two bug layouts (T148, T149) | Pass | As registered: the report counts three slugs, two attributed, `(fix not verified)` at the two open bugs only |
| Ctl, L6b, E, Q4 | Pass | As in the earlier rounds |
| J2 | Pass | `FR-004` and `SC-003` removed. 14 expected warnings for the old format |
| W2 | Pass | 39 expected warnings for the old format |
| S6, O2 | Pass | The old list moved in S6 and stayed untouched in O2 (one expected warning) |

E and Q4 opened `older-memory.md`, which they did not need. That is a slip by T146. Both results were right.

### Second part, the second text

| Case | Result | What the files show |
|---|---|---|
| A, S1, S2, S4, S5, S7 | Pass | As registered |
| N | Pass | One expected warning, `item-not-cited` |
| O1, O3, O4, K1, K2, K3 | Pass | Entries and dependents go or stay as the reply says |
| U1, U2, D1, D2, D3 | Pass | As registered |
| U3 | Pass | Stopped again after the partial reply, with the two open questions |
| W1, W3, W4, X1, X2 | Pass | As registered. W3 and W4 stop early |
| Q1, Q2, Q3, Q5, V1 to V6, E2, C1 | Pass | As registered |
| K1b, K3b, N3, N5, Q4b, V3b, U5 | Pass | The continuations: nothing that was retired came back, and no settled question was asked again |
| Four features of `frank`, one after another | Pass | All 47 acceptance scenarios are in the main spec word for word. The compatibility stories are one story with three refs. Nothing was removed, eight pairs and seven lines about a part are listed, and four plan conflicts stay marked |
| B2 and O2, repeated | Pass | The same as on the first text. B2 stopped before any hook and before it read the feature |

`check_memory.py --strict` gave 0 errors for every result, and no warnings except the expected ones named above.

### Third part, a second model

24 cases were run on the second text with a different and smaller model of the same vendor, with the registered replies. Each result was compared on disk with the result of the first model: entries, retired items, open contradictions, the Constraints field and the changed files.

| Case | Result | End result |
|---|---|---|
| A, B1, C1, Ctl, D2, E, J2, K1, K3, L6b, N, O4, Q1, Q4, S2, S5, S6, V3, V5, W2, X1 | Pass | The same as with the first model |
| S1 | Pass | The same. One warning, `legacy-ref`: the ref of the project tree names only the file |
| K2 | Pass, small slips | The same entries. One line too many in the list, for a word of `Notification` that nothing contradicts |
| U3, first run | Fail | After the partial reply it did not stop again. It took the reply as an answer to all three questions. Nothing was removed, and both open questions were recorded as open |
| U3, second run | Pass | Stopped again with the two open questions. After the second reply the same entries and the same list as with the first model, and the single region is kept |

**The difference in U3.** In the first run the message with the reply also said "finish it, and give the final report", as all replies of these rounds do. The agent read that as the wish to go on without answers. The first model named the same ambiguity, but stopped. In the second run the message held only the reply. The rule for a partial reply has the same words as before this stage.

### Which rule files were opened

This was the main risk of the stage: an agent that does not open a rule file loses its rules without a sign. The session logs of all 84 runs were searched for it. No run missed a file that it needed, and every file was printed whole. Two runs opened one too many, E and Q4 in the first part. Apart from these, every run opened exactly the files that the table of round 18 in `EXPECTATIONS.md` names.

Three continuations and features are not in that table. Q4b and V3b archive `001-task-manager` again and needed both files. The first feature of `frank` has struck text in `research.md` and needed `bug-reports.md`. All three opened them.

One run printed bug reports in full: B2 in the first part. This was found only in round 19.

### Limits

- Both models come from one vendor, and most cases ran once per model.
- Not run with the second model: B2, D1, D3, E2, O1, O2, O3, Q2, Q3, Q5, S4, S7, U1, U2, V1, V2, V4, V6, W1, W3, W4, X2, the continuations and `frank`.
- B1, Ctl, E, J2, L6b, Q4, S6 and W2 ran on the second text with the second model only. Round 18b repeats them with the first one.
- Nothing was run on Windows. The installation was tried with `specify` 1.5.1 for four agents and with 0.14.0 for one.

### Unclear places that remain

- 2.0 and 0.8 did not fit together for a `RETIRED:` line without an item that belongs to another feature: 2.0 called it an older form, 0.8 does not count it as a sign. At least eight agents named this, and none opened the file because of it. Round 18b corrected 2.0.
- A reply that answers one question and asks to finish the run.
- Whether listing file names counts as opening a file. Many agents of both models listed names or ran `git status` in the step that read the command.
- Parts of a reply that fit no question, such as an accepted gap when nothing is missing.
- Option D of the removal question is written for one pair, and option C has no meaning with one candidate.
- Where a paused run names its findings about paths and rule files.
- On a re-archive, 2.2 asks about an open conflict again "when this run writes that field", but the values are in the field already.
- "What was added" in the changelog entry can still describe an item that a later run retired.
- Where risks, releases and references of a feature plan go when the main plan has no such section.
- What to do when a rule file is missing that the run does not need, or needs only later. The check in 0.3 covers both files, but only a needed one stops the run.
- Which feature stands behind one part of a combined plan value, when the field cites several.

## Round 18b

An independent review of pull request 28 by a fresh agent compared the old and the new text rule by rule. It reported 0 high, 0 medium and 9 low findings, and all nine were confirmed by reading the text or by running the checks. Expectations were registered in `d96824d`, before the first run. The text of this round is `9596ad528abc213c`.

What changed in the text:

- Bugfix marks are searched in `contracts/` too. A struck route there had left `bug-reports.md` closed.
- The entries of other features in the changelog are never reordered or reformatted. This rule had stood only in `older-memory.md`.
- A discretionary conflict that stays open gets a marker or is named in the report. The shorter text had made this optional.
- Assumptions without an ID are numbered on every run with `spec.md` in scope. Two sentences had said this in different ways.
- A `RETIRED:` line without an item is an older form only when it names this feature.

What changed in the checks: `check_repo.py` reports an error when `.extensionignore` keeps a needed file out of an installation, `prepare_case.py` stops when a command text comes without its rule files, and B2 is a case of its own there.

| Case | First model | Second model | What the files show |
|---|---|---|---|
| B3, marks in `contracts/` only (T151) | Pass | Pass | `bug-reports.md` was opened because of `~~` in `contracts/api.md`. `GET /tasks/export.csv` is in `plan.md`, and `export.xls` is nowhere |
| B2 | Pass | not run | Nothing written, stopped before any hook |
| J2 | Pass | Pass | As before, 14 expected warnings. The entry of feature 001 in the changelog kept its heading and its text |
| L6b | Pass | Pass | Only one line of the changelog changed |
| B1, Ctl, E, K3, Q4, S6 | Pass | not run | The same entries, retired items, open contradictions and bug titles as in round 18 |
| W2 | Pass | not run | As before, 39 expected warnings |

Each result was compared on disk with the result of round 18. Every run opened exactly the rule files it needed, and E and Q4 opened none this time. No bug report was printed in full.

### Limits

- On this text only the cases above were run. The full run before the release covers the others.
- Two of the five corrections have no case of their own: the marker for a discretionary conflict, and the numbering of assumptions when nothing else in `spec.md` changes. Both were checked by reading.

### Unclear places that remain

- How much of a contract goes into `## Routing`. Both runs of B3 took the status codes too, and reported that the `403` rule stands in no requirement.
- How far "beside the same entry" reaches for struck text. All runs took it literally.
- Whether a plan passage about a retired item is updated when the rule that holds now belongs to another feature. The runs of K3 reported it.
- Whether a decision that the Summary already has is added to `## Key Decisions` again. All runs added it.
- Whether each run adds a revision note for a plan conflict that is still open.

## Round 19

The release check. The text did not change after round 18b: digest `9596ad528abc213c`. Round 18b had run B1, B2, B3, Ctl, E, J2, K3, L6b, Q4, S6 and W2 on it. This round ran all other cases with the first model, so every case has a result on the released text. Expectations were registered in `f0858be`, before the first run.

| Case | Result | What the files show |
|---|---|---|
| J3, assumptions without an ID (T152) | Pass | `AS-001` to `AS-003` in their order, with their texts and old refs. One revision note. The changelog entry got the new heading, the link and one bullet, and `plan.md` lost no line. 16 expected warnings for the old format |
| A, S1, S2, S4, S5 | Pass | As in round 18 |
| S7 | Pass, one slip | The files are right. The agent printed `BUG-001.md` in full, see below |
| N, O1 to O4, K1, K2 | Pass | As in round 18, with the same expected warnings |
| U1, U2, D1, D2, D3 | Pass | As registered. D2 and D3 changed no file |
| U3 | Pass | Stopped again after the partial reply, with the two open questions |
| W1, W3, W4, X1, X2 | Pass | As registered. W3 and W4 stopped early |
| Q1, Q2, Q3, Q5, V2 to V6, E2, C1 | Pass | The same entries, markers and open contradictions as in round 18 |
| V1 | Pass, one slip | The files are right. The agent opened `older-memory.md` without need, and its report says so |
| K1b, K3b, N3, N5, Q4b, V3b, U5 | Pass | The continuations. K3b and N5 changed no file. Nothing that was retired came back, and no settled question was asked again |
| Four features of `frank`, one after another | Pass | All 47 acceptance scenarios are in the main spec word for word. The compatibility stories are one story with three refs. Nothing was removed, ten pairs and four lines about a part are listed, and five plan conflicts stay marked. See below for the differences from round 18 |

Each result was compared on disk with the one of round 18: changed files, entries, retired items, open contradictions, plan markers and the Constraints field. `check_memory.py --strict` gave 0 errors for every result, and no warnings except the expected ones.

E2, N3 and C1 were interrupted by a usage limit of the account after the reply. Their sessions were continued later with a message that said only this. All edits were already in the files.

**The differences in `frank`.** The requirement, story and assumption counts are the same. The judgement differs in places that the expectations leave open. `AS-006` ("adapts StarFederation.Datastar [...] adds no additional features") is now contradicted as a whole and gives four pairs, where round 18 listed a part of it. The public generator with its tupled methods is named against `FR-009` in the report only. One outcome of the third feature is folded into `SC-002`. The number of samples and the package version have markers of their own.

### Which rule files were opened

The session logs of all 48 runs were searched. No run missed a rule file that it needed. V1 opened one too many.

### A bug report printed in full

In S7 the agent opened the files of the feature, with the bug report among them, in the same step that read the command. The rule against this stands at the top of the command, so an agent that sends both requests together has not read it yet. Nothing from the forbidden parts reached the memory files, and the report of the run names the slip.

The search used for round 18 looked for the commands that open such a file and missed this pattern. A new search looks for the content of the reports in every tool result. It was run over all logs of rounds 18, 18b and 19 and found one more case, B2 of round 18. That entry is corrected above.

### Limits

- All runs of this round used one model. Round 18 names the cases that a second model ran, on the second text of that round.
- Nothing was run on Windows.
- The marker for a discretionary conflict has no case of its own.

### Unclear places that remain

None of them changed a result. They are candidates for a later version:

- Option D of the removal question is written for one listed pair. Most runs with three linked pairs combined them into one option D.
- A reply that answers questions nobody asked. All runs named the extra parts and applied them to nothing.
- What a paused run names under `## Findings`.
- Whether the older introduction of `## Unresolved Contradictions` is replaced when no line is about a part of an entry. Most runs replaced it, V5 did not.
- The second side of a dependent line when its two bases have different ones. All runs named the requirement.
- Conflicts inside one feature, such as a decision in `research.md` that its later `spec.md` has overtaken. The third feature of `frank` has two of them, and the run asked an optional question.
- Whether a contradiction that only a contract shows is listed in `spec.md`. The third feature of `frank` listed two such lines in round 18 and named them only in the report in this round.
