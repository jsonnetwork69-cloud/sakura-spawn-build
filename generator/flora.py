"""Flora, torii, lanterns, planters and natural features."""
import math
import random

from terrain import (
    COARSE,
    DIRT,
    GRASS,
    GROUND_LIKE,
    LEVEL_PLAZA,
    MOSS,
    PATH,
    ground_level_xy,
)
from world import (
    CZ,
    CX,
    GRID,
    H,
    L,
    STRIDE_Y,
    W,
    fence,
    hash2,
    hash3,
    lantern,
    leaves,
    log,
    petals,
    put,
    puti,
    sid,
    slab,
    stairs,
)

LEAF_I = sid(leaves())
CHERRY_LEAF_I = sid("minecraft:cherry_leaves[persistent=true]")

FACE_NAME = {"n": "north", "s": "south", "e": "east", "w": "west"}
DIRMAP = {
    "n": {"fwd": "north", "back": "south", "right": "east", "left": "west"},
    "s": {"fwd": "south", "back": "north", "right": "west", "left": "east"},
    "e": {"fwd": "east", "back": "west", "right": "south", "left": "north"},
    "w": {"fwd": "west", "back": "east", "right": "north", "left": "south"},
}


def lxy(x0, z0, facing, u, w):
    if facing == "n":
        return x0 + u, z0 - w
    if facing == "s":
        return x0 - u, z0 + w
    if facing == "e":
        return x0 + w, z0 + u
    return x0 - w, z0 - u


def lput(x0, y0, z0, facing, u, v, w, state):
    x, z = lxy(x0, z0, facing, u, w)
    put(x, y0 + v, z, state)


def lget(x0, y0, z0, facing, u, v, w):
    x, z = lxy(x0, z0, facing, u, w)
    return GRID[(y0 + v) * STRIDE_Y + z * W + x] if (0 <= x < W and 0 <= z < L) else 0


# ---------------------------------------------------------------- trees
def _leaf_lobe(cx_, cy_, cz_, rx, ry, rz, seed):
    x_lo = int(math.floor(cx_ - rx))
    x_hi = int(math.ceil(cx_ + rx))
    y_lo = int(math.floor(cy_ - ry))
    y_hi = int(math.ceil(cy_ + ry))
    z_lo = int(math.floor(cz_ - rz))
    z_hi = int(math.ceil(cz_ + rz))
    for x in range(x_lo, x_hi + 1):
        if not (0 <= x < W):
            continue
        for z in range(z_lo, z_hi + 1):
            if not (0 <= z < L):
                continue
            for y in range(y_lo, y_hi + 1):
                if not (0 <= y < H):
                    continue
                dx = (x - cx_) / rx
                dy = (y - cy_) / ry
                dz = (z - cz_) / rz
                d = dx * dx + dy * dy + dz * dz
                if d > 1.0:
                    continue
                h = hash3(x, y, z, seed)
                if d > 0.58 and h < 0.13:
                    continue
                if d < 0.40 and h < 0.42:
                    continue
                i = y * STRIDE_Y + z * W + x
                if GRID[i] == 0:
                    GRID[i] = LEAF_I
    # hanging wisps under the canopy
    for x in range(x_lo, x_hi + 1):
        if not (0 <= x < W):
            continue
        for z in range(z_lo, z_hi + 1):
            if not (0 <= z < L):
                continue
            nx = (x - cx_) / rx
            nz = (z - cz_) / rz
            rem = 1.0 - nx * nx - nz * nz
            if rem <= 0.05:
                continue
            ymin = int(round(cy_ - ry * math.sqrt(rem)))
            if hash3(x, ymin, z, seed + 3) > 0.24:
                continue
            length = 1 + int(hash3(x, ymin, z, seed + 9) * 3)
            for k in range(1, length + 1):
                yy = ymin - k
                if yy < 0:
                    break
                i = yy * STRIDE_Y + z * W + x
                if GRID[i] == 0:
                    GRID[i] = LEAF_I
                else:
                    break


def sakura_tree(x0, z0, scale, seed):
    gy = ground_level_xy(x0, z0)
    rng = random.Random(seed)
    if scale == "hero":
        trunk_r = 1
        trunk_h = rng.randint(10, 13)
        n_limbs = rng.randint(4, 6)
        limb_min, limb_max = 6.0, 9.0
        lobe_min, lobe_max = 4.4, 6.0
        petal_r = 11
    elif scale == "med":
        trunk_r = 0
        trunk_h = rng.randint(6, 8)
        n_limbs = rng.randint(2, 3)
        limb_min, limb_max = 3.0, 4.6
        lobe_min, lobe_max = 2.8, 3.9
        petal_r = 6
    else:
        trunk_r = 0
        trunk_h = rng.randint(3, 4)
        n_limbs = 1
        limb_min, limb_max = 2.0, 3.0
        lobe_min, lobe_max = 2.0, 2.7
        petal_r = 3

    bark = log("cherry_log")
    pale = log("stripped_cherry_log")
    tx = x0 + (0.5 if trunk_r == 1 else 0.0)
    tz = z0 + (0.5 if trunk_r == 1 else 0.0)

    for k in range(trunk_h):
        y = gy + 1 + k
        state = bark if k < 2 else pale
        if trunk_r == 1:
            for dx in (0, 1):
                for dz in (0, 1):
                    put(x0 + dx, y, z0 + dz, state)
        else:
            put(x0, y, z0, state)

    if trunk_r == 1:
        for dx, dz in ((-1, 0), (0, -1), (2, 1), (1, 2), (-1, 1), (0, 2), (2, 0), (1, -1)):
            if hash3(x0 + dx, gy, z0 + dz, seed) > 0.35:
                put(x0 + dx, gy + 1, z0 + dz, bark)

    top_y = gy + trunk_h
    centres = [(tx, top_y + 1.5, tz)]
    base_angle = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(n_limbs):
        a = base_angle + i * (2.0 * math.pi / max(n_limbs, 1)) + rng.uniform(-0.4, 0.4)
        length = rng.uniform(limb_min, limb_max)
        rise = rng.uniform(0.55, 0.95)
        ux, uz = math.cos(a), math.sin(a)
        steps = int(round(length))
        px, py, pz = tx, top_y, tz
        for s in range(1, steps + 1):
            px = tx + ux * s
            pz = tz + uz * s
            py = top_y + s * rise
            put(int(round(px)), int(round(py)), int(round(pz)), pale)
            if scale == "hero" and s < steps * 0.5:
                put(int(round(px)), int(round(py)) + 1, int(round(pz)), pale)
        centres.append((px, py + 1.0, pz))
        if scale == "hero" and steps > 5:
            centres.append((tx + ux * steps * 0.55, top_y + steps * 0.55 * rise + 1.5, tz + uz * steps * 0.55))

    for k, (lx, ly, lz) in enumerate(centres):
        rr = rng.uniform(lobe_min, lobe_max)
        _leaf_lobe(lx, ly, lz, rr, rr * 0.72, rr, seed + 31 * k + 7)

    if petal_r >= 3:
        for dx in range(-petal_r, petal_r + 1):
            for dz in range(-petal_r, petal_r + 1):
                if dx * dx + dz * dz > petal_r * petal_r:
                    continue
                x = int(tx) + dx
                z = int(tz) + dz
                if not (0 <= x < W and 0 <= z < L):
                    continue
                gy2 = ground_level_xy(x, z)
                base = z * W + x
                cur = GRID[gy2 * STRIDE_Y + base]
                if cur not in GROUND_LIKE:
                    continue
                if GRID[(gy2 + 1) * STRIDE_Y + base] != 0:
                    continue
                h = hash3(x, gy2, z, seed + 17)
                if h < 0.5:
                    amt = 1 if h < 0.16 else 2 if h < 0.3 else 3 if h < 0.42 else 4
                    fac = ("north", "east", "south", "west")[int(h * 97) % 4]
                    put(x, gy2 + 1, z, petals(amt, fac))


# ---------------------------------------------------------------- torii
def torii(cx_, cz_, y0, facing, hero=False, style="red"):
    pillar_mat = "red_concrete" if style == "red" else "stripped_cherry_log"
    beam_mat = "red_concrete" if style == "red" else "cherry_planks"
    cap_mat = "polished_blackstone" if style == "red" else "cherry_slab"
    if hero:
        half = 5
        ph = 11
        for u in (-5, -4, 4, 5):
            for w in (-1, 0, 1):
                lput(cx_, cz_ - 0, y0, facing, u, 0, 0, "minecraft:stone_bricks")
            for w in (-1, 0, 1):
                lput(cx_, cz_, y0, facing, u, 1, 0, "minecraft:stone_bricks")
            for v in range(2, ph + 1):
                lput(cx_, cz_, y0, facing, u, v, 0, pillar_mat)
        for u in range(-7, 8):
            lput(cx_, cz_, y0, facing, u, 8, 0, beam_mat if abs(u) < 7 else cap_mat)
        for u in range(-8, 9):
            lput(cx_, cz_, y0, facing, u, 10, 0, beam_mat if abs(u) < 8 else cap_mat)
        for u in range(-9, 10):
            lput(cx_, cz_, y0, facing, u, 11, 0, cap_mat)
        lput(cx_, cz_, y0, facing, -10, 12, 0, slab("polished_blackstone", "top"))
        lput(cx_, cz_, y0, facing, 10, 12, 0, slab("polished_blackstone", "top"))
        lput(cx_, cz_, y0, facing, -9, 12, 0, stairs("polished_blackstone", FACE_NAME[facing]))
        lput(cx_, cz_, y0, facing, 9, 12, 0, stairs("polished_blackstone", FACE_NAME[facing]))
        lput(cx_, cz_, y0, facing, 0, 9, 0, "minecraft:chiseled_quartz_block")
        lput(cx_, cz_, y0, facing, 0, 9, 1, "minecraft:chiseled_quartz_block")
        lput(cx_, cz_, y0, facing, -6, 7, 0, lantern(True))
        lput(cx_, cz_, y0, facing, 6, 7, 0, lantern(True))
        lput(cx_, cz_, y0, facing, -6, 7, -1, lantern(True))
        lput(cx_, cz_, y0, facing, 6, 7, -1, lantern(True))
        for u in (-2, 2):
            lput(cx_, cz_, y0, facing, u, 4, 0, "minecraft:shroomlight")
    else:
        ph = 5
        for u in (-2, 2):
            lput(cx_, cz_, y0, facing, u, 0, 0, "minecraft:stone_bricks")
            for v in range(1, ph + 1):
                lput(cx_, cz_, y0, facing, u, v, 0, pillar_mat)
        for u in range(-3, 4):
            lput(cx_, cz_, y0, facing, u, 4, 0, beam_mat if abs(u) < 3 else cap_mat)
        for u in range(-4, 5):
            lput(cx_, cz_, y0, facing, u, 6, 0, cap_mat)
        for u in (-4, 4):
            lput(cx_, cz_, y0, facing, u, 7, 0, slab("polished_blackstone", "top"))
        lput(cx_, cz_, y0, facing, 0, 5, 0, "minecraft:chiseled_quartz_block")
        lput(cx_, cz_, y0, facing, 0, 4, 0, "minecraft:shroomlight")


# ---------------------------------------------------------------- props
def lantern_post(x, z, y0=None, post_mat="stone_brick_wall"):
    if y0 is None:
        y0 = ground_level_xy(x, z)
    for k in range(1, 4):
        put(x, y0 + k, z, "minecraft:" + post_mat)
    put(x, y0 + 4, z, "minecraft:stone_brick_slab[type=bottom,waterlogged=false]")
    put(x, y0 + 5, z, lantern(False))


def planter(x, z, y0, facing="n", flowers=True):
    if flowers:
        lput(x, y0, z, facing, 0, 1, 0, "minecraft:spruce_trapdoor[facing=%s,half=bottom,open=false,powered=false,waterlogged=false]" % FACE_NAME[facing])
    else:
        lput(x, y0, z, facing, 0, 1, 0, "minecraft:spruce_trapdoor[facing=%s,half=bottom,open=false,powered=false,waterlogged=false]" % FACE_NAME[facing])
    return


def flower_box(x0, z0, y0, facing, width=3):
    for u in range(0, width):
        lput(x0, y0, z0, facing, u, 1, 0, "minecraft:spruce_trapdoor[facing=%s,half=bottom,open=false,powered=false,waterlogged=false]" % FACE_NAME[facing])
        lput(x0, y0, z0, facing, u, 2, 1, "minecraft:spruce_trapdoor[facing=%s,half=top,open=false,powered=false,waterlogged=false]" % FACE_NAME[facing])
        lput(x0, y0, z0, facing, u, 2, 0, "minecraft:dirt")
    for u in range(0, width):
        h = hash3(x0 + u, y0, z0, 55)
        if h < 0.3:
            lput(x0, y0, z0, facing, u, 3, 1, "minecraft:poppy")
        elif h < 0.6:
            lput(x0, y0, z0, facing, u, 3, 1, "minecraft:dandelion")
        elif h < 0.8:
            lput(x0, y0, z0, facing, u, 3, 1, "minecraft:cornflower")
        else:
            lput(x0, y0, z0, facing, u, 3, 1, "minecraft:pink_tulip")


def bench(x0, z0, y0, facing, width=4):
    fwd = FACE_NAME[facing]
    for u in range(width):
        lput(x0, y0, z0, facing, u, 1, 0, slab("stone_brick", "bottom"))
        lput(x0, y0, z0, facing, u, 2, -1, stairs("stone_brick", fwd, "bottom"))


def spires(cx_, cz_, y0, base_r, height, seed):
    """Calcite / quartz rock spires."""
    rng = random.Random(seed)
    for y in range(height + 1):
        t = y / float(height)
        r = base_r * (1.0 - t) ** 0.85 + 0.35
        if y > height - 2:
            r = 0.6
        for dx in range(-int(r) - 1, int(r) + 2):
            for dz in range(-int(r) - 1, int(r) + 2):
                d = math.hypot(dx, dz)
                if d > r + (hash2(cx_ + dx, cz_ + dz, seed + y) - 0.5) * 0.9:
                    continue
                h = hash3(cx_ + dx, y, cz_ + dz, seed)
                if h < 0.5:
                    b = "minecraft:calcite"
                elif h < 0.75:
                    b = "minecraft:diorite"
                elif h < 0.9:
                    b = "minecraft:white_terracotta"
                else:
                    b = "minecraft:smooth_quartz"
                put(cx_ + dx, y0 + y, cz_ + dz, b)


def water_pool(cx_, cz_, r, y_surface, depth=2, rim="stone_brick_slab"):
    """Small lily pond cut into the terrain."""
    for dx in range(-r - 2, r + 3):
        for dz in range(-r - 2, r + 3):
            d = math.hypot(dx, dz)
            if d > r + 1.6:
                continue
            x = cx_ + dx
            z = cz_ + dz
            if d <= r - 0.5:
                for k in range(0, depth + 1):
                    puti(x, y_surface - k, z, 0)
                put(x, y_surface - depth - 1, z, "minecraft:clay" if hash2(x, z, 5) < 0.5 else "minecraft:gravel")
                put(x, y_surface - depth, z, "minecraft:water[level=0]")
                if hash2(x, z, 13) < 0.18:
                    put(x, y_surface, z, "minecraft:lily_pad")
            else:
                put(x, y_surface, z, "minecraft:moss_block" if hash2(x, z, 9) < 0.6 else "minecraft:stone_bricks")
                if hash2(x, z, 19) < 0.25:
                    put(x, y_surface + 1, z, "minecraft:moss_carpet")
