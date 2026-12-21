## ADDED Requirements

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
