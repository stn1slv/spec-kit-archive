# Template resolver overlay

Exercises Step 0.4's seeding when the project customises its templates. Core commands read a template through `resolve-template`, which applies `.specify/templates/overrides/`, presets and extensions. The plain `project/` has no resolver, like spec-kit before 0.16.2, so it covers the fallback.

| File | Purpose |
|------|---------|
| `.specify/scripts/bash/{common,check-prerequisites,resolve-template}.sh` | Copied unchanged from spec-kit `571736d3` (after v1.5.1), MIT |
| `.specify/templates/overrides/spec-template.md` | The project template plus a `## Team Review Notes` section |
| `.specify/templates/overrides/plan-template.md` | The project template plus a `## Rollout Plan` section |

To use: copy a clean `project/`, copy these files over it, and archive `specs/001-task-manager`.

Neither extra section exists in `.specify/templates/spec-template.md` or `plan-template.md`, so a memory file without it proves the template was read from disk.
