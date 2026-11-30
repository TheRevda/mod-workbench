"""Keep broken or ambiguous data out of the release database."""
import json
import math
import re
from pathlib import Path

KEY = re.compile(r"^[a-z][a-z0-9_]{1,47}$")
VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


class InvalidPack(ValueError):
    def __init__(self, errors):
        self.errors = errors
        super().__init__("\n".join(errors))


def validate(data):
    errors = []
    if not isinstance(data, dict):
        raise InvalidPack(["pack: expected a JSON object"])

    def identifier(value, path):
        if not isinstance(value, str) or not KEY.fullmatch(value):
            errors.append(f"{path}: use 2–48 lowercase letters, digits or underscores, starting with a letter")

    def number(value, path, minimum=0, exclusive=False):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            errors.append(f"{path}: expected a finite number")
        elif value < minimum or (exclusive and value == minimum):
            errors.append(f"{path}: must be {'greater than' if exclusive else 'at least'} {minimum}")

    identifier(data.get("id"), "id")
    if not isinstance(data.get("version"), str) or not VERSION.fullmatch(data["version"]):
        errors.append("version: expected MAJOR.MINOR.PATCH, such as 1.0.0")
    creatures = data.get("creatures")
    if not isinstance(creatures, list) or not creatures:
        errors.append("creatures: expected a nonempty list")
        creatures = []
    seen = set()
    for i, creature in enumerate(creatures):
        path = f"creatures[{i}]"
        if not isinstance(creature, dict):
            errors.append(f"{path}: expected an object")
            continue
        key = creature.get("id")
        identifier(key, f"{path}.id")
        if isinstance(key, str):
            if key in seen:
                errors.append(f"{path}.id: duplicate creature {key}")
            seen.add(key)
        name = creature.get("name")
        if not isinstance(name, str) or not name.strip() or len(name) > 100:
            errors.append(f"{path}.name: expected a nonempty name up to 100 characters")
        for field in ("health", "stamina", "speed"):
            number(creature.get(field), f"{path}.{field}", exclusive=True)
        abilities = creature.get("abilities")
        if not isinstance(abilities, list) or not abilities:
            errors.append(f"{path}.abilities: expected a nonempty list")
            continue
        ability_ids = set()
        for j, ability in enumerate(abilities):
            prefix = f"{path}.abilities[{j}]"
            if not isinstance(ability, dict):
                errors.append(f"{prefix}: expected an object")
                continue
            ability_id = ability.get("id")
            identifier(ability_id, f"{prefix}.id")
            if isinstance(ability_id, str):
                if ability_id in ability_ids:
                    errors.append(f"{prefix}.id: duplicate ability {ability_id}")
                ability_ids.add(ability_id)
            number(ability.get("damage"), f"{prefix}.damage")
            number(ability.get("cooldown"), f"{prefix}.cooldown", exclusive=True)
            number(ability.get("cost"), f"{prefix}.cost")
            if isinstance(ability.get("cost"), (int, float)) and isinstance(creature.get("stamina"), (int, float)):
                if ability["cost"] > creature["stamina"]:
                    errors.append(f"{prefix}.cost: exceeds this creature's stamina pool")
    if errors:
        raise InvalidPack(errors)
    return data


def load_pack(path):
    try:
        return validate(json.loads(Path(path).read_text(encoding="utf-8")))
    except (json.JSONDecodeError, UnicodeError) as error:
        raise InvalidPack([f"{path}: invalid UTF-8 JSON ({error})"]) from error
