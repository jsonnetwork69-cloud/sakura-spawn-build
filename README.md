# Sakura Spawn v2.0

A 289 x 112 x 289 Minecraft spawn schematic built for an economy server: a floating
cherry-blossom island modelled on the layout of *Sakura Spawn v1.1* (terraced stone
cliffs, teal pagoda roofs, white quartz crags, blossom groves, sunken stone-brick
plaza), extended with everything an economy hub needs.

## Contents

- **Grand temple** on the north podium: main hall, twin three-tier pagodas, a hero torii
  and a nine-wide grand staircase up from the plaza.
- **Six crate shrines** ringed around the spawn plaza - Common, Uncommon, Rare, Epic,
  Legendary and Mythic - each a five-by-five canopy shrine with its own tier tile, tier
  banner, barrel crate and sign.
- **RTP well**: a 9x9 sunken pad three blocks deep with a cherry staircase entrance, an
  amethyst and crying-obsidian floor, a lodestone core, sea-lantern kerb lights and a
  torii framing the approach.
- **Pinata party terrace**: a 19x19 confetti plaza with a 13x13 pergola, a hanging pink
  llama pinata, a candy booth with cake and bells, a balloon arch gate, a three-tier
  cake stand and a pinata stick rack.
- **Economy district**: bank hall and auction house on the east terraces, a six-stall
  market street on the west, and a leaderboard wall by the plaza.
- **Nine plaza NPC booths** plus market and hall booths, colour-coded by category
  (quests, warps, jobs, daily, vote, ranks, crates, repair, upgrades, bank, auction,
  market) with signs and counter props.
- Terraced cliffs with stone-brick retaining walls, lantern posts, planters and benches,
  ponds, a cliff waterfall, white calcite spires, bamboo and dozens of cherry trees.

## Files

- `release/spawn.schem` - the schematic (Sponge schematic v2, DataVersion 3700, loads on
  WorldEdit 7.x and FAWE, Minecraft 1.20.4 through 1.21.x).
- `release/SPAWN_INFO.md` - generated marker table: crate barrels, NPC slabs, the RTP
  region, the spawn point.
- `generator/` - the Python generator (standard library only, no dependencies).

## Regenerating

```bash
python generator/run.py
```

The GitHub Actions workflow runs the generator on every push and commits the new
`release/` output back to the repository.
