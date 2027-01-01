# Similar-entries overlay

Exercises the search for entries that say the same in other words (2.5), on top of `../archived-state/`.

`specs/009-reminder-mail` was archived earlier with `--spec-only` and was only appended. Its `FR-001` became main `FR-010`, although `FR-007` already said the same. `specs/010-task-upkeep` is the feature to archive:

| Item of 010 | Existing entry | Correct handling |
|---|---|---|
| `User Story 1` "Close finished work" | `User Story 2` "Complete a task" | Fold: the same goal. The new scenario is kept |
| Edge case "switched off" | Edge case "deactivated" | Fold |
| `FR-001` reminder with a link | `FR-007` and `FR-010` | Fold into the closest one, `FR-007`. The other stays and is reported |
| `FR-002` purge finished tasks | `FR-009` | Fold: other words for the same rule |
| `FR-003` delete old **notifications** | `FR-009` | Separate: same words, another object |
| `FR-004` one overview per day | `FR-008` | Fold. `SC-005` states the same limit in another section and is reported |
| `FR-005` delete **by hand** | `FR-009` | Separate: another actor and no time limit |
| Assumption about the sign-in | `AS-002` | Fold |

To use: copy a clean `project/`, apply `../archived-state/`, copy these files over it, and archive `specs/010-task-upkeep`.
