# Security policy

## Supported version

Security fixes target the latest tagged release and the `main` branch.

## Design guarantees

- The extension never installs Python packages or downloads executables at startup.
- Model auto-downloads are restricted to the allowlist in `nodes/model_manifest.py`.
- Allowlisted downloads use immutable Hugging Face revisions and verified SHA-256 hashes.
- Checkpoints must use the non-pickle `.safetensors` format.
- `HF_HUB_OFFLINE=1` or the loader's `local_only` policy disables model network access.
- There is no telemetry.

Optional performance and 3D dependencies are never installed automatically. Review
their platform-specific wheels before installing them.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting for this repository. Do not include
private model URLs, tokens, prompts, or generated customer data in a public issue.
