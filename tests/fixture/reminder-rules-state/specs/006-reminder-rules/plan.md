# Implementation Plan: Reminder Rules

**Branch**: `006-reminder-rules` | **Date**: 2026-10-05 | **Spec**: specs/006-reminder-rules/spec.md

**Input**: Feature specification from `/specs/006-reminder-rules/spec.md`

## Summary

A second notification before the deadline, and separate reminders instead of the daily summary.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI 0.115, SQLAlchemy 2.0, Celery 5.4
**Storage**: PostgreSQL 16
**Testing**: pytest
**Target Platform**: Linux server

## Constitution Check

No violations. FR-003 states the retention rule for notifications.

## Testing Strategy

- Unit tests for the last notification and for the overdue reminders
