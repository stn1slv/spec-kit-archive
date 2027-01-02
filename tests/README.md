# Tests

The product is a prompt, so two different checks are needed.

| Check | Who runs it | What it shows |
|---|---|---|
| **Structure** | CI, on every pull request | IDs, links, source refs and `RETIRED:` lines are consistent. No LLM is used. |
| **Behaviour** | You, before a release that changes the rules or the size of `commands/archive.md` or `references/` | An agent that follows the command produces the expected memory. |

A passing structure check does not show that the prompt works. It cannot see a missed contradiction or a fold that lost a condition.

## Structure check

```bash
python3 tests/check_repo.py                      # versions, step numbers, size and rule files in this repository
python3 -m unittest discover -s tests            # the checks, the saved states, and every case can be built
python3 tests/check_memory.py PATH_TO_PROJECT    # the memory of any project
```

Only the Python standard library is needed, except that behaviour case `S4` needs PyYAML: its preset is read by the project's own resolver. `check_memory.py` reads files and writes nothing.

**Errors** are states that the command forbids. The exit code is 1.

| Code | Meaning |
|---|---|
| `duplicate-id`, `retired-id-reused`, `retired-twice` | An ID is defined twice, came back after its retirement, or was retired twice |
| `missing-source`, `missing-item` | A source ref names a file or an ID that does not exist |
| `broken-link`, `duplicate-feature` | A changelog link leads nowhere, or a feature has two entries |
| `pending`, `bad-retired-line`, `unknown-replacement` | A `RETIRED:` line is unfinished, or its replacement is neither live nor retired |
| `resolved-contradiction`, `duplicate-contradiction`, `contradictions-not-last` | The contradictions list holds a resolved pair, a pair twice, or is not the last section |

**Warnings** can be correct, so they fail only with `--strict`. Memory from older versions has `legacy-ref`, `no-source` and `scaffolding`. `old-contradictions-list` is the list that versions before 1.5.0 kept in `changelog.md`. `backslash-path` is a feature path written as `specs\001-x`, which versions before 1.5.0 could write on Windows. The others are `duplicate-ref`, `dangling-id`, `bad-contradiction-line`, `missing-item` for a quoted phrase, for a ref that names neither an ID nor a phrase, and for a ref in a revision note, which no later run may change, and `item-not-cited`.

`item-not-cited` deserves attention: a numbered item of an archived feature is neither cited in `spec.md` nor retired. The item was lost, was withheld because of a constitution conflict, or was added to the feature after archiving.

Each code has at least one test in `test_checks.py` that damages a valid memory and expects that code.

## Behaviour check

**When.** Before a release that changes the rules or the size of the command. `check_repo.py` prints a warning while no baseline records the current command text.

1. **Write the expectations first.** Add new cases to `fixture/EXPECTATIONS.md`, and commit and push them before any run.
2. **Choose the cases.** Take the cases that cover the change, and always `Ctl` and `E`. For a change of size or structure, take all of them. `python3 tests/prepare_case.py --list` shows what each one covers.
3. **Use two model families.** One family can share a blind spot with the author of the prompt. Both must run the same command text.
4. **Build a working copy** outside this repository: `python3 tests/prepare_case.py E /tmp/case-E`. It prints the arguments and the replies. `--command FILE` takes another command text, for a comparison with the previous release. Since 1.6.0 the command needs its rule files, so keep the folders `commands/` and `references/` of that release side by side.
5. **Run a fresh agent** for each case, with the text below and nothing else. It must not see this repository. Note whether it opened the rule files of `references/` that the case needs, and only those. When it stops with questions, check `git status` first: nothing may have changed. Then send the next printed reply in the same session. If it asks nothing, send nothing.
6. **Check the files, not the report.** Run `python3 tests/check_memory.py --strict /tmp/case-E`, then compare `git diff` with the expectations.
7. **Record the result** in `fixture/BASELINE-v<version>.md`: the first 16 characters of the SHA-256 of the command text with its rule files (`cat commands/archive.md references/*.md | sha256sum`), the model family of each run, the result of each case, and what was not tested.

If a case fails, change the command and run that case again. The old result does not count for the new text.

Some cases are a second run on the result of another one, for example `K1b` and `K1c` after `K1`, and `K3b` after `K3`. `prepare_case.py` does not build them. Copy the finished folder, commit everything in the copy, and start a fresh agent there with the same arguments. The reply is in `fixture/EXPECTATIONS.md`.

Five cases do not pass `--strict`, and that is correct. `J2` and `J3` keep the old refs and headers of their legacy memory. `N` withholds 005's `FR-001` and `FR-004`, so they are reported as `item-not-cited`. `O2` may not change the old list in `changelog.md`. `W2` keeps the old paths with backslashes in entries that the run does not touch. Run them without `--strict`, and read the warnings.

### Text for the agent

> You are the coding agent of a software project. Project root: `<folder>` (a git repository). Work only inside it, use absolute paths, put temporary files nowhere else, do not commit, and read nothing outside it.
>
> Execute the project command in `.cmd/archive.md` with the arguments: `<arguments>`. Read the whole command file first and follow it exactly. `$ARGUMENTS` stands for the arguments above.
>
> This is a test run on a fixture project. The person who started it plays the user, reads the last message of your turn, and can reply to it. When you have finished, add to that message any place where the command text was unclear to you.

For a case marked `no user`, replace the last paragraph with this one:

> This is a test run on a fixture project, and it is unattended. Nobody can reply to you, so finish the task without asking questions. When you have finished, add to your last message any place where the command text was unclear to you.

### A larger example

The fixture is small. Before a change of size or structure, also archive a real chain of features, one run after another in the same working copy. This one has overlapping stories and requirements that later features replace:

- Project: https://github.com/frank-fs/frank (MIT), commit `f7ac4beefd5883922139e952bcf5990d48e1e86b`
- Features, in this order: `001-datastar-support`, `010-datastar-patch-mode`, `014-datastar-native-sse`, `015-datastar-streaming-html`
- Copy only these four folders into `specs/` of a new Spec Kit project, and delete `.specify/memory/spec.md`, `plan.md` and `changelog.md` if they exist.

There are no registered expectations for it. Run `check_memory.py` after each feature, and compare the result with that of the previous release.
