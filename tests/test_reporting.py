import csv
import io
import json

from src.common.reporting import (
    escape_csv_formula,
    export_rows_csv,
    export_rows_json,
)


class TestReportExports:
    def test_csv_escapes_common_formula_prefixes(self):
        rows = [
            {"name": "equals", "value": "=SUM(A1:A2)"},
            {"name": "plus", "value": "+cmd"},
            {"name": "minus", "value": "-1+2"},
            {"name": "at", "value": "@user"},
            {"name": "tab", "value": "\t=SUM(A1:A2)"},
            {"name": "newline", "value": "\n=SUM(A1:A2)"},
        ]

        parsed = _parse_csv(export_rows_csv(rows, ["name", "value"]))

        assert [row["value"] for row in parsed] == [
            "'=SUM(A1:A2)",
            "'+cmd",
            "'-1+2",
            "'@user",
            "'\t=SUM(A1:A2)",
            "'\n=SUM(A1:A2)",
        ]

    def test_csv_leaves_non_formula_values_unchanged(self):
        rows = [
            {"name": "plain", "value": "safe text"},
            {"name": "numeric", "value": 42},
            {"name": "blank", "value": ""},
            {"name": "none", "value": None},
        ]

        parsed = _parse_csv(export_rows_csv(rows, ["name", "value"]))

        assert parsed == [
            {"name": "plain", "value": "safe text"},
            {"name": "numeric", "value": "42"},
            {"name": "blank", "value": ""},
            {"name": "none", "value": ""},
        ]

    def test_json_preserves_original_values(self):
        rows = [{"name": "raw", "value": "=SUM(A1:A2)", "count": 3}]

        exported = export_rows_json(rows)

        assert json.loads(exported) == rows

    def test_fieldnames_are_collected_when_not_provided(self):
        exported = export_rows_csv([
            {"first": "one"},
            {"second": "=two"},
        ])

        parsed = _parse_csv(exported)

        assert parsed == [
            {"first": "one", "second": ""},
            {"first": "", "second": "'=two"},
        ]

    def test_escape_csv_formula_is_string_only(self):
        assert escape_csv_formula("=1+1") == "'=1+1"
        assert escape_csv_formula(10) == 10
        assert escape_csv_formula(None) is None


def _parse_csv(data):
    return list(csv.DictReader(io.StringIO(data)))
