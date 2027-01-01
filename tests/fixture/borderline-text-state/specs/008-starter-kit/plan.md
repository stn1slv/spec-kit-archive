# Implementation Plan: Starter Kit Export

**Branch**: `008-starter-kit` | **Date**: 2026-11-17 | **Spec**: specs/008-starter-kit/spec.md

**Input**: Feature specification from `/specs/008-starter-kit/spec.md`

## Summary

A background job builds a ZIP archive with a team's tasks and a generated agent instruction file.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI 0.115, SQLAlchemy 2.0, Celery 5.4
**Storage**: PostgreSQL 16
**Testing**: pytest
**Target Platform**: Linux server

## Constitution Check

No violations. FR-003 states the retention rule for export archives.

## Project Structure

### Source Code (repository root)

```text
src/
├── api/
│   └── exports.py         # export endpoint
└── workers/
    └── export_archive.py  # builds and expires archives
```

## Routing

- `POST /teams/{id}/exports`: request an export

## Testing Strategy

- Integration test for `POST /teams/{id}/exports`
