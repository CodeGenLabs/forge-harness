# Proposal: Autonomous Evidence, Responsive Proof, and Regression Lock

## Intent

Make post-implementation functional evidence genuinely autonomous and mechanically enforced at the Merge Gate so agents never silently skip screenshots/recordings on UI changes, never flood users with excessive captures on large changes, verify both Desktop (`1440x900`) and Mobile (`375x812`) entry-point flows, triage out-of-scope UI defects cleanly, and lock fixed defects with regression tests.

## In-Scope

- Enforce `functional_evidence` in full `forge verify` (`src/forge/verify.py`), skipped in `--fast` mode, passing only when valid `evidence/walkthrough.md` OR a reasoned `skip_evidence` exists.
- Extend `forge evidence init` (`src/forge/walkthrough.py`, `src/forge/cli.py`) with `--cases` and `--max` (default cap 5 in `critical` mode), `SKIP_CATEGORIES`, Desktop (`1440x900`) + Mobile (`375x812`) asset slots for `web`/`hybrid` surfaces, and a `## Incidental Findings` section.
- Update `capture-evidence` and `implement` skills (strictly host-neutral per Constitution #12), `hosts.py` Antigravity rules + Swarm protocol, and multilingual docs (`docs/{en,vi,ja}/{workflow,cli-reference,guides}.md`).

## Not in this change

- Bundling any browser binary or Playwright runtime inside the Forge kernel (still zero runtime dependencies; uses the host project's Playwright or host browser).
- Adding new claim kinds beyond existing `PIT-` / `INV-` / `CON-` claims.
