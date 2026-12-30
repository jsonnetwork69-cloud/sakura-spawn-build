# Sakura Spawn v2.0 - placement report

- File: `spawn.schem` (Minecraft 1.20.4+, Sponge schematic v2, DataVersion 3700)
- Size: 289 x 112 x 289 blocks (X x Y x Z)
- Paste origin: the schematic corner is (0,0,0); the plaza centre is at 144 71 144 inside the schematic

## What is inside
- Floating sakura island, terraced stone cliffs, teal pagoda roofs, cherry groves, white calcite spires, pond + waterfall
- Grand temple on the north podium (main hall + twin 3-tier pagodas + hero torii + 9-wide stair)
- 6 crate shrines around the spawn plaza, one per tier
- RTP well, piñata party terrace, bank, auction house, market street, leaderboard wall
- NPC booths with colour-coded banners and signs

## Marker list (schematic coordinates)

| Feature | X | Y | Z | Note |
|---|---|---|---|---|
| Spawn point | 144 | 71 | 150 | set world spawn on the plaza just south of the dais |
| Crate: Common | 165 | 72 | 144 | barrel at 165 72 144 |
| Crate: Uncommon | 159 | 72 | 159 | barrel at 159 72 159 |
| Crate: Rare | 129 | 72 | 159 | barrel at 129 72 159 |
| Crate: Epic | 123 | 72 | 144 | barrel at 123 72 144 |
| Crate: Legendary | 129 | 72 | 129 | barrel at 129 72 129 |
| Crate: Mythic | 159 | 72 | 129 | barrel at 159 72 129 |
| NPC: QUESTS | 171 | 71 | 151 | npc on the slab at 171 70 151 |
| NPC: WARPS | 164 | 71 | 164 | npc on the slab at 164 70 164 |
| NPC: JOBS | 151 | 71 | 171 | npc on the slab at 151 70 171 |
| NPC: DAILY | 137 | 71 | 171 | npc on the slab at 137 70 171 |
| NPC: VOTING | 117 | 71 | 151 | npc on the slab at 117 70 151 |
| NPC: RANKS | 117 | 71 | 137 | npc on the slab at 117 70 137 |
| NPC: CRATES | 124 | 71 | 124 | npc on the slab at 124 70 124 |
| NPC: REPAIR | 164 | 71 | 124 | npc on the slab at 164 70 124 |
| NPC: UPGRADES | 171 | 71 | 137 | npc on the slab at 171 70 137 |
| RTP zone | 144 | 67 | 162 | region 141 67 159 -> 147 70 165 |
| NPC: BANK | 179 | 65 | 135 | npc on the slab at 179 64 135 |
| BANK | 186 | 65 | 128 | hall |
| NPC: AUCTION HOUSE | 179 | 65 | 167 | npc on the slab at 179 64 167 |
| AUCTION HOUSE | 186 | 65 | 160 | hall |
| NPC: MARKET | 88 | 65 | 136 | npc on the slab at 88 64 136 |
| NPC: MARKET | 88 | 65 | 152 | npc on the slab at 88 64 152 |
| Pinata party | 144 | 65 | 192 | pergola centre; piñata at 144 65 192 |

## Paste checklist

1. `/gamerule randomTickSpeed 0` before pasting (stops leaves decaying while the paste runs).
2. `//schem load spawn` then `//paste -a` at the centre of an empty area - the island is 245 blocks across.
3. Set world spawn on the plaza just south of the quartz monument.
4. Bind your crate plugin to the 6 barrels listed above (one per tier).
5. Select the RTP region listed above with WorldEdit (`//pos1`, `//pos2`) for RtpZone/BetterRTP.
6. Spawn Citizens/DecentHolograms NPCs on the slab coordinates in the table.
7. Set `randomTickSpeed` back to 3 when finished.

