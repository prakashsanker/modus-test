"""CLI runner for evals. Usage: python -m evals.runner [--case CASE_ID] [--all] [--type TYPE]"""

import argparse
import sys
from pathlib import Path

from .compare import compare
from .metrics import format_result, format_summary


DATA_DIR = Path(__file__).parent.parent / "data"
MOCK_DATA_DIR = Path(__file__).parent.parent / "mock_agent" / "mock_data"


def discover_cases(
    data_dir: Path,
    mock_data_dir: Path | None = None,
    file_type: str | None = None,
) -> list[tuple[str, str, Path, Path]]:
    """Discover test cases that have both golden.csv and output.csv.

    Looks for output.csv in the case data dir first, then falls back to
    mock_data_dir if provided.

    Returns list of (case_id, file_type, golden_path, output_path).
    """
    cases = []
    type_dirs = []
    if file_type:
        type_dirs = [data_dir / file_type]
    else:
        type_dirs = [d for d in data_dir.iterdir() if d.is_dir()]

    for type_dir in sorted(type_dirs):
        ft = type_dir.name
        for case_dir in sorted(type_dir.iterdir()):
            if not case_dir.is_dir():
                continue
            golden = case_dir / "golden.csv"
            if not golden.exists():
                continue
            # Look for output in data dir first, then mock_data dir
            output = case_dir / "output.csv"
            if not output.exists() and mock_data_dir:
                output = mock_data_dir / ft / case_dir.name / "output.csv"
            if golden.exists() and output.exists():
                cases.append((case_dir.name, ft, golden, output))
    return cases


def run_case(case_id: str, file_type: str, golden_path: Path, output_path: Path, verbose: bool = True) -> dict:
    """Run eval for a single case."""
    result = compare(golden_path, output_path, file_type, case_id)
    if verbose:
        print(format_result(result))
        print()
    return result


def main():
    parser = argparse.ArgumentParser(description="Run data cleaning agent evals")
    parser.add_argument("--case", help="Run a specific case (e.g., tb_001)")
    parser.add_argument("--all", action="store_true", help="Run all cases with output.csv")
    parser.add_argument("--type", choices=["trial_balance", "fixed_assets"], help="Filter by file type")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR, help="Path to data directory")
    parser.add_argument("--quiet", action="store_true", help="Only show summary")
    args = parser.parse_args()

    if not args.case and not args.all:
        parser.print_help()
        sys.exit(1)

    cases = discover_cases(args.data_dir, MOCK_DATA_DIR, args.type)

    if args.case:
        cases = [(cid, ft, g, o) for cid, ft, g, o in cases if cid == args.case]
        if not cases:
            print(f"Case '{args.case}' not found or missing output.csv", file=sys.stderr)
            sys.exit(1)

    if not cases:
        print("No cases found with both golden.csv and output.csv", file=sys.stderr)
        sys.exit(1)

    results = []
    for case_id, file_type, golden_path, output_path in cases:
        result = run_case(case_id, file_type, golden_path, output_path, verbose=not args.quiet)
        results.append(result)

    if len(results) > 1:
        print(format_summary(results))


if __name__ == "__main__":
    main()
