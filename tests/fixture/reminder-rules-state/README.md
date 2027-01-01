# Reminder-rules overlay

Exercises entries that depend on a replaced one, and IDs inside a copied scenario, on top of `../archived-state/`.

`specs/006-reminder-rules` replaces the daily summary and the delivered flag of `Notification`:

| Existing entry | Correct handling |
|---|---|
| `FR-008`, `User Story 5` | Replaced |
| `FR-010` "sent at 08:00", `SC-005` | Depend on `FR-008`, removed with it |
| `Notification`, "delivered flag" | This statement is replaced, the other fields stay |
| `SC-006` "flag set within 1 minute" | Depends on the removed statement of an entity that stays. Removed with the statement |

A scenario of `User Story 1` names `FR-002`. In the main spec that number is the single-owner rule.

To use: copy a clean `project/`, apply `../archived-state/`, copy these files over it, and archive `specs/006-reminder-rules`.
