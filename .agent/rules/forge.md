# Forge Harness Operating Rules for Antigravity

Operating rules for working in this repository with Google Antigravity.

- **Unified Entrypoint (/forge):** All changes must start with `/forge <goal>` or `forge`.
- **Adaptive Clarify Gate:** Read codebase context first (`forge status`). If requirements, boundaries, or trade-offs are ambiguous, pause and ask 3-5 targeted multiple-choice questions with recommended defaults and lock In-Scope / Out-of-Scope before writing `spec/` and `tasks.md`.
- **Clarified Preparation & Single Decision Gate:** Once intent is clear, chain `investigate`, `spec/`, and `tasks.md` (with File Map and Out-of-Scope), present one unified plan, and ask for execution strategy: Sequential (Single Agent) vs Parallel (`/swarm` or Multi Subagents).
- **Fast Dev Loop (Per Prompt):** Execute tasks in `tasks.md` with strict TDD (Red -> Green -> Refactor) `@covers REQ-...` tags using targeted tests and `forge check --fast`. Do not run full `forge verify` or `forge sync derived` after every prompt on feature branches.
- **Post-Implementation Evidence & Living Guide:** After tasks pass, run `forge evidence plan --change <n>`, confirm case scope with the user (`P0 Critical` / `Full Matrix` / `Skip`), capture real screenshots/recordings or command output (`forge evidence check`), and optionally publish `docs/guides/<capability>.md` (`forge evidence publish`).
- **Workspace Isolation:** All changes must occur on a dedicated feature branch (`forge change new "<title>" --track <A|B|C> --branch`). Never modify code directly on `main` or `master`.
- **Merge Gate & Integration Gate (G5):** Run `forge sync derived`, full `forge verify --change <n>`, `forge check`, and `forge drift --store` once when ready to integrate into `main`, then stop and ask the user whether to merge locally, create a PR, or keep the branch.

## Swarm Execution Protocol (/swarm)

When executing in Parallel via `/swarm`:

- **Trigger Threshold (User-Triggered):** `/swarm` is user-triggered (cannot be auto-invoked by an agent). At the Decision Gate, whenever >= 3 tasks have disjoint `[scope: ...]` boundaries (or for Bootstrap Pass 2 `docs/system/candidates/<topic>.md` and Track C read-only investigation), proactively suggest `/swarm` with a ready-to-paste `/swarm ...` command for the user. If the user selects Parallel without invoking `/swarm`, execute via standard subagents instead. Do not suggest `/swarm` for Track A probes or small sequential Track B changes.
- **Wave Ordering & Workspace Isolation:** Execute `[BLOCKING]` tasks sequentially first. Run concurrent code-editing workers in isolated `workspace: "share"` working copies with disjoint file scopes; run read-only investigators and `@verifier` in `workspace: "inherit"`.
- **Single Writer for Harness Metadata:** Only the Coordinator modifies `changes/<n>/tasks.md`, `changes/<n>/impact.md`, and `docs/system/derived/`. Workers edit only source and test files inside their assigned scope (with `# @covers REQ-...` tests) and post diff summaries plus touched claims on the shared message board.
- **Adversarial @verifier & Safe Landing:** Pair every implementation wave with an independent `@verifier` (cross-model recommended) to audit diffs, verify TDD/`@covers`, and run targeted tests + `forge check --fast`. Always land/merge approved worker changes onto the feature branch before removing (`kill`) any worker so isolated workspaces are never lost.
- **Human Gates Preserved:** Never bypass G1, G4, or G5; run the Merge Gate once on the integrated feature branch and stop at Gate G5.
