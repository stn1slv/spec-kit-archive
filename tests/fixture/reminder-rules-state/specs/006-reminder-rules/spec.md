# Feature Specification: Reminder Rules

**Feature Branch**: `006-reminder-rules`
**Created**: 2026-10-05
**Status**: Implemented
**Input**: User description: "A last notification before the deadline, and one reminder per overdue task"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Be warned before a deadline (Priority: P1)

An owner hears about a deadline in time, and gets a last notification one hour before it.

**Why this priority**: Owners missed deadlines although they had got the first notification.

**Independent Test**: Create a task due in one hour and verify that the last notification arrives.

**Acceptance Scenarios**:

1. **Given** a task due in one hour, **When** the notification of FR-002 is sent, **Then** it names the task and the remaining time.
2. **Given** a task that was completed in the last hour, **When** the time for the last notification comes, **Then** nothing is sent.

### User Story 2 - One reminder per overdue task (Priority: P2)

An owner gets a separate daily reminder for each overdue task.

**Why this priority**: Tasks were overlooked in the long list of the summary.

**Independent Test**: Give an owner two overdue tasks and verify that two reminders arrive.

**Acceptance Scenarios**:

1. **Given** an owner with two overdue tasks, **When** the daily job runs, **Then** the owner gets two reminders, one for each task.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST send the owner one reminder per overdue task per day. This replaces the daily summary.
- **FR-002**: System MUST send the task owner a last notification 1 hour before the deadline of the task.
- **FR-003**: Sent notifications MUST be kept for 30 days and then deleted.

### Key Entities

- **Notification**: Has a `state` (queued, sent, failed). The state replaces the delivered flag, which is removed.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 99% of the last notifications arrive at least 50 minutes before the deadline.

## Assumptions

- The clock of the server is synchronized.
