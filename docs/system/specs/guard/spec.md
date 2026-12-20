# guard

## Purpose

Provides pre-execution command and path scope guardrails for coding agents, concurrent execution with timing for verification commands, and Track B inline claim-touch accounting in `proposal.md`.

### Requirement: REQ-guard-command-safety - Pre-execution guard blocks destructive commands and protected branch commits
The system SHALL provide a `forge guard --cmd <command>` check that rejects destructive git or filesystem commands (`git reset --hard`, `git push --force`, `git clean -fd`, root/store `rm -rf`) and rejects `git commit` on `main` or `master` when `protect_main` is enabled in `.forge/config.yaml`.

#### Scenario: Destructive git command is blocked

- **WHEN** `forge guard --cmd "git reset --hard HEAD~1"` is run
- **THEN** the command exits 1 and emits a `guard.destructive_command` error

#### Scenario: Safe command passes

- **WHEN** `forge guard --cmd "pytest -q tests/test_cli.py"` is run
- **THEN** the command exits 0 with no issues

#### Scenario: Commit on protected main branch is blocked

- **WHEN** `protect_main: true` is configured and the repository is on `main`
- **AND** `forge guard --cmd "git commit -m test"` is run
- **THEN** the command exits 1 and emits a `guard.protected_branch` error

### Requirement: REQ-guard-task-scope - Path guard enforces one active task
Forge SHALL validate paths against one unfinished task per change and worktree. The one-based task number counts every checkbox. A successful explicit selection SHALL persist locally. Missing, completed, stale or unscoped selections SHALL NOT grant broader access. Exact paths SHALL match only themselves, * SHALL match within a segment, and ** or a trailing slash SHALL allow descendants.

#### Scenario: Isolate two unfinished tasks
- Given checkout and payment scopes on separate unchecked tasks
- When task 1 is selected and payment is checked later
- Then checkout passes and payment fails with guard.out_of_scope

#### Scenario: Missing selection and scope
- Given multiple pending tasks without selection or one unscoped task
- When checking an ordinary source file
- Then Forge blocks and gives corrective guidance

#### Scenario: Completed or edited task
- Given a persisted selection
- When the task is completed, reordered or its declaration changes
- Then no ordinary file is authorized until explicit reselection

#### Scenario: Legacy single task and own artifacts
- Given no stored selection
- When one unchecked task remains or the caller edits an artifact under the chosen change
- Then the sole scope is usable and own artifacts remain editable

#### Scenario: Canonical paths
- Given a declared scope including a dot directory
- When absolute paths, Windows separators, dot segments or paths leaving the repository are checked
- Then only paths inside the repository and authorized scope pass

#### Scenario: Linked worktrees
- Given two worktrees with the same change
- When each selects a different task
- Then neither selection affects the other or creates tracked state

#### Scenario: Ambiguous change
- Given more than one open change
- When paths are checked without identifying a change
- Then Forge blocks and requests a change identifier

### Requirement: REQ-verify-parallel-commands - Verification runs build first, then independent commands concurrently, and records duration
`forge verify` SHALL execute `build` before fanning out the remaining runnable commands (`typecheck`, `lint`, `tests`, `ui`) concurrently, so compiled toolchains never race on shared build outputs, and SHALL record `duration_ms` (non-negative integer milliseconds) in each executed command's gate dictionary in `verification.json`.

#### Scenario: Executed command gate records duration_ms

- **GIVEN** a project declaring `commands.test` and `commands.lint`
- **WHEN** `forge verify` runs commands
- **THEN** `gates.tests` and `gates.lint` both pass and include an integer `duration_ms >= 0`

### Requirement: REQ-impact-track-b-inline - Track B changes can account for touched claims inline in proposal.md
When a change is on Track B and has no `impact.md`, `check_claim_touch` and `forge verify` SHALL read the `## Claims touched` section from `proposal.md` to satisfy `trace.claim_touch_complete`.

#### Scenario: Track B change accounts for a touched claim in proposal.md

- **GIVEN** a Track B change that edits a file anchored by a ratified claim and has no `impact.md`
- **WHEN** `proposal.md` contains a valid `## Claims touched` section accounting for that claim
- **THEN** `check_claim_touch` and `forge verify` report 0 `trace.claim_touch_complete` errors
