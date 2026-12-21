import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
import repoready

class RepoReadyTests(unittest.TestCase):
    def test_empty(self):
        with tempfile.TemporaryDirectory() as folder:
            rows = repoready.inspect(folder)
            self.assertEqual(len(rows), 5)
            self.assertTrue(all(r["status"] == "review" for r in rows))

    def test_complete_js(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("README.md", "LICENSE", ".gitignore", "package-lock.json"):
                (root / name).write_text("")
            (root / "package.json").write_text('{"scripts":{"build":"tsc"}}')
            (root / "tests").mkdir()
            (root / ".github/workflows").mkdir(parents=True)
            (root / ".github/workflows/ci.yml").write_text("name: CI")
            self.assertTrue(all(r["status"] == "pass" for r in repoready.inspect(root)))

    def test_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "package.json").write_text("{")
            self.assertIn({"check":"npm manifest","status":"review","advice":"Repair invalid or unreadable package.json."}, repoready.inspect(folder))

    def test_json_and_strict(self):
        with tempfile.TemporaryDirectory() as folder:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(repoready.main([folder,"--json","--strict"]),1)
            self.assertEqual(len(json.loads(out.getvalue())),5)

    def test_python_setup_py_passes_strict(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("README.md", "LICENSE", ".gitignore"):
                (root / name).write_text("")
            (root / "setup.py").write_text('from setuptools import setup\nsetup(name="demo", install_requires=["requests"])\n')
            (root / "tests").mkdir()
            (root / ".github/workflows").mkdir(parents=True)
            (root / ".github/workflows/ci.yml").write_text("name: CI")
            rows = repoready.inspect(root)
            self.assertIn({"check": "Python dependency declaration", "status": "pass", "advice": ""}, rows)
            self.assertTrue(all(r["status"] == "pass" for r in rows))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(repoready.main([folder, "--strict"]), 0)

    def test_python_setup_cfg_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "setup.cfg").write_text("[metadata]\nname = demo\n")
            rows = repoready.inspect(root)
            self.assertIn({"check": "Python dependency declaration", "status": "pass", "advice": ""}, rows)

    def test_no_writes(self):
        with tempfile.TemporaryDirectory() as folder:
            repoready.inspect(folder)
            self.assertEqual(list(Path(folder).iterdir()),[])
