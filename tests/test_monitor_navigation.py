"""Monitor navigation and live controls, without training or hardware access."""

from contextlib import ExitStack
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class MonitorNavigationTests(unittest.TestCase):
    def monitor(self, jobs, stack):
        stack.enter_context(patch("app.experiment_runner.list_jobs", return_value=jobs))
        stack.enter_context(patch("app.experiment_runner.get_recovery_status", return_value={}))
        stack.enter_context(patch("app.experiment_runner.get_queue_worker_status", return_value={"running": True}))
        stack.enter_context(patch("app.experiment_runner.read_log_tail", return_value=""))
        stack.enter_context(patch("app.gpu_view.render_gpu_overview"))
        stack.enter_context(patch("app.run_transfer.can_export", return_value=False))
        app = AppTest.from_file("app/streamlit_app.py").run(timeout=30)
        return app.switch_page("pages/3_Job_Monitor.py").run(timeout=30)

    def job(self, job_id="12345678-full-job-id", status="finished"):
        return {"job_id": job_id, "stage": "baseline", "status": status,
                "dataset": "plantvillage", "model": "resnet18"}

    def test_navigation_stores_explicit_target_and_run_id_fallback(self):
        from app.experiment_ui import open_job_results

        for fields, expected in [({"mlflow_run_id": "preferred", "run_id": "legacy"}, "preferred"),
                                 ({"run_id": "legacy"}, "legacy"), ({}, "")]:
            for comparison in (False, True):
                state = {}
                with self.subTest(fields=fields, comparison=comparison), \
                        patch("app.experiment_ui.st.session_state", state), \
                        patch("app.experiment_ui.st.switch_page") as switch:
                    open_job_results({"job_id": 123, **fields}, comparison=comparison)
                    self.assertEqual(state, {"results_target_job_id": "123",
                                             "results_target_run_id": expected,
                                             "results_target_view": "comparison" if comparison else "results"})
                    switch.assert_called_once_with("pages/4_Results_Explorer.py")

    def test_finished_actions_preserve_selected_job(self):
        for label, view in [("Bu deneyin sonucunu aç", "results"),
                            ("Baseline ile karşılaştır", "comparison")]:
            with self.subTest(label=label), ExitStack() as stack:
                job = self.job()
                if view == "comparison":
                    job.update(stage="knowledge_distillation", teacher_model="resnet50", kd_type="logit")
                app = self.monitor([self.job("other-job"), job], stack)
                next(widget for widget in app.selectbox if widget.label == "Deney seç").select(job["job_id"]).run(timeout=30)
                stack.enter_context(patch("app.experiment_ui.st.switch_page"))
                next(button for button in app.button if button.label == label).click().run(timeout=30)
                self.assertFalse(app.exception)
                self.assertEqual(app.session_state["results_target_job_id"], job["job_id"])
                self.assertEqual(app.session_state["results_target_view"], view)

    def test_only_distillation_jobs_offer_baseline_comparison(self):
        for stage in ("baseline", "teacher_cnn", "teacher_vision_transformer",
                      "knowledge_distillation", "multi_teacher_knowledge_distillation"):
            with self.subTest(stage=stage), ExitStack() as stack:
                job = self.job()
                job["stage"] = stage
                app = self.monitor([job], stack)
                labels = [button.label for button in app.button]
                self.assertIn("Bu deneyin sonucunu aç", labels)
                self.assertEqual("Baseline ile karşılaştır" in labels, stage.endswith("distillation"))

    def test_fresh_status_removes_stop_controls(self):
        job = self.job(status="running")
        with ExitStack() as stack:
            app = self.monitor([job], stack)
            self.assertIn("Zorla Durdur", [button.label for button in app.button])
            job["status"] = "finished"
            app.button(key="monitor_refresh_now").click().run(timeout=30)
            self.assertFalse(app.exception)
            self.assertNotIn("Zorla Durdur", [button.label for button in app.button])
            self.assertIn("Bu deneyin sonucunu aç", [button.label for button in app.button])
            self.assertEqual(next(metric.value for metric in app.metric if metric.label == "Durum"), "Tamamlandı")

    def test_confirmation_does_not_transfer_between_jobs(self):
        jobs = [self.job("12345678-first", "queued"), self.job("87654321-second", "queued")]
        with ExitStack() as stack:
            app = self.monitor(jobs, stack)
            app.checkbox(key="confirm_cancel_12345678-first").check().run(timeout=30)
            self.assertFalse(next(button for button in app.button if button.label == "Kuyruktan çıkar").disabled)
            next(widget for widget in app.selectbox if widget.label == "Deney seç").select("87654321-second").run(timeout=30)
            self.assertFalse(app.exception)
            self.assertFalse(app.checkbox(key="confirm_cancel_87654321-second").value)
            self.assertTrue(next(button for button in app.button if button.label == "Kuyruktan çıkar").disabled)

    def test_option_uses_short_id_and_detail_keeps_full_id(self):
        job = self.job()
        with ExitStack() as stack:
            app = self.monitor([job], stack)
        option = next(widget for widget in app.selectbox if widget.label == "Deney seç").options[0]
        self.assertIn("resnet18", option)
        self.assertIn("Tamamlandı", option)
        self.assertIn("12345678", option)
        self.assertNotIn(job["job_id"], option)
        self.assertTrue(any(job["job_id"] in caption.value for caption in app.caption))

    def test_auto_refresh_uses_configured_fragment_interval(self):
        import streamlit as st

        original_fragment = st.fragment
        intervals = []

        def fragment(*args, **kwargs):
            intervals.append(kwargs.get("run_every"))
            return original_fragment(*args, **kwargs)

        with ExitStack() as stack:
            stack.enter_context(patch("streamlit.fragment", side_effect=fragment))
            app = self.monitor([self.job()], stack)
            self.assertIsNone(intervals[-1])
            app.checkbox(key="monitor_auto_refresh").check().run(timeout=30)
            self.assertFalse(app.exception)
            self.assertEqual(intervals[-1], 5)
            next(widget for widget in app.number_input if widget.label == "Yenileme saniyesi").set_value(9).run(timeout=30)
            self.assertEqual(intervals[-1], 9)
        source = Path("app/pages/3_Job_Monitor.py").read_text()
        self.assertNotIn("time.sleep", source)

    def test_metric_cards_scale_scores_and_preserve_losses(self):
        with ExitStack() as stack:
            stack.enter_context(patch("app.experiment_runner.parse_log_progress", return_value={
                "metrics": {"val_macro_f1": .87654, "val_accuracy": .91234,
                            "val_loss": .123456, "train_loss": .234567}}))
            app = self.monitor([self.job()], stack)
        self.assertFalse(app.exception)
        metrics = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(metrics["Validation Macro-F1 (%)"], "87.65%")
        self.assertEqual(metrics["Validation Accuracy (%)"], "91.23%")
        self.assertEqual(metrics["val_loss"], "0.123456")
        self.assertEqual(metrics["train_loss"], "0.234567")
        self.assertTrue(any("0–1" in caption.value for caption in app.caption))
        self.assertEqual(app.dataframe[-1].value["val_macro_f1"].iloc[0], .87654)

    def test_transfer_import_button_opens_import_tab_and_keeps_prepared_folder(self):
        with ExitStack() as stack:
            app = self.monitor([self.job()], stack)
            stack.enter_context(patch("app.run_transfer.can_export", return_value=True))
            switch = stack.enter_context(patch("streamlit.switch_page"))
            transfer = {"folder": "synthetic/transfer", "inbox_folder": "runs/import_inbox/synthetic"}
            app.session_state["transfer_ready_12345678-full-job-id"] = transfer
            app.run(timeout=30)
            app.button(key="transfer_import_12345678-full-job-id").click().run(timeout=30)
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state["results_active_tab"], "İçe Aktar")
            self.assertEqual(app.session_state["transfer_ready_12345678-full-job-id"], transfer)
            switch.assert_called_once_with("pages/4_Results_Explorer.py")


if __name__ == "__main__":
    unittest.main()
