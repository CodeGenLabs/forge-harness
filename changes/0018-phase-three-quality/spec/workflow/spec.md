## ADDED Requirements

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
