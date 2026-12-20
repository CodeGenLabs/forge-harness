## ADDED Requirements

### Requirement: REQ-host-skill-command - Executable packaged skill instructions
Pointer hosts SHALL display a valid Forge command for packaged skills as a single Markdown code span and preserve repository-local skill paths.

#### Scenario: Read a packaged skill
- Given a pointer export backed by packaged skills
- When a reader substitutes investigate in the displayed command
- Then forge skill show investigate succeeds and prints that skill

#### Scenario: Reject a missing skill
- Given the same packaged pointer
- When a reader supplies an unknown skill name
- Then Forge reports an error and exits with a nonzero status

#### Scenario: Keep a repository-local path
- Given a repository with its own .forge/skills directory
- When a pointer is exported
- Then the reader sees the relative skill directory instead of the packaged fallback
