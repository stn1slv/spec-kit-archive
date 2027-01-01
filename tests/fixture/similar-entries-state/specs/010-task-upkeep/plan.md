# Implementation Plan: Task Upkeep

**Branch**: `010-task-upkeep` | **Date**: 2026-10-05 | **Spec**: specs/010-task-upkeep/spec.md

**Input**: Feature specification from `/specs/010-task-upkeep/spec.md`

## Summary

Reminders get a link to their task, and the retention job also deletes old notifications.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI 0.115, SQLAlchemy 2.0, Celery 5.4
**Storage**: PostgreSQL 16
**Testing**: pytest
**Target Platform**: Linux server

## Constitution Check

No violations. FR-003 states the retention rule for notifications.

## Routing

- `DELETE /tasks/{id}`: delete a completed task

## Testing Strategy

- API test for `DELETE /tasks/{id}`
