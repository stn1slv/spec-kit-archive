# Preset overlay

Exercises Step 0.4's seeding where only the resolver can produce the template. The `team-review` preset **appends** a `## Data Protection Review` section to the spec template, so the finished text is in no file on disk. `../resolver-state/` uses a full override file, which an agent could also find without the resolver.

| File | Purpose |
|------|---------|
| `.specify/scripts/python/*.py` | Copied unchanged from spec-kit `571736d3` (after v1.5.1), MIT |
| `.specify/presets/team-review/` | The preset: one appended section with an instructional comment and one line of the team's own text |

To use: copy a clean `project/`, copy these files over it, replace `{SCRIPT}` with `python3 .specify/scripts/python/check_prerequisites.py --json --paths-only`, and archive `specs/001-task-manager`. The resolver needs PyYAML to read a preset.
