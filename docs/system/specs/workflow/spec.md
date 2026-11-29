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
