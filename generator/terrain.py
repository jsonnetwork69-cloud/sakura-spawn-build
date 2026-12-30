"""Island shape, terrain layers, terraces, paving and paths."""
import math

from world import (
    CX,
    CZ,
    GRID,
    H,
    L,
    STRIDE_Y,
    W,
    fill_box,
    geti,
    hash2,
    hash3,
    put,
    puti,
    sid,
    slab,
    stairs,
)

# ---------------------------------------------------------------- levels
LEVEL_PLAZA = 70
LEVEL_T1 = 64
LEVEL_T2 = 59
LEVEL_T3 = 55
LEVEL_RIM = 51

R_PLAZA = 34.0
R_T1 = 58.0
R_T2 = 82.0
R_T3 = 104.0

TERRACES = (
    (R_PLAZA, LEVEL_PLAZA, LEVEL_T1),
    (R_T1, LEVEL_T1, LEVEL_T2),
    (R_T2, LEVEL_T2, LEVEL_T3),
    (R_T3, LEVEL_T3, LEVEL_RIM),
)


def island_radius(theta):
    return (
        114.0
        + 7.0 * math.sin(3.0 * theta + 0.7)
        + 4.0 * math.sin(5.0 * theta + 2.1)
        + 2.5 * math.sin(7.0 * theta + 0.3)
    )


def warp(theta, r):
    return r + 2.4 * math.sin(5.0 * theta + 0.3) + 1.4 * math.sin(9.0 * theta + 1.1)


def ground_level_xy(x, z):
    dx = x - CX
    dz = z - CZ
    r = math.hypot(dx, dz)
    th = math.atan2(dz, dx)
    rr = warp(th, r)
    if rr <= R_PLAZA:
        return LEVEL_PLAZA
    if rr <= R_T1:
        return LEVEL_T1
    if rr <= R_T2:
        return LEVEL_T2
    if rr <= R_T3:
        return LEVEL_T3
    return LEVEL_RIM


# ---------------------------------------------------------------- cached block ids
AIR = 0
GRASS = sid("minecraft:grass_block[snowy=false]")
MOSS = sid("minecraft:moss_block")
DIRT = sid("minecraft:dirt")
COARSE = sid("minecraft:coarse_dirt")
PATH = sid("minecraft:dirt_path")
STONE = sid("minecraft:stone")
ANDESITE = sid("minecraft:andesite")
COBBLE = sid("minecraft:cobblestone")
TUFF = sid("minecraft:tuff")
GRAVEL = sid("minecraft:gravel")
DEEPSLATE = sid("minecraft:deepslate[axis=y]")
CDEEPSLATE = sid("minecraft:cobbled_deepslate")
STONEBRICK = sid("minecraft:stone_bricks")
MOSSY_BRICK = sid("minecraft:mossy_stone_bricks")
CRACKED_BRICK = sid("minecraft:cracked_stone_bricks")
CHISELED_BRICK = sid("minecraft:chiseled_stone_bricks")
POLISHED_ANDESITE = sid("minecraft:polished_andesite")
CALCITE = sid("minecraft:calcite")
DIORITE = sid("minecraft:diorite")
SAND = sid("minecraft:sand")
CLAY = sid("minecraft:clay")

GROUND_LIKE = (GRASS, MOSS, DIRT, COARSE, PATH, GRAVEL)


def rock_bottom(x, z, r, radius, top):
    t = min(1.0, r / max(radius, 1.0))
    depth = ((1.0 - t ** 1.8) ** 0.6) * 58.0
    n = (hash2(x // 4, z // 4, 3) - 0.5) * 6.0
    b = int(round(top - 3 - depth + n))
    return max(2, b)


def rock_id(x, y, z, depth):
    h = hash3(x, y + (y // 3) * 7, z, 11)
    if depth <= 12:
        if h < 0.44:
            return STONE
        if h < 0.68:
            return ANDESITE
        if h < 0.86:
            return COBBLE
        if h < 0.96:
            return TUFF
        return GRAVEL
    if h < 0.40:
        return DEEPSLATE
    if h < 0.60:
        return CDEEPSLATE
    if h < 0.80:
        return TUFF
    if h < 0.93:
        return STONE
    return ANDESITE


def surface_id(x, y, z):
    h = hash3(x, y, z, 31)
    if h < 0.58:
        return GRASS
    if h < 0.86:
        return MOSS
    if h < 0.94:
        return COARSE
    return DIRT


def build_terrain():
    for x in range(W):
        for z in range(L):
            dx = x - CX
            dz = z - CZ
            r = math.hypot(dx, dz)
            if r > 132:
                continue
            th = math.atan2(dz, dx)
            radius = island_radius(th)
            if r > radius:
                continue
            top = ground_level_xy(x, z)
            edge = radius - r
            if edge < 7:
                top -= int((7 - edge) * 1.15)
            bot = rock_bottom(x, z, r, radius, top)
            if bot >= top:
                bot = top - 2
            base = z * W + x
            for y in range(bot, top + 1):
                depth = top - y
                if depth == 0:
                    b = surface_id(x, y, z)
                elif depth <= 3:
                    h = hash3(x, y, z, 3)
                    b = DIRT if h > 0.28 else MOSS
                else:
                    b = rock_id(x, y, z, depth)
                GRID[y * STRIDE_Y + base] = b


def build_terrace_edges():
    pal = [STONEBRICK, STONEBRICK, STONEBRICK, MOSSY_BRICK, MOSSY_BRICK, CRACKED_BRICK, ANDESITE]
    for x in range(W):
        for z in range(L):
            dx = x - CX
            dz = z - CZ
            r = math.hypot(dx, dz)
            if r > 132:
                continue
            th = math.atan2(dz, dx)
            if r > island_radius(th):
                continue
            rr = warp(th, r)
            for rb, yhi, ylo in TERRACES:
                if rb - 1.1 <= rr <= rb + 2.0:
                    idx_ = hash3(x, yhi, z, 21)
                    b = pal[int(idx_ * (len(pal) - 1) + 0.5)]
                    base = z * W + x
                    for y in range(ylo + 1, yhi + 1):
                        GRID[y * STRIDE_Y + base] = b
                    break


def pave_plaza():
    plaza = [STONEBRICK, STONEBRICK, STONEBRICK, STONEBRICK, CRACKED_BRICK, MOSSY_BRICK, ANDESITE]
    for x in range(W):
        for z in range(L):
            dx = x - CX
            dz = z - CZ
            r = math.hypot(dx, dz)
            if r > 46:
                continue
            th = math.atan2(dz, dx)
            rr = warp(th, r)
            if rr > R_PLAZA - 0.2:
                continue
            y = LEVEL_PLAZA
            base = z * W + x
            h = hash3(x, y, z, 41)
            b = plaza[int(h * (len(plaza) - 1) + 0.5)]
            # concentric inlay rings
            for ring, blk in ((9.0, CHISELED_BRICK), (18.0, POLISHED_ANDESITE), (27.0, MOSSY_BRICK)):
                if abs(r - ring) < 0.7:
                    b = blk
            # 12 radial spokes
            if r > 9.0 and r < 33.5:
                ang = (th % (math.pi / 6.0))
                ang = min(ang, math.pi / 6.0 - ang)
                if ang * r < 0.55:
                    b = POLISHED_ANDESITE if h > 0.35 else CHISELED_BRICK
            GRID[y * STRIDE_Y + base] = b
            if GRID[(y + 1) * STRIDE_Y + base] != 0:
                GRID[(y + 1) * STRIDE_Y + base] = 0


def _ray_cells(theta, halfw, r0, r1):
    ux, uz = math.cos(theta), math.sin(theta)
    rmax = int(r1) + 3
    for dx in range(-rmax, rmax + 1):
        x = CX + dx
        if not (0 <= x < W):
            continue
        for dz in range(-rmax, rmax + 1):
            z = CZ + dz
            if not (0 <= z < L):
                continue
            t = dx * ux + dz * uz
            if t < r0 or t > r1:
                continue
            perp = abs(-dx * uz + dz * ux)
            if perp > halfw:
                continue
            yield x, z


def paint_ray(theta_deg, halfw, r0, r1):
    th = math.radians(theta_deg)
    ux, uz = math.cos(th), math.sin(th)
    for x, z in _ray_cells(th, halfw, r0, r1):
        dx, dz = x - CX, z - CZ
        r = math.hypot(dx, dz)
        ang = math.atan2(dz, dx)
        if r > island_radius(ang) - 2:
            continue
        y = ground_level_xy(x, z)
        base = z * W + x
        cur = GRID[y * STRIDE_Y + base]
        if cur not in GROUND_LIKE and cur != STONEBRICK:
            continue
        h = hash3(x, y, z, 77)
        perp = abs(-dx * uz + dz * ux)
        if perp > halfw - 0.7:
            b = CHISELED_BRICK if h > 0.6 else STONEBRICK
        elif h < 0.55:
            b = STONEBRICK
        elif h < 0.74:
            b = CRACKED_BRICK
        elif h < 0.86:
            b = ANDESITE
        elif h < 0.94:
            b = GRAVEL
        else:
            b = MOSSY_BRICK
        GRID[y * STRIDE_Y + base] = b
        if GRID[(y + 1) * STRIDE_Y + base] != 0:
            GRID[(y + 1) * STRIDE_Y + base] = 0
        if GRID[(y + 2) * STRIDE_Y + base] != 0:
            GRID[(y + 2) * STRIDE_Y + base] = 0


def find_boundary(th, rb):
    ux, uz = math.cos(th), math.sin(th)
    prev = None
    for i in range(-40, 41):
        rr = rb + i * 0.5
        x = int(round(CX + ux * rr))
        z = int(round(CZ + uz * rr))
        g = ground_level_xy(x, z)
        if prev is not None and g < prev:
            return rr
        prev = g
    return rb


FACE_INWARD = {0: "west", 90: "north", 180: "east", 270: "south"}
FACE_OUTWARD = {0: "east", 90: "south", 180: "west", 270: "north"}


def inward_face(theta_deg):
    th = math.radians(theta_deg)
    ux, uz = math.cos(th), math.sin(th)
    if abs(ux) >= abs(uz):
        return "west" if ux > 0 else "east"
    return "north" if uz > 0 else "south"


def build_radial_stairs(theta_deg, rb, halfw):
    th = math.radians(theta_deg)
    ux, uz = math.cos(th), math.sin(th)
    rb_real = find_boundary(th, rb)
    xin = int(round(CX + ux * (rb_real - 5)))
    zin = int(round(CZ + uz * (rb_real - 5)))
    xout = int(round(CX + ux * (rb_real + 5)))
    zout = int(round(CZ + uz * (rb_real + 5)))
    g_in = ground_level_xy(xin, zin)
    g_out = ground_level_xy(xout, zout)
    n = g_in - g_out
    if n <= 0:
        return
    facing = inward_face(theta_deg)
    r_start = rb_real - n * 0.5
    for k in range(n - 1):
        rr = r_start + k + 0.5
        yy = g_in - 1 - k
        for x, z in _ray_cells(th, halfw, rr - 0.6, rr + 0.6):
            base = z * W + x
            for fy in range(g_out, yy + 1):
                GRID[fy * STRIDE_Y + base] = STONEBRICK
            GRID[yy * STRIDE_Y + base] = sid(stairs("stone_brick_stairs", facing))
            if GRID[(yy + 1) * STRIDE_Y + base] != 0:
                GRID[(yy + 1) * STRIDE_Y + base] = 0
            if GRID[(yy + 2) * STRIDE_Y + base] != 0:
                GRID[(yy + 2) * STRIDE_Y + base] = 0
    # landing clearance
    for x, z in _ray_cells(th, halfw, rb_real + n * 0.5, rb_real + n * 0.5 + 2.5):
        for fy in range(g_out + 1, g_out + 4):
            puti(x, fy, z, 0)


def build_all_paths():
    # main spokes: east / west / south down the terraces
    for deg, halfw in ((0, 2.6), (180, 2.6), (90, 3.0)):
        th = math.radians(deg)
        paint_ray(deg, halfw, 8.0, 112.0)
        for rb, yhi, ylo in TERRACES:
            build_radial_stairs(deg, rb, halfw)
    # diagonal garden paths on the lower terraces
    for deg, halfw in ((45, 1.7), (135, 1.7), (225, 1.7), (315, 1.7)):
        paint_ray(deg, halfw, 40.0, 108.0)
    # short connectors between terraces on the diagonals
    for deg in (45, 135, 225, 315):
        for rb, yhi, ylo in TERRACES[1:]:
            build_radial_stairs(deg, rb, 1.7)


def build_flowers_and_tufts():
    """Small ground dressing across the terraces."""
    for x in range(W):
        for z in range(L):
            dx = x - CX
            dz = z - CZ
            r = math.hypot(dx, dz)
            if r < 36 or r > 126:
                continue
            th = math.atan2(dz, dx)
            if r > island_radius(th) - 3:
                continue
            y = ground_level_xy(x, z)
            base = z * W + x
            cur = GRID[y * STRIDE_Y + base]
            if cur not in (GRASS, MOSS):
                continue
            if GRID[(y + 1) * STRIDE_Y + base] != 0:
                continue
            h = hash3(x, y, z, 91)
            if h < 0.035:
                put(x, y + 1, z, "minecraft:short_grass")
            elif h < 0.055:
                put(x, y + 1, z, "minecraft:oxeye_daisy")
            elif h < 0.070:
                put(x, y + 1, z, "minecraft:cornflower")
            elif h < 0.082:
                put(x, y + 1, z, "minecraft:pink_tulip")
            elif h < 0.092:
                put(x, y + 1, z, "minecraft:allium")
            elif h < 0.100:
                put(x, y + 1, z, "minecraft:fern")
