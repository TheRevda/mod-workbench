-- Bind :pack, :before and :after. Match stable creature/ability keys, not row IDs.
SELECT new.creature_key, new.ability_key,
       old.damage AS old_damage, new.damage AS new_damage,
       ROUND(new.damage - old.damage, 3) AS damage_delta,
       old.nominal_dps AS old_dps, new.nominal_dps AS new_dps,
       ROUND(new.nominal_dps - old.nominal_dps, 3) AS dps_delta
FROM ability_balance AS new
JOIN ability_balance AS old
  ON old.pack_key = new.pack_key
 AND old.creature_key = new.creature_key
 AND old.ability_key = new.ability_key
WHERE new.pack_key = :pack AND old.version = :before AND new.version = :after
ORDER BY new.creature_key, new.ability_key;
