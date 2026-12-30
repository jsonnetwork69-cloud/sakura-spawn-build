"""Top-down preview renderer (PNG, standard library only)."""
import struct
import zlib

from world import GRID, H, L, STATES, STRIDE_Y, W

COLOURS = {
    "grass_block": (104, 158, 74),
    "moss_block": (90, 130, 60),
    "dirt": (134, 96, 67),
    "coarse_dirt": (119, 85, 59),
    "dirt_path": (150, 117, 75),
    "stone": (128, 128, 128),
    "andesite": (136, 136, 136),
    "cobblestone": (115, 115, 115),
    "tuff": (108, 110, 102),
    "gravel": (136, 130, 127),
    "deepslate": (74, 74, 78),
    "cobbled_deepslate": (72, 72, 76),
    "calcite": (224, 224, 220),
    "diorite": (200, 200, 200),
    "water": (60, 120, 220),
    "lava": (240, 120, 20),
    "cherry_planks": (226, 168, 180),
    "cherry_log": (60, 40, 44),
    "stripped_cherry_log": (240, 200, 190),
    "cherry_leaves": (240, 160, 190),
    "pink_petals": (245, 180, 205),
    "pink_wool": (238, 150, 175),
    "white_wool": (235, 235, 235),
    "magenta_wool": (190, 70, 190),
    "yellow_wool": (245, 220, 70),
    "lime_wool": (110, 210, 60),
    "black_wool": (25, 25, 30),
    "white_concrete": (238, 240, 242),
    "red_concrete": (150, 35, 35),
    "smooth_quartz": (235, 230, 225),
    "quartz_block": (235, 230, 222),
    "chiseled_quartz_block": (225, 220, 210),
    "stone_bricks": (130, 130, 130),
    "mossy_stone_bricks": (110, 125, 105),
    "cracked_stone_bricks": (120, 120, 120),
    "chiseled_stone_bricks": (135, 135, 135),
    "polished_andesite": (150, 150, 150),
    "polished_deepslate": (66, 66, 70),
    "polished_blackstone": (48, 44, 52),
    "polished_blackstone_bricks": (44, 40, 48),
    "black_concrete": (20, 20, 25),
    "dark_prismarine": (40, 90, 80),
    "prismarine_bricks": (110, 160, 160),
    "oxidized_cut_copper": (80, 150, 130),
    "dark_oak_planks": (60, 42, 24),
    "dark_oak_log": (46, 32, 18),
    "stripped_dark_oak_log": (80, 60, 40),
    "spruce_planks": (115, 85, 50),
    "sea_lantern": (190, 230, 230),
    "glowstone": (250, 220, 130),
    "shroomlight": (240, 160, 70),
    "pearlescent_froglight": (230, 210, 240),
    "lantern": (250, 200, 100),
    "end_rod": (240, 240, 230),
    "chiseled_stone": (130, 130, 130),
    "amethyst_block": (150, 100, 200),
    "crying_obsidian": (60, 20, 110),
    "lodestone": (140, 140, 150),
    "gold_block": (250, 220, 70),
    "iron_block": (220, 220, 220),
    "barrel": (140, 110, 70),
    "chest": (170, 130, 60),
    "leaf": (240, 170, 195),
}


def _colour_of(state):
    base = state.split("[")[0].replace("minecraft:", "")
    if base in COLOURS:
        return COLOURS[base]
    for key, val in COLOURS.items():
        if key in base:
            return val
    if "leaves" in base:
        return COLOURS["cherry_leaves"]
    if "glass" in base:
        return (180, 210, 240)
    if "planks" in base or "wood" in base:
        return (190, 150, 120)
    if "terracotta" in base:
        return (180, 110, 90)
    if "concrete" in base:
        return (200, 200, 200)
    if "wool" in base:
        return (220, 190, 200)
    if "stairs" in base or "slab" in base:
        return (160, 160, 160)
    return (150, 150, 150)


def _chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def render(path, y_min=None, y_max=None):
    """Render the topmost block of every column with a simple height shade."""
    top = [[-1] * L for _ in range(W)]
    colour = [[(0, 0, 0)] * L for _ in range(W)]
    lowest = 10 ** 6
    highest = -1
    for x in range(W):
        for z in range(L):
            for y in range(H - 1, -1, -1):
                v = GRID[y * STRIDE_Y + z * W + x]
                if v != 0:
                    top[x][z] = y
                    colour[x][z] = _colour_of(STATES[v])
                    if y < lowest:
                        lowest = y
                    if y > highest:
                        highest = y
                    break

    if y_min is None:
        y_min = lowest
    if y_max is None:
        y_max = highest
    span = max(1, y_max - y_min)

    rows = []
    for z in range(L):
        row = bytearray()
        for x in range(W):
            y = top[x][z]
            if y < 0:
                row += bytes((16, 18, 32))
                continue
            r, g, b = colour[x][z]
            shade = 0.62 + 0.55 * ((y - y_min) / float(span))
            # sun from the north-west using the local height gradient
            yn = top[x][max(0, z - 1)]
            yw = top[max(0, x - 1)][z]
            delta = ((y - (yn if yn >= 0 else y)) + (y - (yw if yw >= 0 else y))) * 0.06
            shade = max(0.35, min(1.35, shade + delta))
            row += bytes(
                (
                    max(0, min(255, int(r * shade))),
                    max(0, min(255, int(g * shade))),
                    max(0, min(255, int(b * shade))),
                )
            )
        rows.append(row)

    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", W, L, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(raw, 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return lowest, highest
