# Proposal: Antigravity Swarm Operating Protocol

## Intent

Integrate the Google Antigravity `/swarm` operating protocol into Forge's Antigravity host adapter (`src/forge/hosts.py::_antigravity_rules()` and `.agent/rules/forge.md`) and publish a multilingual Swarm Playbook across `docs/en/guides.md`, `docs/vi/guides.md`, and `docs/ja/guides.md`. This enables disciplined parallel execution (Bootstrap Pass 2, Track C read-only investigation, and parallel wave implementation) while preserving Forge's deterministic gates, Single Writer metadata ownership, and Constitution #12 host neutrality.

## In-Scope

- Update `src/forge/hosts.py::_antigravity_rules()` to include the Swarm Execution Protocol (`/swarm`, `workspace: "share"` vs `"inherit"`, Single Writer for `tasks.md`/`impact.md`/`docs/system/derived/`, adversarial `@verifier`, land before `kill`, and Human Gates G1/G4/G5).
- Sync `.agent/rules/forge.md` via `forge install --host antigravity`.
- Add unit/integration test coverage in `tests/test_hosts.py` tagged with `@covers REQ-host-antigravity-rules`.
- Add the Google Antigravity `/swarm` playbook section (with 3 prompt templates) to `docs/en/guides.md`, `docs/vi/guides.md`, and `docs/ja/guides.md`.

## Not in this change

- Any modifications to packaged skills under `src/forge/_skills/**` (skills remain 100% host-neutral per Constitution #12).
- Kernel CLI enhancements for parallel execution (such as per-task `forge guard --task` or `forge change waves`), which are deferred to Step 2.

## Claims touched

### Unaffected
- None expected; no ratified claims anchor to `src/forge/hosts.py` or `docs/{en,vi,ja}/guides.md`. Will verify via `forge impact --change 6` after edits.
