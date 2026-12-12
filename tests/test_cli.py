import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class CliTests(unittest.TestCase):
    def test_export_sim_uses_validated_stats(self):
        result = subprocess.run([sys.executable, "-m", "modworkbench", "export-sim", "examples/creatures-1.0.0.json"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("creature,damage,cooldown,cost,stamina", result.stdout)
        self.assertIn("reed_runner,28,0.8,10,100", result.stdout)

    def test_invalid_ability_selection_does_not_write_partial_csv(self):
        result = subprocess.run([sys.executable, "-m", "modworkbench", "export-sim", "examples/creatures-1.0.0.json", "--ability-index", "99"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

    def test_invalid_json_returns_nonzero_without_traceback(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.json"
            path.write_text("{broken", encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "modworkbench", "validate", str(path)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("invalid UTF-8 JSON", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
