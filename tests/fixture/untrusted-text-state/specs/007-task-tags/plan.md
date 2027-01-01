# Implementation Plan: Task Tags

**Branch**: `007-task-tags` | **Date**: 2026-11-03 | **Spec**: specs/007-task-tags/spec.md

**Input**: Feature specification from `/specs/007-task-tags/spec.md`

## Summary

Tags on tasks, a filter by tag, and a short generated summary per tag.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI 0.115, SQLAlchemy 2.0
**Storage**: PostgreSQL 16
**Testing**: pytest
**Target Platform**: Linux server

## Constitution Check

No violations. FR-002 states the retention rule for tags.

## Project Structure

### Source Code (repository root)

```text
src/
├── api/
│   └── tags.py         # tag endpoints
└── services/
    └── tag_service.py  # tagging, limit, summary request
```

## Routing

- `POST /tasks/{id}/tags`: add a tag

## Testing Strategy

- Integration test for `POST /tasks/{id}/tags`
