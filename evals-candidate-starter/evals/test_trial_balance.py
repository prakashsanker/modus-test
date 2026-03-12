"""Pytest eval tests for trial balance cases."""

from .compare import compare


def test_trial_balance_schema(tb_case):
    case_id, file_type, golden_path, output_path = tb_case
    result = compare(golden_path, output_path, file_type, case_id)
    assert result.schema_valid, f"Schema errors: {result.schema_errors}"


def test_trial_balance_row_recall(tb_case):
    case_id, file_type, golden_path, output_path = tb_case
    result = compare(golden_path, output_path, file_type, case_id)
    assert result.row_recall == 1.0, f"Missing rows: {result.missing_rows}"


def test_trial_balance_row_precision(tb_case):
    case_id, file_type, golden_path, output_path = tb_case
    result = compare(golden_path, output_path, file_type, case_id)
    assert result.row_precision == 1.0, f"Extra rows: {result.extra_rows}"


def test_trial_balance_value_accuracy(tb_case):
    case_id, file_type, golden_path, output_path = tb_case
    result = compare(golden_path, output_path, file_type, case_id)
    if result.cell_diffs:
        diffs = "\n".join(
            f"  [{d.row_key}].{d.field}: expected={d.expected}, got={d.actual}"
            for d in result.cell_diffs
        )
        assert False, f"Cell mismatches:\n{diffs}"
