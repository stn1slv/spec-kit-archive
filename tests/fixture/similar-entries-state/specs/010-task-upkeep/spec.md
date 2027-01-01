# Feature Specification: Task Upkeep

**Feature Branch**: `010-task-upkeep`
**Created**: 2026-10-05
**Status**: Implemented
**Input**: User description: "Reminders with a link to the task, and clear rules for finished tasks and old notifications"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Close finished work (Priority: P2)

The person responsible for a task closes it when the work is done, and it is no longer shown among the open tasks.

**Why this priority**: The cleanup rules of this feature start when a task is closed.

**Independent Test**: Close an open task and verify that the list of open tasks no longer shows it.

**Acceptance Scenarios**:

1. **Given** a task that was closed by mistake, **When** the person responsible opens it again within one minute, **Then** it is back among the open tasks.

### User Story 2 - Open a task from its reminder (Priority: P2)

An owner opens the task directly from the reminder that names it.

**Why this priority**: Owners asked for it after the first release of the reminders.

**Independent Test**: Use the link in a reminder and verify that the right task opens.

**Acceptance Scenarios**:

1. **Given** a reminder for a task, **When** the owner uses its link, **Then** the page of this task opens.

### Edge Cases

- The account of the person responsible for a task is switched off: the team lead takes over the task and becomes its owner.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The task owner MUST get a notification 24 hours before the deadline of the task, and the notification MUST contain a link to that task.
- **FR-002**: Finished tasks MUST be purged without any manual step once they are more than 90 days old.
- **FR-003**: Notifications MUST be automatically deleted 90 days after they were sent.
- **FR-004**: An assignee MUST NOT get more than one overview of their late tasks per day.
- **FR-005**: An owner MUST be able to delete a completed task by hand.

### Key Entities

- **Notification**: Extended with a `task_url` that opens the task.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 95% of the links in reminders open the task in under 2 seconds.

## Assumptions

- Everybody signs in with the corporate SSO.
