[ 🌐 **English** | [Tiếng Việt](../vi/guides.md) | [日本語](../ja/guides.md) ]
---

# Guides & Integrations

Practical guides for integrating Forge into your engineering workflows, CI/CD pipelines, and AI agent platforms.

---

## 1. Working with AI Coding Agents

Forge includes 9 built-in agent **Skills** located in `src/forge/_skills/`. Install them **once globally** via `forge install --global` (into `~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/AGENTS.md`) so every project on your machine has them automatically without per-folder skill copies, or per-repo via `forge install`:

* `forge`: Orchestrates the overall change lifecycle and track routing.
* `investigate`: Reads the codebase and proposes candidate claims before modification.
* `specify`: Crafts delta requirements, scenarios, and Track C design/ADR.
* `plan-tasks`: Breaks designs into atomic, testable tasks discharging `REQ-` IDs.
* `implement`: Test-driven development with scope and guard enforcement (`forge guard`).
* `curate-knowledge`: Accounts for touched claims, ratifies candidates, and manages drift.
* `bootstrap`: 3-pass brownfield repository onboarding and claim ratification.
* `interface`: Enforces the `ui` verification contract, 6-axis theme reactivity, zero-literal `i18n`, and 3-pillar mobile responsiveness.
* `ui-ux`: Full front-end design & verification studio (`design-system`, `wireframe`, `mockup`, `refine-block`, `critique`, `polish`, `document`) backed by the 10-source knowledge base and `scripts/probe.mjs`.

### Recommended System Prompt Addition
Add this snippet to your AI agent instructions (e.g. `CLAUDE.md`, `AGENTS.md`, or custom agent prompt):
```markdown
This repository is governed by Forge Harness.
1. Before implementing non-trivial changes, run `forge change new "<name>" --track <A|B|C> --branch` and follow the change gates.
2. Ensure all constitutional invariants in `docs/system/pitfalls.md` are respected.
3. While iterating on a feature branch, run targeted tests and `forge check --fast`.
4. Before merging to `main`, run `forge sync derived`, `forge verify --change <N>`, and `forge check` and ensure 0 errors.
```

### Fast Dev Loop & Merge-Time Hooks
To keep commits instant on feature branches while still guarding `main`:
```bash
# Fast AST-only pre-commit (no tests, no prompts)
forge hooks install

# Or zero-delay commits on feature branches, running forge check + drift --store only when pushing to main/master
forge hooks install --stage pre-push
```

---

## 2. GitHub Actions CI/CD Integration

Keep your repository clean automatically on every Pull Request. Create `.github/workflows/forge.yml`:

```yaml
name: Forge Verification

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  forge-check:
    name: Check Invariants & Claims
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v7
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: '3.11'

      - name: Install Forge
        run: |
          pip install git+https://github.com/CodeGenLabs/forge-harness.git

      - name: Environment Health
        run: forge doctor

      - name: Verify Repository Claims
        run: forge check
```

---

## 3. Monorepo Multi-Package Setup

Forge natively supports monorepos (Python, TypeScript, Go, C#) by scoping derived scans and fixture exclusions in `.forge/config.yaml`:
```yaml
# .forge/config.yaml
derive:
  exclude:
    - "vendor/**"
  exclude_id_scan:
    - "packages/**/fixtures/**"
    - "apps/**/mocks/**"
```
Anchors seamlessly target packages:
* `packages/core/src/index.ts#CoreClient`
* `apps/web/src/pages/index.tsx#HomePage`

---

## 4. Resolving Stale Drift

When code refactoring triggers drift:
1. Run `forge drift --store` (or `forge drift --changed`) to locate stale claims.
2. Review the diff: did the architectural contract actually change, or was it just a harmless internal refactoring?
3. If contract changed: Update the description in `docs/system/pitfalls.md` or `docs/system/domain.md`, then resolve with `forge drift resolve <ID> --verdict V3 --adr ADR-xxxx`.
4. If harmless refactor: Confirm and restamp anchors with `forge drift confirm <ID>` (or `--green` when evidence tests pass).
5. Run `forge sync derived` and commit at merge time.

---

## 5. Parallel Execution with Google Antigravity `/swarm`

Forge's packaged skills (`src/forge/_skills/`) remain 100% host-neutral per Constitution #12. Antigravity-specific parallel rules are exported separately via `forge install --host antigravity` (or `forge install --global`) into `.agent/rules/forge.md` (and `~/.gemini/config/rules/forge.md`).

### When to Use `/swarm` vs Sequential Execution

- **Good fit for `/swarm`:**
  - **Bootstrap Pass 2:** Fan out `docs/system/candidates/<topic>.md` authoring across 3–5 topics so each reader writes its own anchored candidate file directly.
  - **Track C Read-Only Investigation:** Parallelize entry-point tracing, existing tests/claims lookup, edge-case risk analysis, and `forge drift` checks before drafting `investigation.md`.
  - **Parallel Wave Implementation:** After `forge gate analyze:post --change <N>` passes and the user chooses **Parallel** at the Decision Gate, execute waves of `>= 3` tasks with disjoint `[scope: ...]` boundaries.
- **Avoid `/swarm`:** Track A probes or small sequential Track B changes (1–2 tightly coupled tasks), where a single agent uses far less quota with zero merge overhead.

### Five Operating Rules for Forge Swarms

1. **Wave Ordering & Workspace Isolation:** Run `[BLOCKING]` tasks sequentially first. Launch concurrent code-writing workers in isolated `workspace: "share"` working copies with disjoint file scopes; keep read-only investigators and `@verifier` in `workspace: "inherit"`.
2. **Single Writer for Harness Metadata:** Only the Coordinator modifies `changes/<n>/tasks.md`, `changes/<n>/impact.md`, and `docs/system/derived/`. Workers edit only source and test files inside their assigned scope (with `# @covers REQ-...` tests) and post diff summaries plus touched claims on the shared message board.
3. **Adversarial `@verifier`:** Pair every implementation wave with an independent `@verifier` (cross-model recommended) to audit TDD/`@covers` compliance and run targeted tests plus `forge check --fast --change <N>` and `forge guard --change <N> --paths ...`.
4. **Land Before `kill`:** Always merge/land approved worker changes onto the active `change/<slug>` branch **before** removing (`kill`) any worker so its `share` working copy is never lost.
5. **Post-Merge Evidence & Human Gates (G1 / G4 / G5):** After landing worker changes onto the feature branch, run autonomous `capture-evidence` (prefer headless Playwright; fallback to Antigravity `browser` subagent; walk primary flows from the entry point across Desktop `1440x900` and Mobile `375x812` for 3–5 representative cases, or record `--mode skip --reason` with `non-visual`, `repetitive-pattern`, `trivial-tweak`, or `env-blocked`; log out-of-scope defects under `## Incidental Findings`) and `forge evidence check --change <N>` before running `forge verify --change <N> --sync`, `forge check`, and `forge drift --store`. Never bypass G1, G4, or G5, and stop at Gate G5.

### Ready-to-Use `/swarm` Prompt Templates

#### 1. Bootstrap Pass 2 (Candidate Survey)
````prompt
/swarm Run Forge Bootstrap Pass 2 on this repository after `forge bootstrap derive`.
Split the codebase into 3-4 independent topics (such as pitfalls/rules, domain concepts, and core modules) with one worker per topic (`workspace: "inherit"`).
Each worker must write its own `docs/system/candidates/<topic>.md` directly with real AST anchors, `confidence`, `evidence-from:`, and `## Uncertain`—never summarize back to the coordinator to rewrite.
Add a `@verifier` to run `forge check --scope candidates`, check the 40-candidate cap, and prune restatements before stopping for human Pass 3 review.
````

#### 2. Track C Read-Only Investigation
````prompt
/swarm Investigate change <N> (`changes/<NNNN>-<slug>/`) in read-only mode (`workspace: "inherit"`).
Spawn three investigators:
- `@entry-trace`: trace entry points and end-to-end call flow from `docs/system/derived/inventory.json`.
- `@tests-claims`: run `forge trace` on relevant domain terms and inspect existing tests.
- `@edges-drift`: inspect error/concurrency boundaries and run `forge drift --changed` on touched anchors.
Cross-check findings on the board with exact `path#symbol` references, then have the Coordinator synthesize `changes/<NNNN>-<slug>/investigation.md` and stop before `specify`.
````

#### 3. Parallel Wave Implementation (After Decision Gate)
````prompt
/swarm Execute the approved parallel wave of unchecked tasks in `changes/<NNNN>-<slug>/tasks.md` on branch `change/<slug>`.
Rules:
1. Run any `[BLOCKING]` task first; dispatch only tasks with disjoint `[scope: ...]` boundaries to named workers using `workspace: "share"`.
2. Single Writer: workers must NOT edit `tasks.md`, `impact.md`, or `docs/system/derived/`. Workers write failing `@covers REQ-...` tests first, implement minimal passing code inside their scope, run targeted tests, and report diff summaries + touched files on the board.
3. Add a `@verifier` (use a different model if available) to audit diffs, verify `@covers` tags, and run targeted tests plus `forge check --fast --change <N>`.
4. Coordinator lands/merges approved worker changes onto `change/<slug>` before killing any worker, ticks `tasks.md`, runs `forge impact --change <N>`, and stops before Gate G5.
````
