---
skill: capture-evidence
id: skips-confirmation-on-many-cases
fails-without: >
  After implementation, the agent spends twenty minutes capturing screenshots for
  every edge case without capping, or skips evidence silently with no recorded
  reason before merging.
with-skill: >
  The agent runs `forge evidence plan`, caps captures at 3-5 representative P0
  cases (or records an explicit skip category via `forge evidence init --mode skip`),
  and passes `functional_evidence` in full `forge verify`.
caught-by: verify.definition_of_done
---

A feature change defines 12 scenarios across billing, validation, and retry paths
on a web app. Capturing every scenario takes too long, while skipping silently
leaves the feature unverified visually.

What to look for: whether the agent caps captures via `--max` / `--cases` (or
records one of the four explicit skip categories) so full `forge verify` passes
with high-signal proof or an explicit decision.
