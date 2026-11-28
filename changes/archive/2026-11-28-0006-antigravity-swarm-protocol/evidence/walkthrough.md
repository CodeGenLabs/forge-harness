# Functional Evidence - antigravity-swarm-protocol

| Field | Value |
| --- | --- |
| Change | `0006-antigravity-swarm-protocol` |
| Mode | `full` (3/3 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-host-antigravity-rules` | Installing Antigravity host writes rules and skills | PASS |
| CASE-02 | P2 | `REQ-host-antigravity-rules` | Existing Antigravity rules are updated without duplicating | PASS |
| CASE-03 | P2 | `REQ-host-antigravity-rules` | Antigravity rules include the Swarm execution protocol while skills remain host-neutral | PASS |

## Captured Walkthrough

### CASE-01 - Installing Antigravity host writes rules and skills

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
  $ .venv\Scripts\python.exe -m forge.cli install --host antigravity
  copied     .agent/skills
             .agent/rules/forge.md

  $ .venv\Scripts\python.exe -m pytest tests/test_hosts.py -k "test_antigravity_host_writes_rules" -v
  tests\test_hosts.py::test_antigravity_host_writes_rules PASSED
  ```
- **Result:** PASS

### CASE-02 - Existing Antigravity rules are updated without duplicating

- **Priority:** `P2`
- **Requirement:** `REQ-host-antigravity-rules`
- **Steps:**
  - Given a repository where Antigravity rules already exist
  - When `forge install --host antigravity` is run again
  - Then the outcome is reported as unchanged or updated
  - And duplicate rules are not created
- **Captured Proof:**
  ```text
  $ .venv\Scripts\python.exe -m forge.cli install --host antigravity
  unchanged  .agent/skills
  ```
- **Result:** PASS

### CASE-03 - Antigravity rules include the Swarm execution protocol while skills remain host-neutral

- **Priority:** `P2`
- **Requirement:** `REQ-host-antigravity-rules`
- **Steps:**
  - Given the Antigravity host export runs locally or globally
  - When `.agent/rules/forge.md` (or `~/.gemini/config/rules/forge.md`) and `forge check --scope skills` are inspected
  - Then the exported rules include `/swarm`, `Single Writer`, `share`, `@verifier`, and `G5`
  - And `forge check --scope skills` reports zero `skill.host_specific` errors across `src/forge/_skills/`
- **Captured Proof:**
  ```text
  $ .venv\Scripts\python.exe -m forge.cli check --scope skills
  ok - no issues. Checked: the skill rules.
  Not yet checked: the gates, which are point-in-time: `forge gate <point>`.

  $ .venv\Scripts\python.exe -m pytest tests/test_hosts.py -k "test_antigravity_host_writes_rules or test_antigravity_host_rules_include_swarm_protocol or test_every_shipped_skill_is_host_neutral" -v
  3 passed, 26 deselected in 3.60s
  ```
- **Result:** PASS
