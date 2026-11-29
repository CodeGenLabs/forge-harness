---
name: capture-evidence
phase: verify
description: >
  Autonomously capture real functional proof (desktop and mobile screenshots,
  recordings, or CLI/API output) or record an explicit skip criterion, triage
  incidental defects, and publish living user guides.
requires-kernel: ["forge evidence plan", "forge evidence init", "forge evidence check", "forge evidence publish"]
reads: from-dag
writes: ["changes/${change}/evidence/**", "docs/guides/**"]
---

# capture-evidence

## Announce

> Running `capture-evidence`: evaluating capture vs. skip criteria and collecting functional evidence.

## What this does

Turns implemented changes into verifiable proof (`changes/<n>/evidence/walkthrough.md`)
without interrupting the user on routine changes, and blocks full merge-gate
verification unless either real proof or a reasoned skip criterion exists.

## 1. Plan the case matrix

```bash
forge evidence plan --change <n>
```

Inspect the detected project surface (`web`, `hybrid`, `api`, `cli`, `library`),
capture methods, prioritized scenarios (`P0` core, `P1` boundary/error, `P2` minor),
and target guide path.

## 2. Autonomous capture vs. skip decision

Decide autonomously by default. Confirm scope with the user only when impact is
genuinely ambiguous or high-risk.

**Capture proof** (capped at 3-5 representative `P0` cases via `--cases` or `--max`)
when a change:

- adds a new route, screen, or interactive flow (modal, form, drawer, wizard, table);
- alters layout, design system, responsive behaviour, or theme polarity;
- introduces a shared interface kit or layout pattern for the first time in a series;
- fixes a visual or user-facing defect.

**Skip capture** when all requirements are already verified by automated tests and
the change matches one of four explicit criteria:

- `non-visual`: backend, domain, migration, internal tooling, tests, config, CI, or docs only;
- `repetitive-pattern`: repeats an existing interface pattern evidenced in an earlier change with no new interaction primitives and passing UI tests;
- `trivial-tweak`: minor copy, localization label, spacing, or token tweak covered by tests;
- `env-blocked`: live runtime, external service, or credentials unavailable (state the blocker and which automated suite substituted).

Record skips immediately with:

```bash
forge evidence init --change <n> --mode skip --reason "<category>: <specific reason>"
```

## 3. Initialize and capture real proof

Select at most 3-5 representative cases when many exist:

```bash
forge evidence init --change <n> --mode critical --max 5
```

Or pick exact case IDs with `--cases CASE-01,CASE-03`. Execute each selected case
against the running build and save real artifacts:

- **Web / Hybrid:** Prefer headless Playwright when available in the project so
  captures run repeatably without occupying the desktop. Run the primary `P0` flow
  from the real entry point and navigation rather than opening a direct URL alone;
  secondary states (empty, error, reload) may deep-link afterwards. Capture both
  **Desktop (`1440x900`)** (`assets/case-XX-desktop.png`) and **Mobile (`375x812`)**
  (`assets/case-XX-mobile.png`), checking zero horizontal overflow (`scrollWidth <= innerWidth`),
  reachable mobile navigation and primary controls, and zero console or unexpected
  network errors. Record a short `.webm` clip only for multi-step stateful flows.
- **API / CLI / Library:** Run the real command or request against repository code
  and paste verbatim command output or HTTP traces into fenced blocks.

Never fabricate checkmarks, console logs, or placeholder asset links.

## 4. Incidental defect triage and regression lock

While walking through live flows, separate defects by ownership:

- **In-scope defects** (caused by or inside this change): fix immediately with a
  failing regression test first, then re-capture desktop and mobile proof.
- **Out-of-scope / incidental defects** (pre-existing broken buttons, crushed inputs,
  or wrapped labels elsewhere): do not widen the current diff silently. Record each
  under `## Incidental Findings` in `walkthrough.md` (route, viewport, selector,
  screenshot, and severity `P0`/`P1`/`P2`) and surface it prominently at Gate G5
  with a ready `forge change new "<bug>" --workflow bugfix --track B --branch` suggestion.
- **Regression lock:** Every fixed defect must leave an automated regression test in
  the test or UI suite. For systemic UI defects, add a shared conformance assertion
  and propose a candidate `PIT-` claim anchored to that test.

## 5. Verify and publish living guide

Remove the template marker from `changes/<n>/evidence/walkthrough.md`, set every
`Result` to `PASS` or `FAIL`, and run:

```bash
forge evidence check --change <n>
```

Publish `docs/guides/<capability>.md` autonomously only for new user-facing
capabilities or major workflows (skip publishing for minor bugfixes or tweaks):

```bash
forge evidence publish --change <n>
```

## Exit

`forge evidence check --change <n>` passes cleanly before running full
`forge verify --change <n> --sync`.
