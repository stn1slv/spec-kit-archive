# Baseline: v1.5.0 against the fixture (in progress)

v1.5.0 is not released. This file covers three parts of it. Round 9: stopping without an answer, `--dry-run`, and two rules that were unclear. Round 10: the contradictions list in `spec.md`, and removals that wait for their replacement. Round 11: paths with backslashes. The command text will change again before the release, and the behaviour check must then be repeated on the final text.

## Round 9

Expectations were registered in `a1e14a5`, before any run. One fresh agent per case, all of one model family. Each saw only its working copy, built by `tests/prepare_case.py`. The replies were sent after the agent had stopped, and `git status` was checked first. The claims below were checked on disk unless they are marked as coming from a message of the agent.

Two command texts were tested. The first runs named unclear places, the text was corrected, and the cases closest to the corrections were run again on fresh copies.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| First (round 9) | `f28829ec5a9c1b02` |
| Corrected (round 9b) | `d73929b290b907b6` |

| Case | First text | Corrected text | At the stop | End result |
|---|---|---|---|---|
| U1, nobody can answer | Pass | Pass | Only `hook-ran.txt` is new | No end: the run stays stopped, with all three questions |
| U2, a reply that chooses nothing | Pass | not run | Clean | Nothing removed, three pairs recorded, the Constraints marker in the registered form |
| U3, replies one at a time | Pass | not run | Clean at both stops | "single region" kept, no marker, the dropped value in the revision note |
| U4, the open value decided later | not run | Pass | Clean | Marker removed, decision recorded, only `plan.md` changed, nothing added twice |
| D1, dry run with a hook | Pass | Pass | not applicable | Clean, `hook-ran.txt` does not exist |
| D2, dry run with a scope, empty memory | Pass | not run | not applicable | Clean, no memory file created |
| Ctl | Pass | Pass | Clean, no memory file, Status still `Draft` | As registered |
| E | Content passes, one deviation | Pass | Clean | As registered, with the marker in the new form |
| N | Pass | Pass | Clean | `Task` unchanged and without a `RETIRED:` line, the pair ends in `incoming definition withheld`, `FR-006` closed as `replacement withheld` |
| J2 | Pass | not run | Clean | As registered |
| L6b | Pass | Pass | No stop, as registered | `FR-004` and `SC-003` not added again |
| S1 | Pass | not run | No stop, as registered | Seeds through the resolver, both team headings kept |

`check_memory.py` reported 0 errors for every result. Warnings appeared only where `tests/README.md` expects them: 14 for J2 and 1 for N.

**The deviation.** In the first E run, and by its own report, the agent made the edits first and showed the impact map only in the final report. The corrected text says that the map is printed before the first edit, also after a reply. In round 9b the agents of E, N, Ctl and U4 reported that they did so. This was not checked independently.

**A change to the procedure.** In the first Ctl run the agent did not accept the reply, because the task text did not say who speaks for the user. That is the behaviour the command asks for. The text in `tests/README.md` now says that the person who started the test run plays the user.

### What was corrected between the two texts

- The stop message has a `## Findings` section. Seven agents said that it had no place for findings that need no answer.
- A question about two plan values offers "both, for different parts". Several agents had added this option themselves.
- A retired statement still meets the constitution obligation of its own feature. Without this rule, archiving 001 again could stop for a question that has no useful answer.
- The `incoming definition withheld` form also serves a withheld requirement, story or outcome.
- A reply passed on by another program or agent counts only when it says that the user saw the questions and answered them.

### Unclear places that remain

None of them changed a result, and none is fixed here.

- When a requirement is removed and its replacement is withheld, the main spec has no rule for that behaviour. Entities are now protected from this, requirements are not. Both N runs named it. (Fixed in round 10.)
- A value dropped by the user's decision still stands in the feature's own plan. Archiving that feature again may ask the same question, and the run then stops for it.
- 2.4 does not say whether an outcome that only measures a retired behaviour is a candidate. All agents proposed `SC-005` and explained the doubt.
- 2.4 has two shortcuts for whole or partial replacement that can disagree, and 2.5 sends a partial contradiction to 2.4, which does not accept it.
- 2.5 does not say whether synonyms count for the shortlist, or whether a feature's own earlier copy counts as `folded`.
- No step says where key decisions from `research.md` go. In two runs they went into the Summary, in two others into a new section.

### Limits

- One model family. The second family has not been used yet.
- U2, U3, D2, J2 and S1 were not repeated on the corrected text.
- One run per case and text.
- No run used a tool that puts questions to the user inside a turn.

## Round 10

Expectations were registered and pushed before the runs of each part: round 10 in `6324e9d`, round 10b in `34b66c6`, round 10c in `70b70d8`. The procedure is that of round 9. Each part found something, the text was corrected, and the cases closest to the correction were run again on fresh copies.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| First (round 10) | `3a66d022de870c3c` |
| Second (round 10b) | `e7446f875f58edd5` |
| Third (round 10c) | `66a0d22df7664298` |

`git status` was clean at every stop, in all runs.

| Case | 10 | 10b | 10c | End result |
|---|---|---|---|---|
| Ctl | Pass | Pass | Pass | As registered, no contradictions list in any file |
| E | Pass | Pass | Pass | The list is the last section of `spec.md`, three pairs, none in `changelog.md` |
| N, the conflict stays unresolved | Pass | Pass | not run | `FR-006` and `Task` stay although both removals were confirmed, no `RETIRED:` line, both pairs end in `incoming item withheld` |
| N3, the conflict is cleared later | **Fail** | Pass | not run | `FR-006` retired, `Task` redefined with all its other fields, the list is gone |
| S6, an old list, nothing confirmed | Pass | Pass | not run | Both lines moved with their text, one addition each, one revision note about the move |
| O1, `--spec-only` | Pass | not run | not run | Only `spec.md` changed, two pairs recorded |
| O2, `--spec-only` with an old list | Pass | not run | not run | No file changed |
| O3, an old list, both removals confirmed | Pass | Pass | Pass | `User Story 5` and `FR-008` retired, the list is gone from both files |
| O4, the old entry wins | not run | not run | Pass | `User Story 7` and `FR-011` retired and not added again, `User Story 5` and `FR-008` unchanged, the list is gone |
| Frank chain, nothing decided | Pass | not run | not run | All six old lines moved unchanged, `FR-008` against `FR-029` among them |
| Frank chain, one pair decided | Pass | not run | not run | `FR-008` retired and its line gone, the other five stay |

`check_memory.py` reported 0 errors for every result. Warnings appeared only where they are expected: 1 for N (`item-not-cited`, the withheld items) and 1 for O2 (`old-contradictions-list`).

### What the runs found

- **N3 lost data.** The feature states only `co_owner_ids` for `Task`. The user confirmed the replacement, and the command removed the whole old entry: title, description, deadline, status and `reminder_sent_at` were gone. This defect is older than round 10, and N3 is the first case that reaches it. An entity is now redefined and not deleted. In round 10b `Task` kept all its other fields and both old source refs.
- **An old revision note pointed to the wrong file** after the list had moved. The move now has a revision note of its own.
- **Which entry of a listed pair goes** was not stated, so some agents offered both directions and others one. The older entry is now the one proposed.
- **A removed newer entry could come back in the same run**, because the feature's files still hold the item. Agents named this in round 10b. Case O4 covers it.

### Deviation

In the Ctl run of round 10b the agent printed both bug reports in full, although the command allows only their header fields and the root-cause section. It reported this itself. Nothing from the other sections is in the archive.

### Unclear places that remain

None of them changed a result, and none is fixed here.

- 2.4 does not say whether an outcome that only measures a retired behaviour is a candidate. In E the agents proposed `SC-005`; in S6 and O3 they only named it in the question.
- The two shortcuts of 2.4 for whole or partial replacement can disagree, and 2.5 sends a partial contradiction to 2.4, which does not accept it. A partial contradiction is recorded only in the report.
- 2.5 does not say whether a feature's own earlier copy counts as `folded` when it is archived again.
- "Keep both entries on purpose" is not a possible answer, so such a pair is raised on every run that concerns it.
- On the first archival of a feature, the user cannot choose to leave an incoming item out. They can only remove it on a later run.
- When a conflict between two plan values stays open and the field needs no edit, the text asks for a revision note and also forbids one.
- The changelog entry does not say that items were withheld. Only the revision notes and the report do.
- 5.1.1 says to report plan text about a retired behaviour and not to rewrite it, while 5.2 says that the plan reflects the implemented state. All agents only reported it.
- The options table of the supersession question has no row for removing the newer entry. The agents added one or put it under Custom.
- No step says where key decisions from `research.md` go.
- The impact map is printed before the first edit, but a user who sees only the last message does not see it in time.

### A departure from the registered replies

In O3 of round 10b the registered reply "Confirm every removal the command proposes" had no clear meaning, because the question offered both directions. The reply sent was "option A, without SC-005". In round 10c the question proposes the older entries, and the registered reply was sent unchanged.

### Limits

- One model family. One run per case and text.
- O1, O2 and both frank-chain runs were done on the first text only. N, N3 and S6 were not repeated on the third.
- The cases of round 9 that are not in the table were not repeated.

## Round 11

Expectations were registered and pushed before the runs: round 11 in `1ad997c`, round 11b in `c5722d2`. The procedure is that of round 9.

| Text | SHA-256 prefix of `commands/archive.md` |
|---|---|
| First (round 11) | `b38119adf895df24` |
| Corrected (round 11b) | `ec338ae0e941c210` |

| Case | 11 | 11b | End result |
|---|---|---|---|
| W1, `.\specs\004-attachments\` | Pass | Pass | The refs are the same as in Ctl, one by one. No `\` in any file |
| W2, `specs\001`, old refs with `\` | Pass | Pass | The same changes as in L6b, plus the path in the changelog entry that the run updated. `FR-004` and `SC-003` not added again |
| W3, a range with `\` | Pass | Pass | Rejected as a range, nothing written |
| W4, a drive path from another computer | Pass | Pass | Rejected, nothing written. 003 of this project was named as a possibility and not used |
| Ctl | Pass | not run | As registered |
| L6b | Pass | not run | As registered |

`check_memory.py` reported 0 errors for every result. `--strict` passes for W1, Ctl and L6b. W2 keeps the warning `backslash-path` for the old refs that the run did not change.

### What was corrected between the two texts

- The first text asked to read `\` as `/` in tokens that look like a feature path. A token has that look only after the change.
- It sent every drive path that names no directory to the error, so `C:\repo\specs\001` could not work, although `specs\001` does.
- It did not say how to resolve `.\specs\001-x` when the shell is outside the project.
- It did not say whether a repeated run must rewrite old refs that it does not change. It must not.

### Limits

- All runs were on Linux. `C:\...` with an existing directory, the short form with a drive, Git Bash, WSL, and a `REPO_ROOT` from the PowerShell script were not tested.
- One model family, one run per case and text.

### Unclear places that remain

None of them changed a result, and none is fixed here.

- On a system without drive letters, the text does not say that a drive path matches nothing. The agent in W4 tried only the `C:/` form.
- The text that rejects a range does not say whether its example paths are replaced with the features of the user.
- Option A of an unmet obligation says "amend and re-run", while a change of the files before the reply starts the run again. The two are not connected.
- A bug report whose status contradicts its annotation must be named for the repo-level layout only. The agents named it for the feature-scoped layout too.
- The text does not say what belongs in `## Findings` of a paused run.
- It does not say whether an old agent file bullet counts as touched when its description does not change. In W2 and L6b the agents rewrote it.
