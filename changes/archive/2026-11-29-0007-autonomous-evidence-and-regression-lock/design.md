# Design: Autonomous Evidence, Responsive Proof, and Regression Lock

## Approach

Enforce functional evidence mechanically at full Merge Gate (`forge verify` adding `functional_evidence` to `CONDITIONS`) while giving the agent autonomy to decide between capturing 3–5 representative cases (`--cases` / `--max`) or recording an explicit reasoned skip (`non-visual`, `repetitive-pattern`, `trivial-tweak`, `env-blocked`). For Web/Hybrid apps, scaffold Desktop (`1440x900`) and Mobile (`375x812`) asset slots, require entry-point flow coverage on the primary P0 case, and separate out-of-scope defects into `## Incidental Findings` so fixes stay focused and regressions are locked with tests and candidate `PIT-` claims.

## Alternatives Rejected

1. **Always prompt the human before every `capture-evidence` run:** Rejected because it interrupts autonomous runs on non-visual or repetitive pattern changes; replaced with deterministic skip categories recorded in `.forge.yaml` and surfaced at Gate G5.
2. **Enforce `functional_evidence` in `--fast` mode too:** Rejected because feature-branch iteration must stay instant; enforcing only on full `forge verify` keeps Fast Dev Loop clean while making Merge Gate unbypassable.
3. **Require full matrix capture for all `P0` scenarios with no cap:** Rejected because changes with 10+ `REQ-` items generate too many redundant screenshots; capping `critical` mode at 5 cases (and adding `--cases` / `--max`) keeps proof high-signal.

## Risks & Mitigations

- **Existing lifecycle test fixtures lack `skip_evidence`:** Mitigated by updating shared `project` fixtures in `tests/test_lifecycle.py` and `tests/test_skills.py` alongside explicit tests covering both `fail` and `pass` states of `functional_evidence`.
- **Host neutrality check (`skill.host_specific`) on skills:** Mitigated by keeping Antigravity-specific terms (`browser` subagent, `/swarm` Coordinator) strictly inside `src/forge/hosts.py` and `docs/{en,vi,ja}/guides.md`.
