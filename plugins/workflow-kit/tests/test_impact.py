import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/project-index/scripts/project_index.py"


class Impact(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.write("src/item.ts", "class Item {\n  calculate() {\n    return 1\n  }\n}")
        self.write("src/wrapper.ts", "export * from './item'\nexport * from './cycle'")
        self.write("src/cycle.ts", "export * from './wrapper'")
        self.write("tests/unit/a.spec.ts", "import {Item} from '@/item'")
        self.write("tests/unit/z.spec.ts", "import {Item} from '@/item'\nitem.calculate()")
        self.write("tests/unit/b.spec.ts", "import {Item} from '@/wrapper'")
        self.write("tests/integration/test.spec.ts", "import {Item} from '@/cycle'")
        self.write("tests/e2e/order.test.ts", "import {Item} from '@/item'")
        self.write("tests/unit/helper.ts", "import {Item} from '@/item'")
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.email=test@example.com", "-c", "user.name=Test",
                        "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
                       cwd=self.root, capture_output=True, check=True)

    def impact(self, base="HEAD", limit=2):
        return json.loads(subprocess.check_output(
            [sys.executable, SCRIPT, "--impact", base, "--limit", str(limit)], cwd=self.root))

    def test_method_first_cycles_and_separate_suites(self):
        self.write("src/item.ts", "class Item {\n  calculate() {\n    return 2\n  }\n}")
        data = self.impact()
        unit = data["batches"]["unit"]
        self.assertEqual(unit["candidates"], 3)
        self.assertEqual(unit["deferred"], 1)
        self.assertEqual(unit["first"][0]["path"], "tests/unit/z.spec.ts")
        self.assertEqual(unit["first"][0]["method_mentions"], 1)
        self.assertEqual(data["batches"]["integration"]["first"][0]["distance"], 3)
        self.assertEqual(data["batches"]["e2e"]["candidates"], 1)
        self.assertIn("shared_dependency", data["warnings"])

    def test_changed_suites_survive_limit_and_staging(self):
        self.write("tests/unit/a.spec.ts", "test('a', () => {})")
        self.git("add", ".")
        self.write("tests/unit/new file.spec.ts", "test('b', () => {})")
        unit = self.impact(limit=1)["batches"]["unit"]
        self.assertEqual(len(unit["first"]), 2)
        self.assertTrue(all(t["reason"] == "changed" for t in unit["first"]))

    def test_base_and_unmapped(self):
        self.write("src/new.ts", "export const x = 1")
        self.git("add", ".")
        self.git("commit", "-qm", "new")
        self.assertEqual(self.impact()["changed_count"], 0)
        self.assertEqual(self.impact("HEAD~1")["unmapped_count"], 1)

    def test_deleted_and_config_require_broader_check(self):
        (self.root / "src/item.ts").unlink()
        self.write("tsconfig.json", "{}")
        result = self.impact()
        self.assertTrue({"deleted_or_unindexed", "configuration_or_unsupported",
                         "no_candidates"}.issubset(result["warnings"]))

    def test_invalid_base_is_an_error(self):
        with self.assertRaises(subprocess.CalledProcessError):
            subprocess.run([sys.executable, SCRIPT, "--impact", "bad-base"],
                           cwd=self.root, check=True, capture_output=True)
