import ast
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PackagingTests(unittest.TestCase):
    def test_no_startup_installer_files(self):
        for relative in (
            "install.py",
            "prestartup_script.py",
            "comfy-env-root.toml",
            "nodes/comfy-env.toml",
        ):
            self.assertFalse((ROOT / relative).exists(), relative)

    def test_python_sources_do_not_import_runtime_installers(self):
        for path in ROOT.rglob("*.py"):
            if ".git" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.extend(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.append(node.module)
            forbidden = ("comfy_env", "subprocess")
            self.assertFalse(
                any(name == root or name.startswith(f"{root}.") for name in imports for root in forbidden),
                str(path),
            )

    def test_entrypoint_uses_native_v3_registration(self):
        module = ast.parse((ROOT / "__init__.py").read_text(encoding="utf-8"))
        functions = {node.name for node in module.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        classes = {node.name for node in module.body if isinstance(node, ast.ClassDef)}
        self.assertIn("comfy_entrypoint", functions)
        self.assertIn("DepthAnythingV3Extension", classes)


if __name__ == "__main__":
    unittest.main()
