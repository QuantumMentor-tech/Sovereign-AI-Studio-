# Memory Provenance, Confidence, and Verification

- **Verification states**: `user-stated`, `assistant-inferred`, `execution-verified`, `user-verified`, `contradicted`, `unknown`.
- **Confidence levels**: `high`, `medium`, `low`, `unknown`.
- Candidates remain `candidate` until explicitly approved (`user-verified`) and never enter model context prior to approval.
