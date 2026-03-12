"""
Evaluation harness for the Modus data cleaning agent.

Discovers test cases from data/, runs the agent, and compares output to golden files.
"""

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from mock_agent.mock_agent import AgentResult, FileType, MockModusAgent, ModusDataAgent


# Expected columns per file type (from schemas.md)
SCHEMAS = {
    FileType.TRIAL_BALANCE: ["account_number", "account_description", "ending_balance"],
    FileType.FIXED_ASSETS: ["asset", "class", "date_in_service", "cost"],
}

DATA_DIR = Path(__file__).parent / "data"


@dataclass
class EvalCase:
    case_id: str
    file_type: FileType
    input_path: Path
    golden_path: Path
    output_path: Path


@dataclass
class CellDiff:
    row: int
    column: str
    expected: str
    actual: str


@dataclass
class EvalResult:
    case: EvalCase
    agent_result: Optional[AgentResult]
    passed: bool
    schema_ok: bool
    row_count_match: bool
    expected_rows: int
    actual_rows: int
    cell_diffs: List[CellDiff] = field(default_factory=list)
    missing_rows: List[dict] = field(default_factory=list)
    extra_rows: List[dict] = field(default_factory=list)
    error: Optional[str] = None


def discover_cases(data_dir: Path = DATA_DIR) -> List[EvalCase]:
    """Find all test cases that have both input.csv and golden.csv."""
    cases = []
    for file_type_dir in sorted(data_dir.iterdir()):
        if not file_type_dir.is_dir():
            continue
        file_type_name = file_type_dir.name
        try:
            file_type = FileType(file_type_name)
        except ValueError:
            continue

        for case_dir in sorted(file_type_dir.iterdir()):
            if not case_dir.is_dir():
                continue
            input_path = case_dir / "input.csv"
            golden_path = case_dir / "golden.csv"
            if input_path.exists() and golden_path.exists():
                cases.append(
                    EvalCase(
                        case_id=case_dir.name,
                        file_type=file_type,
                        input_path=input_path,
                        golden_path=golden_path,
                        output_path=case_dir / "output.csv",
                    )
                )
    return cases


def _read_csv(path: Path) -> List[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _row_key(row: dict, file_type: FileType) -> str:
    """Build a key to match rows between golden and output."""
    if file_type == FileType.TRIAL_BALANCE:
        return row.get("account_number", "")
    else:
        return row.get("asset", "")


def compare(golden_path: Path, output_path: Path, file_type: FileType) -> tuple:
    """
    Compare output CSV to golden CSV.

    Returns (schema_ok, row_count_match, expected_rows, actual_rows,
             cell_diffs, missing_rows, extra_rows).
    """
    golden_rows = _read_csv(golden_path)
    output_rows = _read_csv(output_path)

    expected_cols = SCHEMAS[file_type]

    # Schema check
    output_cols = list(output_rows[0].keys()) if output_rows else []
    schema_ok = output_cols == expected_cols

    row_count_match = len(golden_rows) == len(output_rows)

    # Index rows by key for matching
    golden_by_key = {_row_key(r, file_type): r for r in golden_rows}
    output_by_key = {_row_key(r, file_type): r for r in output_rows}

    golden_keys = set(golden_by_key)
    output_keys = set(output_by_key)

    missing_rows = [golden_by_key[k] for k in sorted(golden_keys - output_keys)]
    extra_rows = [output_by_key[k] for k in sorted(output_keys - golden_keys)]

    # Cell-level diffs for matched rows
    cell_diffs = []
    for i, key in enumerate(sorted(golden_keys & output_keys)):
        g = golden_by_key[key]
        o = output_by_key[key]
        for col in expected_cols:
            gv = g.get(col, "")
            ov = o.get(col, "")
            if gv != ov:
                cell_diffs.append(CellDiff(row=i, column=col, expected=gv, actual=ov))

    return schema_ok, row_count_match, len(golden_rows), len(output_rows), cell_diffs, missing_rows, extra_rows


def run_eval(
    cases: Optional[List[EvalCase]] = None,
    agent: Optional[ModusDataAgent] = None,
) -> List[EvalResult]:
    """Run the agent on each test case and compare to golden."""
    if cases is None:
        cases = discover_cases()
    if agent is None:
        agent = MockModusAgent()

    results = []
    for case in cases:
        try:
            agent_result = agent.run_agent(
                input_file_path=str(case.input_path),
                output_file_path=str(case.output_path),
                file_type=case.file_type,
                prompt="Clean and standardize this financial data",
                tools=[{"name": "format_cells"}, {"name": "validate_data"}],
            )

            schema_ok, row_count_match, expected_rows, actual_rows, cell_diffs, missing_rows, extra_rows = compare(
                case.golden_path, case.output_path, case.file_type
            )

            passed = schema_ok and row_count_match and not cell_diffs and not missing_rows and not extra_rows

            results.append(
                EvalResult(
                    case=case,
                    agent_result=agent_result,
                    passed=passed,
                    schema_ok=schema_ok,
                    row_count_match=row_count_match,
                    expected_rows=expected_rows,
                    actual_rows=actual_rows,
                    cell_diffs=cell_diffs,
                    missing_rows=missing_rows,
                    extra_rows=extra_rows,
                )
            )
        except Exception as e:
            results.append(
                EvalResult(
                    case=case,
                    agent_result=None,
                    passed=False,
                    schema_ok=False,
                    row_count_match=False,
                    expected_rows=0,
                    actual_rows=0,
                    error=str(e),
                )
            )

    return results


def print_report(results: List[EvalResult]) -> None:
    """Print a human-readable summary of eval results."""
    total = len(results)
    passed = sum(1 for r in results if r.passed)

    print(f"\n{'='*60}")
    print(f"  Eval Results: {passed}/{total} passed")
    print(f"{'='*60}\n")

    for r in results:
        status = "PASS" if r.passed else "FAIL"
        label = f"[{status}] {r.case.file_type.value}/{r.case.case_id}"
        print(label)

        if r.error:
            print(f"  Error: {r.error}")
            continue

        if not r.passed:
            if not r.schema_ok:
                print(f"  Schema mismatch")
            if not r.row_count_match:
                print(f"  Row count: expected {r.expected_rows}, got {r.actual_rows}")
            for diff in r.cell_diffs:
                print(f"  Cell diff row {diff.row} [{diff.column}]: expected={diff.expected!r} actual={diff.actual!r}")
            for row in r.missing_rows:
                print(f"  Missing row: {row}")
            for row in r.extra_rows:
                print(f"  Extra row: {row}")

    print()


if __name__ == "__main__":
    results = run_eval()
    print_report(results)
