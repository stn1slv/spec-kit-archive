# Baseline: v1.5.0 against the fixture (in progress)

v1.5.0 is not released. This file covers the first part of it: stopping without an answer, `--dry-run`, and two rules that were unclear. The command text will change again before the release, and the behaviour check must then be repeated on the final text.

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

- When a requirement is removed and its replacement is withheld, the main spec has no rule for that behaviour. Entities are now protected from this, requirements are not. Both N runs named it.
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
