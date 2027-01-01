# Main Project Specification

> **Revision**: 2026-09-20 — Archived feature `011-zametki` (Заметки) with `--spec-only`; first population of this document.

## User Scenarios & Testing

### User Story 1 - Создание заметки (Priority: P1)

Сотрудник создает заметку с заголовком и текстом и видит ее в своем списке.

**Why this priority**: Без создания заметок остальные функции не нужны.

**Independent Test**: Создать заметку и проверить, что она появилась в списке.

**Acceptance Scenarios**:

1. **Given** пустой список заметок, **When** сотрудник сохраняет новую заметку, **Then** она появляется в списке первой.

[Source: specs/011-zametki/spec.md -> User Story 1]

## Requirements

### Functional Requirements

- **FR-001**: Сотрудник ДОЛЖЕН иметь возможность создать заметку с заголовком и текстом. [Source: specs/011-zametki/spec.md -> FR-001]
- **FR-002**: Система ДОЛЖНА автоматически удалять заметки, которые находятся в корзине дольше 30 дней. [Source: specs/011-zametki/spec.md -> FR-002]
- **FR-003**: Система ДОЛЖНА отправлять автору уведомление, когда кто-то комментирует его заметку. [Source: specs/011-zametki/spec.md -> FR-003]
- **FR-004**: Поиск ДОЛЖЕН находить заметки по заголовку и по тексту. [Source: specs/011-zametki/spec.md -> FR-004]

## Success Criteria

### Measurable Outcomes

- **SC-001**: Результаты поиска появляются быстрее чем за 1 секунду в 95% случаев. [Source: specs/011-zametki/spec.md -> SC-001]

## Assumptions

- **AS-001**: Сотрудники входят в систему с корпоративной учетной записью. [Source: specs/011-zametki/spec.md -> "Сотрудники входят в систему с корпоративной учетной записью"]
