# Implementation Plan: Legal Hold

**Branch**: `013-legal-hold` | **Date**: 2026-10-13 | **Spec**: specs/013-legal-hold/spec.md

**Input**: Feature specification from `/specs/013-legal-hold/spec.md`

## Summary

A legal hold on single tasks. The cleanup job skips tasks under a hold.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI 0.115, SQLAlchemy 2.0, Celery 5.4
**Storage**: PostgreSQL 16
**Testing**: pytest
**Target Platform**: Linux server

## Constitution Check

No violations. FR-002 records the change of the 90-day retention rule, and the entity Legal Hold states its own retention rule.

## Testing Strategy

- Unit tests for the cleanup job with and without a hold
