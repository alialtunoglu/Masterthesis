"""Read-only import preview contracts using disposable synthetic packages."""

import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch

from app.external_run_import import (
    ExternalRunImportError,
    import_external_bundle,
    inspect_external_bundle,
)
from src.tracking.external_bundle import create_external_bundle


class ImportPreviewTests(unittest.TestCase):
    def fixture(self, base, *, checkpoint=True):
        source, target = base / "source", base / "target"
        history = source / "results/baseline/runs/demo/history.csv"
        history.parent.mkdir(parents=True)
        history.write_text("epoch,loss\n1,0.2\n", encoding="utf-8")
        split = source / "splits/appleleaf9.json"
        split.parent.mkdir(parents=True)
        split.write_text('{"classes": ["a", "b"]}', encoding="utf-8")
        row = {"run_name": "demo", "stage": "baseline", "dataset_name": "appleleaf9",
               "model_name": "mobilenet_v3_small", "seed": 42,
               "history_path": "results/baseline/runs/demo/history.csv",
               "split_file": "splits/appleleaf9.json"}
        if checkpoint:
            model = source / "checkpoints/demo.pt"
            model.parent.mkdir(parents=True)
            model.write_bytes(b"synthetic checkpoint")
            row["checkpoint_path"] = "checkpoints/demo.pt"
        outputs = create_external_bundle(source, row, source_commit="a" * 40, output_dir=base / "out")
        local_split = target / row["split_file"]
        local_split.parent.mkdir(parents=True)
        shutil.copy2(split, local_split)
        inbox = target / "runs/import_inbox" / outputs.bundle_id
        inbox.mkdir(parents=True)
        archive = inbox / outputs.archive.name
        shutil.copy2(outputs.archive, archive)
        if outputs.checkpoint:
            shutil.copy2(outputs.checkpoint, inbox / outputs.checkpoint.name)
        return target, inbox, archive, outputs.bundle_id

    def snapshot(self, root):
        return {path.relative_to(root).as_posix():
                (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else None
                for path in root.rglob("*")}

    def inspect_unchanged(self, root, inbox):
        before = self.snapshot(root)
        try:
            with patch("app.external_run_import._default_register_run") as register:
                preview = inspect_external_bundle(root, inbox)
                register.assert_not_called()
                return preview
        finally:
            self.assertEqual(self.snapshot(root), before, "Preview must not mutate project files or directories")

    def rewrite_zip(self, archive, *, tamper=False, unexpected=False):
        with zipfile.ZipFile(archive) as bundle:
            entries = {info.filename: bundle.read(info) for info in bundle.infolist()}
        if tamper:
            member = json.loads(entries["manifest.json"])["files"][0]["member"]
            entries[member] = b"tampered payload"
        if unexpected:
            entries["unexpected.txt"] = b"not declared in manifest"
        with zipfile.ZipFile(archive, "w") as bundle:
            for name, contents in entries.items():
                bundle.writestr(name, contents)

    def test_ready_preview_is_read_only_with_optional_checkpoint(self):
        for checkpoint in (True, False):
            with self.subTest(checkpoint=checkpoint), tempfile.TemporaryDirectory() as directory:
                root, inbox, _, bundle_id = self.fixture(Path(directory), checkpoint=checkpoint)
                preview = self.inspect_unchanged(root, inbox)
                self.assertEqual(preview, {"bundle_id": bundle_id, "run_name": "demo",
                                          "stage": "baseline", "dataset": "appleleaf9",
                                          "model": "mobilenet_v3_small", "kd_type": None, "seed": 42,
                                          "checkpoint_available": checkpoint, "status": "ready"})
                self.assertFalse((root / "results").exists())
                self.assertFalse((root / "checkpoints").exists())
                self.assertFalse((root / "runs/imported").exists())

    def test_existing_receipt_is_reported_without_importing_again(self):
        with tempfile.TemporaryDirectory() as directory:
            root, inbox, _, _ = self.fixture(Path(directory))
            register = Mock(return_value="synthetic-local-run")
            receipt = import_external_bundle(root, inbox, register_run=register)
            register.assert_called_once()
            preview = self.inspect_unchanged(root, inbox)
            self.assertEqual(preview["status"], "imported")
            self.assertEqual(preview["bundle_id"], receipt["bundle_id"])
            register.assert_called_once()

    def test_rejects_tampered_archive_payload_without_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root, inbox, archive, _ = self.fixture(Path(directory))
            self.rewrite_zip(archive, tamper=True)
            with self.assertRaisesRegex(ExternalRunImportError, "Artifact hash mismatch"):
                self.inspect_unchanged(root, inbox)

    def test_rejects_tampered_checkpoint_without_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root, inbox, _, _ = self.fixture(Path(directory))
            next(inbox.glob("*.pt")).write_bytes(b"tampered checkpoint")
            with self.assertRaisesRegex(ExternalRunImportError, "Checkpoint hash mismatch"):
                self.inspect_unchanged(root, inbox)

    def test_rejects_existing_target_collisions_without_overwriting(self):
        for target, message in [("results/baseline/runs/demo/history.csv", "Artifact target collision"),
                                ("checkpoints/demo.pt", "Checkpoint target collision")]:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                root, inbox, _, _ = self.fixture(Path(directory))
                occupied = root / target
                occupied.parent.mkdir(parents=True)
                occupied.write_bytes(b"keep existing local result")
                with self.assertRaisesRegex(ExternalRunImportError, message):
                    self.inspect_unchanged(root, inbox)

    def test_rejects_malformed_zip_as_import_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root, inbox, archive, _ = self.fixture(Path(directory))
            archive.write_bytes(b"not a ZIP file")
            with self.assertRaises(ExternalRunImportError):
                self.inspect_unchanged(root, inbox)

    def test_rejects_malformed_manifest_records_without_writes(self):
        cases = [("manifest", []), ("files", {}), ("files", ["not an object"]),
                 ("result_row", ["not an object"]), ("checkpoint", ["not an object"])]
        for field, value in cases:
            with self.subTest(field=field, value=value), tempfile.TemporaryDirectory() as directory:
                root, inbox, archive, _ = self.fixture(Path(directory))
                with zipfile.ZipFile(archive) as bundle:
                    entries = {info.filename: bundle.read(info) for info in bundle.infolist()}
                manifest = json.loads(entries["manifest.json"])
                if field == "manifest":
                    manifest = value
                else:
                    manifest[field] = value
                entries["manifest.json"] = json.dumps(manifest).encode()
                with zipfile.ZipFile(archive, "w") as bundle:
                    for name, contents in entries.items():
                        bundle.writestr(name, contents)
                with self.assertRaisesRegex(ExternalRunImportError, "JSON object|files.*list"):
                    self.inspect_unchanged(root, inbox)

    def test_rejects_unexpected_archive_and_inbox_files(self):
        for location in ("archive", "inbox"):
            with self.subTest(location=location), tempfile.TemporaryDirectory() as directory:
                root, inbox, archive, _ = self.fixture(Path(directory))
                if location == "archive":
                    self.rewrite_zip(archive, unexpected=True)
                else:
                    (inbox / "unexpected.txt").write_bytes(b"unexpected")
                with self.assertRaisesRegex(ExternalRunImportError, "unexpected files"):
                    self.inspect_unchanged(root, inbox)

    def test_rejects_mismatched_local_split_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root, inbox, _, _ = self.fixture(Path(directory))
            (root / "splits/appleleaf9.json").write_text('{"classes": ["different"]}', encoding="utf-8")
            with self.assertRaisesRegex(ExternalRunImportError, "split does not match"):
                self.inspect_unchanged(root, inbox)


if __name__ == "__main__":
    unittest.main()
