# Changelog

> **Revision**: 2026-08-10 — Created with first archived feature `001-task-manager` (Task Manager).
> **Revision**: 2026-08-10 — Added entry for archived feature `002-notifications` (Deadline Notifications), retiring FR-004 and SC-003.

## Merged Features Log

### Legal Hold — archived 2026-11-02
**Branch:** `013-legal-hold`
**Spec:** [specs/013-legal-hold/spec.md](../../specs/013-legal-hold/spec.md)

**What was added:**
- A legal officer can put a task under a legal hold and end the hold (User Story 6)
- Completed tasks under a legal hold are not deleted until the hold ends; the 90-day rule stays for all other tasks
- The deadline notification of a task under a hold also goes to the legal officer
- Legal hold records are kept for 5 years after the hold ends

**New Components:**
- None named in the feature plan; the existing cleanup job now skips tasks under a hold

**Tasks Completed:** 3/3 tasks

### Deadline Notifications — archived 2026-08-10
**Branch:** `002-notifications`
**Spec:** [specs/002-notifications/spec.md](../../specs/002-notifications/spec.md)

**What was added:**
- 24-hour deadline reminder notifications to task owners (User Story 1)
- One daily summary per owner listing all overdue tasks (User Story 2)
- Automatic deletion of completed tasks older than 90 days
- `GET /notifications` endpoint for a user's recent notifications

**New Components:**
- `src/workers/` (reminders.py, summaries.py, retention.py)
- `src/services/notification_service.py`

**Superseded:**
- RETIRED: FR-004 (from specs/001-task-manager/spec.md) → replaced by FR-009. Reason: retention rule changed from keep-forever to automatic deletion of completed tasks after 90 days.
- RETIRED: SC-003 (from specs/001-task-manager/spec.md) → no replacement. Reason: measured the keep-forever retention rule that this feature retires outright.

**Tasks Completed:** 7/8 tasks

### Task Manager — archived 2026-08-10
**Branch:** `001-task-manager`
**Spec:** [specs/001-task-manager/spec.md](../../specs/001-task-manager/spec.md)

**What was added:**
- Create and assign a task with a title, deadline, and exactly one owner (User Story 1)
- Complete a task and move it out of the active list (User Story 2)
- Filter tasks by deadline to see tasks due this week (User Story 3)
- Paginated task list, overdue flagging, and owner-deactivation move to the team backlog

**New Components:**
- `src/api/` (tasks.py, users.py)
- `src/models/` (task.py, user.py)
- `src/services/task_service.py`
- `src/web/templates/`

**Tasks Completed:** 10/10 tasks
