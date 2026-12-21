## ADDED Requirements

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
