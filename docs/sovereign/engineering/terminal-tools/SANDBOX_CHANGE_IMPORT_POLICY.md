# Sandbox Change Import Policy

- Post-execution change detection compares snapshot digests (`created`, `modified`, `removed`).
- Changes are imported only as Step 52 `ChangeProposalRecord`s (`awaiting-approval`); removed files become `quarantine` proposals.
