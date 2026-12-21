## ADDED Requirements

### Requirement: REQ-release-consistency - Release version consistency
The packaged version, CLI version and repository kernel pin SHALL agree for a release.
#### Scenario: Version check
- Given a release candidate
- When a maintainer compares the package metadata and kernel pin with the CLI version
- Then all three versions agree
