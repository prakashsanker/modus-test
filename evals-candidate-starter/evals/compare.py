"""Core comparison logic for evaluating agent outputs against golden CSVs."""

import pandas as pd
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CellDiff:
    row_key: str
    field: str
    expected: str
    actual: str


@dataclass
class CompareResult:
    case_id: str
    file_type: str  # "trial_balance" or "fixed_assets"
    schema_valid: bool
    schema_errors: list[str]
    matched_rows: int
    golden_rows: int
    output_rows: int
    missing_rows: list[str]  # keys in golden but not output
    extra_rows: list[str]  # keys in output but not golden
    cell_diffs: list[CellDiff] = field(default_factory=list)
    field_accuracy: dict[str, tuple[int, int]] = field(default_factory=dict)  # field -> (correct, total)

    @property
    def row_recall(self) -> float:
        return self.matched_rows / self.golden_rows if self.golden_rows > 0 else 0.0

    @property
    def row_precision(self) -> float:
        return self.matched_rows / self.output_rows if self.output_rows > 0 else 0.0

    @property
    def overall_accuracy(self) -> float:
        total_correct = sum(c for c, t in self.field_accuracy.values())
        total_cells = sum(t for c, t in self.field_accuracy.values())
        return total_correct / total_cells if total_cells > 0 else 0.0


TB_COLUMNS = ["account_number", "account_description", "ending_balance"]
FA_COLUMNS = ["asset", "class", "date_in_service", "cost"]

TB_KEY = "account_number"
FA_KEY = ["asset", "class"]

NUMERIC_FIELDS = {"ending_balance", "cost"}
DATE_FIELDS = {"date_in_service"}
NUMERIC_TOLERANCE = 0.01


def _check_schema(df: pd.DataFrame, expected_columns: list[str]) -> tuple[bool, list[str]]:
    errors = []
    actual = list(df.columns)
    if actual != expected_columns:
        errors.append(f"Expected columns {expected_columns}, got {actual}")
    return len(errors) == 0, errors


def _normalize_numeric(val) -> float | None:
    if pd.isna(val):
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _normalize_date(val) -> str | None:
    if pd.isna(val):
        return None
    return str(val).strip()


def _values_match(field_name: str, expected, actual) -> bool:
    if field_name in NUMERIC_FIELDS:
        exp = _normalize_numeric(expected)
        act = _normalize_numeric(actual)
        if exp is None and act is None:
            return True
        if exp is None or act is None:
            return False
        return abs(exp - act) <= NUMERIC_TOLERANCE
    if field_name in DATE_FIELDS:
        return _normalize_date(expected) == _normalize_date(actual)
    # String comparison
    return str(expected).strip() == str(actual).strip()


def _make_key(row: pd.Series, key_fields: str | list[str]) -> str:
    if isinstance(key_fields, str):
        return str(row[key_fields]).strip()
    return "|".join(str(row[f]).strip() for f in key_fields)


def compare(golden_path: str | Path, output_path: str | Path, file_type: str, case_id: str = "") -> CompareResult:
    """Compare an agent output CSV against a golden CSV.

    Args:
        golden_path: Path to the golden/expected CSV.
        output_path: Path to the agent output CSV.
        file_type: "trial_balance" or "fixed_assets".
        case_id: Identifier for this test case.

    Returns:
        CompareResult with detailed metrics.
    """
    golden_df = pd.read_csv(golden_path)
    output_df = pd.read_csv(output_path)

    expected_cols = TB_COLUMNS if file_type == "trial_balance" else FA_COLUMNS
    key_fields = TB_KEY if file_type == "trial_balance" else FA_KEY
    compare_fields = expected_cols  # compare all fields including keys

    # Schema check
    schema_valid, schema_errors = _check_schema(output_df, expected_cols)

    # If schema is invalid, return early with what we can
    if not schema_valid:
        return CompareResult(
            case_id=case_id,
            file_type=file_type,
            schema_valid=False,
            schema_errors=schema_errors,
            matched_rows=0,
            golden_rows=len(golden_df),
            output_rows=len(output_df),
            missing_rows=[],
            extra_rows=[],
        )

    # Build key -> row index mappings
    golden_keys = {}
    for i, row in golden_df.iterrows():
        key = _make_key(row, key_fields)
        golden_keys[key] = i

    output_keys = {}
    for i, row in output_df.iterrows():
        key = _make_key(row, key_fields)
        output_keys[key] = i

    # Find matches, missing, extra
    matched_key_set = set(golden_keys.keys()) & set(output_keys.keys())
    missing_keys = sorted(set(golden_keys.keys()) - set(output_keys.keys()))
    extra_keys = sorted(set(output_keys.keys()) - set(golden_keys.keys()))

    # Per-cell comparison for matched rows
    cell_diffs = []
    field_correct = {f: 0 for f in compare_fields}
    field_total = {f: 0 for f in compare_fields}

    for key in sorted(matched_key_set):
        golden_row = golden_df.iloc[golden_keys[key]]
        output_row = output_df.iloc[output_keys[key]]

        for f in compare_fields:
            field_total[f] += 1
            if _values_match(f, golden_row[f], output_row[f]):
                field_correct[f] += 1
            else:
                cell_diffs.append(CellDiff(
                    row_key=key,
                    field=f,
                    expected=str(golden_row[f]),
                    actual=str(output_row[f]),
                ))

    field_accuracy = {f: (field_correct[f], field_total[f]) for f in compare_fields}

    return CompareResult(
        case_id=case_id,
        file_type=file_type,
        schema_valid=schema_valid,
        schema_errors=schema_errors,
        matched_rows=len(matched_key_set),
        golden_rows=len(golden_df),
        output_rows=len(output_df),
        missing_rows=missing_keys,
        extra_rows=extra_keys,
        cell_diffs=cell_diffs,
        field_accuracy=field_accuracy,
    )
