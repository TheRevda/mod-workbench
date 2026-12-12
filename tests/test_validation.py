import copy
import json
import unittest
from pathlib import Path

from modworkbench.validation import InvalidPack, validate

SAMPLE = json.loads((Path(__file__).parents[1] / "examples/creatures-1.0.0.json").read_text())


class ValidationTests(unittest.TestCase):
    def test_sample_is_valid(self):
        self.assertIs(validate(SAMPLE), SAMPLE)

    def test_collects_multiple_errors_with_paths(self):
        data = copy.deepcopy(SAMPLE)
        data["creatures"][0]["health"] = -1
        data["creatures"][0]["abilities"][0]["cooldown"] = 0
        with self.assertRaises(InvalidPack) as result:
            validate(data)
        self.assertIn("creatures[0].health", str(result.exception))
        self.assertIn("creatures[0].abilities[0].cooldown", str(result.exception))

    def test_rejects_bool_and_nonfinite_stats(self):
        for value in (True, float("nan"), float("inf"), "100"):
            data = copy.deepcopy(SAMPLE)
            data["creatures"][0]["stamina"] = value
            with self.subTest(value=value), self.assertRaises(InvalidPack):
                validate(data)

    def test_duplicate_ids_and_unusable_cost_are_rejected(self):
        data = copy.deepcopy(SAMPLE)
        data["creatures"].append(copy.deepcopy(data["creatures"][0]))
        data["creatures"][0]["abilities"][0]["cost"] = 999
        with self.assertRaises(InvalidPack) as result:
            validate(data)
        self.assertIn("duplicate creature", str(result.exception))
        self.assertIn("exceeds", str(result.exception))


if __name__ == "__main__":
    unittest.main()
