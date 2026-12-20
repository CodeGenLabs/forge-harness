## ADDED Requirements

### Requirement: REQ-change-atomic-open - Isolated change creation
Forge SHALL validate a new change before writing metadata, create the requested branch before publishing the change and prevent simultaneous local creation from sharing a change number.

#### Scenario: Existing branch
- Given a repository with a colliding branch and user edits
- When a user requests that branch with change new --branch
- Then the command fails without changing HEAD, status, existing refs or change files

#### Scenario: Invalid workflow
- Given an unknown workflow
- When a change is requested
- Then the command fails before creating a branch or metadata

#### Scenario: Metadata failure
- Given checkout succeeded
- When metadata cannot be written
- Then no partial change is published and Forge restores the original checkout when safe or reports a recovery action without discarding user data

#### Scenario: Concurrent requests
- Given two local workers competing for one change number
- When they open changes concurrently
- Then at most one owns the number and the other receives a different number or an actionable error

#### Scenario: Normal creation
- Given an available branch and valid workflow
- When the user creates a branched change
- Then the matching branch is active and its metadata is readable

### Requirement: REQ-verify-input-freshness - Bind full verification to its inputs
Full verification SHALL identify the change and checked inputs. Both verify:post and ordinary archive SHALL reject missing, invalid, fast or stale evidence with a rerun instruction.

#### Scenario: Committed source changes
- Given a full pass and a successful archive preview
- When a source edit is committed
- Then both consumers reject the stale report before folding

#### Scenario: Workspace inputs change
- Given a full pass
- When a test, spec, config, workflow, source or evidence changes in the workspace or index
- Then each input invalidates the pass independently

#### Scenario: Report publication
- Given a full pass
- When the report alone is written, committed or amended with current derived outputs
- Then the same verified inputs remain acceptable

#### Scenario: Invalid report
- Given a legacy, malformed, incomplete, wrong-change or fast report
- When a consumer checks it
- Then it blocks and explains how to rerun full verification

#### Scenario: Changes during verification
- Given a full verification in progress
- When a command modifies a checked input
- Then the run cannot report a pass

#### Scenario: Explicit archive exception
- Given a stale report
- When the user explicitly forces archive
- Then the recorded blockers include the verification condition

### Requirement: REQ-verify-pending-policy - Explicit decisions for pending checks
Forge SHALL preserve raw pending checks and distinguish advisory and required pending names in human and JSON output. Required pending checks SHALL prevent a passing verdict and normal archive without claiming that measurement ran.

#### Scenario: Advisory default
- Given no verification policy and otherwise passing checks
- When full verification runs
- Then it exits zero with a warning, both pending names and an eligible fresh report

#### Scenario: Required pending
- Given verification.required_pending lists no_new_skips
- When a report still shows no_new_skips pending
- Then the CLI exits nonzero with unproven and both verify:post and archive reject it

#### Scenario: Waiver conflict
- Given debt is required and still pending
- When the caller requests a debt waiver
- Then the report retains pending, records no applied debt waiver and explains the conflict

#### Scenario: Invalid policy
- Given a malformed list or unknown pending condition
- When verification runs
- Then it reports a configuration problem and cannot pass

#### Scenario: Valid waiver or skipped command
- Given optional debt and an explicitly absent UI command
- When debt is waived
- Then the report distinguishes waived, skipped and advisory checks

#### Scenario: Failure precedence
- Given a required pending check and a failing command
- When verification runs
- Then fail takes precedence and both causes remain visible

#### Scenario: Fast and stale evidence
- Given a fast pass or a full report recorded before a policy edit
- When archive is requested
- Then existing fast and freshness protections still block archive

#### Scenario: Inconsistent policy summary
- Given a report edited to claim pass despite a mandatory pending condition
- When a consumer reads the report
- Then both consumers block the unsupported pass

### Requirement: REQ-portable-python-command - Portable Python commands
An exact leading `{python}` token SHALL select the platform-specific project virtual environment interpreter when present, otherwise the running Forge interpreter. Doctor, verification and claim evidence SHALL agree on the selection. Existing shell strings and none declarations SHALL keep their meaning.

#### Scenario: Windows interpreter with spaces
- Given a Windows project or interpreter path containing spaces
- When a portable command receives quoted arguments
- Then the program runs from the repository root with each argument intact

#### Scenario: Linux interpreter with spaces
- Given the same configuration on Linux
- When the portable command runs
- Then the runner receives the same arguments and working directory semantics

#### Scenario: Execution failures
- Given a failing or slow Python program
- When it exits nonzero or exceeds the timeout
- Then verification retains the exit code or reports timeout as unavailable

#### Scenario: Targeted evidence
- Given an evidence target containing spaces
- When a portable evidence test runs
- Then the target is passed as a single literal argument

#### Scenario: Doctor and legacy declarations
- Given portable commands, legacy shell strings and none
- When the commands are inspected and run
- Then executable checks agree with the runner, shell behavior is preserved and none is skipped

### Requirement: REQ-portable-test-runner - Preserve test selection across systems
The repository SHALL select affected tests in fast mode and the entire suite in full mode, including when pytest-xdist is absent.

#### Scenario: Fast versus full
- Given a changed module and an unrelated test
- When fast and full commands run against the same fixture
- Then fast runs the affected test and full runs both

#### Scenario: No xdist
- Given an environment without pytest-xdist
- When the runner receives parallel options
- Then it removes only the parallel options and their values and retains explicit targets

### Requirement: REQ-ci-lifecycle - Exercise the real CLI from change creation through archive preview
Each Windows and Ubuntu CI job for Python 3.11 and 3.12 SHALL exercise the checked-out kernel in a temporary Git repository with history, use a small isolated test command and retain a per-cell log on success or failure.

#### Scenario: Branch isolation
- Given a committed fixture with an existing conflicting ref
- When opening a change on that ref and then a valid new branch
- Then the collision leaves no metadata and the valid change uses an isolated checkout

#### Scenario: Portable tests
- Given the same portable Python test command on each OS
- When testing the fixture
- Then its local suite runs without invoking the parent pytest suite

#### Scenario: Fast report
- Given a passing fast report
- When archive is previewed
- Then it is blocked specifically because the report is fast

#### Scenario: Evidence and full verification
- Given actual captured fixture output and a passing evidence check
- When running full verification with default advisory policy
- Then the full pass includes both pending names and a successful preview leaves the change intact

#### Scenario: Stale report
- Given a successful preview
- When source is edited and committed without re-verifying
- Then verify:post and archive preview both report stale verification

#### Scenario: Required pending policy
- Given a required unmeasured check
- When verification is repeated
- Then the verdict is unproven and archive preview explains the blocker

#### Scenario: Matrix logging
- Given each supported OS and Python version
- When the probe succeeds or a step fails
- Then CI preserves a uniquely named diagnostic log containing the relevant command and exit code

### Requirement: REQ-phase-one - Shared CLI compatibility
Generated skill instructions and task selection SHALL work in the same installation.

#### Scenario: Combined CLI
- Given an exported AGENTS.md
- When reading the skill pointer and guard help
- Then the pointer uses forge skill show and guard exposes --task
