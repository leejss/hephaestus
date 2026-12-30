import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Commands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.cwd = self.home
        self.command = self.home / ".local/bin/decision"
        self.env = dict(os.environ, HOME=tmp.name, CODEX_SESSION_ID="test",
                        PATH=str(self.command.parent) + os.pathsep + os.environ["PATH"])

    def invoke(self, *args, ok=True):
        result = subprocess.run(args, env=self.env, cwd=self.cwd, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout.strip()

    def install(self, *args, ok=True):
        self.invoke(sys.executable, ROOT / "install.py", *args, ok=ok)

    def test_links(self):
        self.install("--check", ok=False)
        self.assertFalse(self.command.exists())
        self.install()
        self.install()
        self.install("--check")
        self.assertTrue(self.command.is_symlink())
        self.assertEqual(self.command.resolve(), ROOT / "scripts/decision.py")

    def test_collision(self):
        self.command.parent.mkdir(parents=True)
        self.command.write_text("keep")
        self.install(ok=False)
        self.assertEqual(self.command.read_text(), "keep")
        self.command.unlink()
        self.command.symlink_to("missing")
        self.install(ok=False)
        self.assertEqual(os.readlink(self.command), "missing")

    def test_logging(self):
        self.install()
        self.cwd = self.home / "outside"
        self.cwd.mkdir()
        self.invoke("decision", "A", ok=False)
        self.invoke("decision", "--reason", "B", ok=False)
        self.invoke("decision", " ", "--reason", "B", ok=False)
        self.invoke("decision", "A", "--reason", " ", ok=False)
        self.assertFalse((self.cwd / ".decisions").exists())
        path = Path(self.invoke("decision", "선택", "--reason", "근거"))
        self.assertEqual(path.parent, self.cwd / ".decisions")
        row = json.loads(path.read_text())
        self.assertEqual((row["decision"], row["reason"]), ("선택", "근거"))
        self.assertEqual(row["session_id"], "test")
        self.assertEqual(Path(row["cwd"]).resolve(), self.cwd.resolve())

    def test_git_root(self):
        self.install()
        root = self.home / "sample repo"
        self.invoke("git", "init", "-q", root)
        self.cwd = root / "src" / "nested"
        self.cwd.mkdir(parents=True)
        path = Path(self.invoke("decision", "A", "--reason", "B"))
        self.assertEqual(path.parent, root / ".decisions")
        self.assertEqual(json.loads(path.read_text())["cwd"], str(self.cwd))
        self.assertFalse((self.cwd / ".decisions").exists())
        self.assertFalse((self.home / ".codex/decisions").exists())
