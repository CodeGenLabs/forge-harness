# Impact
## Claims touched
### Unaffected
- PIT-derived-self-reference - Only an unused pytest import was removed from the evidence file. Derived input selection is unchanged.
- PIT-markdown-bullet-is-not-a-diff - The fold assertions check parsed identifiers. Neither parsing bullet lines nor the evidence assertions changed.
- PIT-precommit-must-not-run-tests - The hook test lost an unused import. No hook commands changed.
- PIT-regex-across-newlines - Removing interpolation prefixes on diagnostic strings leaves the pattern and matching behavior intact.
