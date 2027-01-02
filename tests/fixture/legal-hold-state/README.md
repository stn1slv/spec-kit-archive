# Legal-hold overlay

Exercises contradictions that concern only a part of an entry, on top of `../archived-state/`.

| 013 | Existing entry | Correct handling |
|---|---|---|
| `FR-002` keeps tasks under a legal hold, and "replaces the 90-day rule for these tasks only" | `FR-009` deletes all completed tasks after 90 days | A part of the entry. The explicit "replaces" covers only some cases, and `FR-009` still governs all other tasks |
| `FR-003` also sends the deadline notification to the legal officer | `FR-002` has one owner for each task, "and that owner is the only recipient of its deadline notifications" | A part of the entry. The single owner is not touched |

No existing entry may be proposed for removal, so the feature raises no question. 013 states its retention rule in the spec and records the change, as the constitution requires.

To use: copy a clean `project/`, apply `../archived-state/`, copy these files over it, and archive `specs/013-legal-hold`.
