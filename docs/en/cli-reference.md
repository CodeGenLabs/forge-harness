[ 🌐 **English** | [Tiếng Việt](../vi/cli-reference.md) | [日本語](../ja/cli-reference.md) ]
---

# CLI Reference

Comprehensive documentation for all subcommands available in the `forge` command-line interface.

---

## Command Summary

| Command | Purpose | Primary Options |
| :--- | :--- | :--- |
| `forge init` | Initialize Forge structure in a project | `--repo <path>`, `--no-skills` |
| `forge install` | Install packaged skills into AI agent hosts | `--global`, `--host <claude\|antigravity\|codex\|all>` |
| `forge doctor` | Diagnose environment and tool dependencies | `--repo <path>` |
| `forge status` | One-screen summary of store, drift, and active changes | `--repo <path>`, `--json` |
| `forge check` | Validate repository integrity, claims, skills & trace | `--repo <path>`, `--scope <store\|derived\|trace\|change\|skills\|candidates>`, `--fast` |
| `forge sync` | Synchronize derived machine-truth tier | `derived`, `--only <file>`, `--amend` |
| `forge bootstrap` | 3-pass brownfield repository onboarding | `derive`, `review`, `seal` |
| `forge claim` | Query, scaffold, and stamp claims | `new <kind>`, `show <id>`, `stamp <id\|--all>` |
| `forge change` | Manage structured change lifecycle | `new [--branch] [--allow-main]`, `list`, `show`, `track` |
| `forge instructions` | Resolve a phase artifact's read contract and template | `<artifact>`, `--change <id>`, `--write [name]` |
| `forge spec` | Fold delta specifications into system store | `fold`, `--change <id>`, `--dry-run` |
| `forge gate` | Evaluate lifecycle checkpoint gates | `<point>`, `--change <id>` |
| `forge impact` | Compute blast radius and claim-touch set | `--change <id>`, `--base <rev>` |
| `forge guard` | Pre-execution command safety and task file-scope guard | `--cmd <cmd>`, `--paths <path>...`, `--change <id>`, `--task <n>` |
| `forge verify` | Execute tests, UI probe, and claim-touch accounting | `--change <id>`, `--fast`, `--sync`, `--amend`, `--no-run`, `--timeout`, `--waive <cond>` |
| `forge evidence` | Plan, initialize, check, and publish functional walkthrough proof | `plan`, `init [--mode <critical\|full\|skip>] [--cases <ids>] [--max <n>]`, `check`, `publish` |
| `forge archive` | Fold spec deltas, restamp claims, and archive change | `--change <id>`, `--amend`, `--dry-run`, `--force`, `--date` |
| `forge drift` | Detect AST anchor staleness and manage drift ledger | `--store`, `--changed`, `--staged`, `--unrecorded`, `record`, `list`, `confirm [--green]`, `resolve`, `waive` |
| `forge fingerprint` | Print normalized AST fingerprint of a file/symbol | `<path>...` |
| `forge reconcile` | Attribute unmanaged drift to commits and open ledger entries | `--since <rev>`, `--head <rev>`, `--record` |
| `forge hooks` | Manage fast AST `pre-commit` or merge-time `pre-push` hook | `status`, `install`, `uninstall`, `--stage <pre-commit\|pre-push>` |
| `forge trace` | Bidirectional traceability lookup for any claim/req ID | `<id>`, `--json` |
| `forge skill` | List, inspect, and export packaged AI agent skills | `list`, `show <name>`, `export [--global] [--host <h>]` |
| `forge report` | Report a bug, crash, or feature request (sanitized) | `--feature`, `--no-browser` |

---

## Detailed Command Documentation

### `forge init`
Initializes `.forge/config.yaml`, workflow schemas, and standard `docs/system/` scaffolding.
```bash
forge init [--repo <path>] [--no-skills]
```
* `--repo`: Target directory (defaults to current directory).
* `--no-skills`: Skip copying `.forge/skills/` into the repository (uses packaged or global skills instead).

### `forge install`
Installs all 10 packaged skills (`forge`, `investigate`, `specify`, `plan-tasks`, `implement`, `capture-evidence`, `curate-knowledge`, `bootstrap`, `interface`, `ui-ux` + companion references and `scripts/probe.mjs`) for AI coding agents:
```bash
# Install ONCE globally into ~/.gemini/config/skills, ~/.claude/skills, ~/.codex/AGENTS.md:
forge install --global

# Or install into the current project workspace (.agent/skills, .claude/skills, AGENTS.md):
forge install [--host <claude|antigravity|codex|all>]
```

### `forge doctor`
Checks Python runtime, Git binary, Tree-sitter parsers, and declared project commands.
```bash
forge doctor
```

### `forge check`
Verifies claim freshness (S1–S18), AST anchor resolution, derived tier freshness, trace integrity, and skill rules.
```bash
forge check [--repo <path>] [--scope <scope>] [--fast]
```
* `--fast`: Fast dev-loop check (`store` and `change` scopes only; skips `derived`, `trace`, `skills`, and `candidates`).

**Exit Codes:**
* `0`: All checks passed, 0 errors.
* `1`: Stale claims, broken anchors, or skill/trace violations detected.

### `forge sync derived`
Recomputes AST dependencies, test mappings, and inventory from Git HEAD.
```bash
forge sync derived [--repo <path>] [--amend]
```
> [!IMPORTANT]
> Always commit your source code changes *first*, then run `forge sync derived` and commit (or `--amend`) the updated `docs/system/derived/` files.

### `forge guard`
Checks shell commands for destructive actions or protected branch commits, and checks target file paths against active task `[scope: ...]` declarations in `tasks.md`:
```bash
forge guard --cmd "pytest -q"
forge guard --change 1 --task 1 --paths src/app.py tests/test_app.py
```
`--task <n>` selects and saves one checkbox task by its one-based position in `tasks.md` (completed tasks count), for that change in the current worktree. When no task is selected and exactly one task is unfinished, the guard uses it automatically. If the saved selection becomes stale, select a task again.

Use exact file names, `src/*.py` for a single directory, or `src/**` (also `src/`) for descendants. Files within the selected change directory are exempt after path resolution. This check runs only when invoked.

### `forge claim`
Scaffolds, inspects, and stamps claims in the system store:
```bash
# Print or append a claim template for a given kind
forge claim new invariant --id INV-refund-cap --title "Refund never exceeds capture" --append

# View one claim as written
forge claim show INV-refund-cap

# Stamp unstamped anchors of a claim at HEAD
forge claim stamp INV-refund-cap
forge claim stamp --all
```

### `forge change` & `forge archive`
Manages changes in `changes/XXXX-name/`:
```bash
# Create a new change workspace on a dedicated branch
forge change new "add-jwt-validation" --track B --branch

# List active changes
forge change list

# Show change status and open gates
forge change show 1

# Archive a completed change
forge archive --change 1 --amend
```

### `forge gate <checkpoint>`
Evaluates whether a change satisfies prerequisites to advance to the next development phase:
```bash
forge gate spec:post --change 1
forge gate impact:post --change 1
forge gate analyze:post --change 1
forge gate implement:pre --change 1
```

### `forge verify`
Runs build, lint, typecheck, test, and UI probe commands configured in `.forge/config.yaml` and reconciles touched claims against git diff:
```bash
forge verify --change 1 [--fast] [--sync] [--amend] [--no-run] [--timeout 900]
```
* `--fast`: Fast dev-loop run (uses `commands.test_fast` when set, skips `ui` and `derived_fresh`); `forge archive` requires a full non-`--fast` pass.
* `--sync` / `--amend`: Auto-sync derived tier before full verification (and fold `derived/` + `verification.json` into `HEAD` with `--amend`).

### `forge evidence`
Plans prioritized test cases (`P0`/`P1`/`P2`), initializes capped or skip-reasoned walkthroughs, verifies captured screenshots/recordings/command output, and turns verified walkthroughs into functional guides:
```bash
forge evidence plan --change 1
forge evidence init --change 1 --mode critical --max 5
forge evidence check --change 1
forge evidence publish --change 1
```
* `--mode`: `critical` (`P0` only, capped at 5 by default), `full` (all prioritized cases), or `skip` (requires `--reason` with `non-visual`, `repetitive-pattern`, `trivial-tweak`, or `env-blocked`).
* `--cases` / `--max`: Select comma-separated case IDs (e.g. `CASE-01,CASE-03`) or override the maximum case count.
* `publish`: Copies referenced local assets to `docs/guides/assets/<capability>/`, writes `docs/guides/<capability>.md`, and updates `docs/guides/README.md`.

---

## 🔒 Privacy & Telemetry Policy

Forge is committed to **Zero Secret Telemetry**:
* 100% of core calculations run offline and locally.
* When reporting issues via `forge report` or during an unexpected crash, all local usernames and paths are scrubbed (`/home/<user>` or `C:\Users\<user>` becomes `~`).
* Nothing is ever submitted silently; you always review and submit issues yourself. For full details, see [PRIVACY.md](https://github.com/CodeGenLabs/forge-harness/blob/main/PRIVACY.md).

## Local task orchestration

- `forge next --json` recommends a step without writing. Select `--change 1` when ambiguous. G5 requires human approval.
- `forge task list --change 1` lists one-based tasks. Use `forge task start --change 1 --task 2` to claim one. Keep both flags for subsequent actions. Use `red --evidence "pytest failed"`, `block --error "awaiting approval"` and `resume`. Both `review` and `done` require operator-supplied `--evidence`. Only done ticks the checkbox.
- `forge resume --change 1 --json` inspects worktree Git metadata without advancing. Recheck branch and task and rerun tests if valid is false.
- `forge context --change 1 --task 2 --budget 1200` estimates one token per four characters. Exit 1 means mandatory material exceeds budget. Omissions list sources and reasons.
- `forge policy --change 1 --profile critical` previews effective rules. Configure `execution.profile` (quick, standard or critical), `execution.triggers` (path globs) and `execution.rules` (additional instructions) in `.forge/config.yaml`. Migrations, ARC/API/DAT anchors and matched paths require track C. Profiles preserve TDD and G5.

### RED / GREEN · Review

Only IDs in the change metadata quality_requirements list opt into the quality gate. The critical profile also requires branch approval. Review decisions are supplied by the reviewer. Repeat --scenario and --evidence for multiple entries. Use scripts/test_runner.py --compare to compare failures with the full suite.

```sh
forge tdd red --change 1 --task 1 --req REQ-demo --node tests/test_app.py::test_app
forge tdd green --change 1 --task 1 --req REQ-demo --node tests/test_app.py::test_app
forge review packet --change 1
forge review spec --change 1 --req REQ-demo --reviewer dev --verdict approve --scenario Demo --evidence tests/test_app.py
forge review technical --change 1 --req REQ-demo --reviewer dev --verdict approve --evidence src/app.py
forge review summary --change 1
forge matrix --change 1 --json
forge health --json
```

### Waves · Lessons

Plan with `forge waves --change 1`. Append `[depends: 1, 2]`, `[contract: API-pay]`, `[scope: src/a.py]` and `[budget: 2]` (files) to task lines as applicable. `forge workers` runs one ready group only with explicit `--parallel --host-allowed` and JSON argv arrays for `--worker` and `--check`. Use a trusted sandbox. Worktrees share the Git object store. Inspect the returned manifest before cleanup. `forge lesson` saves a proposal for human review. The source path is relative to the change. `forge similar` returns advisory history.

```sh
forge lesson --change 1 --req REQ-demo --anchor src/app.py --source tasks.md --text "Validate inputs"
forge similar --change 1 --json
```
