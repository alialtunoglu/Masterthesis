import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from app.external_run_import import SUMMARY_PATHS
from app.result_navigation import resolve_result_target


class ResultNavigationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write_rows(self, rows, stage="baseline"):
        path = self.root / SUMMARY_PATHS[stage]
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(path, index=False)

    def test_source_id_resolves_imported_local_id_and_original_index(self):
        self.write_rows([{"mlflow_run_id": "other"},
                         {"mlflow_run_id": "local", "source_mlflow_run_id": "remote"}])
        for run_id in ("remote", "local"):
            with patch("app.result_navigation.list_jobs") as jobs:
                target = resolve_result_target(self.root, run_id=run_id)
            jobs.assert_not_called()
            self.assertEqual(target["run_id"], "local")
            self.assertEqual(target["row_index"], 1)
            self.assertEqual(target["summary_path"], SUMMARY_PATHS["baseline"])
            self.assertEqual(target["row"]["source_mlflow_run_id"], "remote")

    def test_job_only_uses_existing_exact_metadata_link(self):
        self.write_rows([{"mlflow_run_id": "local", "run_name": "experiment"},
                         {"mlflow_run_id": "unrelated", "run_name": "other"}])
        with patch("app.result_navigation.list_jobs", return_value=[{"job_id": "job", "mlflow_run_id": "local"}]):
            target = resolve_result_target(self.root, job_id="job")
        self.assertEqual(target["run_id"], "local")

    def test_job_without_run_id_requires_exact_name_and_can_return_empty_local_id(self):
        self.write_rows([{"run_name": "linked"}, {"run_name": "unrelated"}])
        with patch("app.result_navigation.list_jobs", return_value=[{"job_id": "job", "run_name": "linked"}]):
            target = resolve_result_target(self.root, job_id="job")
        self.assertEqual(target["run_id"], "")
        self.assertEqual(target["row"]["run_name"], "linked")

    def test_mismatching_explicit_id_never_falls_back_to_job_or_model(self):
        self.write_rows([{"mlflow_run_id": "local", "model_name": "tiny", "seed": 42}])
        with patch("app.result_navigation.list_jobs", return_value=[{"job_id": "job", "mlflow_run_id": "local"}]):
            self.assertIsNone(resolve_result_target(self.root, job_id="job", run_id="wrong"))
        self.assertIsNone(resolve_result_target(self.root))
        with patch("app.result_navigation.list_jobs", return_value=[]):
            self.assertIsNone(resolve_result_target(self.root, job_id="missing"))

    def test_missing_and_empty_summaries_are_skipped(self):
        path = self.root / SUMMARY_PATHS["baseline"]
        path.parent.mkdir(parents=True)
        path.write_text("")
        self.assertIsNone(resolve_result_target(self.root, run_id="missing"))

    def test_duplicate_id_across_summaries_and_ambiguous_job_raise(self):
        self.write_rows([{"mlflow_run_id": "same"}])
        self.write_rows([{"mlflow_run_id": "same"}], "knowledge_distillation")
        with self.assertRaisesRegex(ValueError, "birden fazla"):
            resolve_result_target(self.root, run_id="same")
        with patch("app.result_navigation.list_jobs", return_value=[{"job_id": "job", "mlflow_run_id": "same"}]):
            with self.assertRaisesRegex(ValueError, "birden fazla"):
                resolve_result_target(self.root, job_id="job")
