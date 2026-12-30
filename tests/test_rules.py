import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BEGIN = b"<!-- hephaestus:begin -->"
END = b"<!-- hephaestus:end -->"


class Rules(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.agents = self.home / "custom codex" / "AGENTS.md"
        self.agents.parent.mkdir()
        self.repo = self.home / "checkout"
        self.repo.mkdir()
        shutil.copy(ROOT / "install.py", self.repo)
        shutil.copytree(ROOT / "scripts", self.repo / "scripts")
        shutil.copytree(ROOT / "rules", self.repo / "rules")
        self.rules = self.repo / "rules/hephaestus.md"

    def install(self, *args, ok=True):
        env = dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.agents.parent))
        result = subprocess.run([sys.executable, self.repo / "install.py", *args],
                                cwd=self.home, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stderr

    def test_fresh_install_check_and_reinstall(self):
        self.install("--check", ok=False)
        self.assertFalse(self.agents.exists())
        self.install()
        expected = BEGIN + b"\n" + self.rules.read_bytes().strip() + b"\n" + END + b"\n"
        self.assertEqual(self.agents.read_bytes(), expected)
        before = self.agents.stat()
        self.install("--check")
        self.install()
        self.assertEqual(self.agents.read_bytes(), expected)
        self.assertEqual(self.agents.stat().st_mtime_ns, before.st_mtime_ns)
        self.assertFalse((self.home / ".codex").exists())

    def test_append_and_update_preserve_other_instructions(self):
        prefix = b"# Personal\r\nKeep this."
        suffix = b"Another instruction without a final newline."
        self.agents.write_bytes(prefix)
        self.agents.chmod(0o640)
        self.install()
        self.assertTrue(self.agents.read_bytes().startswith(prefix + b"\r\n\r\n" + BEGIN))
        before = self.agents.read_bytes() + suffix
        self.agents.write_bytes(before)
        self.rules.write_text("Updated\nrule\n")
        self.assertIn("outdated", self.install("--check", ok=False))
        self.assertEqual(self.agents.read_bytes(), before)
        self.install()
        self.install("--check")
        self.assertEqual(self.agents.read_bytes(), prefix + b"\r\n\r\n" + BEGIN
                         + b"\r\nUpdated\r\nrule\r\n" + END + b"\r\n" + suffix)
        self.assertEqual(self.agents.stat().st_mode & 0o777, 0o640)

    def test_invalid_markers_do_not_change_files_or_install_links(self):
        block = BEGIN + b"\nold\n" + END + b"\n"
        for text in (BEGIN, END, END + b"\n" + BEGIN, block * 2, block + BEGIN):
            with self.subTest(text=text):
                self.agents.write_bytes(text)
                self.assertIn("markers", self.install(ok=False))
                self.assertEqual(self.agents.read_bytes(), text)
                self.assertFalse((self.home / ".local/bin/hephaestus").exists())

    def test_invalid_source(self):
        for body in (b" ", BEGIN):
            self.rules.write_bytes(body)
            self.install(ok=False)
            self.assertFalse(self.agents.exists())
