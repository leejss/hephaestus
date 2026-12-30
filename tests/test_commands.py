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
        self.command = self.home / ".local/bin/hephaestus"
        self.env = dict(os.environ, HOME=tmp.name, CODEX_HOME=str(self.home / ".codex"),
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
        self.assertEqual(self.command.resolve(), ROOT / "scripts/hephaestus.py")

    def test_upgrade_removes_only_owned_links(self):
        target = self.command.parent
        target.mkdir(parents=True)
        old = target / "decision"
        old.symlink_to(ROOT / "scripts/decision.py")
        unrelated = target / "failure"
        unrelated.symlink_to(self.home / "other/failure.py")
        (target / "lesson").write_text("keep")
        self.install()
        self.assertFalse(old.is_symlink())
        self.assertTrue(unrelated.is_symlink())
        self.assertEqual((target / "lesson").read_text(), "keep")
        old.symlink_to(ROOT / "scripts/decision.py")
        self.install("--check", ok=False)
        self.assertTrue(old.is_symlink())
        self.install()
        self.install("--check")

    def test_help_and_unknown_command(self):
        self.install()
        help_text = self.invoke("hephaestus", "--help")
        for name in ("decision", "finding", "failure", "lesson", "proposal"):
            self.assertIn(name, help_text)
        self.invoke("hephaestus", ok=False)
        self.invoke("hephaestus", "unknown", ok=False)
        self.assertFalse((self.cwd / ".hephaestus").exists())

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
        self.invoke("hephaestus", "decision", "A", ok=False)
        self.invoke("hephaestus", "decision", "--reason", "B", ok=False)
        self.invoke("hephaestus", "decision", " ", "--reason", "B", ok=False)
        self.invoke("hephaestus", "decision", "A", "--reason", " ", ok=False)
        self.assertFalse((self.cwd / ".hephaestus/decisions").exists())
        path = Path(self.invoke("hephaestus", "decision", "Use UTF-8", "--reason", "Preserve symbols like →"))
        self.assertEqual(path.parent, self.cwd / ".hephaestus/decisions")
        row = json.loads(path.read_text())
        self.assertEqual((row["decision"], row["reason"]), ("Use UTF-8", "Preserve symbols like →"))
        self.assertEqual(set(row), {"timestamp", "cwd", "decision", "reason"})
        self.assertEqual(Path(row["cwd"]).resolve(), self.cwd.resolve())

    def test_git_root(self):
        self.install()
        root = self.home / "sample repo"
        self.invoke("git", "init", "-q", root)
        self.cwd = root / "src" / "nested"
        self.cwd.mkdir(parents=True)
        path = Path(self.invoke("hephaestus", "decision", "A", "--reason", "B"))
        self.assertEqual(path.parent, root / ".hephaestus/decisions")
        self.assertEqual(json.loads(path.read_text())["cwd"], str(self.cwd))
        self.assertFalse((self.cwd / ".hephaestus/decisions").exists())
        self.assertFalse((self.home / ".codex/decisions").exists())

    def test_project_logs(self):
        self.install()
        for git in (False, True):
            root = self.home / ("repo" if git else "outside")
            if git:
                self.invoke("git", "init", "-q", root)
            self.cwd = root / "nested"
            self.cwd.mkdir(parents=True)
            for name, fields in (
                ("finding", {"evidence": "Observed output"}),
                ("lesson", {"cause": "Root cause", "solution": "Verified fix"}),
                ("failure", {"context": "Failure conditions", "evidence": "Observed error"}),
                ("proposal", {"context": "Current constraint", "reason": "Expected benefit"}),
            ):
                with self.subTest(git=git, command=name):
                    directory = (root if git else self.cwd) / ".hephaestus" / f"{name}s"
                    opts = [arg for k, v in fields.items() for arg in ("--" + k, v)]
                    self.invoke("hephaestus", name, *opts, ok=False)
                    self.invoke("hephaestus", name, " ", *opts, ok=False)
                    for i in range(0, len(opts), 2):
                        self.invoke("hephaestus", name, "Entry", *opts[:i], *opts[i+2:], ok=False)
                        self.invoke("hephaestus", name, "Entry", *opts[:i+1], " ", *opts[i+2:], ok=False)
                    self.assertFalse(directory.exists())
                    for text in ("First entry", "Second entry"):
                        path = Path(self.invoke("hephaestus", name, text, *opts))
                        self.assertEqual(path.parent, directory)
                    rows = [json.loads(line) for line in path.read_text().splitlines()]
                    self.assertEqual([row[name] for row in rows], ["First entry", "Second entry"])
                    for row in rows:
                        self.assertEqual(row["cwd"], str(self.cwd))
                        self.assertEqual(set(row), {"timestamp", "cwd", name, *fields})
                        self.assertEqual(path.name, row["timestamp"][:10] + ".jsonl")
                        self.assertEqual({k: row[k] for k in fields}, fields)
