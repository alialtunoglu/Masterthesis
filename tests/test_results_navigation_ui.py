"""Read-only AppTest coverage of monitor handoffs and lazy Results tabs."""

from contextlib import ExitStack
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from app.external_run_import import SUMMARY_PATHS
from tests.test_experiment_comparison import _run


class ResultsNavigationUITests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.patches = ExitStack()
        self.addCleanup(self.patches.close)
        for name in ("app.ui_utils.get_project_root", "app.result_loader.get_project_root"):
            self.patches.enter_context(patch(name, return_value=self.root))
        self.jobs = self.patches.enter_context(patch("app.experiment_runner.list_jobs", return_value=[]))
        self.patches.enter_context(patch("app.gpu_view.render_gpu_overview"))
        self.import_view = self.patches.enter_context(patch("app.import_view.render_import"))
        self.comparison_loader = self.patches.enter_context(patch("app.comparison_view.load_comparison_runs", return_value=[]))
        self.write_rows([
            {"mlflow_run_id": "other", "run_name": "other", "dataset_name": "appleleaf9",
             "model_name": "mobilenet_v3_small", "seed": 1, "test_macro_f1": .91},
            {"mlflow_run_id": "local", "source_mlflow_run_id": "remote", "run_name": "target",
             "dataset_name": "plantvillage", "model_name": "mobilenet_v3_small", "seed": 42, "test_macro_f1": .83},
        ])

    def write_rows(self, rows, stage="baseline"):
        path = self.root / SUMMARY_PATHS[stage]
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(path, index=False)

    def open_results(self, *, view=None, run_id=""):
        app = AppTest.from_file("app/streamlit_app.py").run(timeout=30)
        self.assertFalse(app.exception)
        if view:
            app.session_state["results_target_view"] = view
            app.session_state["results_target_job_id"] = "monitor-job"
            app.session_state["results_target_run_id"] = run_id
        app.switch_page("pages/4_Results_Explorer.py").run(timeout=30)
        self.assertFalse(app.exception)
        return app

    def test_monitor_handoff_focuses_exact_imported_result_and_scales_display(self):
        app = self.open_results(view="results", run_id="remote")
        self.assertEqual(app.session_state["results_active_tab"], "Sonuçlar")
        self.assertEqual(app.session_state["results_focus"]["run_id"], "local")
        self.assertNotIn("results_target_view", app.session_state.filtered_state)
        percent = next(item.value for item in app.dataframe if "Test Macro-F1 (%)" in item.value)
        self.assertEqual(len(percent), 1)
        self.assertEqual(percent.iloc[0]["Test Macro-F1 (%)"], 83.)
        raw = next(item.value for item in app.dataframe if "mlflow_run_id" in item.value)
        self.assertEqual(raw.iloc[0]["mlflow_run_id"], "local")
        self.assertEqual(raw.iloc[0]["test_macro_f1"], .83)
        self.comparison_loader.assert_not_called()
        self.import_view.assert_not_called()
        self.assertFalse(any(item.key == "artifact_source" for item in app.selectbox))

    def test_comparison_handoff_is_exact_and_applies_only_once(self):
        self.write_rows([{"mlflow_run_id": "kd", "dataset_name": "appleleaf9",
                          "student_model_name": "mobilenet_v3_small", "seed": 42}], "knowledge_distillation")
        ref = {"revision": "new", "split_id": "split"}
        self.comparison_loader.return_value = [
            _run("base", "baseline", .8, dataset_ref=ref),
            _run("wrong-version", "baseline", .99, .99, dataset_ref={"revision": "old", "split_id": "old"}),
            _run("kd", "single_kd", .85, dataset_ref=ref),
        ]
        app = self.open_results(view="comparison", run_id="kd")
        self.assertEqual(app.session_state["results_active_tab"], "Karşılaştırma ve Rapor")
        self.assertEqual(app.multiselect(key="comparison_runs").value, ["base", "kd"])
        self.assertEqual(app.selectbox(key="comparison_seed").value, 42)
        self.assertEqual(app.selectbox(key="comparison_student").value, "tiny")
        self.assertNotIn("results_comparison_target", app.session_state.filtered_state)
        app.multiselect(key="comparison_runs").set_value(["kd"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.multiselect(key="comparison_runs").value, ["kd"])
        self.import_view.assert_not_called()
        self.assertFalse(any(item.key == "results_source" for item in app.selectbox))

    def test_missing_or_ambiguous_handoff_warns_without_selecting_a_run(self):
        for ambiguous in (False, True):
            with self.subTest(ambiguous=ambiguous):
                if ambiguous:
                    self.write_rows([{"mlflow_run_id": "duplicate"}, {"mlflow_run_id": "duplicate"}])
                app = self.open_results(view="comparison", run_id="duplicate" if ambiguous else "missing")
                self.assertEqual(app.session_state["results_active_tab"], "Sonuçlar")
                self.assertNotIn("results_focus", app.session_state.filtered_state)
                self.assertNotIn("results_comparison_target", app.session_state.filtered_state)
                self.assertTrue(any("tekil bir sonuç" in item.value for item in app.warning))
                if ambiguous:
                    self.assertTrue(any("birden fazla" in item.value for item in app.warning))
        self.comparison_loader.assert_not_called()

    def test_lazy_tab_changes_preserve_results_filter_and_comparison_selection(self):
        self.comparison_loader.return_value = [_run("base", "baseline", .8), _run("kd", "single_kd", .85)]
        app = self.open_results()
        dataset_key = "results_baseline_baseline_results_csv_dataset_single"
        app.selectbox(key=dataset_key).set_value("plantvillage").run()
        app.session_state["results_active_tab"] = "Karşılaştırma ve Rapor"
        app.run()
        self.assertFalse(app.exception)
        app.multiselect(key="comparison_runs").set_value(["kd"]).run()
        calls = self.comparison_loader.call_count
        app.session_state["results_active_tab"] = "İçe Aktar"
        app.run()
        self.assertFalse(app.exception)
        self.import_view.assert_called_once_with(self.root)
        self.assertEqual(self.comparison_loader.call_count, calls)
        self.assertFalse(app.selectbox)
        app.session_state["results_active_tab"] = "Sonuçlar"
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key=dataset_key).value, "plantvillage")
        app.session_state["results_active_tab"] = "Karşılaştırma ve Rapor"
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.multiselect(key="comparison_runs").value, ["kd"])
