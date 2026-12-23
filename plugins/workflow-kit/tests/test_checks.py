import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/incremental-validation/scripts"
PYTHON = sys.executable


class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        (self.cwd / "src").mkdir()
        self.file = self.cwd / "src/input"
        self.file.write_text("a")
        self.options = ["--cache", "proof", "--input", "src"]
        self.command = ["--", "test", PYTHON, "-c", "print('ran')"]

    def invoke(self, *args, status=0, **env):
        result = subprocess.run([PYTHON, SCRIPTS / "run_checks.py", *args],
                                capture_output=True, text=True, timeout=10,
                                cwd=self.cwd, env={**os.environ, **env})
        self.assertEqual(result.returncode, status, result.stderr)
        return result

    def test_cache_is_opt_in(self):
        for _ in range(2):
            self.assertEqual(self.invoke(*self.command).stdout, "ran\n")

    def test_cache_identity(self):
        args = self.options + self.command
        self.invoke(*args)
        self.assertIn("reused=1", self.invoke(*args).stderr)
        self.file.write_text("b")
        self.assertTrue(self.invoke(*args).stdout)
        (self.cwd / "src/new").touch()
        self.assertTrue(self.invoke(*args).stdout)
        self.assertTrue(self.invoke(*args, TOKEN_TEST="hidden").stdout)
        self.assertNotIn("hidden", (self.cwd / "proof").read_text())
        self.assertTrue(self.invoke(*args, "different", TOKEN_TEST="hidden").stdout)
        self.assertTrue(self.invoke("--fresh", *args, "different", TOKEN_TEST="hidden").stdout)
        self.assertFalse((self.cwd / "proof").exists())

    def test_failed_commands_do_not_cache_or_suppress_peers(self):
        for _ in range(2):
            r = self.invoke(*self.options, "--jobs", "2", "--", "fail", PYTHON, "-c",
                            "exit(7)", ":::", *self.command[1:], status=7)
            self.assertIn("ran", r.stdout)
            self.assertIn("failed=1", r.stderr)
            self.assertFalse((self.cwd / "proof").exists())

    def test_missing_or_mutated_inputs(self):
        self.file.unlink()
        self.invoke(*self.options, "--", "write", PYTHON, "-c",
                    "open('src/input','w').write('changed')")
        self.assertFalse((self.cwd / "proof").exists())
        self.invoke(*self.options, "--input", "missing", *self.command)
        self.assertFalse((self.cwd / "proof").exists())

    def test_parallel_barrier(self):
        code = """import sys,time,pathlib
pathlib.Path(sys.argv[1]).touch()
for i in range(100):
    if pathlib.Path(sys.argv[2]).exists(): break
    time.sleep(.02)
else: exit(3)
"""
        self.invoke("--jobs", "2", "--", "a", PYTHON, "-c", code, "a", "b",
                    ":::", "b", PYTHON, "-c", code, "b", "a")

    def test_invalid_invocations(self):
        self.invoke("--cache", "proof", *self.command, status=2)
        self.invoke(*self.command, ":::", *self.command[1:], status=2)
        self.invoke("--", "missing", "unknown-program-xyz", status=127)
        (self.cwd / "proof").write_text("keep")
        self.invoke(*self.options, *self.command, status=1)
        self.assertEqual((self.cwd / "proof").read_text(), "keep")

    def test_guard_and_verify_without_execution(self):
        args = ["receipt", "--input", "src", *self.command]
        self.assertIn("evidence=stable", self.invoke("--guard", *args).stderr)
        self.assertEqual((self.cwd / "receipt").stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.invoke("--verify", *args, CODEX_TOOL_CALL_ID="next").stdout, "")
        self.invoke("--verify", *args, "other", status=75)
        self.invoke("--verify", *args, status=75, NEW_KEY="value")
        self.invoke("--guard", *args, status=1)
        self.file.write_text("new")
        self.invoke("--verify", *args, status=75)

    def test_mutation_during_guard_discards_success(self):
        args = ["--guard", "receipt", "--input", "src", "--", "test", PYTHON, "-c"]
        result = self.invoke(*args, "open('src/input','w').write('changed')", status=75)
        self.assertIn("evidence=stale", result.stderr)
        self.assertFalse((self.cwd / "receipt").exists())
        self.invoke(*args, "exit(9)", status=9)
        self.assertFalse((self.cwd / "receipt").exists())

    def test_missing_inputs_and_missing_receipts(self):
        self.invoke("--guard", "receipt", *self.command, status=2)
        self.invoke("--guard", "receipt", "--input", "absent", *self.command, status=75)
        self.invoke("--verify", "receipt", "--input", "src", *self.command, status=75)

    def test_stage_files(self):
        import re
        root = ROOT / "skills/feature-delivery"
        entry = (root / "SKILL.md").read_text()
        for path in re.findall(r"\x60(references/[^\x60]+\.md)\x60", entry):
            self.assertTrue((root / path).is_file(), path)
        routes = (root / "references/workflow-presets.md").read_text()
        for name in ["turbo", "fast-contract", "standard", "full"]:
            self.assertIn("| `" + name + "` |", routes)
