## MODIFIED Requirements

### Requirement: REQ-guard-task-scope - Path guard enforces one active task
Forge SHALL validate paths against one unfinished task per change and worktree. The one-based task number counts every checkbox. A successful explicit selection SHALL persist locally. Missing, completed, stale or unscoped selections SHALL NOT grant broader access. Exact paths SHALL match only themselves, * SHALL match within a segment, and ** or a trailing slash SHALL allow descendants.

#### Scenario: Isolate two unfinished tasks
- Given checkout and payment scopes on separate unchecked tasks
- When task 1 is selected and payment is checked later
- Then checkout passes and payment fails with guard.out_of_scope

#### Scenario: Missing selection and scope
- Given multiple pending tasks without selection or one unscoped task
- When checking an ordinary source file
- Then Forge blocks and gives corrective guidance

#### Scenario: Completed or edited task
- Given a persisted selection
- When the task is completed, reordered or its declaration changes
- Then no ordinary file is authorized until explicit reselection

#### Scenario: Legacy single task and own artifacts
- Given no stored selection
- When one unchecked task remains or the caller edits an artifact under the chosen change
- Then the sole scope is usable and own artifacts remain editable

#### Scenario: Canonical paths
- Given a declared scope including a dot directory
- When absolute paths, Windows separators, dot segments or paths leaving the repository are checked
- Then only paths inside the repository and authorized scope pass

#### Scenario: Linked worktrees
- Given two worktrees with the same change
- When each selects a different task
- Then neither selection affects the other or creates tracked state

#### Scenario: Ambiguous change
- Given more than one open change
- When paths are checked without identifying a change
- Then Forge blocks and requests a change identifier
