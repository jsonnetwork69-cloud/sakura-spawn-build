"""Buildings, crates, RTP well, piñata party, market and monuments."""
import math
import random

from flora import FACE_NAME, lput, lxy
from terrain import (
    CHISELED_BRICK,
    GROUND_LIKE,
    LEVEL_PLAZA,
    LEVEL_T1,
    MOSSY_BRICK,
    POLISHED_ANDESITE,
    STONEBRICK,
    ground_level_xy,
)
from world import (
    CX,
    CZ,
    GRID,
    L,
    MARKERS,
    STRIDE_Y,
    W,
    candle,
    fence,
    glazed,
    hash2,
    hash3,
    lantern,
    leaves,
    log,
    petals,
    put,
    puti,
    register_sign,
    sid,
    sign_state,
    slab,
    stairs,
    trapdoor,
    wall_banner,
)

END_ROD_UP = "minecraft:end_rod[facing=up]"
END_ROD_DOWN = "minecraft:end_rod[facing=down]"
GLOW = "minecraft:shroomlight"
SEA = "minecraft:sea_lantern"
PINK_FROG = "minecraft:pearlescent_froglight[axis=y]"

TIERS = [
    ("Common", "white", "white"),
    ("Uncommon", "lime", "lime"),
    ("Rare", "light_blue", "light_blue"),
    ("Epic", "purple", "purple"),
    ("Legendary", "yellow", "yellow"),
    ("Mythic", "magenta", "magenta"),
]


# ---------------------------------------------------------------- roofs & walls
def roof_rect(cx_, cz_, y, rx, rz, stair_mat, slab_mat, block_mat, upturn=True, rise=3):
    n = max(0, min(rise, min(rx, rz)))
    for k in range(n + 1):
        hx = rx - k
        hz = rz - k
        if hx < 0 or hz < 0:
            break
        yy = y + k
        for dx in range(-hx, hx + 1):
            for dz in range(-hz, hz + 1):
                on_x = abs(dx) == hx
                on_z = abs(dz) == hz
                if not on_x and not on_z:
                    continue
                if on_x and on_z:
                    put(cx_ + dx, yy, cz_ + dz, block_mat)
                    if upturn and dx != 0 and dz != 0:
                        put(cx_ + dx, yy + 1, cz_ + dz, slab(slab_mat, "top"))
                elif on_z:
                    put(cx_ + dx, yy, cz_ + dz, stairs(stair_mat, "north" if dz > 0 else "south"))
                else:
                    put(cx_ + dx, yy, cz_ + dz, stairs(stair_mat, "west" if dx > 0 else "east"))
    hx = rx - n
    hz = rz - n
    if hx > 0 or hz > 0:
        for dx in range(-hx, hx + 1):
            for dz in range(-hz, hz + 1):
                if abs(dx) < hx and abs(dz) < hz:
                    put(cx_ + dx, y + n, cz_ + dz, block_mat)
        if hx > 0 and hz == 0:
            for dx in range(-hx, hx + 1):
                put(cx_ + dx, y + n + 1, cz_, slab(slab_mat, "bottom"))
        if hz > 0 and hx == 0:
            for dz in range(-hz, hz + 1):
                put(cx_, y + n + 1, cz_ + dz, slab(slab_mat, "bottom"))


def building_rect(cx_, cz_, y0, hx, hz, height, door_side="s", wall="white_concrete",
                  post="stripped_dark_oak_log", trim="dark_oak_planks", window="black_stained_glass"):
    for y in range(y0, y0 + height):
        for dx in range(-hx, hx + 1):
            for dz in range(-hz, hz + 1):
                on_x = abs(dx) == hx
                on_z = abs(dz) == hz
                if not on_x and not on_z:
                    continue
                corner = on_x and on_z
                if corner:
                    b = post
                elif (on_x and dz % 3 == 0) or (on_z and dx % 3 == 0):
                    b = post
                else:
                    b = wall
                if y == y0 and not corner:
                    b = trim
                if not corner and y in (y0 + height - 2, y0 + height - 3):
                    if (on_x and dz % 3 != 0) or (on_z and dx % 3 != 0):
                        if (dx + dz) % 2 == 0:
                            b = window
                put(cx_ + dx, y, cz_ + dz, b)
    for dx in range(-hx + 1, hx):
        for dz in range(-hz + 1, hz):
            put(cx_ + dx, y0 + height - 1, cz_ + dz, trim)
    dx_door, dz_door, facing = 0, 0, "north"
    if door_side == "s":
        dz_door = hz
        facing = "north"
    elif door_side == "n":
        dz_door = -hz
        facing = "south"
    elif door_side == "e":
        dx_door = hx
        facing = "west"
    else:
        dx_door = -hx
        facing = "east"
    put(cx_ + dx_door, y0, cz_ + dz_door, "minecraft:air")
    put(cx_ + dx_door, y0 + 1, cz_ + dz_door, "minecraft:cherry_door[facing=%s,half=lower,hinge=left,open=false,powered=false]" % facing)
    put(cx_ + dx_door, y0 + 2, cz_ + dz_door, "minecraft:cherry_door[facing=%s,half=upper,hinge=left,open=false,powered=false]" % facing)


def pagoda(cx_, cz_, y0, tiers=3, base_half=5):
    y = y0
    half = base_half
    for t in range(tiers):
        h = 6 if t == 0 else 4
        building_rect(cx_, cz_, y, half, half, h, door_side="s")
        y += h
        roof_rect(cx_, cz_, y, half + 3, half + 3, "dark_prismarine_stairs", "dark_prismarine_slab", "dark_prismarine", upturn=True, rise=3)
        y += 4
        half = max(1, half - 1)
    put(cx_, y, cz_, "minecraft:dark_prismarine")
    put(cx_, y + 1, cz_, "minecraft:gold_block")
    put(cx_, y + 2, cz_, END_ROD_UP)
    put(cx_, y + 3, cz_, "minecraft:chain[axis=y,waterlogged=false]")
    put(cx_, y + 4, cz_, END_ROD_UP)
    return y + 5


def hall(cx_, cz_, y0, hx, hz, facing="s", height=7):
    building_rect(cx_, cz_, y0, hx, hz, height, door_side=facing)
    roof_rect(cx_, cz_, y0 + height, hx + 3, hz + 3, "dark_prismarine_stairs", "dark_prismarine_slab", "dark_prismarine", upturn=True, rise=3)
    ry = y0 + height + 4
    long_x = hx >= hz
    if long_x:
        for dx in range(-(hx - 1), hx):
            put(cx_ + dx, ry, cz_, "minecraft:dark_prismarine")
        for dx in (-hx - 1, hx):
            put(cx_ + dx, ry + 1, cz_, "minecraft:dark_prismarine")
            put(cx_ + dx, ry + 2, cz_, "minecraft:gold_block")
    else:
        for dz in range(-(hz - 1), hz):
            put(cx_, ry, cz_ + dz, "minecraft:dark_prismarine")
        for dz in (-hz - 1, hz):
            put(cx_, ry + 1, cz_ + dz, "minecraft:dark_prismarine")
            put(cx_, ry + 2, cz_ + dz, "minecraft:gold_block")
    return ry + 3


def small_house(cx_, cz_, y0, facing="s", hx=3, hz=2):
    for y in range(y0 + 1, y0 + 5):
        for dx in range(-hx, hx + 1):
            for dz in range(-hz, hz + 1):
                on_x = abs(dx) == hx
                on_z = abs(dz) == hz
                if not on_x and not on_z:
                    continue
                corner = on_x and on_z
                if corner or (on_x and dz % 2 == 0) or (on_z and dx % 2 == 0):
                    b = "stripped_dark_oak_log"
                else:
                    b = "white_concrete"
                if not corner and y in (y0 + 2, y0 + 3) and (dx + dz) % 2 == 0:
                    b = "dark_oak_stained_glass" if False else "black_stained_glass"
                if y == y0 + 1 and not corner:
                    b = "dark_oak_planks"
                put(cx_ + dx, y, cz_ + dz, b)
    for dx in range(-hx + 1, hx):
        for dz in range(-hz + 1, hz):
            put(cx_ + dx, y0 + 4, cz_ + dz, "dark_oak_planks")
    roof_rect(cx_, cz_, y0 + 5, hx + 2, hz + 2, "dark_prismarine_stairs", "dark_prismarine_slab", "dark_prismarine", upturn=True, rise=3)
    put(cx_, y0 + 1, cz_ + hz, "minecraft:air")
    put(cx_, y0 + 2, cz_ + hz, "minecraft:air")
    put(cx_, y0 + 1, cz_ + hz, "minecraft:cherry_door[facing=north,half=lower,hinge=left,open=false,powered=false]")
    put(cx_, y0 + 2, cz_ + hz, "minecraft:cherry_door[facing=north,half=upper,hinge=left,open=false,powered=false]")
    put(cx_, y0 + 6, cz_, lantern(False))
    return y0 + 8


# ---------------------------------------------------------------- crates
def crate_shrine(x0, z0, y0, facing, tier_index):
    name, tile, banner = TIERS[tier_index]
    fwd = FACE_NAME[facing]
    back = DIRMAP_BACK[facing]

    for u in range(-2, 3):
        for w in range(-2, 3):
            if abs(u) == 2 or abs(w) == 2:
                lput(x0, y0, z0, facing, u, 0, w, glazed(tile, fwd))
            else:
                lput(x0, y0, z0, facing, u, 0, w, "minecraft:polished_andesite")
    lput(x0, y0, z0, facing, -2, 1, 0, petals(3, fwd))
    lput(x0, y0, z0, facing, 2, 1, 0, petals(3, fwd))

    for u in range(-1, 2):
        for w in range(-1, 2):
            lput(x0, y0, z0, facing, u, 1, w, "minecraft:polished_andesite")
    lput(x0, y0, z0, facing, 0, 2, 0, "minecraft:barrel[facing=up,open=false]")
    for u, w, d in ((0, 1, fwd), (0, -1, back), (1, 0, DIRMAP_SIDE[facing]), (-1, 0, DIRMAP_SIDE_REV[facing])):
        lput(x0, y0, z0, facing, u, 2, w, "minecraft:spruce_trapdoor[facing=%s,half=bottom,open=false,powered=false,waterlogged=false]" % d)
    for u, w in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        lput(x0, y0, z0, facing, u, 2, w, "minecraft:polished_andesite")

    for u in (-2, 2):
        for w in (-2, 2):
            for v in range(1, 6):
                lput(x0, y0, z0, facing, u, v, w, log("stripped_cherry_log"))

    for u in range(-2, 3):
        lput(x0, y0, z0, facing, u, 5, 2, "minecraft:red_concrete")
        lput(x0, y0, z0, facing, u, 5, -2, "minecraft:red_concrete")
    for w in range(-2, 3):
        lput(x0, y0, z0, facing, 2, 5, w, "minecraft:red_concrete")
        lput(x0, y0, z0, facing, -2, 5, w, "minecraft:red_concrete")

    rcx, rcz = lxy(x0, z0, facing, 0, 0)
    roof_rect(rcx, rcz, y0 + 6, 3, 3, "dark_prismarine_stairs", "dark_prismarine_slab", "dark_prismarine", upturn=True, rise=2)
    lput(x0, y0, z0, facing, 0, 6, 0, GLOW)
    lput(x0, y0, z0, facing, 0, 9, 0, END_ROD_UP)

    for u in (-2, 2):
        lput(x0, y0, z0, facing, u, 4, 3, wall_banner(banner, fwd))
        lput(x0, y0, z0, facing, u, 4, -3, wall_banner(banner, back))

    sx, sz = lxy(x0, z0, facing, 0, 2)
    put(sx, y0 + 1, sz, sign_state("cherry", fwd))
    register_sign(sx, y0 + 1, sz, [name.upper() + " CRATE", "Right-click to open", "", ""], color="black", glowing=True)

    for u in (-3, 3):
        for w in (-3, 3):
            lx, lz = lxy(x0, z0, facing, u, w)
            put(lx, y0 + 6, lz, leaves())

    MARKERS.append(("Crate: " + name, x0, y0 + 2, z0, "barrel at %d %d %d" % (x0, y0 + 2, z0)))


DIRMAP_BACK = {"n": "south", "s": "north", "e": "west", "w": "east"}
DIRMAP_SIDE = {"n": "east", "s": "west", "e": "south", "w": "north"}
DIRMAP_SIDE_REV = {"n": "west", "s": "east", "e": "north", "w": "south"}


# ---------------------------------------------------------------- NPC booths
def npc_booth(x0, z0, y0, facing, color, prop=None, label=None, lines=None):
    fwd = FACE_NAME[facing]

    for u in range(-1, 2):
        for w in range(-1, 2):
            lput(x0, y0, z0, facing, u, 0, w, "minecraft:cherry_planks")
    lput(x0, y0, z0, facing, 0, 0, 0, glazed(color, fwd))
    lput(x0, y0, z0, facing, 0, 0, 2, glazed(color, fwd))

    for u in (-1, 0, 1):
        for v in range(1, 4):
            b = "minecraft:dark_oak_planks" if u == 0 else log("stripped_dark_oak_log")
            lput(x0, y0, z0, facing, u, v, -1, b)
    for u in (-1, 1):
        for v in range(1, 4):
            lput(x0, y0, z0, facing, u, v, 1, log("stripped_dark_oak_log"))
        lput(x0, y0, z0, facing, u, 1, 0, "minecraft:dark_oak_planks")
    lput(x0, y0, z0, facing, 0, 1, 1, slab("dark_oak", "bottom"))
    for u in (-1, 0, 1):
        lput(x0, y0, z0, facing, u, 3, 1, "minecraft:dark_oak_planks")
    for u in range(-1, 2):
        for w in range(-1, 2):
            lput(x0, y0, z0, facing, u, 4, w, slab("dark_oak", "bottom"))
    lput(x0, y0, z0, facing, 0, 4, 1, stairs("dark_oak", fwd))
    for u in (-1, 1):
        lput(x0, y0, z0, facing, u, 3, 2, wall_banner(color, fwd))
    sx, sz = lxy(x0, z0, facing, 0, 2)
    put(sx, y0 + 3, sz, sign_state("dark_oak", fwd))
    register_sign(sx, y0 + 3, sz, lines or [label or "NPC", "", "", ""], color="black")
    if prop is not None:
        px, pz = lxy(x0, z0, facing, 1, 1)
        put(px, y0 + 1, pz, prop)
    px, pz = lxy(x0, z0, facing, 0, 0)
    MARKERS.append(("NPC: " + (label or "npc"), px, y0 + 1, pz, "npc on the slab at %d %d %d" % (px, y0, pz)))


def stall(x0, z0, y0, facing, color):
    fwd = FACE_NAME[facing]
    for u in range(0, 4):
        for w in range(0, 3):
            lput(x0, y0, z0, facing, u, 0, w, "minecraft:cherry_planks" if w < 2 else "minecraft:polished_andesite")
    for u in (0, 3):
        for v in range(1, 5):
            lput(x0, y0, z0, facing, u, v, 1, log("stripped_cherry_log"))
    for u in range(0, 4):
        lput(x0, y0, z0, facing, u, 1, 2, slab("dark_oak", "top"))
        lput(x0, y0, z0, facing, u, 4, 1, "minecraft:dark_oak_planks")
        c = color if u % 2 == 0 else "white"
        for w in (0, 1, 2):
            lput(x0, y0, z0, facing, u, 5, w, "minecraft:%s_wool" % c)
        lput(x0, y0, z0, facing, u, 5, 2, stairs("cherry_stairs", fwd))
    lput(x0, y0, z0, facing, 1, 2, 1, "minecraft:barrel[facing=up,open=false]")
    lput(x0, y0, z0, facing, 2, 2, 1, "minecraft:chest[facing=%s,type=single,waterlogged=false]" % fwd)
    lput(x0, y0, z0, facing, 1, 2, 2, "minecraft:poppy")
    lput(x0, y0, z0, facing, 2, 2, 2, "minecraft:pink_tulip")
    lput(x0, y0, z0, facing, 0, 4, 2, wall_banner(color, fwd))
    lput(x0, y0, z0, facing, 3, 4, 2, wall_banner(color, fwd))


# ---------------------------------------------------------------- RTP well
def rtp_well(cx_, cz_, y0):
    x0 = cx_ - 4
    z0 = cz_ - 4

    def L(u, w, y, state):
        put(x0 + u, y, z0 + w, state)

    for u in range(9):
        for w in range(9):
            rim = u in (0, 8) or w in (0, 8)
            if not rim:
                L(u, w, y0, "minecraft:air")
                continue
            if (u, w) in ((0, 0), (8, 0), (0, 8), (8, 8)):
                L(u, w, y0, log("stripped_cherry_log"))
            elif w == 0 and u in (3, 4, 5):
                L(u, w, y0, "minecraft:air")
            elif w == 0 and u in (2, 6):
                L(u, w, y0, fence("cherry_fence"))
            else:
                L(u, w, y0, slab("cherry", "bottom"))

    for u in range(9):
        for w in range(9):
            rim = u in (0, 8) or w in (0, 8)
            if not rim:
                L(u, w, y0 - 1, "minecraft:air")
            elif w == 0 and u in (3, 4, 5):
                L(u, w, y0 - 1, stairs("cherry_stairs", "south"))
            else:
                L(u, w, y0 - 1, "minecraft:stone_bricks")

    for u in range(9):
        for w in range(9):
            rim = u in (0, 8) or w in (0, 8)
            if not rim:
                L(u, w, y0 - 2, "minecraft:air")
            elif (u, w) in ((0, 4), (8, 4), (4, 8), (4, 0)):
                L(u, w, y0 - 2, SEA)
            else:
                L(u, w, y0 - 2, "minecraft:stone_bricks")
    for u in (3, 4, 5):
        L(u, 1, y0 - 2, stairs("cherry_stairs", "south"))

    for u in range(1, 8):
        for w in range(1, 8):
            if u in (1, 7) or w in (1, 7):
                b = "minecraft:stone_bricks"
            elif (u, w) in ((2, 2), (6, 2), (2, 6), (6, 6)):
                b = "minecraft:crying_obsidian"
            elif (u, w) in ((4, 2), (4, 6), (2, 4), (6, 4)):
                b = "minecraft:chiseled_quartz_block"
            elif (u, w) == (4, 4):
                b = "minecraft:lodestone"
            else:
                b = "minecraft:amethyst_block"
            L(u, w, y0 - 3, b)
    for u, w in ((2, 2), (6, 2), (2, 6), (6, 6)):
        L(u, w, y0 - 2, "minecraft:amethyst_cluster[facing=up,waterlogged=false]")

    for u in range(9):
        for w in range(9):
            L(u, w, y0 - 4, "minecraft:stone_bricks")
    L(4, 4, y0 - 4, "minecraft:glowstone")

    for u in (0, 8):
        for w in (0, 8):
            for v in range(1, 6):
                L(u, w, y0 + v, log("stripped_cherry_log"))
            L(u, w, y0 + 5, "minecraft:polished_blackstone")
            L(u, w, y0 + 6, lantern(False))

    for u in (2, 6):
        L(u, 0, y0 + 1, sign_state("cherry", None, 8))
        register_sign(x0 + u, y0 + 1, z0, ["WILD RTP", "/rtp", "Random teleport", ""], color="light_purple", glowing=True)

    MARKERS.append(("RTP zone", cx_, y0 - 3, cz_, "region %d %d %d -> %d %d %d" % (x0 + 1, y0 - 3, z0 + 1, x0 + 7, y0, z0 + 7)))


# ---------------------------------------------------------------- piñata party
def pinata_party(cx_, cz_, y0):
    tile_cols = ["pink_glazed_terracotta", "white_wool", "magenta_glazed_terracotta",
                 "white_wool", "pink_petals", "light_blue_glazed_terracotta",
                 "yellow_glazed_terracotta", "white_wool", "lime_wool"]
    for dx in range(-9, 10):
        for dz in range(-9, 10):
            x = cx_ + dx
            z = cz_ + dz
            r = math.hypot(dx, dz)
            if abs(dx) == 9 or abs(dz) == 9 or r > 8.6:
                put(x, y0, z, "minecraft:cherry_planks")
                put(x, y0 + 1, z, "minecraft:air")
                continue
            idx = ((dx + dz) % 3) + ((dx - dz) % 3) * 3
            col = tile_cols[idx % 9]
            if col == "pink_petals":
                put(x, y0, z, "minecraft:moss_block")
                put(x, y0 + 1, z, petals(4, "north"))
            elif col.endswith("glazed_terracotta"):
                put(x, y0, z, glazed(col.replace("_glazed_terracotta", ""), "north"))
            else:
                put(x, y0, z, "minecraft:%s" % col)

    for dx in range(-1, 2):
        for dz in range(-9, 10):
            put(cx_ + dx, y0, cz_ + dz, "minecraft:cherry_planks")
            if not (-9 < dz < 9 and abs(dx) == 1 and abs(dz) < 8):
                put(cx_ + dx, y0 + 1, cz_ + dz, "minecraft:air")

    posts = [(-6, -6), (-6, 0), (-6, 6), (0, -6), (0, 6), (6, -6), (6, 0), (6, 6)]
    for (px, pz) in posts:
        put(cx_ + px, y0 + 1, cz_ + pz, "minecraft:stone_bricks")
        for v in range(2, 11):
            put(cx_ + px, y0 + v, cz_ + pz, log("cherry_log") if v < 4 else log("stripped_cherry_log"))

    for u in range(-6, 7):
        for w in (-6, 6):
            put(cx_ + u, y0 + 10, cz_ + w, log("stripped_cherry_log", "x"))
    for w in range(-6, 7):
        for u in (-6, 6):
            put(cx_ + u, y0 + 10, cz_ + w, log("stripped_cherry_log", "z"))
    for u in range(-6, 7):
        put(cx_ + u, y0 + 10, cz_, log("stripped_cherry_log", "x"))
    for w in range(-6, 7):
        put(cx_, y0 + 10, cz_ + w, log("stripped_cherry_log", "z"))

    for u in range(-7, 8):
        for w in range(-7, 8):
            edge = abs(u) == 7 or abs(w) == 7
            if edge:
                put(cx_ + u, y0 + 11, cz_ + w, leaves() if (u + w) % 2 == 0 else "minecraft:pink_wool")
            elif (u + w) % 2 == 0:
                put(cx_ + u, y0 + 11, cz_ + w, "minecraft:pink_wool" if (abs(u) + abs(w)) % 4 else "minecraft:white_wool")
            else:
                put(cx_ + u, y0 + 11, cz_ + w, "minecraft:white_wool" if (abs(u) + abs(w)) % 4 else "minecraft:pink_wool")
    for u, w in ((0, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        put(cx_ + u, y0 + 11, cz_ + w, GLOW)
        put(cx_ + u, y0 + 10, cz_ + w, slab("cherry", "bottom"))

    for u, w in ((-6, 0), (6, 0), (0, -6), (0, 6)):
        put(cx_ + u, y0 + 9, cz_ + w, lantern(True))
    for u, w in ((-3, -6), (3, -6), (-3, 6), (3, 6), (-6, -3), (-6, 3), (6, -3), (6, 3)):
        put(cx_ + u, y0 + 9, cz_ + w, "minecraft:chain[axis=y,waterlogged=false]")
        put(cx_ + u, y0 + 8, cz_ + w, lantern(True))

    py = y0 + 1

    def P(u, v, w, b):
        put(cx_ + u, py + v, cz_ + w, b)

    WHITE = "minecraft:white_wool"
    PINK = "minecraft:pink_wool"
    MAG = "minecraft:magenta_wool"
    BLK = "minecraft:black_wool"
    for w in (0, 1):
        P(-2, 7, w, PINK)
        P(2, 7, w, PINK)
        for u in range(-2, 3):
            P(u, 6, w, WHITE)
        for u in range(-2, 3):
            P(u, 5, w, BLK if u in (-1, 1) else WHITE)
        for u in range(-1, 2):
            P(u, 4, w, WHITE)
            P(u, 3, w, MAG)
        for u in range(-3, 4):
            P(u, 2, w, PINK)
            P(u, 1, w, WHITE)
    P(0, 4, 2, BLK)
    for u in (-3, -2, 2, 3):
        P(u, 0, 0, PINK)
        P(u, 0, 1, PINK)
    P(3, 2, -1, PINK)
    P(3, 1, -1, MAG)
    for v in (8, 9):
        put(cx_, py + v, cz_, "minecraft:chain[axis=y,waterlogged=false]")

    bx = cx_ - 4
    bz = cz_ - 8
    for u in range(0, 9):
        put(bx + u, y0 + 1, bz, "minecraft:cherry_planks")
        put(bx + u, y0 + 1, bz + 1, "minecraft:cherry_planks")
        put(bx + u, y0 + 2, bz, "minecraft:stripped_cherry_wood")
        put(bx + u, y0 + 2, bz + 1, "minecraft:stripped_cherry_wood")
        put(bx + u, y0 + 2, bz + 2, slab("cherry", "top"))
    for u in (0, 8):
        for v in range(1, 6):
            put(bx + u, y0 + v, bz + 1, fence("cherry_fence"))
    for u in range(0, 9):
        c = "pink_wool" if u % 2 == 0 else "white_wool"
        for w in (0, 1, 2):
            put(bx + u, y0 + 5, bz + w, "minecraft:%s" % c)
        put(bx + u, y0 + 5, bz + 2, stairs("cherry_stairs", "south"))
        if u % 2 == 0:
            put(bx + u, y0 + 4, bz + 2, wall_banner("pink", "south"))
        else:
            put(bx + u, y0 + 4, bz + 2, wall_banner("white", "south"))
    put(bx + 1, y0 + 3, bz + 1, candle("pink", 4, True))
    put(bx + 2, y0 + 3, bz + 1, "minecraft:cake[bites=0]")
    put(bx + 2, y0 + 4, bz + 1, candle("red", 1, True))
    put(bx + 3, y0 + 3, bz + 1, "minecraft:potted_cherry_sapling")
    put(bx + 4, y0 + 3, bz + 1, "minecraft:pink_shulker_box")
    put(bx + 5, y0 + 3, bz + 1, petals(4, "south"))
    put(bx + 6, y0 + 3, bz + 1, candle("light_blue", 4, True))
    put(bx + 7, y0 + 3, bz + 1, "minecraft:bell[facing=south,attachment=floor,powered=false]")
    put(bx + 0, y0 + 1, bz - 1, "minecraft:barrel[facing=up,open=false]")
    put(bx + 8, y0 + 1, bz - 1, "minecraft:barrel[facing=up,open=false]")
    put(bx + 0, y0 + 2, bz - 1, "minecraft:white_shulker_box")
    put(bx + 8, y0 + 2, bz - 1, "minecraft:lime_shulker_box")
    put(bx + 4, y0 + 4, bz + 2, sign_state("cherry", "south"))
    register_sign(bx + 4, y0 + 4, bz + 2, ["PINATA PARTY", "Hit the pinata for loot", "", ""], color="dark_purple", glowing=True)

    cxs, czs = cx_ + 7, cz_ + 7
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            put(cxs + dx, y0, czs + dz, "minecraft:cherry_planks")
            if abs(dx) < 2 and abs(dz) < 2:
                put(cxs + dx, y0 + 1, czs + dz, "minecraft:white_concrete")
            else:
                put(cxs + dx, y0 + 1, czs + dz, "minecraft:pink_wool")
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            put(cxs + dx, y0 + 2, czs + dz, "minecraft:white_concrete")
            if abs(dx) == 1 or abs(dz) == 1:
                put(cxs + dx, y0 + 3, czs + dz, "minecraft:white_concrete")
    put(cxs, y0 + 4, czs, "minecraft:cake[bites=0]")
    put(cxs, y0 + 5, czs, candle("red", 4, True))
    put(cxs + 2, y0 + 2, czs, candle("yellow", 4, True))
    put(cxs - 2, y0 + 2, czs, candle("light_blue", 4, True))

    cubes = [(-4, 1, "pink"), (-4, 3, "white"), (-4, 5, "magenta"),
             (3, 1, "pink"), (3, 3, "white"), (3, 5, "magenta"),
             (-2, 6, "magenta"), (0, 8, "yellow"), (2, 6, "magenta")]
    for (u, v, col) in cubes:
        for du in (0, 1):
            for dv in (0, 1):
                for dw in (0, 1):
                    put(cx_ + u + du, y0 + v + dv, cz_ + 9 + dw, "minecraft:%s_concrete" % col)
    for u in (-4, 3):
        for du in (0, 1):
            for dw in (0, 1):
                put(cx_ + u + du, y0, cz_ + 9 + dw, "minecraft:cherry_planks")
    put(cx_, y0 + 10, cz_ + 9, GLOW)
    put(cx_, y0 + 10, cz_ + 10, GLOW)
    put(cx_, y0 + 11, cz_ + 9, END_ROD_UP)

    for (gx, gz, col) in ((-8, 6, "pink"), (-7, 7, "lime"), (-8, 7, "light_blue")):
        put(cx_ + gx, y0 + 1, cz_ + gz, "minecraft:%s_shulker_box" % col)

    for w in (-2, -1, 0):
        put(cx_ - 8, y0 + 1, cz_ + w, fence("cherry_fence"))
        put(cx_ - 8, y0 + 2, cz_ + w, "minecraft:cherry_pressure_plate[powered=false]")
    for w in (-2, -1, 0):
        put(cx_ - 8, y0 + 3, cz_ + w, END_ROD_UP)

    MARKERS.append(("Pinata party", cx_, py, cz_, "pergola centre; piñata at %d %d %d" % (cx_, py, cz_)))


# ---------------------------------------------------------------- bank / auction
def bank_hall(cx_, cz_, y0, facing, title, sign_lines, prop_block):
    for dx in range(-8, 9):
        for dz in range(-7, 8):
            put(cx_ + dx, y0, cz_ + dz, "minecraft:stone_bricks")
    building_rect(cx_, cz_, y0 + 1, 6, 5, 7, door_side="s")
    roof_rect(cx_, cz_, y0 + 8, 9, 8, "dark_prismarine_stairs", "dark_prismarine_slab", "dark_prismarine", upturn=True, rise=4)
    for dx in range(-6, 7):
        put(cx_ + dx, y0 + 12, cz_, "minecraft:dark_prismarine")
    for dx in (-7, 7):
        put(cx_ + dx, y0 + 13, cz_, "minecraft:gold_block")
    for dx in range(-3, 4):
        put(cx_ + dx, y0 + 1, cz_ + 6, "minecraft:air")
        put(cx_ + dx, y0, cz_ + 6, "minecraft:stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]")
    put(cx_, y0 + 2, cz_ + 6, "minecraft:air")
    put(cx_, y0 + 3, cz_ + 6, "minecraft:air")
    for dx in range(-3, 4):
        if dx == 1:
            continue
        put(cx_ + dx, y0 + 2, cz_ - 1, "minecraft:dark_oak_slab[type=bottom,waterlogged=false]")
        put(cx_ + dx, y0 + 3, cz_ - 1, "minecraft:dark_oak_slab[type=bottom,waterlogged=false]")
    put(cx_ - 3, y0 + 3, cz_ - 1, prop_block)
    put(cx_ + 3, y0 + 3, cz_ - 1, "minecraft:chest[facing=south,type=single,waterlogged=false]")
    for dx in (-3, 0, 3):
        put(cx_ + dx, y0 + 7, cz_, lantern(True))
    put(cx_, y0 + 5, cz_ + 6, sign_state("cherry", "south"))
    register_sign(cx_, y0 + 5, cz_ + 6, sign_lines, color="gold", glowing=True)
    put(cx_ - 6, y0 + 5, cz_ + 5, wall_banner("yellow", "south"))
    put(cx_ + 6, y0 + 5, cz_ + 5, wall_banner("yellow", "south"))
    npc_booth(cx_ - 7, cz_ + 7, y0, "n", "yellow", prop=prop_block, label=title,
              lines=[title, "", "", ""])
    MARKERS.append((title, cx_, y0 + 1, cz_, "hall"))


def leaderboards(cx_, cz_, y0, facing):
    fwd = FACE_NAME[facing]
    for u in range(-5, 6):
        for v in range(1, 6):
            b = "minecraft:polished_blackstone_bricks" if (abs(u) == 5 or v == 5 or v == 1) else "minecraft:black_concrete"
            lput(cx_, y0, cz_, facing, u, v, 0, b)
        lput(cx_, y0, cz_, facing, u, 6, 0, slab("dark_prismarine", "bottom"))
    for u in (-3, 0, 3):
        lput(cx_, y0, cz_, facing, u, 7, 0, END_ROD_UP)
    for u in (-5, 5):
        lput(cx_, y0, cz_, facing, u, 6, 0, "minecraft:dark_prismarine")
    lput(cx_, y0, cz_, facing, -6, 5, 1, wall_banner("yellow", fwd))
    lput(cx_, y0, cz_, facing, 6, 5, 1, wall_banner("yellow", fwd))
    sx, sz = lxy(cx_, cz_, facing, 0, 1)
    put(sx, y0 + 5, sz, sign_state("cherry", fwd))
    register_sign(sx, y0 + 5, sz, ["TOP BALANCE", "TOP VOTES", "TOP PLAYTIME", ""], color="gold", glowing=True)


# ---------------------------------------------------------------- spawn monument
def spawn_monument(cx_, cz_, y0):
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            if abs(dx) == 4 or abs(dz) == 4:
                b = "minecraft:smooth_quartz"
            else:
                b = "minecraft:chiseled_quartz_block" if (dx + dz) % 2 == 0 else "minecraft:quartz_block"
            put(cx_ + dx, y0, cz_ + dz, b)
            put(cx_ + dx, y0 + 1, cz_ + dz, "minecraft:air")
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            b = "minecraft:smooth_quartz" if abs(dx) != 2 and abs(dz) != 2 else "minecraft:quartz_bricks"
            put(cx_ + dx, y0 + 1, cz_ + dz, b)
    for y in range(0, 22):
        t = y / 21.0
        r = 2.6 * (1.0 - t) ** 0.75 + 0.45
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d = math.hypot(dx, dz)
                if d > r + (hash2(cx_ + dx, cz_ + dz, 700 + y) - 0.5) * 0.95:
                    continue
                h = hash3(cx_ + dx, y0 + 2 + y, cz_ + dz, 71)
                if h < 0.5:
                    b = "minecraft:calcite"
                elif h < 0.74:
                    b = "minecraft:diorite"
                elif h < 0.88:
                    b = "minecraft:smooth_quartz"
                else:
                    b = "minecraft:white_terracotta"
                put(cx_ + dx, y0 + 2 + y, cz_ + dz, b)
    put(cx_, y0 + 24, cz_, "minecraft:quartz_pillar[axis=y]")
    put(cx_, y0 + 25, cz_, END_ROD_UP)
    put(cx_, y0 + 26, cz_, "minecraft:gold_block")
    for dx in (-4, 4):
        for dz in (-4, 4):
            for v in range(1, 4):
                put(cx_ + dx, y0 + v, cz_ + dz, log("stripped_cherry_log"))
            put(cx_ + dx, y0 + 4, cz_ + dz, "minecraft:polished_blackstone")
            put(cx_ + dx, y0 + 5, cz_ + dz, lantern(False))
            put(cx_ + dx, y0 + 6, cz_ + dz, "minecraft:polished_blackstone_slab[type=bottom,waterlogged=false]")
    for dx, dz in ((-3, 2), (3, -2), (2, 3), (-2, -3)):
        put(cx_ + dx, y0 + 1, cz_ + dz, petals(3, "north"))
    MARKERS.append(("Spawn point", cx_, y0 + 1, cz_ + 6, "set world spawn on the plaza just south of the dais"))
