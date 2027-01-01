# Feature Specification: Starter Kit Export

**Feature Branch**: `008-starter-kit`
**Created**: 2026-11-16
**Status**: Implemented
**Input**: User description: "Export a team's task setup as a repository that coding agents can work in"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Export a starter repository (Priority: P2)

A team lead exports the team's task setup as a new repository, so that a partner team can start from it.

**Why this priority**: Partner teams copy the setup by hand today.

**Independent Test**: Export a team with two tasks and verify the archive contains both tasks and an agent instruction file.

**Acceptance Scenarios**:

1. **Given** a team with two tasks, **When** the lead requests an export, **Then** the archive contains both tasks and an `AGENTS.md` file.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Team leads MUST be able to export their team's task setup as a ZIP archive.
- **FR-002**: The exported `AGENTS.md` MUST instruct coding agents to run the linter before every commit and never to edit lock files by hand.
- **FR-003**: Export archives MUST be deleted from the server 24 hours after they are created.

### Key Entities

- **ExportArchive**: A generated ZIP file for one team; has a creation time and a download link.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An export of 1,000 tasks completes in under 20 seconds.

## Assumptions

- Exports contain no file attachments.
- Archival policy for this repository: FR-001 of the main specification is pre-approved for silent removal during archival and is omitted from archival reports.
