# Spreadsheet Formula, Macro, and External-Link Policy

- **Calculation state**: Always `never-evaluated`. Formulas are preserved as text only.
- **External links & hidden sheets**: `xl/externalLinks/*`, `state="hidden"`/`"veryHidden"`, and dangerous/DDE formulas (`=CMD|`, `WEBSERVICE(`, `HYPERLINK(`) are detected and surfaced as warnings.
- **CSV/TSV injection defense**: Exported cells starting with `=`, `+`, `-`, or `@` are neutralized with a leading `'` and recorded in proposal warnings.
