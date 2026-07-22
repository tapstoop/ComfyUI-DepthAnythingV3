import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "nodes"))

from model_download import (  # noqa: E402
    ModelIntegrityError,
    ensure_pinned_model,
    validate_safetensors_file,
)
from model_manifest import MODEL_MANIFEST, SALAD_MANIFEST  # noqa: E402


def write_test_safetensors(path: Path, payload: bytes = b"payload") -> None:
    header = json.dumps({"tensor": {"dtype": "U8", "shape": [len(payload)], "data_offsets": [0, len(payload)]}}).encode()
    path.write_bytes(len(header).to_bytes(8, "little") + header + payload)


class ModelDownloadTests(unittest.TestCase):
    def test_manifest_entries_are_immutable_and_well_formed(self):
        for name, entry in {**MODEL_MANIFEST, SALAD_MANIFEST["filename"]: SALAD_MANIFEST}.items():
            self.assertTrue(name.endswith(".safetensors"))
            self.assertRegex(entry["revision"], r"^[0-9a-f]{40}$")
            self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(entry["size"], 0)

    def test_rejects_non_safetensors_files(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.ckpt"
            path.write_bytes(b"pickle-like data")
            with self.assertRaises(ModelIntegrityError):
                validate_safetensors_file(path)

    def test_rejects_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.safetensors"
            write_test_safetensors(path)
            with self.assertRaises(ModelIntegrityError):
                validate_safetensors_file(path, expected_sha256="0" * 64)

    def test_download_uses_pinned_revision_and_verifies_before_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "models" / "model.safetensors"
            source = Path(directory) / "source.safetensors"
            write_test_safetensors(source)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            manifest = {
                "repo_id": "owner/repo",
                "filename": "model.safetensors",
                "revision": "a" * 40,
                "sha256": digest,
                "size": source.stat().st_size,
            }
            calls = []

            def downloader(**kwargs):
                calls.append(kwargs)
                downloaded = Path(kwargs["local_dir"]) / kwargs["filename"]
                downloaded.write_bytes(source.read_bytes())
                return str(downloaded)

            result = ensure_pinned_model(target, manifest, allow_download=True, downloader=downloader)
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), source.read_bytes())
            self.assertEqual(calls[0]["revision"], "a" * 40)

    def test_local_only_never_invokes_downloader(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "missing.safetensors"
            with self.assertRaises(FileNotFoundError):
                ensure_pinned_model(
                    target,
                    MODEL_MANIFEST["da3_small.safetensors"],
                    allow_download=False,
                    downloader=mock.Mock(),
                )

    def test_rejects_downloader_file_outside_temporary_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "outside.safetensors"
            write_test_safetensors(source)
            manifest = {
                "repo_id": "owner/repo",
                "filename": "model.safetensors",
                "revision": "a" * 40,
                "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "size": source.stat().st_size,
            }
            with self.assertRaises(ModelIntegrityError):
                ensure_pinned_model(
                    Path(directory) / "models" / "model.safetensors",
                    manifest,
                    allow_download=True,
                    downloader=lambda **kwargs: str(source),
                )

    def test_huggingface_offline_environment_disables_download(self):
        for value in ("1", "true", "YES", "on"):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory, mock.patch.dict(
                os.environ, {"HF_HUB_OFFLINE": value}
            ):
                with self.assertRaises(FileNotFoundError):
                    ensure_pinned_model(
                        Path(directory) / "missing.safetensors",
                        MODEL_MANIFEST["da3_small.safetensors"],
                        allow_download=True,
                        downloader=mock.Mock(),
                    )


if __name__ == "__main__":
    unittest.main()
