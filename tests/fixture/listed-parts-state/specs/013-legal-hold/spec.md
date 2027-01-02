# Feature Specification: Legal Hold

**Feature Branch**: `013-legal-hold`
**Created**: 2026-10-12
**Status**: Completed

## User Scenarios & Testing

### User Story 1 - Put a task under a legal hold (Priority: P1)

A legal officer puts a task under a legal hold, so that it stays available for an investigation.

**Why this priority**: Without the hold, evidence can be lost.

**Independent Test**: Put a completed task under a hold, run the cleanup job, and verify that the task is still there.

**Acceptance Scenarios**:

1. **Given** a task that was completed 91 days ago and is under a legal hold, **When** the cleanup job runs, **Then** the task is not deleted.

## Requirements

### Functional Requirements

- **FR-001**: A legal officer MUST be able to put a task under a legal hold and to end the hold.
- **FR-002**: Completed tasks MUST be kept for 5 years and then deleted, and a task under a legal hold MUST NOT be deleted until the hold ends. This replaces the 90-day rule entirely: no task is deleted after 90 days any more.
- **FR-003**: The deadline notification of a task under a legal hold MUST be sent to the legal officer as well as to its owner.

### Key Entities

- **Legal Hold**: The marking of one task for an investigation, with a start time, an end time and the legal officer who set it. It is kept for 5 years after the hold ends and then deleted.

## Success Criteria

### Measurable Outcomes

- **SC-001**: No task under a legal hold is deleted by the cleanup job.

## Assumptions

- Each company has at least one legal officer.
