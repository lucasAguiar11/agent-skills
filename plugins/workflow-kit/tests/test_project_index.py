import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

INDEX = Path(__file__).resolve().parents[1] / "skills/project-index/scripts/project_index.py"


class ProjectIndex(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "sample repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.cache = self.root / ".git/workflow-kit-index.json"
        self.write("src/item.ts", "export const value = 1")
        self.write("src/list.ts", "import {value} from './item'")
        self.write("tests/unit/item.spec.ts", "import {value} from '@/item'")
        self.write("package.json", '{"scripts":{"test":"secret_value"}}')
        self.git("add", ".")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       cwd=self.root, check=True, capture_output=True)

    def write(self, name, body):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)

    def index(self, *args, cwd=None):
        return json.loads(subprocess.check_output(
            [sys.executable, INDEX, *args], cwd=cwd or self.root))

    def test_overview_and_exact_path(self):
        first = self.index()
        self.assertEqual(first["scripts"], ["test"])
        self.assertEqual(first["refresh"]["updated"], 4)
        result = self.index("src/item.ts", cwd=self.root / "src")
        self.assertEqual(result["refresh"]["updated"], 0)
        self.assertEqual(result["consumers"], ["src/list.ts"])
        self.assertEqual(result["direct_tests"], ["tests/unit/item.spec.ts"])
        self.assertEqual(self.index("list")["imports"], ["src/item.ts"])
        self.assertNotIn("secret_value", self.cache.read_text())
        self.assertNotIn("export const", self.cache.read_text())
        self.assertEqual(self.cache.stat().st_mode & 0o777, 0o600)

    def test_unstaged_change_new_rename_and_delete(self):
        self.index()
        self.write("src/list.ts", "import {value} from './next'")
        self.assertEqual(self.index("list")["refresh"]["updated"], 1)
        self.write("src/next.ts", "export const value = 2")
        self.assertEqual(self.index("list")["imports"], ["src/next.ts"])
        (self.root / "src/next.ts").rename(self.root / "src/other.ts")
        result = self.index("list")
        self.assertEqual(result["refresh"]["removed"], 1)
        self.assertEqual(result["imports"], [])
        (self.root / "src/item.ts").unlink()
        self.assertEqual(self.index("src/item.ts")["sources"], [])

    def test_ignored_secret_and_links(self):
        self.write(".gitignore", "ignored.ts\n")
        self.write("ignored.ts", "")
        self.write(".env.local.ts", "")
        self.write("secrets/private.ts", "")
        (self.root / "linked.ts").symlink_to(self.root / "src/item.ts")
        self.assertEqual(self.index()["refresh"]["indexed"], 4)

    def test_corrupt_cache_and_explicit_rebuild(self):
        self.cache.write_text("{")
        self.assertEqual(self.index()["refresh"]["updated"], 4)
        self.assertEqual(self.index("--rebuild")["refresh"]["updated"], 4)

    def test_separate_worktree(self):
        self.git("commit", "-qm", "base")
        other = self.base / "linked worktree"
        self.git("worktree", "add", "--detach", str(other))
        self.write("src/local.ts", "")
        self.assertEqual(self.index()["refresh"]["indexed"], 5)
        self.assertEqual(self.index(cwd=other)["refresh"]["indexed"], 4)
        self.assertEqual(self.index()["refresh"]["updated"], 0)
