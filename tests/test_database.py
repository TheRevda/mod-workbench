import copy
import sqlite3
import unittest

from modworkbench.database import connect, import_pack, compare
from test_validation import SAMPLE


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")

    def tearDown(self):
        self.db.close()

    def test_idempotent_import_and_immutable_release(self):
        release_id, created = import_pack(self.db, SAMPLE)
        self.assertTrue(created)
        self.assertEqual(import_pack(self.db, SAMPLE), (release_id, False))
        changed = copy.deepcopy(SAMPLE)
        changed["creatures"][0]["health"] += 1
        with self.assertRaisesRegex(ValueError, "Bump the version"):
            import_pack(self.db, changed)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM releases").fetchone()[0], 1)

    def test_sql_comparison_uses_stable_keys(self):
        import_pack(self.db, SAMPLE)
        changed = copy.deepcopy(SAMPLE)
        changed["version"] = "1.1.0"
        changed["creatures"].reverse()
        changed["creatures"][1]["abilities"][0]["damage"] = 40
        import_pack(self.db, changed)
        rows = compare(self.db, SAMPLE["id"], "1.0.0", "1.1.0")
        runner = next(row for row in rows if row["creature_key"] == "reed_runner")
        self.assertEqual(runner["damage_delta"], 12)

    def test_sql_constraints_and_foreign_keys(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO abilities(creature_id,ability_key,damage,cooldown,cost) VALUES (999,'bite',10,1,0)")
        import_pack(self.db, SAMPLE)
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE abilities SET cooldown=0")

    def test_missing_version_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "not found"):
            compare(self.db, "unknown", "1.0.0", "2.0.0")


if __name__ == "__main__":
    unittest.main()
