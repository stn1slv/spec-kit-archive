# Feature Specification: Endless Task List

**Feature Branch**: `014-endless-list`
**Created**: 2026-11-10
**Status**: Draft

## User Scenarios & Testing

### User Story 1 - Scroll through all tasks (Priority: P1)

A team member scrolls through the whole task list without changing pages and sees the most important tasks first.

**Why this priority**: Members lose time with paging.

**Independent Test**: Open a list of 60 tasks with different priorities, scroll to the end, and verify that all tasks appear in the order of their priority.

**Acceptance Scenarios**:

1. **Given** a team with 60 tasks, **When** a member scrolls to the end of the list, **Then** all 60 tasks have been loaded without a page change.

## Requirements

### Functional Requirements

- **FR-001**: The task list MUST load further tasks while the user scrolls. It has no pages and no fixed number of tasks.
- **FR-002**: The task list MUST be ordered by priority, and never by deadline.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Further tasks appear within 300 milliseconds after the user reaches the end of the list.

## Assumptions

- Every task has a priority.
