import unittest

import pandas as pd

from app.result_presentation import presentation_frame, run_label


class ResultPresentationTests(unittest.TestCase):
    def test_display_scales_once_and_does_not_mutate_raw_metrics_or_deltas(self):
        raw = pd.DataFrame([{"test_macro_f1": .83, "precision": .75,
                             "delta_macro_f1_pp": 3., "params": 12}])
        before = raw.copy(deep=True)
        display = presentation_frame(raw)
        pd.testing.assert_frame_equal(raw, before)
        self.assertEqual(display.iloc[0]["Test Macro-F1 (%)"], 83.)
        self.assertEqual(display.iloc[0]["Precision (%)"], 75.)
        self.assertEqual(display.iloc[0]["Macro-F1 farkı (yüzde puan)"], 3.)
        pd.testing.assert_frame_equal(display, presentation_frame(display))

    def test_labels_accept_raw_and_normalized_records_and_missing_values(self):
        label = run_label({"student_model_name": "tiny", "teacher_models": '["A", "B"]',
                           "kd_type": "logits", "seed": 42, "mlflow_run_id": "1234567890abcdef"})
        self.assertEqual(label, "tiny ← A + B | logits | seed=42 | 1234567890ab")
        self.assertIn("tiny | baseline", run_label({"model": "tiny", "kd_type": float("nan")}))

    def test_hardware_precision_is_not_scaled(self):
        raw = pd.DataFrame([{"precision": "fp32", "test_accuracy": .9}])
        display = presentation_frame(raw)
        self.assertEqual(display.iloc[0]["precision"], "fp32")
        self.assertEqual(display.iloc[0]["Test Accuracy (%)"], 90.)
