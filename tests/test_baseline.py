"""Offline regression tests; never contact Telegram or production PostgreSQL."""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TREE = ast.parse((ROOT / "bot.py").read_text(encoding="utf-8"))
NAMES = next(ast.literal_eval(n.value) for n in TREE.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "NAMES" for t in n.targets))

class Baseline(unittest.TestCase):
    def test_unique_names(self):
        self.assertEqual(len(NAMES), len({n[0] for n in NAMES}))
    def test_nonempty_fields(self):
        for entry in NAMES:
            self.assertEqual(len(entry), 3)
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in entry))
    def test_secret_environment(self):
        source = (ROOT / "bot.py").read_text(encoding="utf-8")
        for key in ("BOT_TOKEN", "DATABASE_URL"):
            self.assertIn('os.environ["' + key + '"]', source)
    def test_gitignore(self):
        self.assertIn(".env", (ROOT / ".gitignore").read_text().splitlines())

if __name__ == "__main__":
    unittest.main()
