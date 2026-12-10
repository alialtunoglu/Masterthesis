import subprocess
import sys
import unittest

from app.launch_summary import experiment_summary, template_label
from app.kd_launcher import _teacher_label


class LaunchSummaryTests(unittest.TestCase):
    def test_summary_uses_current_values_and_preserves_identity(self):
        ref = {"revision": "a" * 64, "split_id": "b" * 64}
        lines = experiment_summary("fixture", ref, "student", {"epochs": 17, "batch_size": 3,
            "gradient_accumulation_steps": 4}, 123, "2", teachers=[{"model_name": "teacher", "run_id": "c" * 32}],
            method="Feature-based")
        text = "\n".join(lines)
        for value in ("a" * 12, "b" * 12, "Öğrenci: student", "teacher", "c" * 12,
                      "Feature-based", "Seed 123", "Epoch 17", "Fiziksel batch 3", "Etkin batch 12", "GPU 2"):
            self.assertIn(value, text)
        self.assertNotIn("a" * 64, text)
        self.assertEqual(ref["split_id"], "b" * 64)

    def test_labels_and_missing_values_are_readable(self):
        self.assertEqual(template_label("configs/presets/teacher_baseline/cnn.json"), "cnn · Genel şablon")
        self.assertNotIn("/", template_label("configs/baseline/dataset/model_name.json"))
        self.assertEqual(_teacher_label({"mlflow_run_id": "a" * 32, "best_val_macro_f1": .875}),
                         "Val F1 87.5% · " + "a" * 12)
        self.assertIn("yok", _teacher_label({"mlflow_run_id": "id", "best_val_macro_f1": None}))
        text = "\n".join(experiment_summary("legacy", None, "model", {"batch_size": 8, "epochs": 2}, 0, "cpu"))
        self.assertIn("eski kayıt · sürüm/bölme kimliği yok", text)
        self.assertIn("Batch 8", text)
        self.assertIn("CPU", text)

    def test_selected_seed_reaches_snapshot_cli_and_portable_payload(self):
        # AppTest navigation and trainer imports both own process-wide state.
        code = r'''
import copy
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from app import standard_launcher as launcher
from src.training import train_baseline, train_teacher

def widget(items, label):
    return next(item for item in items if item.label == label)

with tempfile.TemporaryDirectory() as folder:
    for page, module, launch, seed in [
        ('2_Baseline_Experiments.py', train_baseline, 'Eğitimi Başlat', 0),
        ('5_CNN_Teacher_Experiments.py', train_teacher, 'Teacher Eğitimi Başlat', 193),
        ('6_Vision_Transformer_Teacher_Experiments.py', train_teacher, 'ViT Eğitimi Başlat', 193)]:
        snapshots, exports, launches = [], [], []
        def snapshot(payload, job_id):
            snapshots.append(copy.deepcopy(payload))
            path = Path(folder) / (job_id + '.json')
            path.write_text(json.dumps(payload))
            return str(path)
        def export(**kwargs):
            exports.append(copy.deepcopy(kwargs))
        def start(command, metadata):
            launches.append((command, metadata))
            return metadata
        with patch.object(launcher, 'save_job_config_snapshot', side_effect=snapshot), \
             patch.object(launcher, 'render_notebook_download', side_effect=export), \
             patch.object(launcher, 'start_job', side_effect=start), \
             patch.object(launcher, 'open_queued_job'):
            app = AppTest.from_file('app/streamlit_app.py').run(timeout=60)
            app.switch_page('pages/' + page).run(timeout=60)
            assert not app.exception, app.exception
            widget(app.number_input, 'Eğitim seed').set_value(seed).run(timeout=60)
            widget(app.number_input, 'Epochs').set_value(9).run(timeout=60)
            if 'Transformer' in page:
                widget(app.number_input, 'Physical batch size').set_value(3).run(timeout=60)
                widget(app.number_input, 'Gradient accumulation').set_value(4).run(timeout=60)
                assert any('Etkin batch 12' in item.value for item in app.markdown)
            assert any(f'Seed {seed}' in item.value and 'Epoch 9' in item.value for item in app.markdown)
            assert exports[-1]['runtime_config']['seed'] == seed
            assert '--seed' in exports[-1]['command']
            command = exports[-1]['command']
            with patch.object(sys, 'argv', command[2:]):
                assert module.build_final_config(module.parse_args())['seed'] == seed
            widget(app.checkbox, 'Uzun süren eğitimi onaylıyorum').set_value(True).run(timeout=60)
            widget(app.button, launch).click().run(timeout=60)
            assert not app.exception, app.exception
            assert snapshots[-1]['seed'] == seed
            assert snapshots[-1].get('dataset_ref') == exports[-1]['runtime_config'].get('dataset_ref')
            command, metadata = launches[-1]
            with patch.object(sys, 'argv', command[2:]):
                assert module.build_final_config(module.parse_args())['seed'] == seed
            assert metadata['config'] == command[command.index('--config') + 1]
print('LAUNCH_SEED_OK')
'''
        result = subprocess.run([sys.executable, "-c", code], text=True, capture_output=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("LAUNCH_SEED_OK", result.stdout)

    def test_kd_summary_tracks_nested_values_and_dynamic_teacher_selection(self):
        code = r'''
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from app import kd_launcher

def widget(items, label):
    return next(item for item in items if item.label == label)

rows = [{'model_name': model, 'mlflow_run_id': run_id, 'checkpoint_path': model + '.pt',
         'checkpoint_sha256': 'a' * 64, 'best_val_macro_f1': None}
        for model, run_id in [('resnet50', 'b' * 32), ('densenet121', 'c' * 32)]]
for page, launch in [('8_Knowledge_Distillation.py', 'KD Eğitimini Başlat'),
                     ('9_Multi_Teacher_Knowledge_Distillation.py', 'Multi-KD Eğitimini Başlat')]:
    with patch.object(kd_launcher, 'teacher_candidates', return_value=[]) as candidates, \
         patch('app.portable_notebook.render_notebook_download') as export:
        app = AppTest.from_file('app/streamlit_app.py').run(timeout=60)
        app.switch_page('pages/' + page).run(timeout=60)
        assert not app.exception, app.exception
        assert any('Öğretmen: Seçilmedi' in item.value for item in app.markdown)
        candidates.return_value = rows
        app.run(timeout=60)
        assert not app.exception, app.exception
        assert not app.error, [item.value for item in app.error]
        widget(app.number_input, 'Eğitim seed').set_value(0).run(timeout=60)
        widget(app.number_input, 'Epochs').set_value(13).run(timeout=60)
        widget(app.number_input, 'Batch size').set_value(7).run(timeout=60)
        assert not app.exception, app.exception
        assert any('Seed 0' in item.value and 'Epoch 13' in item.value and 'Batch 7' in item.value for item in app.markdown)
        assert any('c' * 12 in item.value for item in app.markdown)
        assert any(item.value == 'c' * 32 for item in app.code)
        payload = export.call_args.kwargs['runtime_config']
        assert payload['experiment']['seed'] == 0
        assert payload['training']['epochs'] == 13
        assert payload['training']['batch_size'] == 7
        assert widget(app.button, launch).disabled
print('KD_SUMMARY_OK')
'''
        result = subprocess.run([sys.executable, "-c", code], text=True, capture_output=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("KD_SUMMARY_OK", result.stdout)
