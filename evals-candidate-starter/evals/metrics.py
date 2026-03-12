"""Metric formatting and aggregation for eval results."""

from .compare import CompareResult


def format_result(result: CompareResult) -> str:
    """Format a single CompareResult as a human-readable string."""
    lines = [f"Case {result.case_id}:"]

    # Schema
    schema_status = "PASS" if result.schema_valid else "FAIL"
    lines.append(f"  Schema:      {schema_status}")
    for err in result.schema_errors:
        lines.append(f"    - {err}")

    if not result.schema_valid:
        lines.append(f"  (Skipping row/field metrics due to schema failure)")
        return "\n".join(lines)

    # Row metrics
    lines.append(f"  Row Recall:  {result.matched_rows}/{result.golden_rows} ({result.row_recall:.0%})")
    lines.append(f"  Row Prec:    {result.matched_rows}/{result.output_rows} ({result.row_precision:.0%})")

    if result.missing_rows:
        lines.append(f"  Missing:     {', '.join(result.missing_rows)}")
    if result.extra_rows:
        lines.append(f"  Extra:       {', '.join(result.extra_rows)}")

    # Field accuracy
    lines.append(f"  Fields:")
    for field, (correct, total) in result.field_accuracy.items():
        pct = correct / total if total > 0 else 0
        marker = "" if correct == total else f" <- {total - correct} wrong"
        lines.append(f"    {field:25s} {correct}/{total} ({pct:.0%}){marker}")

    # Cell diffs
    if result.cell_diffs:
        lines.append(f"  Diffs:")
        for diff in result.cell_diffs:
            lines.append(f"    [{diff.row_key}].{diff.field}: expected={diff.expected}, got={diff.actual}")

    lines.append(f"  Overall:     {result.overall_accuracy:.1%}")
    return "\n".join(lines)


def format_summary(results: list[CompareResult]) -> str:
    """Format a summary table across multiple cases."""
    lines = ["=" * 70, "EVAL SUMMARY", "=" * 70]
    lines.append(f"{'Case':<12} {'Schema':<8} {'Recall':<10} {'Precision':<10} {'Accuracy':<10}")
    lines.append("-" * 70)

    total_matched = 0
    total_golden = 0
    total_output = 0
    total_correct = 0
    total_cells = 0

    for r in results:
        schema = "PASS" if r.schema_valid else "FAIL"
        recall = f"{r.row_recall:.0%}" if r.schema_valid else "N/A"
        prec = f"{r.row_precision:.0%}" if r.schema_valid else "N/A"
        acc = f"{r.overall_accuracy:.0%}" if r.schema_valid else "N/A"
        lines.append(f"{r.case_id:<12} {schema:<8} {recall:<10} {prec:<10} {acc:<10}")

        if r.schema_valid:
            total_matched += r.matched_rows
            total_golden += r.golden_rows
            total_output += r.output_rows
            for correct, total in r.field_accuracy.values():
                total_correct += correct
                total_cells += total

    lines.append("-" * 70)
    overall_recall = total_matched / total_golden if total_golden > 0 else 0
    overall_prec = total_matched / total_output if total_output > 0 else 0
    overall_acc = total_correct / total_cells if total_cells > 0 else 0
    lines.append(f"{'TOTAL':<12} {'':8} {overall_recall:<10.0%} {overall_prec:<10.0%} {overall_acc:<10.0%}")
    lines.append("=" * 70)
    return "\n".join(lines)
