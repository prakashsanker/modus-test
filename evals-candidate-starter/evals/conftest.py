"""Pytest fixtures for eval test cases."""

import pytest
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
MOCK_DATA_DIR = Path(__file__).parent.parent / "mock_agent" / "mock_data"


def _collect_cases(file_type: str):
    """Collect test cases for a file type that have both golden and output CSVs."""
    type_dir = DATA_DIR / file_type
    if not type_dir.exists():
        return []
    cases = []
    for case_dir in sorted(type_dir.iterdir()):
        if not case_dir.is_dir():
            continue
        golden = case_dir / "golden.csv"
        if not golden.exists():
            continue
        output = case_dir / "output.csv"
        if not output.exists():
            output = MOCK_DATA_DIR / file_type / case_dir.name / "output.csv"
        if golden.exists() and output.exists():
            cases.append(pytest.param(
                (case_dir.name, file_type, golden, output),
                id=case_dir.name,
            ))
    return cases


def pytest_generate_tests(metafunc):
    if "tb_case" in metafunc.fixturenames:
        cases = _collect_cases("trial_balance")
        metafunc.parametrize("tb_case", cases)
    if "fa_case" in metafunc.fixturenames:
        cases = _collect_cases("fixed_assets")
        metafunc.parametrize("fa_case", cases)
