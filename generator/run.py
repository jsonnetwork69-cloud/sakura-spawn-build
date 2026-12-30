#!/usr/bin/env python3
"""Sakura Spawn v2.0 -- builds the schematic and the marker report."""
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import flora
import structures
import terrain
import world
from world import CX, CZ, GRID, H, L, MARKERS, STRIDE_Y, W, put, puti, sid

PLAZA = terrain.LEVEL_PLAZA
T1 = terrain.LEVEL_T1
T2 = terrain.LEVEL_T2
T3 = terrain.LEVEL_T3
RIM = terrain.LEVEL_RIM


def polar(r, deg, cx=CX, cz=CZ):
    th = math.radians(deg)
    return int(round(cx + r * math.cos(th))), int(round(cz + r * math.sin(th)))


def face_center(x, z):
    dx = CX - x
    dz = CZ - z
    if abs(dx) >= abs(dz):
        return "e" if dx > 0 else "w"
    return "s" if dz > 0 else "n"


def flatten(cx_, cz_, hx, hz, y, surface="minecraft:stone_bricks"):
    surf = sid(surface)
    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            x = cx_ + dx
            z = cz_ + dz
            if not (0 <= x < W and 0 <= z < L):
                continue
            base = z * W + x
            for yy in range(max(0, y - 14), y):
                i = yy * STRIDE_Y + base
                if GRID[i] == 0:
                    GRID[i] = terrain.STONE
            GRID[y * STRIDE_Y + base] = surf
            for yy in range(y + 1, min(H, y + 4)):
                GRID[yy * STRIDE_Y + base] = 0


def natural_ground(x, z, y):
    i = GRID[y * STRIDE_Y + z * W + x]
    return i in (terrain.GRASS, terrain.MOSS, terrain.COARSE, terrain.DIRT, terrain.PATH)


def clear_above(x, z, y, n=7):
    for k in range(1, n + 1):
        if GRID[(y + k) * STRIDE_Y + z * W + x] != 0:
            return False
    return True


# ------------------------------------------------------------------ build order
def build():
    t0 = time.time()
    terrain.build_terrain()
    print("terrain      %.1fs" % (time.time() - t0))
    terrain.build_terrace_edges()
    terrain.pave_plaza()
    print("terraces     %.1fs" % (time.time() - t0))
    terrain.build_all_paths()
    print("paths        %.1fs" % (time.time() - t0))

    # ---- plaza -----------------------------------------------------------
    structures.spawn_monument(CX, CZ, PLAZA)

    crate_angles = [0, 45, 135, 180, 225, 315]
    for i, deg in enumerate(crate_angles):
        x, z = polar(21, deg)
        flatten(x, z, 3, 3, PLAZA, "minecraft:polished_andesite")
        structures.crate_shrine(x, z, PLAZA, face_center(x, z), i)

    booth_specs = [
        (15, "magenta", None, "QUESTS", ["QUESTS", "Daily missions", "", ""]),
        (45, "cyan", None, "WARPS", ["WARPS", "Teleport hubs", "", ""]),
        (75, "lime", "minecraft:composter", "JOBS", ["JOBS", "Pick a job", "", ""]),
        (105, "green", None, "DAILY", ["DAILY REWARDS", "Claim every 24h", "", ""]),
        (165, "pink", "minecraft:lectern", "VOTING", ["VOTE", "Rewards in /vote", "", ""]),
        (195, "purple", "minecraft:enchanting_table", "RANKS", ["RANKS", "Rank up", "", ""]),
        (225, "red", None, "CRATES", ["CRATES INFO", "6 crates around the plaza", "", ""]),
        (315, "orange", "minecraft:anvil", "REPAIR", ["REPAIR", "Fix your gear", "", ""]),
        (345, "blue", "minecraft:smithing_table", "UPGRADES", ["UPGRADES", "Netherite & kits", "", ""]),
    ]
    for deg, color, prop, label, lines in booth_specs:
        x, z = polar(28, deg)
        flatten(x, z, 2, 2, PLAZA, "minecraft:cherry_planks")
        structures.npc_booth(x, z, PLAZA, face_center(x, z), color, prop=prop, label=label, lines=lines)

    rtp_x, rtp_z = CX, CZ + 18
    flatten(rtp_x, rtp_z, 5, 5, PLAZA, "minecraft:stone_bricks")
    structures.rtp_well(rtp_x, rtp_z, PLAZA)
    flora.torii(rtp_x, rtp_z - 7, PLAZA, "s", hero=False, style="red")

    flatten(CX + 11, CZ - 21, 6, 1, PLAZA, "minecraft:polished_andesite")
    structures.leaderboards(CX + 11, CZ - 21, PLAZA, "s")

    # plaza lantern posts on the spokes
    for deg in (22, 68, 112, 158, 202, 248, 292, 338):
        x, z = polar(31, deg)
        if ground_level_ok(x, z, PLAZA):
            flora.lantern_post(x, z, PLAZA)

    print("plaza        %.1fs" % (time.time() - t0))

    # ---- grand temple (north) -------------------------------------------
    # podium 25 x 19, top at y = PLAZA + 6
    pod_y = PLAZA + 6
    pz0 = CZ - 34
    pz1 = CZ - 52
    for dx in range(-12, 13):
        for dz in range(pz1, pz0 + 1):
            base = dz * W + CX + dx
            for y in range(T1, pod_y + 1):
                if y == pod_y:
                    b = terrain.POLISHED_ANDESITE if (dx + dz) % 2 else terrain.STONEBRICK
                elif y >= pod_y - 1:
                    b = terrain.MOSSY_BRICK if (dx * 7 + dz * 13) % 5 == 0 else terrain.STONEBRICK
                else:
                    b = terrain.STONEBRICK if (dx + dz + y) % 3 else terrain.CRACKED_BRICK
                GRID[y * STRIDE_Y + base] = b
    # retaining skirt of the podium down to terrace 1 on the sides
    for dz in range(pz1, pz0 + 1):
        for dx in (-13, 13):
            for y in range(T1, pod_y + 1):
                put(CX + dx, y, dz, "minecraft:stone_bricks")
    for dx in range(-13, 14):
        for y in range(T1, pod_y + 1):
            put(CX + dx, y, pz1 - 1, "minecraft:stone_bricks")
    # grand stairs from the plaza up to the podium
    flatten(CX, CZ - 31, 5, 3, PLAZA, "minecraft:stone_bricks")
    for k in range(6):
        zz = CZ - 28 - k
        for dx in range(-4, 5):
            for y in range(PLAZA, PLAZA + k + 1):
                put(CX + dx, y, zz, "minecraft:stone_bricks")
            put(CX + dx, PLAZA + k + 1, zz, "minecraft:stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]")
    for dx in range(-5, 6):
        put(CX + dx, pod_y, CZ - 34, "minecraft:stone_brick_slab[type=bottom,waterlogged=false]")

    flora.torii(CX, CZ - 35, pod_y, "s", hero=True, style="red")
    structures.hall(CX, CZ - 45, pod_y + 1, 7, 4, facing="s", height=7)
    structures.pagoda(CX - 8, CZ - 46, pod_y + 1, tiers=3, base_half=3)
    structures.pagoda(CX + 8, CZ - 46, pod_y + 1, tiers=3, base_half=3)
    # hall lanterns
    for dx in (-6, 6):
        put(CX + dx, pod_y + 5, CZ - 40, "minecraft:lantern[hanging=true,waterlogged=false]")
    print("temple       %.1fs" % (time.time() - t0))

    # ---- economy halls ---------------------------------------------------
    for (hhx, hhz, title, lines, prop) in (
        (CX + 42, CZ - 16, "BANK", ["SAKURA BANK", "Balance / pay / trade", "", ""], "minecraft:cauldron"),
        (CX + 42, CZ + 16, "AUCTION HOUSE", ["AUCTION HOUSE", "Buy & sell with players", "", ""], "minecraft:lectern"),
    ):
        flatten(hhx, hhz, 10, 9, T1, "minecraft:stone_bricks")
        structures.bank_hall(hhx, hhz, T1, "s", title, lines, prop)

    # ---- market street (west) -------------------------------------------
    colors = ["pink", "magenta", "light_blue", "yellow", "lime", "purple"]
    idx = 0
    for i, xx in enumerate((CX - 40, CX - 45, CX - 50)):
        for zz, facing in ((CZ - 8, "s"), (CZ + 8, "n")):
            flatten(xx - 2, zz, 4, 3, T1, "minecraft:cherry_planks")
            structures.stall(xx, zz, T1, facing, colors[idx % len(colors)])
            idx += 1
    # market NPC booths at each end of the street
    for zz, facing in ((CZ - 8, "s"), (CZ + 8, "n")):
        xb = CX - 56 if ground_level_ok(CX - 56, zz, T1) else CX - 55
        flatten(xb, zz, 2, 2, T1, "minecraft:cherry_planks")
        structures.npc_booth(xb, zz, T1, facing, "orange", prop="minecraft:chest[facing=north,type=single,waterlogged=false]", label="MARKET", lines=["MARKET", "Buy & sell", "", ""])

    # ---- pinata party (south terrace) -----------------------------------
    party_x, party_z = CX, CZ + 48
    flatten(party_x, party_z, 10, 10, T1, "minecraft:cherry_planks")
    structures.pinata_party(party_x, party_z, T1)
    print("party        %.1fs" % (time.time() - t0))

    # ---- houses ----------------------------------------------------------
    house_sites = [(66, 20), (70, 55), (66, 155), (72, 200), (68, 250), (70, 340)]
    for r, deg in house_sites:
        x, z = polar(r, deg)
        y = terrain.ground_level_xy(x, z)
        flatten(x, z, 5, 4, y, "minecraft:stone_bricks")
        structures.small_house(x, z, y, "s", 3, 2)
    print("houses       %.1fs" % (time.time() - t0))

    # ---- ponds, waterfall, spires ---------------------------------------
    px, pz = polar(68, 30)
    flora.water_pool(px, pz, 5, terrain.ground_level_xy(px, pz))
    px2, pz2 = polar(92, 120)
    flora.water_pool(px2, pz2, 4, terrain.ground_level_xy(px2, pz2))
    build_waterfall(60)

    for (r, deg, base, height) in ((78, 300, 3.0, 16), (96, 200, 3.5, 18), (104, 40, 3.0, 14), (60, 100, 2.5, 12)):
        x, z = polar(r, deg)
        y = terrain.ground_level_xy(x, z)
        flora.spires(x, z, y + 1, base, height, 900 + deg)

    # ---- trees -----------------------------------------------------------
    plant_trees()
    print("flora        %.1fs" % (time.time() - t0))

    terrain.build_flowers_and_tufts()
    world.resolve_connectors()
    print("done         %.1fs" % (time.time() - t0))


def ground_level_ok(x, z, y):
    return terrain.ground_level_xy(x, z) == y


def surface_y(x, z):
    for y in range(min(H - 2, 96), 0, -1):
        if GRID[y * STRIDE_Y + z * W + x] != 0:
            return y
    return 0


def build_waterfall(deg=60):
    """A spring run on the outer terrace and a fall pouring off the island rim."""
    th = math.radians(deg)
    ux, uz = math.cos(th), math.sin(th)
    radius = terrain.island_radius(th)
    r = radius - 9.0
    while r < radius + 1.5:
        x = int(round(CX + ux * r))
        z = int(round(CZ + uz * r))
        gy = surface_y(x, z)
        for d in (-1, 0, 1):
            px = int(round(CX + ux * r - uz * d))
            pz = int(round(CZ + uz * r + ux * d))
            put(px, gy, pz, "minecraft:water[level=0]")
            put(px, gy - 1, pz, "minecraft:stone_bricks")
            put(px, gy - 2, pz, "minecraft:stone_bricks")
            for up in (1, 2, 3):
                puti(px, gy + up, pz, 0)
        r += 0.5
    x = int(round(CX + ux * (radius + 2.0)))
    z = int(round(CZ + uz * (radius + 2.0)))
    top = surface_y(int(round(CX + ux * (radius - 2))), int(round(CZ + uz * (radius - 2))))
    for y in range(10, top + 1):
        for d in (-2, -1, 0, 1, 2):
            px = int(round(x - uz * d))
            pz = int(round(z + ux * d))
            put(px, y, pz, "minecraft:water[level=0]")


def plant_trees():
    rng = random.Random(977)
    # hero trees ring the plaza edge and the temple approach
    hero_sites = [(39, 15), (41, 75), (40, 105), (39, 165), (41, 200), (40, 240), (39, 285), (41, 345)]
    for r, deg in hero_sites:
        x, z = polar(r, deg)
        y = terrain.ground_level_xy(x, z)
        if natural_ground(x, z, y) and clear_above(x, z, y):
            flora.sakura_tree(x, z, "hero", 1000 + deg)
    # scattered grove trees on the outer terraces
    for r in range(44, 116, 7):
        n = max(6, int(r * 0.5))
        for i in range(n):
            deg = i * (360.0 / n) + rng.uniform(-6, 6)
            rr = r + rng.uniform(-2.5, 2.5)
            x, z = polar(rr, deg)
            if not (0 <= x < W and 0 <= z < L):
                continue
            th = math.atan2(z - CZ, x - CX)
            dist = math.hypot(x - CX, z - CZ)
            if dist > terrain.island_radius(th) - 6:
                continue
            y = terrain.ground_level_xy(x, z)
            if not natural_ground(x, z, y) or not clear_above(x, z, y, 5):
                continue
            ok = True
            for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                if not natural_ground(x + dx, z + dz, y):
                    ok = False
            if not ok:
                continue
            if rng.random() < 0.34:
                scale = "med"
            else:
                scale = "small"
            flora.sakura_tree(x, z, scale, rng.randint(1, 99999))


def build_spires_and_extras():
    pass


def write_report(path):
    lines = []
    lines.append("# Sakura Spawn v2.0 - placement report")
    lines.append("")
    lines.append("- File: `spawn.schem` (Minecraft 1.20.4+, Sponge schematic v2, DataVersion 3700)")
    lines.append("- Size: %d x %d x %d blocks (X x Y x Z)" % (W, H, L))
    lines.append("- Paste origin: the schematic corner is (0,0,0); the plaza centre is at %d %d %d inside the schematic" % (CX, PLAZA + 1, CZ))
    lines.append("")
    lines.append("## What is inside")
    lines.append("- Floating sakura island, terraced stone cliffs, teal pagoda roofs, cherry groves, white calcite spires, pond + waterfall")
    lines.append("- Grand temple on the north podium (main hall + twin 3-tier pagodas + hero torii + 9-wide stair)")
    lines.append("- 6 crate shrines around the spawn plaza, one per tier")
    lines.append("- RTP well, piñata party terrace, bank, auction house, market street, leaderboard wall")
    lines.append("- NPC booths with colour-coded banners and signs")
    lines.append("")
    lines.append("## Marker list (schematic coordinates)")
    lines.append("")
    lines.append("| Feature | X | Y | Z | Note |")
    lines.append("|---|---|---|---|---|")
    for (label, x, y, z, note) in MARKERS:
        lines.append("| %s | %d | %d | %d | %s |" % (label, x, y, z, note))
    lines.append("")
    lines.append("## Paste checklist")
    lines.append("")
    lines.append("1. `/gamerule randomTickSpeed 0` before pasting (stops leaves decaying while the paste runs).")
    lines.append("2. `//schem load spawn` then `//paste -a` at the centre of an empty area - the island is %.0f blocks across." % (terrain.island_radius(0) * 2))
    lines.append("3. Set world spawn on the plaza just south of the quartz monument.")
    lines.append("4. Bind your crate plugin to the 6 barrels listed above (one per tier).")
    lines.append("5. Select the RTP region listed above with WorldEdit (`//pos1`, `//pos2`) for RtpZone/BetterRTP.")
    lines.append("6. Spawn Citizens/DecentHolograms NPCs on the slab coordinates in the table.")
    lines.append("7. Set `randomTickSpeed` back to 3 when finished.")
    lines.append("")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    out_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "release"))
    os.makedirs(out_dir, exist_ok=True)
    build()
    schem_path = os.path.join(out_dir, "spawn.schem")
    pal, data_len, raw_len = world.write_schematic(
        schem_path,
        data_version=3700,
        name="Sakura Spawn v2.0",
        author="FreeMilk Build",
    )
    report_path = os.path.join(out_dir, "SPAWN_INFO.md")
    write_report(report_path)
    try:
        import preview

        lo, hi = preview.render(os.path.join(out_dir, "preview_top.png"))
        print("preview: y %d..%d" % (lo, hi))
    except Exception as exc:  # preview is a bonus, never fail the build over it
        print("preview skipped: %r" % (exc,))
    size = os.path.getsize(schem_path)
    print("schematic: %s" % schem_path)
    print("palette states: %d  blockdata bytes: %d  nbt: %d  file: %.2f MB" % (pal, data_len, raw_len, size / 1048576.0))
    print("block entities: %d  markers: %d" % (len(world.BLOCK_ENTITIES), len(MARKERS)))


if __name__ == "__main__":
    main()
