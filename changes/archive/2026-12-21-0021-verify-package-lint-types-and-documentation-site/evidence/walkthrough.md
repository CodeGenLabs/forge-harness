# Functional Evidence - Verify package lint types and documentation site

| Field | Value |
| --- | --- |
| Change | `0021-verify-package-lint-types-and-documentation-site` |
| Mode | `full` (3/3 cases) |
| Surface | `hybrid` (screenshot, video, console-log, terminal-transcript) |
| Guide Target | `docs/guides/workflow.md` |

## Case Matrix

| Case | Priority | Requirement | Title | Status |
| --- | --- | --- | --- | --- |
| CASE-01 | P0 | `REQ-repo-wheel` | Local wheel | [PASS] |
| CASE-02 | P0 | `REQ-repo-static` | Clean Python | [PASS] |
| CASE-03 | P0 | `REQ-repo-site` | Published navigation | [PASS] |

## Captured Walkthrough

### CASE-01 - Local wheel

- **Priority:** `P0`
- **Requirement:** `REQ-repo-wheel`
- **Steps:**
  - Given the development extras
  - When the build gate runs
  - Then the distribution includes the CLI entry point and packaged skills
- **Captured Proof:**
  - [Command output](assets/case-01.txt)
- **Result:** [PASS]

### CASE-02 - Clean Python

- **Priority:** `P0`
- **Requirement:** `REQ-repo-static`
- **Steps:**
  - Given the maintained Python sources
  - When lint and type checks run
  - Then both report zero errors
- **Captured Proof:**
  - [Command output](assets/case-02.txt)
- **Result:** [PASS]

### CASE-03 - Published navigation

- **Priority:** `P0`
- **Requirement:** `REQ-repo-site`
- **Steps:**
  - Given the documentation extras
  - When the site renders
  - Then each language has content, navigation and local styles
- **Captured Proof:**
  - [Command output](assets/case-03.txt)
  - [Desktop](assets/case-03-desktop.png) and [mobile](assets/case-03-mobile.png) in Vietnamese. Edge checked article headings, local quick-start targets and viewport width at 1440 and 375 pixels for en, vi and ja.
- **Result:** [PASS]

## Incidental Findings

None.
