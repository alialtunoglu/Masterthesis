"""Import selection flow with synthetic inbox entries and mocked services."""

from contextlib import ExitStack
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app.external_run_import import ExternalRunImportError


def import_page(root):
    from pathlib import Path
    from app.import_view import render_import
    render_import(Path(root))


class ImportViewTests(unittest.TestCase):
    def fixture(self, root, names):
        for name in names:
            bundle = root / "runs/import_inbox" / name
            bundle.mkdir(parents=True)
            (bundle / f"{name}.zip").write_bytes(b"synthetic package")

    def preview(self, root, bundle):
        return {"bundle_id": bundle.name, "status": "ready", "dataset": "appleleaf9",
                "model": "resnet18", "stage": "baseline", "checkpoint_available": False}

    def app(self, root):
        return AppTest.from_function(import_page, args=(str(root),)).run(timeout=30)

    def import_button(self, app):
        return next(button for button in app.button if button.label == "Seçili paketleri içe aktar")

    def test_pending_requires_validation_then_selection_and_confirmation(self):
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            root = Path(directory)
            self.fixture(root, ["aaaa1111-package"])
            inspect = stack.enter_context(patch("app.import_view.inspect_external_bundle", side_effect=self.preview))
            imported = stack.enter_context(patch("app.import_view.import_external_bundle"))
            app = self.app(root)
            self.assertFalse(app.exception)
            inspect.assert_not_called()
            self.assertEqual(app.dataframe[0].value["Durum"].tolist(), ["Doğrulama bekliyor"])
            self.assertEqual(app.multiselect[0].options, [])
            self.assertTrue(self.import_button(app).disabled)
            app.button(key="external_validate_bundles").click().run(timeout=30)
            self.assertFalse(app.exception)
            inspect.assert_called_once()
            self.assertEqual(app.dataframe[0].value["Durum"].tolist(), ["Aktarıma hazır"])
            app.multiselect[0].set_value(["aaaa1111-package"]).run(timeout=30)
            self.assertTrue(self.import_button(app).disabled)
            app.checkbox[0].check().run(timeout=30)
            self.assertFalse(self.import_button(app).disabled)
            imported.assert_not_called()

    def test_multi_package_import_preserves_success_when_another_fails(self):
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            root = Path(directory)
            self.fixture(root, ["aaaa1111-package", "bbbb2222-package"])
            stack.enter_context(patch("app.import_view.inspect_external_bundle", side_effect=self.preview))

            def import_bundle(root, bundle):
                if bundle.name == "bbbb2222-package":
                    raise ExternalRunImportError("synthetic import failure")
                return {"mlflow_run_id": "local-a"}

            imported = stack.enter_context(patch("app.import_view.import_external_bundle", side_effect=import_bundle))
            app = self.app(root)
            app.button(key="external_validate_bundles").click().run(timeout=30)
            app.multiselect[0].set_value(["aaaa1111-package", "bbbb2222-package"]).run(timeout=30)
            app.checkbox[0].check().run(timeout=30)
            self.import_button(app).click().run(timeout=30)
            self.assertFalse(app.exception)
            self.assertEqual(imported.call_count, 2)
            states = app.dataframe[0].value.set_index("Paket")["Durum"].to_dict()
            self.assertEqual(states, {"aaaa1111-package": "Zaten aktarılmış", "bbbb2222-package": "Doğrulama hatası"})
            outcomes = app.dataframe[1].value.set_index("Paket")
            self.assertEqual(outcomes.loc["aaaa1111-package", "Durum"], "Aktarıldı")
            self.assertEqual(outcomes.loc["bbbb2222-package", "Durum"], "Başarısız")
            self.assertEqual(outcomes.loc["bbbb2222-package", "Açıklama"], "synthetic import failure")
            self.assertEqual(app.multiselect[0].value, [])
            self.assertTrue(self.import_button(app).disabled)

    def test_changed_package_resets_validation_selection_and_confirmation(self):
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            root = Path(directory)
            self.fixture(root, ["aaaa1111-package"])
            inspect = stack.enter_context(patch("app.import_view.inspect_external_bundle", side_effect=self.preview))
            imported = stack.enter_context(patch("app.import_view.import_external_bundle"))
            app = self.app(root)
            app.button(key="external_validate_bundles").click().run(timeout=30)
            app.multiselect[0].set_value(["aaaa1111-package"]).run(timeout=30)
            app.checkbox[0].check().run(timeout=30)
            self.assertFalse(self.import_button(app).disabled)
            (root / "runs/import_inbox/aaaa1111-package/aaaa1111-package.zip").write_bytes(b"changed package with different size")
            app.run(timeout=30)
            self.assertFalse(app.exception)
            self.assertEqual(app.dataframe[0].value["Durum"].tolist(), ["Doğrulama bekliyor"])
            self.assertEqual(app.multiselect[0].value, [])
            self.assertTrue(self.import_button(app).disabled)
            app.button(key="external_validate_bundles").click().run(timeout=30)
            app.multiselect[0].set_value(["aaaa1111-package"]).run(timeout=30)
            self.assertFalse(app.checkbox[0].value)
            self.assertTrue(self.import_button(app).disabled)
            self.assertEqual(inspect.call_count, 2)
            imported.assert_not_called()

    def test_expected_list_reports_missing_packages_without_validating(self):
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            root = Path(directory)
            self.fixture(root, ["present-package"])
            inspect = stack.enter_context(patch("app.import_view.inspect_external_bundle", side_effect=self.preview))
            app = self.app(root)
            app.text_area(key="external_expected_bundles").set_value("present-package\nmissing-package\nmissing-package\n").run(timeout=30)
            self.assertFalse(app.exception)
            self.assertTrue(any("2 beklenen · 1 klasör mevcut · 1 eksik" in caption.value for caption in app.caption))
            self.assertTrue(any("Eksik paket klasörleri: missing-package" == warning.value for warning in app.warning))
            inspect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
