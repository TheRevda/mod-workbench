"""One command to exercise validation, SQLite import and release comparisons."""
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from modworkbench.database import connect, import_pack, compare
from modworkbench.validation import load_pack


def main():
    with tempfile.TemporaryDirectory(prefix="modworkbench-demo-") as folder:
        connection = connect(Path(folder) / "balance.db")
        try:
            for filename in ("creatures-1.0.0.json", "creatures-1.1.0.json"):
                data = load_pack(ROOT / "examples" / filename)
                release, created = import_pack(connection, data)
                print(f"Validated and imported {data['id']} {data['version']} -> release {release}")
            rows = compare(connection, "marsh_creatures", "1.0.0", "1.1.0")
            print(json.dumps(rows, indent=2))
        finally:
            connection.close()


if __name__ == "__main__":
    main()
