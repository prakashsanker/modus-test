# Modus Data Cleaning Agent Evaluation

Auditors spend significant time translating messy client files to standard formats before they can perform audits and prepare financial statements. Modus has released a data cleaning agent to automate this task, and now wants to engineer a system to evaluate the agent's efficacy.

**Your job:** Design and build an evaluation framework for the data cleaning agent.

> **Note:** You shouldn't need to modify any existing files — `mock_agent/`, `test_agent.py`, `schemas.md`, and `data/` are provided as-is. Your work will involve adding new code for the evaluation framework.

## Getting Started

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

### Installation

```bash
# Install dependencies with uv
uv sync

# Or with pip
pip install -e .
```

### Running the Test Agent

The `test_agent.py` script provides a quick way to run the mock agent on any input file:

```bash
# Run on a trial balance
python test_agent.py data/trial_balance/tb_001/input.csv

# Run on a fixed asset schedule
python test_agent.py data/fixed_assets/fa_001/input.csv
```

The script auto-detects the file type from the path and writes output alongside the input file.

### Using the Mock Agent Programmatically

```python
from mock_agent import MockModusAgent, FileType

agent = MockModusAgent()

result = agent.run_agent(
    input_file_path="data/trial_balance/tb_001/input.csv",
    output_file_path="data/trial_balance/tb_001/output.csv",
    file_type=FileType.TRIAL_BALANCE,
    prompt="Clean and standardize this financial data",
    tools=[{"name": "format_cells"}, {"name": "validate_data"}],
)

print(f"Output: {result.output_file_path}")
print(f"Duration: {result.duration_seconds:.2f}s")
print(f"Cost: ${result.cost_usd:.4f}")
```

## What You're Provided

| Resource | Description |
|----------|-------------|
| `data/` | Sample raw and "golden" (manually cleaned) files for trial balances and fixed assets |
| `mock_agent/` | A mock `run_agent` method that simulates the Modus data cleaning agent |
| `schemas.md` | Output schema documentation |

## Domain Context

### Trial Balance

A trial balance lists all accounts in a company's general ledger with their ending balances. In accounting, every transaction has equal debits and credits, so a trial balance should always sum to zero (total debits = total credits).

Client trial balances are often messy: accounts may be split across multiple sub-rows (by department, cost center, etc.), column names vary between clients, and files may contain header rows or metadata that needs to be skipped. The "clean" version consolidates to one row per account with standardized columns.

### Fixed Asset Schedule

A fixed asset schedule tracks property, equipment, and improvements owned by a company. Each asset has an acquisition date, original cost, and classification (e.g., "Furniture", "Computer Equipment", "Leasehold Improvements"). This information is used for depreciation calculations and financial reporting.

Client files often include extra columns (accumulated depreciation, monthly depreciation amounts), blank rows, header sections, and inconsistent formatting. The "clean" version extracts just the essential asset information in a standardized format.

## Guidelines

- **Extensibility** — Design a system that works beyond the files and formats currently provided
- **Quality over completeness** — Note the tradeoffs in your design decisions
- **PR-ready output** — Your final deliverable should be high-quality, akin to a pull request you would make on the job
- **Show your thinking** — We care most about clarity of thought; one-shotting solutions may work, but we won't learn anything about your thought process
