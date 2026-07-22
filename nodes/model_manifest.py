"""Pinned model sources used by the opt-in Hugging Face downloader.

Revisions and hashes come from the repositories' public Hugging Face API
metadata. Updating a model is an explicit code review change.
"""

MODEL_MANIFEST = {
    "da3_small.safetensors": {
        "repo_id": "depth-anything/DA3-SMALL",
        "filename": "model.safetensors",
        "revision": "e08cab65ca0ec38e7826075418411ab90cab4da3",
        "sha256": "364492e38a3a06d221ac75da7f6621ada3f2361cd24fde11ba79091e9f40efcf",
        "size": 137248940,
        "license": "Apache-2.0",
    },
    "da3_base.safetensors": {
        "repo_id": "depth-anything/DA3-BASE",
        "filename": "model.safetensors",
        "revision": "f4a6c9b3c95e41c82048423d3493a81ec3fa810e",
        "sha256": "e01067dc1659613083d9145a9a2547ccdbe6ccbbf83c4fe7b3e8a4e2bdae78b5",
        "size": 541518028,
        "license": "Apache-2.0",
    },
    "da3_large.safetensors": {
        "repo_id": "depth-anything/DA3-LARGE-1.1",
        "filename": "model.safetensors",
        "revision": "0e109ae307c5982f319a67cf6f9f99ccdc0ec97c",
        "sha256": "739905c423cf0d6ccaf9e61a8401d82ba1ac32d7f4d3ee6dca8f92b377633f64",
        "size": 1643843860,
        "license": "Apache-2.0",
    },
    "da3_giant.safetensors": {
        "repo_id": "depth-anything/DA3-GIANT-1.1",
        "filename": "model.safetensors",
        "revision": "72ee9f89ce4e50d704e9d55ee9c646ec8dc25a19",
        "sha256": "1e47a08338ca73a6d6a21d37fd060b26b993b672bc6ddf6295fe474df2592001",
        "size": 5422814644,
        "license": "CC-BY-NC-4.0",
    },
    "da3mono_large.safetensors": {
        "repo_id": "depth-anything/DA3MONO-LARGE",
        "filename": "model.safetensors",
        "revision": "f465978e618db8cc79c83b8bbf24964857db1875",
        "sha256": "7a799a7f95eb8d4c404c2ca8be3dc3276b350a417ddc4420db72ba850cc0e960",
        "size": 1336734448,
        "license": "Apache-2.0",
    },
    "da3metric_large.safetensors": {
        "repo_id": "depth-anything/DA3METRIC-LARGE",
        "filename": "model.safetensors",
        "revision": "4010e39f3634a45bc60553321fb49fb760bd594e",
        "sha256": "bbea5b0b3ee389849cffa7ddae89de064a90abd2b055fc5aa99aac68db324776",
        "size": 1336734448,
        "license": "Apache-2.0",
    },
    "da3nested_giant_large.safetensors": {
        "repo_id": "depth-anything/DA3NESTED-GIANT-LARGE-1.1",
        "filename": "model.safetensors",
        "revision": "b2359bdf726fb44ef62acca04d629dcf158053e7",
        "sha256": "8ebe871a022ed58d2fc8fdfb2ebdb31d57b60fe39611c849095851a7b7c6020c",
        "size": 6759558100,
        "license": "CC-BY-NC-4.0",
    },
}

SALAD_MANIFEST = {
    "repo_id": "apozz/salad-safetensors",
    "filename": "dino_salad.safetensors",
    "revision": "ddfc77c2e34c1f624b5b0391baf669ea619fdda2",
    "sha256": "e916cbcfb5c130183df59454dcd962b114cc6d0d7d24ad7fd9bfe2d84effb6dc",
    "size": 351985980,
    "license": "GPL-3.0",
}

# Backward-compatible lookup used by existing node code and external scripts.
MODEL_REPOS = {
    name: entry["repo_id"]
    for name, entry in MODEL_MANIFEST.items()
}

