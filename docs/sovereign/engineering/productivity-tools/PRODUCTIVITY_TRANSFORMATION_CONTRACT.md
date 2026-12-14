# Productivity Transformation Contract

- Tabular transformations accept only allowlisted structured operations: `select-columns`, `rename-columns`, `filter-rows`, `sort-rows`, `deduplicate-rows`, `normalize-whitespace`.
- Arbitrary Python, JavaScript, SQL, or formula expressions are rejected.
- Approving a transformation proposal creates a Step 52 workspace proposal (`workspace_proposal_id`) so writes remain atomic, snapshot-backed, and reversible.
