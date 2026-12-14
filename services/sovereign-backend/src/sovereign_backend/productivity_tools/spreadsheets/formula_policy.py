"""
Spreadsheet formula-safety and CSV formula-injection neutralization policy for Step 56.
Formulas are preserved as text and NEVER evaluated.
"""
from __future__ import annotations

_FORMULA_PREFIXES = ("=", "+", "-", "@")
_DANGEROUS_FORMULA_TOKENS = ("WEBSERVICE(", "HYPERLINK(", "CMD|", "MSEXCEL|", "IMPORTXML(", "IMPORTRANGE(")


def inspect_formula_risks(formula_text: str) -> list[str]:
    warnings: list[str] = []
    upper = formula_text.upper()
    if any(tok in upper for tok in _DANGEROUS_FORMULA_TOKENS):
        warnings.append("dangerous_or_dde_formula_detected")
    if "[" in formula_text and "]" in formula_text:
        warnings.append("external_workbook_reference_detected")
    return warnings


def neutralize_csv_formula_cell(value: str) -> tuple[str, bool]:
    """
    Prefixes cells starting with =, +, -, @ with a single quote when exporting CSV/TSV
    to prevent spreadsheet formula injection. Returns (safe_value, was_neutralized).
    """
    if value and value[0] in _FORMULA_PREFIXES:
        return "'" + value, True
    return value, False
