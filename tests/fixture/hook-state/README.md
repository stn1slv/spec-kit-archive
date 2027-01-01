# Hook overlay

Adds one mandatory `before_archive` hook. Its command, `.specify/extensions/fixture-hook/commands/stamp.md`, writes `hook-ran.txt`, so a run that executed the hook can be told apart from a run that only named it.

To use: copy a clean `project/`, apply `../archived-state/`, and copy these files over it.
