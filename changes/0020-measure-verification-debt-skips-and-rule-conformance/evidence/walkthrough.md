# Functional Evidence - Measure verification debt skips and rule conformance

| Field | Value |
| --- | --- |
| Change | `0020-measure-verification-debt-skips-and-rule-conformance` |
| Mode | `full` (8/8 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-debt-delta` | Existing item | PASS |
| CASE-02 | P1 | `REQ-debt-delta` | New debt | PASS |
| CASE-03 | P0 | `REQ-skip-delta` | Known skips | PASS |
| CASE-04 | P1 | `REQ-skip-delta` | Replaced skip | PASS |
| CASE-05 | P1 | `REQ-skip-delta` | Missing results | PASS |
| CASE-06 | P0 | `REQ-claim-rules` | Valid source | PASS |
| CASE-07 | P2 | `REQ-claim-rules` | Broken source | PASS |
| CASE-08 | P1 | `REQ-claim-rules` | Invalid rule | PASS |

## Captured Walkthrough

CLI subprocesses ran against a disposable lifecycle fixture. Cases 01 and 03 share a full verification. The test suite skips one test, then exchanges the skipped identity. The runner is replaced with an empty program for case 05. Rule checks use two ordered calls in the source fixture. See [full command output](assets/cli.log). Excerpts abbreviate output and use underscores for fixture IDs. Expected rejections are included.

### CASE-01 - Existing item

- **Priority:** `P0`
- **Requirement:** `REQ-debt-delta`
- **Steps:**
  - Given an existing open entry
  - When the entry moves or closes
  - Then the debt condition passes
- **Captured Proof:**
  ```text
  $ python -m forge verify --change 1 --sync --json
  {
    "advisory_pending": [],
    "base": "6d775264687f99ae1f208c4db7b36bec2bef0634",
  exit 0
  ```
- **Result:** PASS

### CASE-02 - New debt

- **Priority:** `P1`
- **Requirement:** `REQ-debt-delta`
- **Steps:**
  - Given an enabled ledger
  - When a new unchecked item or debt comment is added
  - Then the report names the new debt and fails
- **Captured Proof:**
  ```text
  $ python -m forge verify --change 1 --sync --json
  {
    "advisory_pending": [],
    "base": "6d775264687f99ae1f208c4db7b36bec2bef0634",
  exit 1
  ```
- **Result:** PASS

### CASE-03 - Known skips

- **Priority:** `P0`
- **Requirement:** `REQ-skip-delta`
- **Steps:**
  - Given an approved skip baseline
  - When the full suite skips only known tests
  - Then the report records the observed counts and passes
- **Captured Proof:**
  ```text
  $ python -m forge verify --change 1 --sync --json
  {
    "advisory_pending": [],
    "base": "6d775264687f99ae1f208c4db7b36bec2bef0634",
  exit 0
  ```
- **Result:** PASS

### CASE-04 - Replaced skip

- **Priority:** `P1`
- **Requirement:** `REQ-skip-delta`
- **Steps:**
  - Given an approved skip baseline
  - When a different test skips at the same count
  - Then the report identifies the new skip and fails
- **Captured Proof:**
  ```text
  $ python -m forge verify --change 1 --sync --json
  {
    "advisory_pending": [],
    "base": "6d775264687f99ae1f208c4db7b36bec2bef0634",
  exit 1
  ```
- **Result:** PASS

### CASE-05 - Missing results

- **Priority:** `P1`
- **Requirement:** `REQ-skip-delta`
- **Steps:**
  - Given a configured baseline
  - When no usable full test results exist
  - Then no passing skip verdict is possible
- **Captured Proof:**
  ```text
  $ python -m forge verify --change 1 --sync --json
  {
    "advisory_pending": [],
    "base": "6d775264687f99ae1f208c4db7b36bec2bef0634",
  exit 1
  ```
- **Result:** PASS

### CASE-06 - Valid source

- **Priority:** `P0`
- **Requirement:** `REQ-claim-rules`
- **Steps:**
  - Given a configured rule and claim
  - When the source marker and call order match
  - Then the conformance gate passes
- **Captured Proof:**
  ```text
  $ python -m forge gate verify:post --change 1 --json
  {
    "point": "verify:post",
    "change": "0001-refund-support",
  exit 0
  ```
- **Result:** PASS

### CASE-07 - Broken source

- **Priority:** `P2`
- **Requirement:** `REQ-claim-rules`
- **Steps:**
  - Given a configured rule
  - When the marker is absent or the order is reversed
  - Then verification and archive report the violation
- **Captured Proof:**
  ```text
  $ python -m forge verify --change 1 --sync --json
  {
    "advisory_pending": [],
    "base": "6d775264687f99ae1f208c4db7b36bec2bef0634",
  exit 1
  $ python -m forge archive --dry-run --change 1
  ERROR  drift.rules_conformance  .forge/rules/refund.yaml
         src/pay.py#refundable expected source call order ['first', 'second']
         fix: restore the claim binding and required source order
  exit 1
  ```
- **Result:** PASS

### CASE-08 - Invalid rule

- **Priority:** `P1`
- **Requirement:** `REQ-claim-rules`
- **Steps:**
  - Given a malformed declaration or unknown claim
  - When conformance runs
  - Then the gate fails with a rule location
- **Captured Proof:**
  ```text
  $ python -m forge gate verify:post --change 1 --json
  {
    "point": "verify:post",
    "change": "0001-refund-support",
  exit 1
  ```
- **Result:** PASS

## Incidental Findings

None.
