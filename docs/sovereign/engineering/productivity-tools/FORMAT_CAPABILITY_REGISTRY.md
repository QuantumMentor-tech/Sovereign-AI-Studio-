# Format Capability Registry

- `txt`, `md`: `available` (read + write-proposal via Step 52)
- `html`: `read-only` (non-executing parser, scripts/forms stripped)
- `docx`: `read-only` (hardened ZIP + XML inspection; macros/OLE/external templates blocked)
- `pdf`: `metadata-only` (header + active-content action scanner)
- `csv`, `tsv`: `available` (read + formula-neutralized write-proposal)
- `xlsx`: `read-only` (hardened ZIP + XML inspection; formulas preserved as text, never evaluated)
- `json`, `jsonl`: `available` (depth-bounded read + write-proposal)
- `xml`: `read-only` (hardened XML parser blocking DTD/XXE/XInclude)
- `eml`: `available` (local RFC 5322/MIME inspection + local draft composition)
- `msg`: `unavailable` (no approved parser installed)
