# WORKFLOW.md — Change Lifecycle & Gates

Detailed specification of the **Change Lifecycle** and **Gate Enforcement** in Forge.

---

## 1. Core Principles

1. **The Artifact DAG is Data:**  
   `.forge/schema/<type>.yaml` declares artifacts with explicit dependency relationships (`generates`, `requires`, `reads`). Completion is derived from file existence on disk, eliminating desynchronized status flags.
2. **Gates are Exit Codes:**  
   A gate runs deterministic checks. If any blocking check fails, the CLI returns a non-zero exit code, physically halting the workflow.

---

## 2. The 3-Track Scale Router

Scale classification occurs at the `understand` phase:

| Feature | Track A (Probe) | Track B (Bounded) | Track C (Structural) |
|---|---|---|---|
| **Use Case** | Feasibility checks, spikes, throwaway research. | Contained changes within existing flows; no schema or architecture changes. | New modules, API changes, schema migrations, invariant touches. |
| **Artifacts** | None (chat output). | `proposal.md`, `spec.md` (if logic changes), `tasks.md`. | `proposal.md`, `spec.md`, `flow.md` (if a screen changes), `impact.md`, `design.md` (ADR), `tasks.md`. |
| **Phases** | understand ➔ investigate. | understand ➔ investigate ➔ spec? ➔ tasks ➔ implement ➔ verify ➔ sync ➔ archive. | Full lifecycle DAG from start to finish. |
| **Human Review** | G1. | G1, G5. | G1, G2, G3, G5. |

### Automatic Escalation (One-Way Ratchet)
A change automatically escalates B ➔ C if:
- Blast radius touches any `ARC-`, `API-`, or `DAT-` claim.
- The diff introduces a public route, export, or migration.
- Changed file count exceeds project budget (default > 15 files).

---

## 3. Dedicated Bugfix Workflow
Bugfixes follow a specialized DAG declaring `reproduce.md` as the root mandatory artifact:
- Proves the defect with a reproducible test case before any fix is designed or attempted.
- Downstream planning (`proposal.md`, `tasks.md`) remains blocked until reproduction evidence is documented.

---

## 4. Verification Conditions (`forge verify`)
Before archiving or merging into `main`, `forge verify` evaluates fourteen recorded gate signals covering the definition-of-done conditions:
1. Toolchain commands (`build`, `typecheck`, `lint`, `tests`, `ui`) — fresh exit codes and `duration_ms` (`build` completes before parallel fan-out).
2. `requirement_cover`: Every promised `REQ-*` is discharged by at least one `@covers` test.
3. `claim_evidence`: Every `enforced` claim in the touch set still resolves its declared `evidence:`.
4. `claim_touch`: Every claim in the computed touch set is accounted for in `impact.md` (or Track B `proposal.md`).
5. `functional_evidence`: Either a verified `evidence/walkthrough.md` or a reasoned `skip_evidence` exists (`skipped` in `--fast` mode).
6. `drift`: No open, unwaived drift entries touch the change's claims (waivable via `--waive drift`).
7. `debt`: Checks new debt against the change base.
8. `derived_fresh`: `docs/system/derived/` regenerates to a no-op (`forge sync derived`).
9. `no_new_skips`: Compares skipped test identities with an approved baseline.
10. `input_freshness` compares the verified inputs before and after the run and again when reusing the report.

```yaml
verification:
  required_pending: [no_new_skips]
```
Allowed names are `debt` and `no_new_skips`. The default is `[]`: pending conditions are advisory and a pass may include them. Required pending conditions make the result unproven (exit 1); invalid policy also makes it unproven. A `fail` always fails; `unavailable` is unproven; a declared command set to `none` is `skipped`. Only `debt` and `drift` may be waived; required pending conditions cannot. JSON reports `pending`, `advisory_pending`, `blocking_pending`, and `policy_error`. `--fast` and stale reports block archive; `--force` still records blockers.

### Fast Dev Loop vs. Merge Gate
With `workflow.verify_on_merge_only: true` (the default), feature-branch iteration runs targeted tests and `forge check --fast` (or `forge verify --fast`, which skips `ui`, `functional_evidence`, `derived_fresh`, and `input_freshness`). Full `forge verify --sync` and `forge sync derived` run once at the Merge Gate before merging or archiving (`forge archive` rejects `--fast` reports).

---

## 5. Adaptive Clarify Gate & Functional Evidence Guides
- **Adaptive Clarify Gate (`forge` skill):** Before drafting specs or tasks, inspect repository context (`forge status`) and run a 5-axis Ambiguity Scan. When requirements or boundaries remain open, pause and ask 3-5 targeted multiple-choice questions with defaults and lock **In-Scope / Out-of-Scope**.
- **Post-Implementation Evidence (`forge evidence`):** After tasks pass, run `forge evidence plan --change <N>` to detect surface (`web`, `hybrid`, `api`, `cli`, `library`) and prioritize cases (`P0`/`P1`/`P2`). The agent decides autonomously to capture 3-5 representative cases (`--cases`/`--max`, running primary `web`/`hybrid` flows from the entry point across Desktop `1440x900` and Mobile `375x812`) OR skip via `--mode skip --reason "<category>: <why>"` (`non-visual`, `repetitive-pattern`, `trivial-tweak`, `env-blocked`), fixes in-scope defects with regression tests, logs out-of-scope defects under `## Incidental Findings` for Gate G5, verifies with `forge evidence check --change <N>`, and publishes `docs/guides/` via `forge evidence publish --change <N>` for new user-facing capabilities.

### Evidence for debt, skips and claim rules

Full verification compares unchecked Markdown tasks in `docs/system/DEBT.md` and Python comment markers (TODO, FIXME, HACK, XXX) with the change base. Moving an item in the same file does not introduce debt. Projects without a ledger keep debt pending.

With `.forge/skip-baseline.json`, the test command must write fresh JUnit XML to `FORGE_JUNIT_XML`. The full runner does this automatically. Populate the baseline's `skipped` array with approved `classname::name` identities, including parameters, from a trusted full run. A new identity fails even if the count stays equal. Expanding the baseline in the same change cannot hide a new skip. Missing results are unproven. Fast runs and projects without a baseline keep this check pending.

Each YAML file in `.forge/rules/` binds a ratified `claim` to a Python `path` and function `symbol`. The function needs a matching `forge:<ID>` comment. The first occurrences of the calls listed in `order` must follow source order. This static check complements runtime tests. Rule errors block verification and archive, including when ledger drift is waived.
