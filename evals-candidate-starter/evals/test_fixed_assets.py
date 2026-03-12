"""Pytest eval tests for fixed assets cases."""

from .compare import compare


def test_fixed_assets_schema(fa_case):
    case_id, file_type, golden_path, output_path = fa_case
    result = compare(golden_path, output_path, file_type, case_id)
    assert result.schema_valid, f"Schema errors: {result.schema_errors}"


def test_fixed_assets_row_recall(fa_case):
    case_id, file_type, golden_path, output_path = fa_case
    result = compare(golden_path, output_path, file_type, case_id)
    assert result.row_recall == 1.0, f"Missing rows: {result.missing_rows}"


def test_fixed_assets_row_precision(fa_case):
    case_id, file_type, golden_path, output_path = fa_case
    result = compare(golden_path, output_path, file_type, case_id)
    assert result.row_precision == 1.0, f"Extra rows: {result.extra_rows}"


def test_fixed_assets_value_accuracy(fa_case):
    case_id, file_type, golden_path, output_path = fa_case
    result = compare(golden_path, output_path, file_type, case_id)
    if result.cell_diffs:
        diffs = "\n".join(
            f"  [{d.row_key}].{d.field}: expected={d.expected}, got={d.actual}"
            for d in result.cell_diffs
        )
        assert False, f"Cell mismatches:\n{diffs}"
