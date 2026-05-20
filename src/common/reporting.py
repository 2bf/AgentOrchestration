"""Report export helpers."""

import csv
import io
import json
from typing import Any, Dict, Iterable, List, Optional, Sequence


FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", "\n")


def escape_csv_formula(value: Any) -> Any:
    """Neutralize spreadsheet formula-like strings for CSV exports."""
    if isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
        return "'" + value
    return value


def export_rows_csv(
    rows: Iterable[Dict[str, Any]],
    fieldnames: Optional[Sequence[str]] = None,
) -> str:
    """Export report rows as spreadsheet-safe CSV.

    CSV is intended for spreadsheet tools, so user-controlled string fields
    that begin with formula trigger characters are prefixed with an apostrophe.
    Structured exports should use ``export_rows_json`` to preserve raw values.
    """
    materialized_rows = list(rows)
    columns = (
        list(fieldnames)
        if fieldnames is not None
        else _collect_columns(materialized_rows)
    )

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in materialized_rows:
        writer.writerow({
            key: escape_csv_formula(row.get(key, "")) for key in columns
        })
    return output.getvalue()


def export_rows_json(rows: Iterable[Dict[str, Any]]) -> str:
    """Export report rows as JSON while preserving original values."""
    return json.dumps(list(rows), ensure_ascii=False)


def _collect_columns(rows: List[Dict[str, Any]]) -> List[str]:
    columns: List[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    return columns
