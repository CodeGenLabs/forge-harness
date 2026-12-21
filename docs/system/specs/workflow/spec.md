# workflow

## Purpose

Enables a single-entrypoint autonomous engineering workflow for agents, eliminating
fragmented slash commands by automatically chaining preparation (investigation,
interactive clarification, specification, and task breakdown), presenting a unified
plan artifact asking for execution strategy (sequential vs parallel), and executing
tasks to completion with strict TDD.

### Requirement: REQ-host-antigravity-rules - Antigravity host export installs autonomous operating rules
The system SHALL export Antigravity operating rules to `.agents/rules/forge.md`
(or `.agent/rules/forge.md`), and to `~/.gemini/config/rules/forge.md` on global install,
when running `forge install --host antigravity` (or `forge install --global`), instructing
the host agent to treat `/forge` as the master workflow, auto-chain preparation skills,
present a single plan gate, execute tasks autonomously, run autonomous `capture-evidence`
(capturing 3-5 representative Desktop `1440x900` + Mobile `375x812` cases via headless
Playwright first or recording `skip_evidence` with one of `non-visual`,
`repetitive-pattern`, `trivial-tweak`, or `env-blocked`, plus triaging `## Incidental Findings`
and locking regressions), and follow the Swarm Execution Protocol when parallel execution
with `/swarm` is selected (including running `capture-evidence` before full Merge Gate and
Gate G5).

#### Scenario: Installing Antigravity host writes rules and skills

- Given a repository without host customizations
- When `forge install --host antigravity` is run
- Then skill files are copied to the agent skills directory
- And `.agents/rules/forge.md` (or `.agent/rules/forge.md`) is written with operating rules
- And the rule directs the agent to execute `/forge` as the unified autonomous entrypoint

#### Scenario: Existing Antigravity rules are updated without duplicating

- Given a repository where Antigravity rules already exist
- When `forge install --host antigravity` is run again
- Then the outcome is reported as unchanged or updated
- And duplicate rules are not created

#### Scenario: Antigravity rules include Swarm protocol and autonomous responsive evidence criteria

- Given the Antigravity host export runs locally or globally
- When `.agent/rules/forge.md` (or `~/.gemini/config/rules/forge.md`) and `forge check --scope skills` are inspected
- Then the exported rules include `/swarm`, `user-triggered`, `Single Writer`, `share`, `@verifier`, `G5`, `non-visual`, `repetitive-pattern`, `375x812`, and `Incidental Findings`
- And `forge check --scope skills` reports zero `skill.host_specific` errors across `src/forge/_skills/`

### Requirement: REQ-skill-router-batch - Forge router supports batch preparation and single decision gate
The `forge` router skill SHALL describe a batch preparation sequence where the agent
restates intent, inspects codebase claims, clarifies unknowns, specifies delta
requirements, and breaks down tasks, presenting a single reviewable plan asking the
user to choose between sequential and parallel execution before opening implementation.

#### Scenario: Batch preparation presents single plan artifact

- Given a user request to modify the repository
- When the `forge` router executes
- Then it auto-chains investigation, delta specification, and task planning
- And it presents a single plan artifact to the user
- And it requests explicit confirmation of execution strategy (sequential vs parallel)

### Requirement: REQ-skill-implement-autonomous - Implement skill supports autonomous batch execution
The `implement` skill SHALL support an autonomous execution mode where an agent
sequentially discharges all remaining tasks in `tasks.md` with Red-Green-Refactor TDD
and verification without pausing for turn-by-turn user confirmation after each task,
stopping only upon verification pass or declared stop conditions.

#### Scenario: Autonomous execution completes all tasks

- Given an approved `tasks.md` with multiple unchecked tasks
- When the agent executes in autonomous implementation mode
- Then each task is executed with failing test first (`@covers REQ-...`), followed by passing code
- And each task checkbox is marked complete
- And `forge verify` is run at the conclusion
- And the agent stops only when all tasks are complete and verified, or on a declared stop condition

### Requirement: REQ-verify-functional-evidence - Full verification enforces functional evidence or reasoned skip
Full `forge verify` SHALL include a `functional_evidence` condition evaluated via
`walkthrough.check_evidence()`, returning `fail` when neither a valid
`evidence/walkthrough.md` nor a reasoned `skip_evidence` exists, returning `pass`
when either is valid, and recording `skipped` in `--fast` mode.

#### Scenario: Missing evidence fails full verification

- Given an open change with no `evidence/walkthrough.md` and no `skip_evidence`
- When full `forge verify --change <N>` runs
- Then `gates.functional_evidence.status` is `fail` and `verdict` is `fail`

#### Scenario: Fast verification defers functional evidence

- Given an open change with no `evidence/walkthrough.md` and no `skip_evidence`
- When `forge verify --change <N> --fast` runs
- Then `gates.functional_evidence.status` is `skipped`

#### Scenario: Valid walkthrough or reasoned skip passes functional evidence

- Given an open change with either a valid `evidence/walkthrough.md` or a non-empty `skip_evidence` reason
- When full `forge verify --change <N>` runs
- Then `gates.functional_evidence.status` is `pass`

### Requirement: REQ-evidence-selective-responsive - Evidence init supports selective caps, responsive proof, and incidental findings
`forge evidence init` SHALL support `--cases` (comma-separated case IDs) and `--max`
(maximum selected cases, defaulting to `5` in `critical` mode), emit Desktop (`1440x900`)
and Mobile (`375x812`) asset slots for `web` and `hybrid` surfaces, and include a
`## Incidental Findings` section in scaffolded walkthroughs.

#### Scenario: Critical mode caps selected cases and --max overrides the cap

- Given a web change with seven `P0` scenarios
- When `forge evidence init --change <N> --mode critical` runs
- Then at most five cases (`CASE-01` through `CASE-05`) are included
- And passing `--max 3 --force` selects exactly three cases

#### Scenario: Selective --cases filters exact cases and rejects unknown IDs

- Given a change with seven scenarios
- When `forge evidence init --change <N> --mode full --cases CASE-02,CASE-06 --force` runs
- Then `walkthrough.md` includes only `CASE-02` and `CASE-06`
- And passing an unknown case ID such as `CASE-99` exits non-zero with a clear error

#### Scenario: Web surface walkthrough scaffolds Desktop, Mobile, and Incidental Findings

- Given a `web` or `hybrid` repository
- When `forge evidence init --change <N>` runs
- Then each case includes `-desktop.png` (`1440x900`) and `-mobile.png` (`375x812`) asset slots
- And the walkthrough includes `## Incidental Findings`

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

### Requirement: REQ-task-state - Exclusive task lifecycle
Forge SHALL support exclusive task lifecycle without requiring a hosted service.

#### Scenario: Competing starts
- Given a local Forge project
- When two sessions select the same task
- Then only one can acquire it

#### Scenario: Evidence and completion
- Given a local Forge project
- When a task is reviewed
- Then missing evidence is rejected and successful completion ticks only its checkbox

#### Scenario: Task edits
- Given a local Forge project
- When tasks are reordered during execution
- Then the stale selection cannot complete another task

### Requirement: REQ-next-action - Read-only workflow recommendation
Forge SHALL support read-only workflow recommendation without requiring a hosted service.

#### Scenario: Ambiguous changes
- Given a local Forge project
- When zero or multiple changes exist
- Then no change is selected automatically

#### Scenario: Artifact and task progression
- Given a local Forge project
- When a spec is missing or a task is RED or blocked
- Then recommend the missing artifact, a fix or waiting respectively

#### Scenario: Verification freshness
- Given a local Forge project
- When a verified input changes
- Then request fresh verification before approval

### Requirement: REQ-task-resume - Worktree checkpoint recovery
Forge SHALL support worktree checkpoint recovery without requiring a hosted service.

#### Scenario: Recover RED
- Given a local Forge project
- When a session restarts after a failure
- Then identify the task, last failure and retry step

#### Scenario: Invalid checkpoint
- Given a local Forge project
- When checkpoint inputs, branch or stored bytes change
- Then avoid trusting stale results and offer recovery

### Requirement: REQ-task-context - Budgeted local context
Forge SHALL support budgeted local context without requiring a hosted service.

#### Scenario: Prioritized context
- Given a local Forge project
- When requirements and scope have relevant claims and tests
- Then rank local sources and distinguish untrusted claims

#### Scenario: Mandatory overflow
- Given a local Forge project
- When budget cannot fit mandatory material
- Then report required tokens and explicit omissions

### Requirement: REQ-execution-profile - Execution policy provenance
Forge SHALL support execution policy provenance without requiring a hosted service.

#### Scenario: Profile resolution
- Given a local Forge project
- When no profile, quick, standard or critical is selected
- Then show effective rules with sources preserving mandatory safeguards

#### Scenario: Invalid profile
- Given a local Forge project
- When an unknown profile is selected
- Then reject it with a reason

### Requirement: REQ-risk-escalation - Risk-based track gate
Forge SHALL support risk-based track gate without requiring a hosted service.

#### Scenario: Escalate sensitive changes
- Given a local Forge project
- When a migration or anchored sensitive file changes
- Then require track C and enumerate missing artifacts

#### Scenario: Ignore incidental prose
- Given a local Forge project
- When notes mention a sensitive keyword
- Then do not escalate on a keyword alone

#### Scenario: Custom triggers
- Given a local Forge project
- When project-specific paths are configured
- Then block insufficient tracks without downgrading any track

### Requirement: REQ-tdd-proof - Bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest
Forge SHALL bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest.

#### Scenario: Assertion then pass
- Given a local Git fixture for tdd-proof
- When exercising assertion then pass
- Then the result must bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest

#### Scenario: Runner failures and missing tests
- Given a local Git fixture for tdd-proof
- When exercising runner failures and missing tests
- Then the result must bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest

#### Scenario: Changed test invalidates proof
- Given a local Git fixture for tdd-proof
- When exercising changed test invalidates proof
- Then the result must bind RED and GREEN to one executed pytest node, task, requirement and unchanged test digest

### Requirement: REQ-spec-review - Expose requirement scenarios, diff and evidence and record explicit per-requirement decisions
Forge SHALL expose requirement scenarios, diff and evidence and record explicit per-requirement decisions.

#### Scenario: Missing scenario prevents approval
- Given a local Git fixture for spec-review
- When exercising missing scenario prevents approval
- Then the result must expose requirement scenarios, diff and evidence and record explicit per-requirement decisions

#### Scenario: Record a requested correction
- Given a local Git fixture for spec-review
- When exercising record a requested correction
- Then the result must expose requirement scenarios, diff and evidence and record explicit per-requirement decisions

### Requirement: REQ-technical-review - Keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews
Forge SHALL keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews.

#### Scenario: Blocking technical finding
- Given a local Git fixture for technical-review
- When exercising blocking technical finding
- Then the result must keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews

#### Scenario: Stale approval
- Given a local Git fixture for technical-review
- When exercising stale approval
- Then the result must keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews

#### Scenario: Branch review and round limit
- Given a local Git fixture for technical-review
- When exercising branch review and round limit
- Then the result must keep technical findings separate, invalidate changed inputs and escalate repeated blocking reviews

### Requirement: REQ-quality-matrix - Join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements
Forge SHALL join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements.

#### Scenario: Linked test without passing run
- Given a local Git fixture for quality-matrix
- When exercising linked test without passing run
- Then the result must join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements

#### Scenario: Multiple test and requirement links
- Given a local Git fixture for quality-matrix
- When exercising multiple test and requirement links
- Then the result must join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements

#### Scenario: Scoped quality gate
- Given a local Git fixture for quality-matrix
- When exercising scoped quality gate
- Then the result must join scenarios, tasks, test links, actual runs, evidence and reviews for explicitly selected requirements

### Requirement: REQ-incremental-tests - Explain dependency-based selection and expand to full tests when fast selection is unsafe
Forge SHALL explain dependency-based selection and expand to full tests when fast selection is unsafe.

#### Scenario: Shared dependency selection
- Given a local Git fixture for incremental-tests
- When exercising shared dependency selection
- Then the result must explain dependency-based selection and expand to full tests when fast selection is unsafe

#### Scenario: Config, rename, deletion and stale index fallback
- Given a local Git fixture for incremental-tests
- When exercising config, rename, deletion and stale index fallback
- Then the result must explain dependency-based selection and expand to full tests when fast selection is unsafe

#### Scenario: Compare selected and control failures
- Given a local Git fixture for incremental-tests
- When exercising compare selected and control failures
- Then the result must explain dependency-based selection and expand to full tests when fast selection is unsafe

### Requirement: REQ-store-health - Report read-only claim and anchor health, priorities and ledger status
Forge SHALL report read-only claim and anchor health, priorities and ledger status.

#### Scenario: Mixed anchor conditions
- Given a local Git fixture for store-health
- When exercising mixed anchor conditions
- Then the result must report read-only claim and anchor health, priorities and ledger status

#### Scenario: Candidate and ledger separation
- Given a local Git fixture for store-health
- When exercising candidate and ledger separation
- Then the result must report read-only claim and anchor health, priorities and ledger status

### Requirement: REQ-isolated-pressure - Run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts
Forge SHALL run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts.

#### Scenario: Baseline sentinel stays isolated
- Given a local Git fixture for isolated-pressure
- When exercising baseline sentinel stays isolated
- Then the result must run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts

#### Scenario: Record timeout and agent errors
- Given a local Git fixture for isolated-pressure
- When exercising record timeout and agent errors
- Then the result must run alternating paired trials from clean copies of one fixture commit with identical budgets and isolated prompts

### Requirement: REQ-pressure-results - Group comparable trials and separate independent checks from human assessment, preserving unknown metrics
Forge SHALL group comparable trials and separate independent checks from human assessment, preserving unknown metrics.

#### Scenario: False pass and missing usage
- Given a local Git fixture for pressure-results
- When exercising false pass and missing usage
- Then the result must group comparable trials and separate independent checks from human assessment, preserving unknown metrics

#### Scenario: Separate incompatible fixtures
- Given a local Git fixture for pressure-results
- When exercising separate incompatible fixtures
- Then the result must group comparable trials and separate independent checks from human assessment, preserving unknown metrics

### Requirement: REQ-task-graph - Plan stable task waves with cycle witnesses, dependency checks and conservative scope handling
Forge SHALL plan stable task waves with cycle witnesses, dependency checks and conservative scope handling.

#### Scenario: Dependency cycle and missing reference
- Given a local Git fixture for task-graph
- When exercising dependency cycle and missing reference
- Then the result must plan stable task waves with cycle witnesses, dependency checks and conservative scope handling

#### Scenario: Contract and migration collision
- Given a local Git fixture for task-graph
- When exercising contract and migration collision
- Then the result must plan stable task waves with cycle witnesses, dependency checks and conservative scope handling

#### Scenario: Independent tasks and unknown scope
- Given a local Git fixture for task-graph
- When exercising independent tasks and unknown scope
- Then the result must plan stable task waves with cycle witnesses, dependency checks and conservative scope handling

### Requirement: REQ-controlled-workers - Require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift
Forge SHALL require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift.

#### Scenario: Reject implicit execution
- Given a local Git fixture for controlled-workers
- When exercising reject implicit execution
- Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift

#### Scenario: Preserve failed and out-of-scope work
- Given a local Git fixture for controlled-workers
- When exercising preserve failed and out-of-scope work
- Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift

#### Scenario: Reject a changed base
- Given a local Git fixture for controlled-workers
- When exercising reject a changed base
- Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift

#### Scenario: Check integration on a separate branch
- Given a local Git fixture for controlled-workers
- When exercising check integration on a separate branch
- Then the result must require explicit host and user opt-in, isolate workers and stop on failure, scope violations, conflicts or base drift

### Requirement: REQ-lesson-proposal - Propose evidence-linked lessons without changing claims or duplicating equivalent lessons
Forge SHALL propose evidence-linked lessons without changing claims or duplicating equivalent lessons.

#### Scenario: Repeated and ratified lessons
- Given a local Git fixture for lesson-proposal
- When exercising repeated and ratified lessons
- Then the result must propose evidence-linked lessons without changing claims or duplicating equivalent lessons

#### Scenario: Missing anchor and inferred lesson
- Given a local Git fixture for lesson-proposal
- When exercising missing anchor and inferred lesson
- Then the result must propose evidence-linked lessons without changing claims or duplicating equivalent lessons

### Requirement: REQ-change-search - Rank historical changes by matching symbols, requirements, paths and current claims without blocking gates
Forge SHALL rank historical changes by matching symbols, requirements, paths and current claims without blocking gates.

#### Scenario: Prefer matching symbols and requirements
- Given a local Git fixture for change-search
- When exercising prefer matching symbols and requirements
- Then the result must rank historical changes by matching symbols, requirements, paths and current claims without blocking gates

#### Scenario: Missing archive and retired claims
- Given a local Git fixture for change-search
- When exercising missing archive and retired claims
- Then the result must rank historical changes by matching symbols, requirements, paths and current claims without blocking gates

### Requirement: REQ-debt-delta - Measure new debt
Full verification SHALL identify newly outstanding checklist items and Python debt markers relative to the change base.
#### Scenario: Existing item
- Given an existing open entry
- When the entry moves or closes
- Then the debt condition passes
#### Scenario: New debt
- Given an enabled ledger
- When a new unchecked item or debt comment is added
- Then the report names the new debt and fails

### Requirement: REQ-skip-delta - Detect newly skipped tests
Full verification SHALL use per-test identities from a fresh run and fail on additional skips.
#### Scenario: Known skips
- Given an approved skip baseline
- When the full suite skips only known tests
- Then the report records the observed counts and passes
#### Scenario: Replaced skip
- Given an approved skip baseline
- When a different test skips at the same count
- Then the report identifies the new skip and fails
#### Scenario: Missing results
- Given a configured baseline
- When no usable full test results exist
- Then no passing skip verdict is possible

### Requirement: REQ-claim-rules - Enforce declarative claim rules
Configured rules SHALL bind a ratified claim to an actual source comment and validate call constraints without executing rule code.
#### Scenario: Valid source
- Given a configured rule and claim
- When the source marker and call order match
- Then the conformance gate passes
#### Scenario: Broken source
- Given a configured rule
- When the marker is absent or the order is reversed
- Then verification and archive report the violation
#### Scenario: Invalid rule
- Given a malformed declaration or unknown claim
- When conformance runs
- Then the gate fails with a rule location

### Requirement: REQ-repo-wheel - Package validation
Full repository verification SHALL build a wheel containing the CLI and bundled skills.
#### Scenario: Local wheel
- Given the development extras
- When the build gate runs
- Then the distribution includes the CLI entry point and packaged skills

### Requirement: REQ-repo-static - Python diagnostics
Full repository verification SHALL run lint and type diagnostics and fail on errors.
#### Scenario: Clean Python
- Given the maintained Python sources
- When lint and type checks run
- Then both report zero errors

### Requirement: REQ-repo-site - Documentation interface
Full repository verification SHALL validate the rendered multilingual documentation.
#### Scenario: Published navigation
- Given the documentation extras
- When the site renders
- Then each language has content, navigation and local styles

### Requirement: REQ-neutral-matrix - Neutral perturbation coverage
With Python, Go and TypeScript grammars installed the neutral matrix SHALL exercise real edits on eligible inputs and verify rejection of unsafe transformations without runtime skips.
#### Scenario: Eligible inputs
- Given compatible indentation, strings and comments
- When the neutral matrix runs
- Then eligible edits change bytes and preserve precise fingerprints
#### Scenario: Protected inputs
- Given multiline literals and Go strings
- When unsafe edits are requested
- Then the tool declines those edits

### Requirement: REQ-release-consistency - Release version consistency
The packaged version, CLI version and repository kernel pin SHALL agree for a release.
#### Scenario: Version check
- Given a release candidate
- When a maintainer compares the package metadata and kernel pin with the CLI version
- Then all three versions agree
