# Functional Evidence - Exercise all neutral anchor perturbations

| Field | Value |
| --- | --- |
| Change | `0022-exercise-all-neutral-anchor-perturbations` |
| Mode | `full` (2/2 cases) |
| Surface | `hybrid` (screenshot, video, console-log, terminal-transcript) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-neutral-matrix` | Eligible inputs | [PASS] |
| CASE-02 | P2 | `REQ-neutral-matrix` | Protected inputs | [PASS] |

## Captured Walkthrough

### CASE-01 - Eligible inputs

- **Priority:** `P0`
- **Requirement:** `REQ-neutral-matrix`
- **Steps:**
  - Given compatible indentation, strings and comments
  - When the neutral matrix runs
  - Then eligible edits change bytes and preserve precise fingerprints
- **Captured Proof:**
  - [pytest matrix](assets/matrix.txt) from `python -m pytest tests/test_perturbations.py -vv`.
- **Result:** [PASS]

### CASE-02 - Protected inputs

- **Priority:** `P2`
- **Requirement:** `REQ-neutral-matrix`
- **Steps:**
  - Given multiline literals and Go strings
  - When unsafe edits are requested
  - Then the tool declines those edits
- **Captured Proof:**
  - [pytest matrix](assets/matrix.txt) from `python -m pytest tests/test_perturbations.py -vv`.
- **Result:** [PASS]

## Incidental Findings

None.
