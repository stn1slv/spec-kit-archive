# Newer-dependents overlay

Exercises a listed pair whose newer entry loses, on top of `../declined-line-state/`.

`specs/003-reporting` and the main spec also contain an edge case and an outcome (`SC-007`) that describe only the per-task reminders of `FR-011`. When the user keeps `FR-008`, nothing supports these two entries any more. They must not turn into a reason to remove `FR-008` on the next run.

To use: copy a clean `project/`, apply `../declined-line-state/`, copy these files over it, and archive `specs/003-reporting`.
