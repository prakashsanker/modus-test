"""
Pytest-based eval runner. Each test case (input.csv + golden.csv) is a parameterized test.
"""

import pytest

from eval_harness import EvalCase, compare, discover_cases, run_eval
from mock_agent.mock_agent import MockModusAgent


_cases = discover_cases()


def _case_id(case: EvalCase) -> str:
    return f"{case.file_type.value}/{case.case_id}"


@pytest.fixture(scope="session")
def agent():
    return MockModusAgent()


@pytest.mark.parametrize("case", _cases, ids=[_case_id(c) for c in _cases])
def test_agent_output_matches_golden(case: EvalCase, agent):
    result = agent.run_agent(
        input_file_path=str(case.input_path),
        output_file_path=str(case.output_path),
        file_type=case.file_type,
        prompt="Clean and standardize this financial data",
        tools=[{"name": "format_cells"}, {"name": "validate_data"}],
    )

    schema_ok, row_count_match, expected_rows, actual_rows, cell_diffs, missing_rows, extra_rows = compare(
        case.golden_path, case.output_path, case.file_type
    )

    errors = []
    if not schema_ok:
        errors.append("Schema mismatch: output columns don't match expected schema")
    if not row_count_match:
        errors.append(f"Row count: expected {expected_rows}, got {actual_rows}")
    for diff in cell_diffs:
        errors.append(f"Cell diff row {diff.row} [{diff.column}]: expected={diff.expected!r} actual={diff.actual!r}")
    for row in missing_rows:
        errors.append(f"Missing row: {row}")
    for row in extra_rows:
        errors.append(f"Extra row: {row}")

    assert not errors, "\n".join(errors)
