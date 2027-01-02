# Main Implementation Plan

> **Revision**: 2026-08-10 — Archived feature `001-task-manager` (Task Manager); first population of this document.
> **Revision**: 2026-08-10 — Archived feature `002-notifications` (Deadline Notifications); added background worker, notification jobs, retention job, and related dependencies, routing, and configuration.
> **Revision**: 2026-10-02 — Archived feature `specs/003-reporting` (Team Reporting); added the `reports/` package, read replica, APScheduler, weekly report route, replica configuration, and reporting tests.
> **Revision**: 2026-10-02 — Open conflict in Constraints: "single region" (specs/001-task-manager) or "multi-region" (specs/003-reporting). Nothing was decided; both values are named in the field's marker.
> **Revision**: 2026-10-02 — Re-archived feature `specs/003-reporting`; resolved the open conflict in Constraints by user decision: "multi-region" [Source: specs/003-reporting/plan.md -> "Constraints"] was dropped and replaced by "single region" [Source: specs/001-task-manager/plan.md -> "Constraints"]. The read-replica constraint from `specs/003-reporting` stays, so its ref stays on the field.
> **Revision**: 2026-11-02 — Re-archived feature `specs/001-task-manager`; Constraints: "single region" [Source: specs/001-task-manager/plan.md -> "Constraints"] dropped, replaced by "one data center on our own premises" [Source: specs/001-task-manager/plan.md -> "Constraints"]. Reason: the plan of the feature changed.

## Summary

A small-team task manager: create tasks, assign a single owner, track deadlines and completion. Backend REST API with a server-rendered frontend. [Source: specs/001-task-manager/plan.md -> "A small-team task manager"] Scheduled notification jobs run on top of it: 24-hour deadline reminders and a daily overdue summary delivered by email, plus a background worker and a retention job that deletes completed tasks older than 90 days. [Source: specs/002-notifications/plan.md -> "Scheduled notification jobs"] Weekly per-team reports and per-task overdue reminders are computed from nightly aggregates on a read replica, so reporting load never touches the primary database. [Source: specs/003-reporting/plan.md -> "Weekly per-team reports"]

## Technical Context

**Language/Version**: Python 3.12 [Source: specs/001-task-manager/plan.md -> "Language/Version"] [Source: specs/003-reporting/plan.md -> "Language/Version"]

**Primary Dependencies**: FastAPI 0.115, SQLAlchemy 2.0, Jinja2 3.1, Celery 5.4, Redis 7.4, APScheduler 4.0 [Source: specs/001-task-manager/plan.md -> "Primary Dependencies"] [Source: specs/002-notifications/plan.md -> "Primary Dependencies"] [Source: specs/003-reporting/plan.md -> "Primary Dependencies"]

**Storage**: PostgreSQL 16 (primary), PostgreSQL read replica (reporting), Redis (broker only) [Source: specs/001-task-manager/plan.md -> "Storage"] [Source: specs/002-notifications/plan.md -> "Storage"] [Source: specs/003-reporting/plan.md -> "Storage"]

**Testing**: pytest [Source: specs/001-task-manager/plan.md -> "Testing"] [Source: specs/003-reporting/plan.md -> "Testing"]

**Target Platform**: Linux server [Source: specs/001-task-manager/plan.md -> "Target Platform"] [Source: specs/003-reporting/plan.md -> "Target Platform"]

**Project Type**: web-service with background worker [Source: specs/001-task-manager/plan.md -> "Project Type"] [Source: specs/002-notifications/plan.md -> "Project Type"] [Source: specs/003-reporting/plan.md -> "Project Type"]

**Performance Goals**: task list page under 1 second at p95; reminders delivered within 5 minutes of schedule; weekly report generated in under 30 seconds per team [Source: specs/001-task-manager/plan.md -> "Performance Goals"] [Source: specs/002-notifications/plan.md -> "Performance Goals"] [Source: specs/003-reporting/plan.md -> "Performance Goals"]

**Constraints**: one data center on our own premises, no offline mode; notifications by email only, no push or SMS; reporting queries run only against a read replica, never the primary [Source: specs/001-task-manager/plan.md -> "Constraints"] [Source: specs/002-notifications/plan.md -> "Constraints"] [Source: specs/003-reporting/plan.md -> "Constraints"]

**Scale/Scope**: up to 50 users per team, 10k tasks per team, up to 10k notifications per team per month, up to 200 reports per week [Source: specs/001-task-manager/plan.md -> "Scale/Scope"] [Source: specs/002-notifications/plan.md -> "Scale/Scope"] [Source: specs/003-reporting/plan.md -> "Scale/Scope"]

## Project Structure

```text
src/
├── api/
│   ├── tasks.py        # task CRUD endpoints
│   └── users.py        # user lookup endpoints
├── models/
│   ├── task.py
│   └── user.py
├── services/
│   ├── task_service.py # assignment, completion, overdue flagging
│   └── notification_service.py
├── workers/
│   ├── reminders.py    # 24h deadline reminder job
│   ├── summaries.py    # daily overdue summary job
│   └── retention.py    # 90-day completed-task cleanup
├── reports/
│   ├── aggregates.py   # nightly precomputed per-team aggregates
│   ├── weekly.py       # weekly report generation
│   └── reminders.py    # per-task overdue reminder job
└── web/
    └── templates/      # Jinja2 pages
```

**Structure Decision**: Single web-service project. API and server-rendered pages live in one deployable unit. [Source: specs/001-task-manager/plan.md -> "Structure Decision"] Background jobs live in a `workers/` package inside the same single deployable; the Celery worker runs as a second process. [Source: specs/002-notifications/plan.md -> "Structure Decision"] Reporting lives in a `reports/` package inside the same deployable; its jobs run on the existing worker. [Source: specs/003-reporting/plan.md -> "Structure Decision"]

## Routing

- `GET /tasks` — paginated task list (25 per page) [Source: specs/001-task-manager/plan.md -> "GET /tasks"]
- `POST /tasks` — create task [Source: specs/001-task-manager/plan.md -> "POST /tasks"]
- `POST /tasks/{id}/complete` — mark completed [Source: specs/001-task-manager/plan.md -> "POST /tasks/{id}/complete"]
- `GET /users/{id}/tasks` — owner's task list [Source: specs/001-task-manager/plan.md -> "GET /users/{id}/tasks"]
- `GET /notifications` — a user's recent notifications [Source: specs/002-notifications/plan.md -> "GET /notifications"]
- `GET /reports/weekly` — latest weekly report for the caller's team [Source: specs/003-reporting/plan.md -> "GET /reports/weekly"]

## Configuration

- `DATABASE_URL` — PostgreSQL connection string [Source: specs/001-task-manager/plan.md -> "DATABASE_URL"]
- `SSO_ISSUER_URL` — company single sign-on issuer [Source: specs/001-task-manager/plan.md -> "SSO_ISSUER_URL"]
- `REDIS_URL` — Celery broker connection string [Source: specs/002-notifications/plan.md -> "REDIS_URL"]
- `SMTP_URL` — outgoing email server [Source: specs/002-notifications/plan.md -> "SMTP_URL"]
- `REPORTS_REPLICA_URL` — read replica connection string [Source: specs/003-reporting/plan.md -> "REPORTS_REPLICA_URL"]

## Testing Strategy

- Unit tests for `task_service` (assignment, completion, overdue rules) [Source: specs/001-task-manager/plan.md -> "Unit tests for task_service"]
- API tests for all four routes with an ephemeral PostgreSQL container [Source: specs/001-task-manager/plan.md -> "API tests for all four routes"]
- Unit tests for reminder scheduling and summary grouping [Source: specs/002-notifications/plan.md -> "Unit tests for reminder scheduling"]
- Worker integration test with a fake SMTP server [Source: specs/002-notifications/plan.md -> "Worker integration test"]
- Unit tests for aggregate math and report rendering [Source: specs/003-reporting/plan.md -> "Unit tests for aggregate math"]
- Integration test for `GET /reports/weekly` against seeded aggregates [Source: specs/003-reporting/plan.md -> "Integration test for GET /reports/weekly"]
