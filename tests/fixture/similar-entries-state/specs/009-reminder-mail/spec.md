# Feature Specification: Reminder Mail

**Feature Branch**: `009-reminder-mail`
**Created**: 2026-09-01
**Status**: Completed
**Input**: User description: "Make reminder mails easy to recognize"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Recognize a reminder in the inbox (Priority: P3)

An owner sees in the subject line of a reminder mail which task it is about.

**Why this priority**: It saves one click, but the reminder works without it.

**Independent Test**: Send a reminder and read its subject line.

**Acceptance Scenarios**:

1. **Given** a reminder mail in the inbox, **When** the owner looks at the list of mails, **Then** the subject line shows the title of the task.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST remind the owner of a task by mail one day before its deadline.
- **FR-002**: A reminder mail MUST show the title of the task in its subject line.
