# Functional Evidence - autonomous-evidence-and-regression-lock

| Field | Value |
| --- | --- |
| Change | `0007-autonomous-evidence-and-regression-lock` |
| Mode | `critical` (3/9 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-verify-functional-evidence` | Missing evidence fails full verification | PASS |
| CASE-04 | P0 | `REQ-evidence-selective-responsive` | Critical mode caps selected cases and --max overrides the cap | PASS |
| CASE-07 | P0 | `REQ-host-antigravity-rules` | Installing Antigravity host writes rules and skills | PASS |

## Captured Walkthrough

### CASE-01 - Missing evidence fails full verification

- **Priority:** `P0`
- **Requirement:** `REQ-verify-functional-evidence`
- **Steps:**
  - Given an open change with no `evidence/walkthrough.md` and no `skip_evidence`
  - When full `forge verify --change <N>` runs
  - Then `gates.functional_evidence.status` is `fail` and `verdict` is `fail`
- **Captured Proof:**
  ```text
  $ .venv\Scripts\python.exe -m pytest tests/test_lifecycle.py -k test_functional_evidence_condition_gates_full_verify_and_skips_in_fast -v
  collected 48 items / 47 deselected / 1 selected
  tests\test_lifecycle.py .                                                [100%]
  1 passed, 47 deselected in 12.20s
  ```
- **Result:** PASS

### CASE-04 - Critical mode caps selected cases and --max overrides the cap

- **Priority:** `P0`
- **Requirement:** `REQ-evidence-selective-responsive`
- **Steps:**
  - Given a web change with seven `P0` scenarios
  - When `forge evidence init --change <N> --mode critical` runs
  - Then at most five cases (`CASE-01` through `CASE-05`) are included
  - And passing `--max 3 --force` selects exactly three cases
- **Captured Proof:**
  ```text
  $ .venv\Scripts\python.exe -m pytest tests/test_walkthrough.py -k test_evidence_init_supports_cases_max_and_responsive_template -v
  collected 7 items / 6 deselected / 1 selected
  tests\test_walkthrough.py .                                              [100%]
  1 passed, 6 deselected in 16.93s
  ```
- **Result:** PASS

### CASE-07 - Installing Antigravity host writes rules and skills

- **Priority:** `P0`
- **Requirement:** `REQ-host-antigravity-rules`
- **Steps:**
  - Given a repository without host customizations
  - When `forge install --host antigravity` is run
  - Then skill files are copied to the agent skills directory
  - And `.agents/rules/forge.md` (or `.agent/rules/forge.md`) is written with operating rules
  - And the rule directs the agent to execute `/forge` as the unified autonomous entrypoint
- **Captured Proof:**
  ```text
  $ .venv\Scripts\python.exe -m pytest tests/test_hosts.py -k test_antigravity_host_rules_include_swarm_protocol -v
  collected 29 items / 28 deselected / 1 selected
  tests\test_hosts.py .                                                    [100%]
  1 passed, 28 deselected in 17.53s

  $ .venv\Scripts\python.exe -m forge.cli check --scope skills
  ok - no issues. Checked: the skill rules.
  ```
- **Result:** PASS

## Incidental Findings

None.
