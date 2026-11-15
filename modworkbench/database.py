"""Immutable release imports: retrying is safe; changing a version is not."""
import hashlib
import json
import sqlite3
from pathlib import Path

from .validation import validate

SQL = Path(__file__).with_name("sql")


def connect(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    connection.executescript((SQL / "001_schema.sql").read_text(encoding="utf-8"))
    return connection


def import_pack(connection, data):
    validate(data)
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    with connection:
        row = connection.execute("SELECT release_id, content_hash FROM releases WHERE pack_key=? AND version=?",
                                 (data["id"], data["version"])).fetchone()
        if row:
            if row["content_hash"] != digest:
                raise ValueError("This version already exists with different data. Bump the version instead of rewriting history.")
            return row["release_id"], False
        release_id = connection.execute("INSERT INTO releases(pack_key,version,content_hash) VALUES (?,?,?)",
                                        (data["id"], data["version"], digest)).lastrowid
        for creature in data["creatures"]:
            creature_id = connection.execute(
                "INSERT INTO creatures(release_id,creature_key,name,health,stamina,speed) VALUES (?,?,?,?,?,?)",
                (release_id, creature["id"], creature["name"], creature["health"], creature["stamina"], creature["speed"])).lastrowid
            connection.executemany("INSERT INTO abilities(creature_id,ability_key,damage,cooldown,cost) VALUES (?,?,?,?,?)",
                                   [(creature_id, ability["id"], ability["damage"], ability["cooldown"], ability["cost"])
                                    for ability in creature["abilities"]])
    return release_id, True


def compare(connection, pack, before, after):
    for version in (before, after):
        if not connection.execute("SELECT 1 FROM releases WHERE pack_key=? AND version=?", (pack, version)).fetchone():
            raise ValueError(f"Release not found: {pack} {version}")
    query = (SQL / "compare_versions.sql").read_text(encoding="utf-8")
    return [dict(row) for row in connection.execute(query, {"pack": pack, "before": before, "after": after})]
