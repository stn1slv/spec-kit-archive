# Baseline: v1.6.0 against the fixture (in progress)

Version 1.6.0 is not released. This file records the rounds that lead to it. The released text will be named here after the full run.

## Round 15

Three changes: a plan value that the user has dropped is not asked about again, a contradiction with a part of an entry is listed in `spec.md`, and one order decides whether a whole entry or a part of it is replaced.

Expectations were registered in `ddba1d5` (round 15) and `e9d7cb6` (round 15b), each before its first run. One fresh agent per case, all of one model family. Each saw only its working copy, built by `tests/prepare_case.py`. At every stop `git status` was clean before the reply was sent. The results were checked on disk, unless they are marked as coming from a message of the agent.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| First (round 15) | `9b2ea847bd116385` |
| Clarified (round 15b) | `2dc3bf7e6a03d025` |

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

### Limits

- One model family, and one run for most cases.
- V1, V2, V3, N, E and Ctl were not repeated on the clarified text. The full run before the release covers them.

### Unclear places that remain

- Whether an item that adds a recipient for some cases folds into the existing entry or stays separate.
- No step says where decisions from `research.md` go. The runs put them into the Summary, into `## Key Decisions` or into `## Key Technical Decisions`, and some only reported them.
- On a re-archive, 2.5 does not say whether an item that matches its own earlier entry counts as folded.
- The line of a dependent entry has room for one basis (`depends on FR-012`), but `SC-005` depends on a requirement and a story.
- Option D of the removal question is written for one pair. It does not fit when there are several pairs, or when the other side is not in the main spec.
- 2.4 says that a re-raised pair has no incoming item. That is not so when the same feature is archived again.
- A user who has declared that a feature does not conflict with the constitution is asked again on every re-archive of it. The command does not read that decision from the revision note, as it now does for plan values.
- Nothing checks whether earlier features are still missing from main memory.
