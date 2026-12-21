# Functional Evidence - Release Forge Harness 0.5.0

| Field | Value |
| --- | --- |
| Change | `0023-release-forge-harness-0-5-0` |
| Mode | `full` (1/1 cases) |
| Surface | `hybrid` (screenshot, video, console-log, terminal-transcript) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-release-consistency` | Version check | [PASS] |

## Captured Walkthrough

### CASE-01 - Version check

- **Priority:** `P0`
- **Requirement:** `REQ-release-consistency`
- **Steps:**
  - Given a release candidate
  - When a maintainer compares the package metadata and kernel pin with the CLI version
  - Then all three versions agree
- **Captured Proof:**
  - [Package metadata and CLI output](assets/version.txt)
- **Result:** [PASS]

## Incidental Findings

None.
