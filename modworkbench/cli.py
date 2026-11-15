import argparse
import json
import sqlite3
import csv
import sys

from .database import connect, import_pack, compare
from .validation import load_pack, InvalidPack


def main(argv=None):
    parser = argparse.ArgumentParser(description="Review creature data before it reaches a game engine.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("validate", help="Check a creature pack and report useful error paths")
    check.add_argument("pack")
    load = sub.add_parser("import", help="Import a validated release into SQLite")
    load.add_argument("pack")
    load.add_argument("--db", required=True)
    export = sub.add_parser("export-sim", help="Write a validated pack as input CSV for the C++ simulator")
    export.add_argument("pack")
    export.add_argument("--ability-index", type=int, default=0, help="Zero-based ability index for each creature (default: first)")
    diff = sub.add_parser("compare", help="Compare matched abilities across two release versions")
    diff.add_argument("pack_id")
    diff.add_argument("before")
    diff.add_argument("after")
    diff.add_argument("--db", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            data = load_pack(args.pack)
            print(f"OK: {data['id']} {data['version']} ({len(data['creatures'])} creatures)")
        elif args.command == "import":
            data = load_pack(args.pack)
            connection = connect(args.db)
            try:
                release_id, created = import_pack(connection, data)
                print(f"{'Imported' if created else 'Already imported'}: {data['id']} {data['version']} (release {release_id})")
            finally:
                connection.close()
        elif args.command == "export-sim":
            data = load_pack(args.pack)
            rows = []
            for creature in data["creatures"]:
                if not 0 <= args.ability_index < len(creature["abilities"]):
                    raise ValueError(f"{creature['id']}: ability index {args.ability_index} does not exist")
                ability = creature["abilities"][args.ability_index]
                if ability["cooldown"] < .01:
                    raise ValueError("C++ simulation requires cooldown >= 0.01 seconds")
                rows.append((creature["id"], ability["damage"], ability["cooldown"], ability["cost"], creature["stamina"]))
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(("creature", "damage", "cooldown", "cost", "stamina"))
            writer.writerows(rows)
        else:
            connection = connect(args.db)
            try:
                print(json.dumps(compare(connection, args.pack_id, args.before, args.after), indent=2))
            finally:
                connection.close()
        return 0
    except (OSError, InvalidPack, ValueError, sqlite3.Error) as error:
        parser.exit(2, f"error: {error}\n")
