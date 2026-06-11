"""
app/utils/helpers.py — Reusable utility functions.
"""

from __future__ import annotations

from typing import Any


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Return numerator / denominator, or default when denominator is zero."""
    return numerator / denominator if denominator else default


def pct_change(current: float, previous: float) -> float:
    """Return percentage change from previous to current, or 0 if previous is 0."""
    return safe_divide((current - previous) * 100, previous)


def fmt_currency(value: float, symbol: str = "$") -> str:
    return f"{symbol}{value:,.2f}"


def fmt_pct(value: float) -> str:
    return f"{value:.2f}%"


def round_dict(d: dict[str, Any], decimals: int = 2) -> dict[str, Any]:
    """Recursively round all float values in a dict."""
    result: dict[str, Any] = {}
    for k, v in d.items():
        if isinstance(v, float):
            result[k] = round(v, decimals)
        elif isinstance(v, dict):
            result[k] = round_dict(v, decimals)
        else:
            result[k] = v
    return result


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))
