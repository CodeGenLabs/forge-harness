# Tasks: Antigravity Swarm Operating Protocol

## File Structure
- Modify: `tests/test_hosts.py` - add `@covers REQ-host-antigravity-rules` test verifying Swarm Execution Protocol in local and global Antigravity rules exports
- Modify: `src/forge/hosts.py` - extend `_antigravity_rules()` with the Swarm Execution Protocol
- Modify: `.agent/rules/forge.md` - sync workspace Antigravity rules via `forge install --host antigravity`
- Modify: `docs/en/guides.md` - add English Google Antigravity `/swarm` playbook
- Modify: `docs/vi/guides.md` - add Vietnamese Google Antigravity `/swarm` playbook
- Modify: `docs/ja/guides.md` - add Japanese Google Antigravity `/swarm` playbook

## 1. Host Adapter & Rules

- [x] Add failing test in `tests/test_hosts.py` asserting Antigravity rules export the Swarm Execution Protocol while packaged skills stay host-neutral (REQ-host-antigravity-rules) [scope: tests/test_hosts.py]
- [x] Update `_antigravity_rules()` in `src/forge/hosts.py` with the Swarm Execution Protocol and sync `.agent/rules/forge.md` via `forge install --host antigravity` (REQ-host-antigravity-rules) [scope: src/forge/hosts.py, .agent/rules/forge.md]

## 2. Multilingual Documentation

- [x] Add the Google Antigravity `/swarm` playbook to `docs/en/guides.md`, `docs/vi/guides.md`, and `docs/ja/guides.md` and pass docs conformance checks (REQ-host-antigravity-rules) [scope: docs/en/guides.md, docs/vi/guides.md, docs/ja/guides.md]
