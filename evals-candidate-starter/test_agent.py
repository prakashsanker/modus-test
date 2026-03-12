#!/usr/bin/env python3
"""
Simple test script to run the mock agent on an input file.

Usage:
    python test_agent.py <input_file>
    python test_agent.py data/trial_balance/tb_001/input.csv
    python test_agent.py data/fixed_assets/fa_001/input.csv
"""

import sys
from pathlib import Path

from mock_agent.mock_agent import FileType, MockModusAgent


def run_agent(input_path: str):
    """Run the mock agent on an input file."""
    input_path = Path(input_path)

    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)

    # Auto-detect file type from path
    if "trial_balance" in str(input_path):
        file_type = FileType.TRIAL_BALANCE
    elif "fixed_assets" in str(input_path):
        file_type = FileType.FIXED_ASSETS
    else:
        print("Warning: Could not detect file type from path, defaulting to trial_balance")
        file_type = FileType.TRIAL_BALANCE

    # Output goes alongside input
    output_path = input_path.parent / "output.csv"

    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Type:   {file_type.value}")
    print()

    agent = MockModusAgent()

    result = agent.run_agent(
        input_file_path=str(input_path),
        output_file_path=str(output_path),
        file_type=file_type,
        prompt="Clean and standardize this financial data",
        tools=[{"name": "format_cells"}, {"name": "validate_data"}],
    )

    print("Result:")
    print(f"  Output:   {result.output_file_path}")
    print(f"  Duration: {result.duration_seconds:.2f}s")
    print(f"  Cost:     ${result.cost_usd:.4f}")

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_agent.py <input_file>")
        print("Example: python test_agent.py data/trial_balance/tb_001/input.csv")
        sys.exit(1)

    run_agent(sys.argv[1])
