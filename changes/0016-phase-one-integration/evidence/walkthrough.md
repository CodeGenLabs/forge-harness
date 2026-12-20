# Functional Evidence - Phase one integration

| Field | Value |
| --- | --- |
| Change | `0016-phase-one-integration` |
| Mode | `full` (44/44 cases) |
| Surface | `cli` (terminal-transcript, command-output) |
| Guide Target | `docs/guides/guard.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-guard-task-scope` | Isolate two unfinished tasks | PASS |
| CASE-02 | P1 | `REQ-guard-task-scope` | Missing selection and scope | PASS |
| CASE-03 | P2 | `REQ-guard-task-scope` | Completed or edited task | PASS |
| CASE-04 | P2 | `REQ-guard-task-scope` | Legacy single task and own artifacts | PASS |
| CASE-05 | P2 | `REQ-guard-task-scope` | Canonical paths | PASS |
| CASE-06 | P2 | `REQ-guard-task-scope` | Linked worktrees | PASS |
| CASE-07 | P1 | `REQ-guard-task-scope` | Ambiguous change | PASS |
| CASE-08 | P0 | `REQ-host-skill-command` | Read a packaged skill | PASS |
| CASE-09 | P1 | `REQ-host-skill-command` | Reject a missing skill | PASS |
| CASE-10 | P2 | `REQ-host-skill-command` | Keep a repository-local path | PASS |
| CASE-11 | P0 | `REQ-change-atomic-open` | Existing branch | PASS |
| CASE-12 | P1 | `REQ-change-atomic-open` | Invalid workflow | PASS |
| CASE-13 | P1 | `REQ-change-atomic-open` | Metadata failure | PASS |
| CASE-14 | P1 | `REQ-change-atomic-open` | Concurrent requests | PASS |
| CASE-15 | P2 | `REQ-change-atomic-open` | Normal creation | PASS |
| CASE-16 | P0 | `REQ-verify-input-freshness` | Committed source changes | PASS |
| CASE-17 | P2 | `REQ-verify-input-freshness` | Workspace inputs change | PASS |
| CASE-18 | P2 | `REQ-verify-input-freshness` | Report publication | PASS |
| CASE-19 | P1 | `REQ-verify-input-freshness` | Invalid report | PASS |
| CASE-20 | P2 | `REQ-verify-input-freshness` | Changes during verification | PASS |
| CASE-21 | P2 | `REQ-verify-input-freshness` | Explicit archive exception | PASS |
| CASE-22 | P0 | `REQ-verify-pending-policy` | Advisory default | PASS |
| CASE-23 | P1 | `REQ-verify-pending-policy` | Required pending | PASS |
| CASE-24 | P1 | `REQ-verify-pending-policy` | Waiver conflict | PASS |
| CASE-25 | P1 | `REQ-verify-pending-policy` | Invalid policy | PASS |
| CASE-26 | P2 | `REQ-verify-pending-policy` | Valid waiver or skipped command | PASS |
| CASE-27 | P1 | `REQ-verify-pending-policy` | Failure precedence | PASS |
| CASE-28 | P1 | `REQ-verify-pending-policy` | Fast and stale evidence | PASS |
| CASE-29 | P1 | `REQ-verify-pending-policy` | Inconsistent policy summary | PASS |
| CASE-30 | P0 | `REQ-portable-python-command` | Windows interpreter with spaces | PASS |
| CASE-31 | P2 | `REQ-portable-python-command` | Linux interpreter with spaces | PASS |
| CASE-32 | P1 | `REQ-portable-python-command` | Execution failures | PASS |
| CASE-33 | P2 | `REQ-portable-python-command` | Targeted evidence | PASS |
| CASE-34 | P2 | `REQ-portable-python-command` | Doctor and legacy declarations | PASS |
| CASE-35 | P0 | `REQ-portable-test-runner` | Fast versus full | PASS |
| CASE-36 | P2 | `REQ-portable-test-runner` | No xdist | PASS |
| CASE-37 | P0 | `REQ-ci-lifecycle` | Branch isolation | PASS |
| CASE-38 | P2 | `REQ-ci-lifecycle` | Portable tests | PASS |
| CASE-39 | P1 | `REQ-ci-lifecycle` | Fast report | PASS |
| CASE-40 | P2 | `REQ-ci-lifecycle` | Evidence and full verification | PASS |
| CASE-41 | P2 | `REQ-ci-lifecycle` | Stale report | PASS |
| CASE-42 | P2 | `REQ-ci-lifecycle` | Required pending policy | PASS |
| CASE-43 | P1 | `REQ-ci-lifecycle` | Matrix logging | PASS |
| CASE-44 | P0 | `REQ-phase-one` | Combined CLI | PASS |

## Captured Walkthrough

Cases 01–43 preserve original feature runs before integration. Case 44 and the [combined lifecycle run](assets/integration.log) were executed on the integrated checkout.

#### F01 source: 0009-f01-align-generated-skill-instructions-with-cli


#### F02 source: 0010-f02-atomic-branch-and-change-creation


#### F03 source: 0011-f03-verification-input-freshness
Actual CLI excerpts from temporary Git repositories built with the test_lifecycle project fixture. Commands ran via python -m forge. Each edit in CASE-02 was restored before the next.

#### F04 source: 0012-f04-active-task-scope
Real python -m forge invocations in a temporary Git fixture. Paths abbreviated. Primary and second share a commit containing these checkbox tasks (fixture-only requirement IDs omitted). CASE-02 additionally removes the scope. CASE-03 changes the first scope, then completes the first task. CASE-04 starts with task 1 complete and no stored selection.

~~~markdown
- [ ] Checkout
  [scope: src/checkout/**, .settings/local.json]
- [ ] Payment [scope: src/payment/**]
~~~

#### F05 source: 0013-f05-pending-verification-policy
Real python -m forge output excerpts in a temporary Git project built with the test_lifecycle fixture. JSON shows selected fields. The same CLI reports were checked against verification.json. Order: 01, 05, 07, 02, 08, 03, 04, 06.

#### F06 source: 0014-f06-portable-test-commands
Real execution excerpts from Windows (Python 3.13.7) and Ubuntu 22.04 under WSL (Python 3.12.16). Temporary roots are abbreviated. Each OS ran the same command templates. CASE-01 to CASE-04 use the runner APIs and a virtual environment under a path with spaces. CASE-05 and CASE-06 use python -m forge with the lifecycle fixture, the repository runner and the two test commands copied from .forge/config.yaml. The tracked module src/forge/target.py changed after the fixture commit. Only test_target and test_other write marker files. Windows limits pytest-xdist auto workers to two. Linux has no xdist. Full verification here covers the disposable fixture only.

#### F07 source: 0015-f07-lifecycle-integration-ci
Each excerpt below comes from a local execution of `python scripts/ci_lifecycle.py --log <path>` in a separate disposable repository. Linux ran on Ubuntu 22.04 via WSL. Windows ran natively. Each log identifies the Python version and records commands and exit codes. The interpreter is displayed as python. The CI wiring and artifact names were tested locally. No hosted workflow was dispatched.

- [Linux 3.11.18](assets/Ubuntu-py3.11.log)
- [Linux 3.12.16](assets/Ubuntu-py3.12.log)
- [Windows 3.11.18](assets/Windows-py3.11.log)
- [Windows 3.12.16](assets/Windows-py3.12.log)
- [Expected failure with the legacy path](assets/negative-legacy.log)

For the negative run only, a test wrapper replaced the fast command's interpreter with the former Windows path in a fixture without a virtual environment. The probe stopped on the expected test execution error and retained its log. The working configuration stayed unchanged.

### CASE-01 - Isolate two unfinished tasks

- **Priority:** `P0`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given checkout and payment scopes on separate unchecked tasks
  - When task 1 is selected and payment is checked later
  - Then checkout passes and payment fails with guard.out_of_scope
- **Captured Proof:**
  ```text
  $ forge guard --change 1 --task 1 --paths src/checkout/cart.py --repo <primary>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --paths src/payment/pay.py --repo <primary>
  ERROR   guard.out_of_scope           src/payment/pay.py
          src/payment/pay.py is outside task 1 (src/checkout/**, .settings/local.json)
          fix: check changes/0001-scoped-tasks/tasks.md and select the intended task with --task N
  exit 1
  $ forge guard --change 1 --paths src/checkout/cart.py --repo <primary>
  ok - guard passed.
  exit 0
  ```
- **Result:** PASS

### CASE-02 - Missing selection and scope

- **Priority:** `P1`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given multiple pending tasks without selection or one unscoped task
  - When checking an ordinary source file
  - Then Forge blocks and gives corrective guidance
- **Captured Proof:**
  ```text
  $ forge guard --change 1 --paths src/checkout/cart.py --repo <primary>
  ERROR   guard.task_required          changes/0001-scoped-tasks/tasks.md
          select one unfinished task
          fix: choose an unfinished scoped task: forge guard --change 1 --task N (count all checkboxes starting at 1)
  exit 1
  $ forge guard --change 1 --paths src/checkout/cart.py --repo <primary>
  ERROR   guard.task_required          changes/0001-scoped-tasks/tasks.md
          task 1 has no [scope: ...] declaration
          fix: choose an unfinished scoped task: forge guard --change 1 --task N (count all checkboxes starting at 1)
  exit 1
  ```
- **Result:** PASS

### CASE-03 - Completed or edited task

- **Priority:** `P2`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given a persisted selection
  - When the task is completed, reordered or its declaration changes
  - Then no ordinary file is authorized until explicit reselection
- **Captured Proof:**
  ```text
  $ forge guard --change 1 --paths src/payment/pay.py --repo <primary>
  ERROR   guard.task_required          changes/0001-scoped-tasks/tasks.md
          saved task has changed or moved
          fix: choose an unfinished scoped task: forge guard --change 1 --task N (count all checkboxes starting at 1)
  exit 1
  $ forge guard --change 1 --paths src/payment/pay.py --repo <primary>
  ERROR   guard.task_required          changes/0001-scoped-tasks/tasks.md
          task 1 is complete
          fix: choose an unfinished scoped task: forge guard --change 1 --task N (count all checkboxes starting at 1)
  exit 1
  $ forge guard --change 1 --task 2 --paths src/payment/pay.py --repo <primary>
  ok - guard passed.
  exit 0
  ```
- **Result:** PASS

### CASE-04 - Legacy single task and own artifacts

- **Priority:** `P2`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given no stored selection
  - When one unchecked task remains or the caller edits an artifact under the chosen change
  - Then the sole scope is usable and own artifacts remain editable
- **Captured Proof:**
  ```text
  $ forge guard --change 1 --paths src/payment/pay.py --repo <primary>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --paths changes/0001-scoped-tasks/tasks.md --repo <primary>
  ok - guard passed.
  exit 0
  ```
- **Result:** PASS

### CASE-05 - Canonical paths

- **Priority:** `P2`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given a declared scope including a dot directory
  - When absolute paths, Windows separators, dot segments or paths leaving the repository are checked
  - Then only paths inside the repository and authorized scope pass
- **Captured Proof:**
  ```text
  $ forge guard --change 1 --task 1 --paths <primary>\src\checkout\cart.py src\checkout\cart.py ./.settings/local.json --repo <primary>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --paths src/checkout/../payment/pay.py --repo <primary>
  ERROR   guard.out_of_scope           src/payment/pay.py
          src/payment/pay.py is outside task 1 (src/checkout/**, .settings/local.json)
          fix: check changes/0001-scoped-tasks/tasks.md and select the intended task with --task N
  exit 1
  $ forge guard --change 1 --paths ../outside.py --repo <primary>
  ERROR   guard.out_of_scope           ../outside.py
          invalid path or outside the repository
          fix: use a file inside the repository
  exit 1
  $ forge guard --change 1 --paths settings/local.json --repo <primary>
  ERROR   guard.out_of_scope           settings/local.json
          settings/local.json is outside task 1 (src/checkout/**, .settings/local.json)
          fix: check changes/0001-scoped-tasks/tasks.md and select the intended task with --task N
  exit 1
  ```
- **Result:** PASS

### CASE-06 - Linked worktrees

- **Priority:** `P2`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given two worktrees with the same change
  - When each selects a different task
  - Then neither selection affects the other or creates tracked state
- **Captured Proof:**
  ```text
  $ forge guard --change 1 --task 1 --repo <primary>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --task 2 --repo <second>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --paths src/checkout/cart.py --repo <primary>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --paths src/payment/pay.py --repo <primary>
  ERROR   guard.out_of_scope           src/payment/pay.py
          src/payment/pay.py is outside task 1 (src/checkout/**, .settings/local.json)
          fix: check changes/0001-scoped-tasks/tasks.md and select the intended task with --task N
  exit 1
  $ forge guard --change 1 --paths src/payment/pay.py --repo <second>
  ok - guard passed.
  exit 0
  $ forge guard --change 1 --paths src/checkout/cart.py --repo <second>
  ERROR   guard.out_of_scope           src/checkout/cart.py
          src/checkout/cart.py is outside task 2 (src/payment/**)
          fix: check changes/0001-scoped-tasks/tasks.md and select the intended task with --task N
  exit 1
  git status --porcelain: empty in both worktrees
  ```
- **Result:** PASS

### CASE-07 - Ambiguous change

- **Priority:** `P1`
- **Requirement:** `REQ-guard-task-scope`
- **Steps:**
  - Given more than one open change
  - When paths are checked without identifying a change
  - Then Forge blocks and requests a change identifier
- **Captured Proof:**
  ```text
  $ forge guard --paths src/checkout/cart.py --repo <primary>
  ERROR   guard.change_required        .
          path checks require one open change
          fix: specify --change <id>
  exit 1
  $ forge guard --change 1 --paths src/checkout/cart.py --repo <primary>
  ok - guard passed.
  exit 0
  ```
- **Result:** PASS

### CASE-08 - Read a packaged skill

- **Priority:** `P0`
- **Requirement:** `REQ-host-skill-command`
- **Steps:**
  - Given a pointer export backed by packaged skills
  - When a reader substitutes investigate in the displayed command
  - Then forge skill show investigate succeeds and prints that skill
- **Captured Proof:**
  ```text
  $ forge skill export --host agents-md --repo <fixture>
  written    AGENTS.md
             AGENTS.md
  exit 0
  AGENTS.md excerpt: syntax; the mechanism lives in the `forge` CLI. Read packaged skills with `forge skill show <name>`.
  $ forge skill show investigate --repo <fixture>
  ---
  name: investigate
  phase: investigate
  description: >
  ... (excerpt)
  exit 0
  ```
- **Result:** PASS

### CASE-09 - Reject a missing skill

- **Priority:** `P1`
- **Requirement:** `REQ-host-skill-command`
- **Steps:**
  - Given the same packaged pointer
  - When a reader supplies an unknown skill name
  - Then Forge reports an error and exits with a nonzero status
- **Captured Proof:**
  ```text
  $ forge skill show nonesuch --repo <fixture>
  forge: no skill named 'nonesuch'; found: bootstrap, capture-evidence, curate-knowledge, forge, implement, interface, investigate, plan-tasks, specify, ui-ux
  exit 2
  ```
- **Result:** PASS

### CASE-10 - Keep a repository-local path

- **Priority:** `P2`
- **Requirement:** `REQ-host-skill-command`
- **Steps:**
  - Given a repository with its own .forge/skills directory
  - When a pointer is exported
  - Then the reader sees the relative skill directory instead of the packaged fallback
- **Captured Proof:**
  ```text
  Fixture: copied investigate/SKILL.md into .forge/skills/investigate/
  $ forge skill export --host agents-md --repo <fixture>
  updated    AGENTS.md
             AGENTS.md
  exit 0
  AGENTS.md excerpt: syntax; the mechanism lives in the `forge` CLI. Read them in `.forge/skills`.
  ```
- **Result:** PASS

### CASE-11 - Existing branch

- **Priority:** `P0`
- **Requirement:** `REQ-change-atomic-open`
- **Steps:**
  - Given a repository with a colliding branch and user edits
  - When a user requests that branch with change new --branch
  - Then the command fails without changing HEAD, status, existing refs or change files
- **Captured Proof:**
  ```text
  $ forge change new sample --branch
  forge: branch change/0001-sample already exists
  exit 2
  Unchanged HEAD / refs / status: ['?? notes.txt', '0359346de8cde9a5112aac82aedd9edd439a98aa refs/heads/change/0001-sample\n0359346de8cde9a5112aac82aedd9edd439a98aa refs/heads/main', 'main', '0359346de8cde9a5112aac82aedd9edd439a98aa']
  ```
- **Result:** PASS

### CASE-12 - Invalid workflow

- **Priority:** `P1`
- **Requirement:** `REQ-change-atomic-open`
- **Steps:**
  - Given an unknown workflow
  - When a change is requested
  - Then the command fails before creating a branch or metadata
- **Captured Proof:**
  ```text
  $ forge change new other --branch --workflow unknown-workflow
  forge: no workflow named 'unknown-workflow': .forge/schema/unknown-workflow.yaml does not exist and the kernel ships only bugfix, feature
  exit 2
  Unchanged HEAD / refs / status: ['?? notes.txt', '0359346de8cde9a5112aac82aedd9edd439a98aa refs/heads/change/0001-sample\n0359346de8cde9a5112aac82aedd9edd439a98aa refs/heads/main', 'main', '0359346de8cde9a5112aac82aedd9edd439a98aa']
  ```
- **Result:** PASS

### CASE-13 - Metadata failure

- **Priority:** `P1`
- **Requirement:** `REQ-change-atomic-open`
- **Steps:**
  - Given checkout succeeded
  - When metadata cannot be written
  - Then no partial change is published and Forge restores the original checkout when safe or reports a recovery action without discarding user data
- **Captured Proof:**
  ```text
  Inject OSError after partial staging write. Assert checkout, refs and user files unchanged.
  $ python -m pytest -o addopts= -q tests/test_change.py::test_atomic_open_preserves_checkout[metadata]
  .                                                                        [100%]
  1 passed in 5.84s
  exit 0
  ```
- **Result:** PASS

### CASE-14 - Concurrent requests

- **Priority:** `P1`
- **Requirement:** `REQ-change-atomic-open`
- **Steps:**
  - Given two local workers competing for one change number
  - When they open changes concurrently
  - Then at most one owns the number and the other receives a different number or an actionable error
- **Captured Proof:**
  ```text
  Two concurrent processes in linked worktrees, shared Git directory.
  a $ forge change new a --branch
  created    changes/0002-a/
  track      C
  branch     change/0002-a
  artifacts  proposal, spec, flow, impact, design, tasks, verification, evidence
  exit 0
  b $ forge change new b --branch
  forge: change creation busy; retry later. If interrupted, confirm no creator is running before removing <fixture>\a\.git\forge-change-new.lock
  exit 2
  retry $ forge change new b --branch
  created    changes/0003-b/
  track      C
  branch     change/0003-b
  artifacts  proposal, spec, flow, impact, design, tasks, verification, evidence
  exit 0
  Published: ['0002-a', '0003-b']
  ```
- **Result:** PASS

### CASE-15 - Normal creation

- **Priority:** `P2`
- **Requirement:** `REQ-change-atomic-open`
- **Steps:**
  - Given an available branch and valid workflow
  - When the user creates a branched change
  - Then the matching branch is active and its metadata is readable
- **Captured Proof:**
  ```text
  $ forge change new normal --branch
  created    changes/0004-normal/
  track      C
  branch     change/0004-normal
  artifacts  proposal, spec, flow, impact, design, tasks, verification, evidence
  exit 0
  Active branch: change/0004-normal
  created: '2026-12-20'
  title: normal
  track: C
  workflow: feature
  ```
- **Result:** PASS

### CASE-16 - Committed source changes

- **Priority:** `P0`
- **Requirement:** `REQ-verify-input-freshness`
- **Steps:**
  - Given a full pass and a successful archive preview
  - When a source edit is committed
  - Then both consumers reject the stale report before folding
- **Captured Proof:**
  ```text
  $ forge archive --change 1 --dry-run --repo <fixture>
  would move  changes/0001-refund-support -> changes/archive/2026-12-20-0001-refund-support
  exit 0
  Committed src/pay.py at b17d117d7109ca608673ea30f8d9d90f4a9c5bbb
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: stale verification report; changed inputs: head, index, workspace
           fix: forge verify --change 1 --sync
  exit 1
  $ forge archive --change 1 --dry-run --repo <fixture>
         stale verification report; changed inputs: head, index, workspace
         fix: forge verify --change 1 --sync
  exit 1
  ```
- **Result:** PASS

### CASE-17 - Workspace inputs change

- **Priority:** `P2`
- **Requirement:** `REQ-verify-input-freshness`
- **Steps:**
  - Given a full pass
  - When a test, spec, config, workflow, source or evidence changes in the workspace or index
  - Then each input invalidates the pass independently
- **Captured Proof:**
  ```text
  Modified src/pay.py
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: stale verification report; changed inputs: workspace
           fix: forge verify --change 1 --sync
  exit 1
  Modified tests/test_pay.py
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: stale verification report; changed inputs: workspace
           fix: forge verify --change 1 --sync
  exit 1
  Modified .forge/config.yaml
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: stale verification report; changed inputs: workspace
           fix: forge verify --change 1 --sync
  exit 1
  Modified .forge/schema/feature.yaml
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: stale verification report; changed inputs: workspace
           fix: forge verify --change 1 --sync
  exit 1
  Modified changes/0001-refund-support/spec/payments/spec.md
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: stale verification report; changed inputs: workspace
           fix: forge verify --change 1 --sync
  exit 1
  ```
- **Result:** PASS

### CASE-18 - Report publication

- **Priority:** `P2`
- **Requirement:** `REQ-verify-input-freshness`
- **Steps:**
  - Given a full pass
  - When the report alone is written, committed or amended with current derived outputs
  - Then the same verified inputs remain acceptable
- **Captured Proof:**
  ```text
  $ forge archive --change 1 --dry-run --repo <fixture>
  would move  changes/0001-refund-support -> changes/archive/2026-12-20-0001-refund-support
  exit 0
  $ forge gate verify:post --change 1 --repo <fixture>
  pass     verify.definition_of_done
  exit 0
  $ forge verify --change 1 --amend --repo <fixture>
    pass         input_freshness
  verdict: pass
  amended  derived tier and changes/0001-refund-support/verification.json into HEAD (b4a6b28955)
  exit 0
  $ forge archive --change 1 --dry-run --repo <fixture>
  would move  changes/0001-refund-support -> changes/archive/2026-12-20-0001-refund-support
  exit 0
  ```
- **Result:** PASS

### CASE-19 - Invalid report

- **Priority:** `P1`
- **Requirement:** `REQ-verify-input-freshness`
- **Steps:**
  - Given a legacy, malformed, incomplete, wrong-change or fast report
  - When a consumer checks it
  - Then it blocks and explains how to rerun full verification
- **Captured Proof:**
  ```text
  Input: malformed
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: no verification report; nothing has been verified at this point
           fix: forge verify --change 1
  exit 1
  Input: legacy
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: incomplete, incompatible or wrong-change verification report
           fix: forge verify --change 1 --sync
  exit 1
  Input: wrong change
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: incomplete, incompatible or wrong-change verification report
           fix: forge verify --change 1 --sync
  exit 1
  Input: fast
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: verification report was produced with --fast; run full verification
           fix: forge verify --change 1 --sync
  exit 1
  ```
- **Result:** PASS

### CASE-20 - Changes during verification

- **Priority:** `P2`
- **Requirement:** `REQ-verify-input-freshness`
- **Steps:**
  - Given a full verification in progress
  - When a command modifies a checked input
  - Then the run cannot report a pass
- **Captured Proof:**
  ```text
  Configured test creates new.py while running.
  $ forge verify --change 1 --repo <fixture>
    fail         input_freshness    inputs changed during verification; rerun full verification
  verdict: fail
  exit 1
  ```
- **Result:** PASS

### CASE-21 - Explicit archive exception

- **Priority:** `P2`
- **Requirement:** `REQ-verify-input-freshness`
- **Steps:**
  - Given a stale report
  - When the user explicitly forces archive
  - Then the recorded blockers include the verification condition
- **Captured Proof:**
  ```text
  $ forge archive --change 1 --force --date 2026-09-11 --repo <fixture>
  archived    changes/archive/2026-09-11-0001-refund-support
  exit 0
  Archived metadata excerpt:
  archived_with_blockers:
  - verify.definition_of_done
  ```
- **Result:** PASS

### CASE-22 - Advisory default

- **Priority:** `P0`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given no verification policy and otherwise passing checks
  - When full verification runs
  - Then it exits zero with a warning, both pending names and an eligible fresh report
- **Captured Proof:**
  ```text
  $ forge verify --change 1 --repo <fixture>
  verdict: pass
  warning: still unchecked by this kernel: debt, no_new_skips
  exit 0
  $ forge verify --change 1 --json --repo <fixture>
  {"mode": "full", "verdict": "pass", "pending": ["debt", "no_new_skips"], "advisory_pending": ["debt", "no_new_skips"], "blocking_pending": [], "policy_error": null, "skipped": ["ui"], "waived": [], "failing": []}
  exit 0
  $ forge archive --change 1 --dry-run --repo <fixture>
  would move  changes/0001-refund-support -> changes/archive/2026-12-20-0001-refund-support
  exit 0
  ```
- **Result:** PASS

### CASE-23 - Required pending

- **Priority:** `P1`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given verification.required_pending lists no_new_skips
  - When a report still shows no_new_skips pending
  - Then the CLI exits nonzero with unproven and both verify:post and archive reject it
- **Captured Proof:**
  ```text
  verification.required_pending = [no_new_skips]
  $ forge verify --change 1 --repo <fixture>
  verdict: unproven
  required but unchecked: no_new_skips
  warning: still unchecked by this kernel: debt
  exit 1
  $ forge verify --change 1 --json --repo <fixture>
  {"mode": "full", "verdict": "unproven", "pending": ["debt", "no_new_skips"], "advisory_pending": ["debt"], "blocking_pending": ["no_new_skips"], "policy_error": null, "skipped": ["ui"], "waived": [], "failing": []}
  exit 1
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: verification verdict is 'unproven'; required but unchecked: no_new_skips (not blocking: debt - the kernel owes those)
           fix: fix what failed and re-run `forge verify --change 1`. Tests passing is one of eight conditions, not the condition
  exit 1
  $ forge archive --change 1 --dry-run --repo <fixture>
         verification verdict is 'unproven'; required but unchecked: no_new_skips (not blocking: debt - the kernel owes those)
         fix: fix what failed and re-run `forge verify --change 1`. Tests passing is one of eight conditions, not the condition
  exit 1
  ```
- **Result:** PASS

### CASE-24 - Waiver conflict

- **Priority:** `P1`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given debt is required and still pending
  - When the caller requests a debt waiver
  - Then the report retains pending, records no applied debt waiver and explains the conflict
- **Captured Proof:**
  ```text
  verification.required_pending = [debt]
  $ forge verify --change 1 --json --waive debt --repo <fixture>
  {"mode": "full", "verdict": "unproven", "pending": ["debt", "no_new_skips"], "advisory_pending": ["no_new_skips"], "blocking_pending": ["debt"], "policy_error": "cannot waive required checks: debt", "skipped": ["ui"], "waived": [], "failing": []}
  exit 1
  $ forge archive --change 1 --dry-run --repo <fixture>
         verification verdict is 'unproven'; cannot waive required checks: debt; required but unchecked: debt (not blocking: no_new_skips - the kernel owes those)
         fix: fix what failed and re-run `forge verify --change 1`. Tests passing is one of eight conditions, not the condition
  exit 1
  ```
- **Result:** PASS

### CASE-25 - Invalid policy

- **Priority:** `P1`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given a malformed list or unknown pending condition
  - When verification runs
  - Then it reports a configuration problem and cannot pass
- **Captured Proof:**
  ```text
  verification.required_pending = [typo]
  $ forge verify --change 1 --json --repo <fixture>
  {"mode": "full", "verdict": "unproven", "pending": ["debt", "no_new_skips"], "advisory_pending": ["debt", "no_new_skips"], "blocking_pending": [], "policy_error": "verification.required_pending must be a list of debt and/or no_new_skips", "skipped": ["ui"], "waived": [], "failing": []}
  exit 1
  $ forge gate verify:post --change 1 --repo <fixture>
           fix: fix what failed and re-run `forge verify --change 1`. Tests passing is one of eight conditions, not the condition
  exit 1
  ```
- **Result:** PASS

### CASE-26 - Valid waiver or skipped command

- **Priority:** `P2`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given optional debt and an explicitly absent UI command
  - When debt is waived
  - Then the report distinguishes waived, skipped and advisory checks
- **Captured Proof:**
  ```text
  $ forge verify --change 1 --json --waive debt --repo <fixture>
  {"mode": "full", "verdict": "pass", "pending": ["no_new_skips"], "advisory_pending": ["no_new_skips"], "blocking_pending": [], "policy_error": null, "skipped": ["ui"], "waived": ["debt"], "failing": []}
  exit 0
  $ forge gate verify:post --change 1 --repo <fixture>
  pass     verify.definition_of_done
  exit 0
  ```
- **Result:** PASS

### CASE-27 - Failure precedence

- **Priority:** `P1`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given a required pending check and a failing command
  - When verification runs
  - Then fail takes precedence and both causes remain visible
- **Captured Proof:**
  ```text
  verification.required_pending = [debt]; test command exits 1
  $ forge verify --change 1 --json --repo <fixture>
  {"mode": "full", "verdict": "fail", "pending": ["debt", "no_new_skips"], "advisory_pending": ["no_new_skips"], "blocking_pending": ["debt"], "policy_error": null, "skipped": ["ui"], "waived": [], "failing": ["tests"]}
  exit 1
  $ forge archive --change 1 --dry-run --repo <fixture>
         verification verdict is 'fail'; required but unchecked: debt; failing: tests (not blocking: no_new_skips - the kernel owes those)
         fix: fix what failed and re-run `forge verify --change 1`. Tests passing is one of eight conditions, not the condition
  exit 1
  ```
- **Result:** PASS

### CASE-28 - Fast and stale evidence

- **Priority:** `P1`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given a fast pass or a full report recorded before a policy edit
  - When archive is requested
  - Then existing fast and freshness protections still block archive
- **Captured Proof:**
  ```text
  $ forge verify --change 1 --fast --repo <fixture>
    skipped      ui                 skipped in --fast mode; run full forge verify before merging
    skipped      functional_evidence deferred in --fast mode; run capture-evidence before full merge-gate verify
    skipped      derived_fresh      deferred in --fast mode; run forge sync derived and full forge verify before merging
  verdict: pass
  warning: still unchecked by this kernel: debt, no_new_skips
  exit 0
  $ forge archive --change 1 --dry-run --repo <fixture>
         verification report was produced with --fast; run full verification
         fix: forge verify --change 1 --sync
  exit 1
  $ forge verify --change 1 --repo <fixture>
  verdict: pass
  warning: still unchecked by this kernel: debt, no_new_skips
  exit 0
  verification.required_pending = [no_new_skips]
  $ forge archive --change 1 --dry-run --repo <fixture>
         stale verification report; changed inputs: workspace
         fix: forge verify --change 1 --sync
  exit 1
  ```
- **Result:** PASS

### CASE-29 - Inconsistent policy summary

- **Priority:** `P1`
- **Requirement:** `REQ-verify-pending-policy`
- **Steps:**
  - Given a report edited to claim pass despite a mandatory pending condition
  - When a consumer reads the report
  - Then both consumers block the unsupported pass
- **Captured Proof:**
  ```text
  Starting from CASE-02, change verdict to pass and move the required name to advisory_pending.
  $ forge gate verify:post --change 1 --repo <fixture>
           ERROR changes/0001-refund-support/verification.json: required but unchecked: no_new_skips
           fix: forge verify --change 1 --sync
  exit 1
  $ forge archive --change 1 --dry-run --repo <fixture>
         required but unchecked: no_new_skips
         fix: forge verify --change 1 --sync
  exit 1
  Also claim that no_new_skips passed and remove it from both pending lists.
  $ forge archive --change 1 --dry-run --repo <fixture>
         unsupported pass for unmeasured condition: no_new_skips
         fix: forge verify --change 1 --sync
  exit 1
  ```
- **Result:** PASS

### CASE-30 - Windows interpreter with spaces

- **Priority:** `P0`
- **Requirement:** `REQ-portable-python-command`
- **Steps:**
  - Given a Windows project or interpreter path containing spaces
  - When a portable command receives quoted arguments
  - Then the program runs from the repository root with each argument intact
- **Captured Proof:**
  ```text
  Windows
  Python 3.13.7 / Windows
  $ verify._run: {python} "probe script.py" "two words" "x&y" ""
  exit 0
  interpreter: <temp>\space project\.venv\Scripts\python.exe
  cwd: <temp>\space project
  argv: ['two words', 'x&y', '']
  ```
- **Result:** PASS

### CASE-31 - Linux interpreter with spaces

- **Priority:** `P2`
- **Requirement:** `REQ-portable-python-command`
- **Steps:**
  - Given the same configuration on Linux
  - When the portable command runs
  - Then the runner receives the same arguments and working directory semantics
- **Captured Proof:**
  ```text
  Linux
  Python 3.12.16 / Linux
  $ verify._run: {python} "probe script.py" "two words" "x&y" ""
  exit 0
  interpreter: <temp>/space project/.venv/bin/python
  cwd: <temp>/space project
  argv: ['two words', 'x&y', '']
  ```
- **Result:** PASS

### CASE-32 - Execution failures

- **Priority:** `P1`
- **Requirement:** `REQ-portable-python-command`
- **Steps:**
  - Given a failing or slow Python program
  - When it exits nonzero or exceeds the timeout
  - Then verification retains the exit code or reports timeout as unavailable
- **Captured Proof:**
  ```text
  Windows
  verify._run(timeout=1): {'status': 'fail', 'cmd': '{python} -c "raise SystemExit(9)"', 'exit': 9, 'duration_ms': 59}
  verify._run(timeout=1): {'status': 'unavailable', 'reason': 'timed out after 1s', 'fix': 'raise `commands.timeout` in .forge/config.yaml, pass --timeout, or make the command faster', 'cmd': '{python} -c "import time; time.sleep(4)"'}
  Linux
  verify._run(timeout=1): {'status': 'fail', 'cmd': '{python} -c "raise SystemExit(9)"', 'exit': 9, 'duration_ms': 18}
  verify._run(timeout=1): {'status': 'unavailable', 'reason': 'timed out after 1s', 'fix': 'raise `commands.timeout` in .forge/config.yaml, pass --timeout, or make the command faster', 'cmd': '{python} -c "import time; time.sleep(4)"'}
  ```
- **Result:** PASS

### CASE-33 - Targeted evidence

- **Priority:** `P2`
- **Requirement:** `REQ-portable-python-command`
- **Steps:**
  - Given an evidence target containing spaces
  - When a portable evidence test runs
  - Then the target is passed as a single literal argument
- **Captured Proof:**
  ```text
  Windows
  run_evidence_test: {python} "probe script.py" tests/a b.py::test_args[x & y]
  exit 0
  argv: ['tests/a b.py::test_args[x & y]']
  Linux
  run_evidence_test: {python} "probe script.py" tests/a b.py::test_args[x & y]
  exit 0
  argv: ['tests/a b.py::test_args[x & y]']
  ```
- **Result:** PASS

### CASE-34 - Doctor and legacy declarations

- **Priority:** `P2`
- **Requirement:** `REQ-portable-python-command`
- **Steps:**
  - Given portable commands, legacy shell strings and none
  - When the commands are inspected and run
  - Then executable checks agree with the runner, shell behavior is preserved and none is skipped
- **Captured Proof:**
  ```text
  Windows
  $ forge doctor (excerpt)
  test             {python} scripts/test_runner.py --all -n auto
  test_fast        {python} scripts/test_runner.py -n auto
  exit 0
  legacy build: {'cmd': 'python -c "pass"', 'duration_ms': 124, 'exit': 0, 'status': 'pass'}
  ui: {'reason': '`commands.ui: none` - this project has no ui step', 'status': 'skipped'}
  Linux
  $ forge doctor (excerpt)
  test             {python} scripts/test_runner.py --all -n auto
  test_fast        {python} scripts/test_runner.py -n auto
  exit 0
  legacy build: {'cmd': 'python -c "pass"', 'duration_ms': 20, 'exit': 0, 'status': 'pass'}
  ui: {'reason': '`commands.ui: none` - this project has no ui step', 'status': 'skipped'}
  ```
- **Result:** PASS

### CASE-35 - Fast versus full

- **Priority:** `P0`
- **Requirement:** `REQ-portable-test-runner`
- **Steps:**
  - Given a changed module and an unrelated test
  - When fast and full commands run against the same fixture
  - Then fast runs the affected test and full runs both
- **Captured Proof:**
  ```text
  Windows
  $ forge verify --change 1 --json --fast
  {'cmd': '{python} scripts/test_runner.py -n auto', 'duration_ms': 1947, 'exit': 0, 'status': 'pass'}
  observed test markers: ['target.ok']
  $ forge verify --change 1 --json
  {'cmd': '{python} scripts/test_runner.py --all -n auto', 'duration_ms': 1829, 'exit': 0, 'status': 'pass'}
  observed test markers: ['other.ok', 'target.ok']
  Linux
  $ forge verify --change 1 --json --fast
  {'cmd': '{python} scripts/test_runner.py -n auto', 'duration_ms': 448, 'exit': 0, 'status': 'pass'}
  observed test markers: ['target.ok']
  $ forge verify --change 1 --json
  {'cmd': '{python} scripts/test_runner.py --all -n auto', 'duration_ms': 478, 'exit': 0, 'status': 'pass'}
  observed test markers: ['other.ok', 'target.ok']
  ```
- **Result:** PASS

### CASE-36 - No xdist

- **Priority:** `P2`
- **Requirement:** `REQ-portable-test-runner`
- **Steps:**
  - Given an environment without pytest-xdist
  - When the runner receives parallel options
  - Then it removes only the parallel options and their values and retains explicit targets
- **Captured Proof:**
  ```text
  Linux
  find_spec("xdist"): None
  run_evidence_test: {python} scripts/test_runner.py --all -n auto tests/test_other.py::test_other
  exit 0
  markers: other.ok only
  ```
- **Result:** PASS

### CASE-37 - Branch isolation

- **Priority:** `P0`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given a committed fixture with an existing conflicting ref
  - When opening a change on that ref and then a valid new branch
  - Then the collision leaves no metadata and the valid change uses an isolated checkout
- **Captured Proof:**
  ```text
  Linux 3.11.18
  forge: branch change/0001-collision already exists
  created    changes/0002-greeting/
  branch     change/0002-greeting
  Linux 3.12.16
  forge: branch change/0001-collision already exists
  created    changes/0002-greeting/
  branch     change/0002-greeting
  Windows 3.11.18
  forge: branch change/0001-collision already exists
  created    changes/0002-greeting/
  branch     change/0002-greeting
  Windows 3.12.16
  forge: branch change/0001-collision already exists
  created    changes/0002-greeting/
  branch     change/0002-greeting
  ```
- **Result:** PASS

### CASE-38 - Portable tests

- **Priority:** `P2`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given the same portable Python test command on each OS
  - When testing the fixture
  - Then its local suite runs without invoking the parent pytest suite
- **Captured Proof:**
  ```text
  Linux 3.11.18
  test_ada (test_greeting.Greeting.test_ada) ... ok
  observed fixture test marker
  Linux 3.12.16
  test_ada (test_greeting.Greeting.test_ada) ... ok
  observed fixture test marker
  Windows 3.11.18
  test_ada (test_greeting.Greeting.test_ada) ... ok
  observed fixture test marker
  Windows 3.12.16
  test_ada (test_greeting.Greeting.test_ada) ... ok
  observed fixture test marker
  ```
- **Result:** PASS

### CASE-39 - Fast report

- **Priority:** `P1`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given a passing fast report
  - When archive is previewed
  - Then it is blocked specifically because the report is fast
- **Captured Proof:**
  ```text
  Linux 3.11.18
  verification report was produced with --fast; run full verification
  Linux 3.12.16
  verification report was produced with --fast; run full verification
  Windows 3.11.18
  verification report was produced with --fast; run full verification
  Windows 3.12.16
  verification report was produced with --fast; run full verification
  ```
- **Result:** PASS

### CASE-40 - Evidence and full verification

- **Priority:** `P2`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given actual captured fixture output and a passing evidence check
  - When running full verification with default advisory policy
  - Then the full pass includes both pending names and a successful preview leaves the change intact
- **Captured Proof:**
  ```text
  Linux 3.11.18
  ok - evidence check passed.
  pass     verify.definition_of_done
  would move  changes/0002-greeting -> changes/archive/2026-12-20-0002-greeting
  Linux 3.12.16
  ok - evidence check passed.
  pass     verify.definition_of_done
  would move  changes/0002-greeting -> changes/archive/2026-12-20-0002-greeting
  Windows 3.11.18
  ok - evidence check passed.
  pass     verify.definition_of_done
  would move  changes/0002-greeting -> changes/archive/2026-12-20-0002-greeting
  Windows 3.12.16
  ok - evidence check passed.
  pass     verify.definition_of_done
  would move  changes/0002-greeting -> changes/archive/2026-12-20-0002-greeting
  ```
- **Result:** PASS

### CASE-41 - Stale report

- **Priority:** `P2`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given a successful preview
  - When source is edited and committed without re-verifying
  - Then verify:post and archive preview both report stale verification
- **Captured Proof:**
  ```text
  Linux 3.11.18
  ERROR changes/0002-greeting/verification.json: stale verification report; changed inputs: head, index, workspace
  Linux 3.12.16
  ERROR changes/0002-greeting/verification.json: stale verification report; changed inputs: head, index, workspace
  Windows 3.11.18
  ERROR changes/0002-greeting/verification.json: stale verification report; changed inputs: head, index, workspace
  Windows 3.12.16
  ERROR changes/0002-greeting/verification.json: stale verification report; changed inputs: head, index, workspace
  ```
- **Result:** PASS

### CASE-42 - Required pending policy

- **Priority:** `P2`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given a required unmeasured check
  - When verification is repeated
  - Then the verdict is unproven and archive preview explains the blocker
- **Captured Proof:**
  ```text
  Linux 3.11.18
  verification verdict is 'unproven'; required but unchecked: no_new_skips (not blocking: debt - the kernel owes those)
  Linux 3.12.16
  verification verdict is 'unproven'; required but unchecked: no_new_skips (not blocking: debt - the kernel owes those)
  Windows 3.11.18
  verification verdict is 'unproven'; required but unchecked: no_new_skips (not blocking: debt - the kernel owes those)
  Windows 3.12.16
  verification verdict is 'unproven'; required but unchecked: no_new_skips (not blocking: debt - the kernel owes those)
  ```
- **Result:** PASS

### CASE-43 - Matrix logging

- **Priority:** `P1`
- **Requirement:** `REQ-ci-lifecycle`
- **Steps:**
  - Given each supported OS and Python version
  - When the probe succeeds or a step fails
  - Then CI preserves a uniquely named diagnostic log containing the relevant command and exit code
- **Captured Proof:**
  ```text
  Linux 3.11.18
  Ubuntu-py3.11.log
  PASS: lifecycle
  Linux 3.12.16
  Ubuntu-py3.12.log
  PASS: lifecycle
  Windows 3.11.18
  Windows-py3.11.log
  PASS: lifecycle
  Windows 3.12.16
  Windows-py3.12.log
  PASS: lifecycle
  Fault injection on Windows: missing legacy interpreter at fast verification
  FAIL: ('python', '-m', 'forge', 'verify', '--change', '2', '--fast', '--json'): expected exit 0 containing '', got 1: ents": 1,
  ```
- **Result:** PASS

### CASE-44 - Combined CLI

- **Priority:** `P0`
- **Requirement:** `REQ-phase-one`
- **Steps:**
  - Given an exported AGENTS.md
  - When reading the skill pointer and guard help
  - Then the pointer uses forge skill show and guard exposes --task
- **Captured Proof:**
  ```text
  $ python -m pytest tests/test_phase_one.py -q
  . [100%]
  ```
- **Result:** PASS

## Incidental Findings

None.
