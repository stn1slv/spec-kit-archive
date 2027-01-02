# Feature Specification: Task Export

**Feature Branch**: `015-task-export`
**Created**: 2026-11-16
**Status**: Draft

## User Scenarios & Testing

### User Story 1 - Export the tasks of a team (Priority: P2)

A team member downloads the tasks of the team as a file and opens it in a spreadsheet program.

**Why this priority**: Members copy tasks by hand today.

**Independent Test**: Export a team with 30 tasks and verify that the file has 30 rows.

**Acceptance Scenarios**:

1. **Given** a team with 30 tasks, **When** a member exports the tasks, **Then** the file holds one row for each task.

## Requirements

### Functional Requirements

- **FR-001**: A team member MUST be able to export all tasks of the team as one file.
- **FR-002**: The server MUST create the file for each request and MUST NOT keep a copy of it.

## Success Criteria

### Measurable Outcomes

- **SC-001**: An export of 1,000 tasks is complete within 5 seconds.
