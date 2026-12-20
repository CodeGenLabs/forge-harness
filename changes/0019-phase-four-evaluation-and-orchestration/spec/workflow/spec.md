## ADDED Requirements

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
