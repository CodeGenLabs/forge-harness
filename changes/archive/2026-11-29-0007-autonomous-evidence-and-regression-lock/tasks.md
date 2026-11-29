# Tasks: Autonomous Evidence, Responsive Proof, and Regression Lock

## File Structure
- Modify: `tests/test_walkthrough.py` - test `--cases`, `--max`, default critical cap, Desktop+Mobile slots, and `## Incidental Findings`
- Modify: `src/forge/walkthrough.py` - implement `--cases`/`--max`, `DEFAULT_MAX_CRITICAL`, `SKIP_CATEGORIES`, responsive slots, and `## Incidental Findings`
- Modify: `src/forge/cli.py` - wire `--cases` and `--max` flags on `forge evidence init`
- Modify: `tests/test_lifecycle.py`, `tests/test_skills.py` - test `functional_evidence` gate in full vs `--fast` verify and update shared fixtures
- Modify: `src/forge/verify.py` - add `functional_evidence` condition to `CONDITIONS` and `verify()`
- Modify: `src/forge/_skills/capture-evidence/SKILL.md`, `src/forge/_skills/implement/SKILL.md`, `tests/skills/capture-evidence/skips-confirmation-on-many-cases.md` - autonomous decision protocol, Desktop+Mobile E2E flow, incidental defect triage, regression lock
- Modify: `src/forge/hosts.py`, `tests/test_hosts.py`, `.agent/rules/forge.md`, `.agent/skills/**` - Antigravity rules + Swarm evidence integration
- Modify: `docs/{en,vi,ja}/{workflow,cli-reference,guides}.md` - multilingual documentation sync

## 1. Selective & Responsive Walkthrough CLI

- [x] Add failing tests in `tests/test_walkthrough.py` for `--cases`, `--max`, default critical cap, Desktop+Mobile slots, and `## Incidental Findings` (REQ-evidence-selective-responsive) [scope: tests/test_walkthrough.py]
- [x] Implement `--cases`, `--max`, `DEFAULT_MAX_CRITICAL`, `SKIP_CATEGORIES`, Desktop+Mobile asset slots, and `## Incidental Findings` in `src/forge/walkthrough.py` and `src/forge/cli.py` (REQ-evidence-selective-responsive) [scope: src/forge/walkthrough.py, src/forge/cli.py]

## 2. Merge Gate Enforcement (`functional_evidence`)

- [x] Add failing lifecycle tests and implement `functional_evidence` in `src/forge/verify.py` while updating existing fixtures in `tests/test_lifecycle.py` and `tests/test_skills.py` (REQ-verify-functional-evidence) [scope: src/forge/verify.py, tests/test_lifecycle.py, tests/test_skills.py, tests/test_lifecycle_repairs.py]

## 3. Skills, Host Rules, and Documentation

- [x] Update `capture-evidence` and `implement` skills, scenario test, `src/forge/hosts.py`, and `tests/test_hosts.py`, then sync `.agent/` via `forge install --host antigravity` (REQ-host-antigravity-rules) [scope: src/forge/_skills/capture-evidence/SKILL.md, src/forge/_skills/implement/SKILL.md, tests/skills/capture-evidence/skips-confirmation-on-many-cases.md, src/forge/hosts.py, tests/test_hosts.py, .agent/rules/forge.md, .agent/skills/capture-evidence/SKILL.md, .agent/skills/implement/SKILL.md]
- [x] Update `docs/en/workflow.md`, `docs/vi/workflow.md`, `docs/ja/workflow.md`, `docs/en/cli-reference.md`, `docs/vi/cli-reference.md`, `docs/ja/cli-reference.md`, `docs/en/guides.md`, `docs/vi/guides.md`, and `docs/ja/guides.md` (REQ-verify-functional-evidence, REQ-evidence-selective-responsive, REQ-host-antigravity-rules) [scope: docs/en/workflow.md, docs/vi/workflow.md, docs/ja/workflow.md, docs/en/cli-reference.md, docs/vi/cli-reference.md, docs/ja/cli-reference.md, docs/en/guides.md, docs/vi/guides.md, docs/ja/guides.md]
