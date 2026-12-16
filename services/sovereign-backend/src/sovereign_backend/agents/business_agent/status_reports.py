"""
Status report helper for Step 67.
"""
from __future__ import annotations


def format_status_report(title: str, summary: str) -> str:
    return f"# Status Report: {title}\n\n{summary}"
