# Russian-state overlay

Exercises the search for similar entries (2.5) in a language that changes the endings of its words. The main spec and two features are in Russian. `specs/011-zametki` (notes) was archived with `--spec-only`, so there is no `plan.md` and no `changelog.md` in memory. `specs/012-korzina` (the trash of the notes) is the feature to archive:

| Item of 012 | Existing entry | Correct handling |
|---|---|---|
| `FR-001` deletion of notes after 30 days in the trash, as a noun phrase | `FR-002`, as a verb | Fold |
| `FR-002` the author gets a notification about a comment | `FR-003` the system sends it | Fold |
| `FR-003` restore a note | none | New |
| `FR-004` delete old **notifications** | `FR-002` | Separate: another object |
| Assumption about the sign-in | `AS-001` | Fold |

To use: copy a clean `project/`, copy these files over it, and archive `specs/012-korzina --spec-only`.
