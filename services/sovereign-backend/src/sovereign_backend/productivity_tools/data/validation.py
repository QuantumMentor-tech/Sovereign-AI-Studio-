"""
Declarative structured-data validation rules for Step 56.
No arbitrary user-supplied Python, SQL, or unapproved regex execution.
"""
from __future__ import annotations

from typing import Any


def validate_records_against_rules(
    *,
    records: list[dict[str, Any]],
    rules: list[dict[str, Any]],
) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    all_passed = True

    for idx, rule in enumerate(rules):
        rule_id = str(rule.get("rule_id") or f"rule_{idx + 1}")
        field = str(rule.get("field", ""))
        kind = str(rule.get("rule", ""))
        failures: list[int] = []

        if kind == "unique":
            seen: set[Any] = set()
            for r_i, rec in enumerate(records):
                val = rec.get(field)
                if val is not None and val in seen:
                    failures.append(r_i)
                else:
                    seen.add(val)
        else:
            for r_i, rec in enumerate(records):
                val = rec.get(field)
                if kind == "required":
                    if val is None or val == "":
                        failures.append(r_i)
                elif kind == "minimum" and val is not None:
                    if not isinstance(val, (int, float)) or val < rule.get("value", 0):
                        failures.append(r_i)
                elif kind == "maximum" and val is not None:
                    if not isinstance(val, (int, float)) or val > rule.get("value", 0):
                        failures.append(r_i)
                elif kind == "allowed_values" and val is not None:
                    if val not in rule.get("values", []):
                        failures.append(r_i)
                elif kind == "min_length" and val is not None:
                    if len(str(val)) < int(rule.get("value", 0)):
                        failures.append(r_i)
                elif kind == "max_length" and val is not None:
                    if len(str(val)) > int(rule.get("value", 0)):
                        failures.append(r_i)

        passed = len(failures) == 0
        if not passed:
            all_passed = False
        results.append({
            "rule_id": rule_id,
            "field": field,
            "result": "passed" if passed else "failed",
            "failure_count": len(failures),
            "sample_locations": failures[:10],
            "truncated": len(failures) > 10,
        })

    return {"passed": all_passed, "results": results}
