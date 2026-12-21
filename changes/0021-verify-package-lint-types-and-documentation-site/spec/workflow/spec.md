## ADDED Requirements

### Requirement: REQ-repo-wheel - Package validation
Full repository verification SHALL build a wheel containing the CLI and bundled skills.
#### Scenario: Local wheel
- Given the development extras
- When the build gate runs
- Then the distribution includes the CLI entry point and packaged skills

### Requirement: REQ-repo-static - Python diagnostics
Full repository verification SHALL run lint and type diagnostics and fail on errors.
#### Scenario: Clean Python
- Given the maintained Python sources
- When lint and type checks run
- Then both report zero errors

### Requirement: REQ-repo-site - Documentation interface
Full repository verification SHALL validate the rendered multilingual documentation.
#### Scenario: Published navigation
- Given the documentation extras
- When the site renders
- Then each language has content, navigation and local styles

