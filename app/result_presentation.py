"""Display-only labels and metric scaling; persisted results stay unchanged."""

from __future__ import annotations

import json
from collections.abc import Mapping

import pandas as pd


PERCENT_LABELS = {
    f"{prefix}{metric}": f"{title}{label} (%)"
    for prefix, title in (("", ""), ("test_", "Test "), ("val_", "Validation "),
                          ("best_val_", "Best validation "), ("ensemble_test_", "Teacher ensemble test "))
    for metric, label in (("accuracy", "Accuracy"), ("macro_f1", "Macro-F1"),
                          ("precision", "Precision"), ("recall", "Recall"), ("f1", "F1"))
}
DELTA_LABELS = {"delta_macro_f1_pp": "Macro-F1 farkı (yüzde puan)",
                "delta_f1_pp": "F1 farkı (yüzde puan)"}


def presentation_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Scale measured fractions once on a copy; pp values are already scaled."""
    display = frame.copy(deep=True)
    for column in display.columns.intersection(PERCENT_LABELS):
        # Hardware precision is a string in some raw result tables.
        numeric = pd.to_numeric(display[column], errors="coerce")
        if display[column].notna().eq(numeric.notna()).all():
            display[column] = numeric * 100
        else:
            continue
        display.rename(columns={column: PERCENT_LABELS[column]}, inplace=True)
    return display.rename(columns=DELTA_LABELS)


def run_label(run: Mapping) -> str:
    """Accept normalized comparison records or raw summary rows."""
    run = {key: value for key, value in run.items()
           if isinstance(value, (list, dict)) or (value is not None and not pd.isna(value))}
    model = run.get("student_model_name") or run.get("model") or run.get("model_name") or run.get("student") or "Bilinmeyen model"
    teachers = run.get("teacher_models")
    if isinstance(teachers, str):
        try:
            teachers = json.loads(teachers)
        except ValueError:
            teachers = []
    if not isinstance(teachers, list):
        teachers = []
    teachers = teachers or ([run["teacher_model_name"]] if run.get("teacher_model_name") else [])
    if teachers:
        model = f"{model} ← {' + '.join(map(str, teachers))}"
    method = run.get("kd_type") or run.get("role") or run.get("stage") or "baseline"
    aggregation = run.get("aggregation")
    if aggregation and not pd.isna(aggregation):
        method = f"{method} / {aggregation}"
    run_id = str(run.get("run_id") or run.get("mlflow_run_id") or run.get("run_name") or "unknown")
    return f"{model} | {method} | seed={run.get('seed', '?')} | {run_id[:12]}"
