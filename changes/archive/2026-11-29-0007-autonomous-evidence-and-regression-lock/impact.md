# Impact Analysis: Autonomous Evidence & Regression Lock

## Blast Radius

- Kernel modules: `src/forge/verify.py`, `src/forge/walkthrough.py`, `src/forge/cli.py`, `src/forge/hosts.py`
- Packaged skills: `src/forge/_skills/capture-evidence/SKILL.md`, `src/forge/_skills/implement/SKILL.md` (mirrored to `.agent/skills/`)
- Tests & docs: `tests/test_walkthrough.py`, `tests/test_lifecycle.py`, `tests/test_hosts.py`, `tests/test_skills.py`, `tests/skills/capture-evidence/skips-confirmation-on-many-cases.md`, `docs/{en,vi,ja}/{workflow,cli-reference,guides}.md`

## Claims touched

### Unaffected
- PIT-build-before-parallel-verify - `src/forge/verify.py#verify` continues to execute `commands.build` sequentially before launching the parallel runner pool; `functional_evidence` evaluates afterwards using `walkthrough.check_evidence()`.
- PIT-single-source-validation - Only shared fixture `project` and new `functional_evidence` tests were added in `tests/test_lifecycle.py`; `validate.find_placeholders` and gate/fold single-source validation are untouched.
