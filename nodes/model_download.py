"""Safe, reproducible model download helpers.

This module intentionally has no ComfyUI or torch imports so it can be tested
without initializing CUDA.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Callable


class ModelIntegrityError(RuntimeError):
    """Raised when a checkpoint does not match its pinned manifest entry."""


_HASH_CACHE: dict[tuple[str, int, int], str] = {}


def sha256_file(path: str | Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _cached_sha256(path: str, size: int, mtime_ns: int) -> str:
    key = (path, size, mtime_ns)
    if key not in _HASH_CACHE:
        _HASH_CACHE[key] = sha256_file(path)
    return _HASH_CACHE[key]


def validate_safetensors_file(
    path: str | Path,
    *,
    expected_sha256: str | None = None,
    expected_size: int | None = None,
) -> Path:
    """Validate extension, basic safetensors structure, size and optional hash."""
    candidate = Path(path)
    if candidate.suffix.lower() != ".safetensors":
        raise ModelIntegrityError(f"Only .safetensors checkpoints are accepted: {candidate}")
    if not candidate.is_file():
        raise FileNotFoundError(candidate)

    actual_size = candidate.stat().st_size
    if expected_size is not None and actual_size != expected_size:
        raise ModelIntegrityError(
            f"Unexpected size for {candidate.name}: {actual_size} bytes, expected {expected_size}"
        )

    with candidate.open("rb") as handle:
        header_size_bytes = handle.read(8)
        if len(header_size_bytes) != 8:
            raise ModelIntegrityError(f"Invalid safetensors header in {candidate.name}")
        header_size = int.from_bytes(header_size_bytes, "little")
        if header_size <= 0 or header_size > min(actual_size - 8, 100 * 1024 * 1024):
            raise ModelIntegrityError(f"Invalid safetensors header size in {candidate.name}")
        try:
            header = json.loads(handle.read(header_size))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ModelIntegrityError(f"Invalid safetensors metadata in {candidate.name}") from exc
        if not isinstance(header, dict):
            raise ModelIntegrityError(f"Invalid safetensors metadata in {candidate.name}")

    if expected_sha256 is not None:
        stat = candidate.stat()
        actual_hash = _cached_sha256(str(candidate.resolve()), stat.st_size, stat.st_mtime_ns)
        if actual_hash.lower() != expected_sha256.lower():
            raise ModelIntegrityError(
                f"SHA-256 mismatch for {candidate.name}: {actual_hash}, expected {expected_sha256}"
            )
    return candidate


def ensure_pinned_model(
    destination: str | Path,
    manifest: dict,
    *,
    allow_download: bool,
    tqdm_class=None,
    downloader: Callable | None = None,
) -> Path:
    """Return a verified model, downloading the pinned artifact if allowed."""
    target = Path(destination)
    if target.exists():
        return validate_safetensors_file(
            target,
            expected_sha256=manifest["sha256"],
            expected_size=manifest["size"],
        )
    offline = os.getenv("HF_HUB_OFFLINE", "0").strip().lower() in {"1", "true", "yes", "on"}
    if not allow_download or offline:
        raise FileNotFoundError(
            f"Pinned model is not available locally: {target}. "
            "Enable downloads or place the verified file in the model directory."
        )

    if downloader is None:
        try:
            from huggingface_hub import hf_hub_download
        except ImportError as exc:
            raise ImportError(
                "huggingface_hub is required for model downloads. Install requirements.txt "
                "or place the model manually."
            ) from exc
        downloader = hf_hub_download

    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{target.stem}-", dir=target.parent) as temp_dir:
        downloaded = downloader(
            repo_id=manifest["repo_id"],
            filename=manifest["filename"],
            revision=manifest["revision"],
            local_dir=temp_dir,
            tqdm_class=tqdm_class,
        )
        verified = validate_safetensors_file(
            downloaded,
            expected_sha256=manifest["sha256"],
            expected_size=manifest["size"],
        )
        if verified.is_symlink():
            raise ModelIntegrityError("Downloader returned a symbolic link instead of a model file")
        try:
            verified.resolve().relative_to(Path(temp_dir).resolve())
        except ValueError as exc:
            raise ModelIntegrityError("Downloader returned a file outside its temporary directory") from exc
        os.replace(verified, target)
        stat = target.stat()
        _HASH_CACHE[(str(target.resolve()), stat.st_size, stat.st_mtime_ns)] = manifest["sha256"]

    return target
