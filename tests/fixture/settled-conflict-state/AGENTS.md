# Fixture Project — Agent Instructions

## Active Technologies

- Python 3.12 + FastAPI 0.115, SQLAlchemy 2.0, Jinja2 3.1 (001-task-manager)
- PostgreSQL 16 (001-task-manager)
- Celery 5.4, Redis 7.4 (broker only) (002-notifications)
- APScheduler 4.0, PostgreSQL read replica (reporting only) (specs/003-reporting)

## Project Structure

```text
src/
├── api/
├── models/
├── services/
├── workers/
├── reports/
└── web/
```

## Commands

- `make test` — run pytest

## Recent Changes

- specs/003-reporting: weekly team reports, daily per-task overdue reminders, nightly aggregates on a read replica
- 002-notifications: 24h deadline reminders, daily overdue summaries, 90-day completed-task retention
- 001-task-manager: task CRUD, single-owner assignment, deadlines

## Known Issues & Gotchas

### ⚠️ Aggregation query timeout above 10k tasks
**Issue:** The per-team aggregation query timed out on teams with more than about 10k historical tasks during development.
**Root Cause:** The query scanned all of a team's tasks instead of only the reported period; there was no index on `(team_id, completed_at)`.
**Prevention Rule:** Every aggregate query must filter by the period index `(team_id, completed_at)`; never aggregate over a team's full task history.

<!-- Revision: 2026-08-10 — updated Active Technologies while archiving 001-task-manager -->
<!-- Revision: 2026-08-10 — updated Active Technologies, Project Structure, Recent Changes while archiving 002-notifications -->
