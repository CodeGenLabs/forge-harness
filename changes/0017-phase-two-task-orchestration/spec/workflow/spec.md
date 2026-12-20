## ADDED Requirements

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
