import tempfile
import unittest
from pathlib import Path

import pandas as pd

from app.comparison_view import load_run_history, report_downloads, table_frames, target_selection
from tests.test_experiment_comparison import _run
from src.evaluation.experiment_comparison import build_comparison


class ComparisonViewTests(unittest.TestCase):
    def test_results_explorer_exposes_comparison_tab_without_errors(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("app/streamlit_app.py").run(timeout=60)
        app.switch_page("pages/4_Results_Explorer.py").run(timeout=60)
        self.assertFalse(app.exception)
        self.assertIn("Karşılaştırma ve Rapor", [tab.label for tab in app.tabs])

    def test_view_uses_the_same_report_for_tables_and_downloads(self):
        runs = [{"run_id": "b", "role": "baseline", "dataset": "d", "model": "m",
                 "student": "m", "seed": 1, "test_macro_f1": .8, "val_macro_f1": .8,
                 "eligible": True, "compatibility": "legacy_unknown", "class_metrics": []}]
        report = build_comparison(runs, ["b"], "b")
        main, classes = table_frames(report)
        downloads = report_downloads(report)
        self.assertEqual(main.iloc[0]["run_id"], "b")
        self.assertTrue(classes.empty)
        self.assertEqual(set(downloads), {"Markdown", "CSV", "LaTeX", "JSON"})
        self.assertIn(b"b", downloads["CSV"])

    def test_navigation_uses_exact_identity_student_seed_and_core_baseline(self):
        ref = {"revision": "new", "split_id": "split"}
        runs = [_run("best", "baseline", .7, .9, dataset_ref=ref),
                _run("test-best", "baseline", .99, .8, dataset_ref=ref),
                _run("other", "baseline", .9, .99, dataset_ref={"revision": "old"}),
                _run("kd", "single_kd", .85, dataset_ref=ref)]
        context = target_selection(runs, "kd")
        self.assertEqual(context["comparison_runs"], ["best", "kd"])
        self.assertEqual(context["comparison_seed"], 42)
        self.assertEqual(context["comparison_student"], "tiny")
        self.assertEqual(context["comparison_baseline"], "best")
        self.assertEqual(target_selection(runs, "missing"), {})

    def test_missing_legacy_and_ambiguous_histories_never_borrow_other_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pd.DataFrame([{"mlflow_run_id": "target", "history_path": "missing.csv"},
                          {"mlflow_run_id": "other", "history_path": "good.csv"}]).to_csv(root / "summary.csv", index=False)
            pd.DataFrame([{"epoch": 1, "val_macro_f1": .8}]).to_csv(root / "good.csv", index=False)
            run = {"mlflow_run_id": "target", "source_files": [{"path": "summary.csv"}]}
            history, warning = load_run_history(root, run)
            self.assertTrue(history.empty)
            self.assertIn("okunamadı", warning)
            run["mlflow_run_id"] = "other"
            history, warning = load_run_history(root, run)
            self.assertEqual(history.iloc[0]["val_macro_f1"], .8)
            self.assertIn("train_loss", warning)
            pd.DataFrame([{"mlflow_run_id": "target"}, {"mlflow_run_id": "target"}]).to_csv(root / "summary.csv", index=False)
            run["mlflow_run_id"] = "target"
            self.assertIn("birden fazla", load_run_history(root, run)[1])
            self.assertIn("bulunamadı", load_run_history(root, {})[1])

    def test_history_accepts_recorded_run_dir_and_requires_numeric_epoch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "run").mkdir()
            pd.DataFrame([{"run_name": "legacy", "run_dir": "run"}]).to_csv(root / "summary.csv", index=False)
            pd.DataFrame([{"epoch": 2, "train_loss": .5, "val_loss": .6, "val_macro_f1": .8},
                          {"epoch": "bad", "train_loss": .4}]).to_csv(root / "run/history.csv", index=False)
            history, warning = load_run_history(root, {"run_name": "legacy", "source_files": [{"path": "summary.csv"}]})
            self.assertEqual(len(history), 1)
            self.assertIsNone(warning)
            self.assertEqual(history.iloc[0]["val_macro_f1"], .8)

    def test_export_still_contains_raw_fraction_measurements(self):
        report = build_comparison([_run("base", "baseline", .8)], ["base"], None)
        import json
        exported = json.loads(report_downloads(report)["JSON"])
        self.assertEqual(exported["rows"][0]["test_macro_f1"], .8)

    def test_navigation_applies_once_and_later_widget_changes_persist(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_string('''
from pathlib import Path
from unittest.mock import patch
import streamlit as st
from app.comparison_view import render_comparison
from tests.test_experiment_comparison import _run
runs = [_run("base", "baseline", .8, teacher_models=[], kd_type=None),
        _run("kd", "single_kd", .85, teacher_models=["teacher"], kd_type="logits"),
        _run("other", "baseline", .7, student="other", teacher_models=[], kd_type=None)]
with patch("app.comparison_view.load_comparison_runs", return_value=runs):
    render_comparison(Path("/tmp"), target_run_id=st.session_state.pop("pending_target", None))
''')
        app.session_state["pending_target"] = "kd"
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.multiselect(key="comparison_runs").value, ["base", "kd"])
        app.multiselect(key="comparison_runs").set_value(["kd"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.multiselect(key="comparison_runs").value, ["kd"])
        app.selectbox(key="comparison_student").set_value("other").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="comparison_student").value, "other")
        self.assertIsNone(app.selectbox(key="comparison_baseline").value)

    def test_teacher_target_is_not_redirected_to_another_student(self):
        self.assertEqual(target_selection([_run("teacher", "teacher", .9)], "teacher"), {})

    def test_missing_seed_shows_explanation_without_creating_invalid_selector(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_string('''
from pathlib import Path
from unittest.mock import patch
from app.comparison_view import render_comparison
from tests.test_experiment_comparison import _run
with patch("app.comparison_view.load_comparison_runs", return_value=[_run("base", "baseline", .8, seed=None)]):
    render_comparison(Path("/tmp"))
''').run()
        self.assertFalse(app.exception)
        self.assertTrue(any("seed kaydı yok" in info.value for info in app.info))
        self.assertFalse(any(widget.key == "comparison_seed" for widget in app.selectbox))
