PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS releases (
    release_id INTEGER PRIMARY KEY,
    pack_key TEXT NOT NULL,
    version TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    imported_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
    UNIQUE (pack_key, version)
);

CREATE TABLE IF NOT EXISTS creatures (
    creature_id INTEGER PRIMARY KEY,
    release_id INTEGER NOT NULL REFERENCES releases(release_id) ON DELETE CASCADE,
    creature_key TEXT NOT NULL,
    name TEXT NOT NULL,
    health REAL NOT NULL CHECK (health > 0),
    stamina REAL NOT NULL CHECK (stamina > 0),
    speed REAL NOT NULL CHECK (speed > 0),
    UNIQUE (release_id, creature_key)
);

CREATE TABLE IF NOT EXISTS abilities (
    ability_id INTEGER PRIMARY KEY,
    creature_id INTEGER NOT NULL REFERENCES creatures(creature_id) ON DELETE CASCADE,
    ability_key TEXT NOT NULL,
    damage REAL NOT NULL CHECK (damage >= 0),
    cooldown REAL NOT NULL CHECK (cooldown > 0),
    cost REAL NOT NULL CHECK (cost >= 0),
    UNIQUE (creature_id, ability_key)
);

CREATE INDEX IF NOT EXISTS idx_creatures_release ON creatures(release_id);
CREATE INDEX IF NOT EXISTS idx_abilities_creature ON abilities(creature_id);

CREATE VIEW IF NOT EXISTS ability_balance AS
SELECT r.pack_key, r.version, c.creature_key, c.name,
       c.health, c.stamina, c.speed, a.ability_key, a.damage, a.cooldown, a.cost,
       ROUND(a.damage / a.cooldown, 3) AS nominal_dps,
       CASE WHEN a.cost > 0 THEN ROUND(a.damage / a.cost, 3) END AS damage_per_stamina
FROM releases r
JOIN creatures c USING (release_id)
JOIN abilities a USING (creature_id);
