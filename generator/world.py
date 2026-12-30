"""Voxel grid, block-state helpers and Sponge schematic (.schem v2) writer."""
import gzip
import json
import math
import struct
from array import array

# ---------------------------------------------------------------- dimensions
W = 289
H = 112
L = 289
CX = W // 2
CZ = L // 2
STRIDE_Y = W * L
TOTAL = W * H * L

# ---------------------------------------------------------------- palette
STATES = ["minecraft:air"]
STATE_ID = {"minecraft:air": 0}
GRID = array("H", [0]) * TOTAL

FIX_FENCES = []  # (x, y, z, material) resolved once the build is complete
FENCE_MAT = {}
BLOCK_ENTITIES = []  # (x, y, z, nbt payload bytes)
MARKERS = []  # (label, x, y, z, note)


def sid(state):
    i = STATE_ID.get(state)
    if i is None:
        i = len(STATES)
        STATE_ID[state] = i
        STATES.append(state)
        if state.startswith("minecraft:cherry_fence[") or state.startswith("minecraft:iron_bars["):
            FENCE_MAT[i] = state.split("[")[0].replace("minecraft:", "")
    return i


def put(x, y, z, state):
    if 0 <= x < W and 0 <= y < H and 0 <= z < L:
        i = state if isinstance(state, int) else sid(state)
        GRID[x + z * W + y * STRIDE_Y] = i
        mat = FENCE_MAT.get(i)
        if mat is not None:
            FIX_FENCES.append((x, y, z, mat))


def puti(x, y, z, i):
    if 0 <= x < W and 0 <= y < H and 0 <= z < L:
        GRID[x + z * W + y * STRIDE_Y] = i


def geti(x, y, z):
    if 0 <= x < W and 0 <= y < H and 0 <= z < L:
        return GRID[x + z * W + y * STRIDE_Y]
    return 0


def get(x, y, z):
    return STATES[geti(x, y, z)]


def is_air(x, y, z):
    return geti(x, y, z) == 0


def clear(x, y, z):
    puti(x, y, z, 0)


def fill_box(x0, y0, z0, x1, y1, z1, state):
    i = state if isinstance(state, int) else sid(state)
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    za, zb = min(z0, z1), max(z0, z1)
    for y in range(max(0, ya), min(H - 1, yb) + 1):
        for z in range(max(0, za), min(L - 1, zb) + 1):
            base = y * STRIDE_Y + z * W
            for x in range(max(0, xa), min(W - 1, xb) + 1):
                GRID[base + x] = i


def fill_if_air(x, y, z, state):
    if 0 <= x < W and 0 <= y < H and 0 <= z < L:
        i = x + z * W + y * STRIDE_Y
        if GRID[i] == 0:
            GRID[i] = state if isinstance(state, int) else sid(state)


# ---------------------------------------------------------------- noise
def _mix(n):
    n &= 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def hash2(x, z, seed=0):
    n = (int(x) * 374761393 + int(z) * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    return _mix(n) / 4294967295.0


def hash3(x, y, z, seed=0):
    n = (
        int(x) * 374761393
        + int(y) * 668265263
        + int(z) * 2147483647
        + seed * 1442695041
    ) & 0xFFFFFFFF
    return _mix(n) / 4294967295.0


# ---------------------------------------------------------------- block states
def stairs(mat, facing, half="bottom"):
    if not mat.endswith("stairs"):
        mat = mat + "_stairs"
    return "minecraft:%s[facing=%s,half=%s,shape=straight,waterlogged=false]" % (mat, facing, half)


def slab(mat, typ="bottom"):
    if not mat.endswith("slab"):
        mat = mat + "_slab"
    return "minecraft:%s[type=%s,waterlogged=false]" % (mat, typ)


def trapdoor(mat, facing, half="top", opened=False):
    return "minecraft:%s[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]" % (
        mat,
        facing,
        half,
        "true" if opened else "false",
    )


def fence(mat):
    return "minecraft:%s[east=false,north=false,south=false,waterlogged=false,west=false]" % mat


def log(mat, axis="y"):
    return "minecraft:%s[axis=%s]" % (mat, axis)


def leaves(mat="cherry_leaves"):
    return "minecraft:%s[persistent=true]" % mat


def petals(amount, facing="north"):
    return "minecraft:pink_petals[facing=%s,flower_amount=%d]" % (facing, amount)


def lantern(hanging=False):
    return "minecraft:lantern[hanging=%s,waterlogged=false]" % ("true" if hanging else "false")


def wall_banner(color, facing):
    return "minecraft:%s_wall_banner[facing=%s]" % (color, facing)


def sign_state(mat, facing=None, rotation=0):
    if facing is None:
        mat = mat if mat.endswith("_sign") else mat + "_sign"
        return "minecraft:%s[rotation=%d,waterlogged=false]" % (mat, rotation)
    mat = mat if mat.endswith("_wall_sign") else mat + "_wall_sign"
    return "minecraft:%s[facing=%s,waterlogged=false]" % (mat, facing)


def glazed(color, facing="north"):
    return "minecraft:%s_glazed_terracotta[facing=%s]" % (color, facing)


def candle(color, count=1, lit=True):
    return "minecraft:%s_candle[candles=%d,lit=%s,waterlogged=false]" % (
        color,
        count,
        "true" if lit else "false",
    )


# ---------------------------------------------------------------- text / signs
def _text_json(msg):
    return json.dumps({"text": msg}, separators=(",", ":"))


def register_sign(x, y, z, lines, color="black", glowing=False):
    """Attach a 1.20-format sign block entity to a sign block already placed."""
    msgs = [_text_json(l) for l in lines[:4]] + [""] * max(0, 4 - len(lines))

    def text(tag, ms):
        out = b"\x0a" + _nbt_str(tag)
        out += b"\x09" + _nbt_str("messages") + struct.pack(">bi", 8, 4)
        for m in ms:
            out += _nbt_str(m)
        out += b"\x08" + _nbt_str("color") + _nbt_str(color)
        out += b"\x01" + _nbt_str("has_glowing_text") + struct.pack(">b", 1 if glowing else 0)
        out += b"\x00"
        return out

    body = b"\x0b" + _nbt_str("Pos") + struct.pack(">i", 3)
    body += struct.pack(">i", x) + struct.pack(">i", y) + struct.pack(">i", z)
    body += b"\x08" + _nbt_str("Id") + _nbt_str("minecraft:sign")
    body += text("front_text", msgs)
    body += text("back_text", ["", "", "", ""])
    body += b"\x01" + _nbt_str("is_waxed") + struct.pack(">b", 0)
    body += b"\x00"
    BLOCK_ENTITIES.append(body)


def _nbt_str(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


# ---------------------------------------------------------------- fence fix-up
def resolve_connectors():
    """Set fence connections from their neighbours (paste-time block updates are not guaranteed)."""
    non_solid = (
        "minecraft:air",
        "minecraft:lantern",
        "minecraft:torch",
        "minecraft:pink_petals",
        "minecraft:poppy",
        "minecraft:dandelion",
        "minecraft:allium",
        "minecraft:cornflower",
        "minecraft:blue_orchid",
        "minecraft:azure_bluet",
        "minecraft:pink_tulip",
        "minecraft:white_tulip",
        "minecraft:red_tulip",
        "minecraft:oxeye_daisy",
        "minecraft:lily_of_the_valley",
        "minecraft:short_grass",
        "minecraft:fern",
        "minecraft:lilac",
        "minecraft:peony",
        "minecraft:rose_bush",
        "minecraft:sunflower",
        "minecraft:end_rod",
        "minecraft:chain",
        "minecraft:cherry_sapling",
        "minecraft:moss_carpet",
        "minecraft:glow_lichen",
    )
    items = FIX_FENCES[:]
    FIX_FENCES.clear()
    for (x, y, z, mat) in items:
        conn = {"north": False, "east": False, "south": False, "west": False}
        for name, dx, dz in (("north", 0, -1), ("east", 1, 0), ("south", 0, 1), ("west", -1, 0)):
            nid = geti(x + dx, y, z + dz)
            if nid == 0:
                continue
            st = STATES[nid]
            base = st.split("[")[0]
            if base in non_solid or base.endswith("_sign") or base.endswith("_banner") or base.endswith("banner"):
                continue
            if "carpet" in base or "candle" in base or "sapling" in base or "flower" in base:
                continue
            conn[name] = True
        put(
            x,
            y,
            z,
            "minecraft:%s[east=%s,north=%s,south=%s,waterlogged=false,west=%s]"
            % (
                mat,
                "true" if conn["east"] else "false",
                "true" if conn["north"] else "false",
                "true" if conn["south"] else "false",
                "true" if conn["west"] else "false",
            ),
        )


# ---------------------------------------------------------------- schematic writer
def _t_short(name, v):
    return b"\x02" + _nbt_str(name) + struct.pack(">h", v)


def _t_int(name, v):
    return b"\x03" + _nbt_str(name) + struct.pack(">i", v)


def _t_long(name, v):
    return b"\x04" + _nbt_str(name) + struct.pack(">q", v)


def _t_byte_array(name, data):
    return b"\x07" + _nbt_str(name) + struct.pack(">i", len(data)) + bytes(data)


def _t_string(name, v):
    return b"\x08" + _nbt_str(name) + _nbt_str(v)


def _t_list(name, item_type, payloads):
    return (
        b"\x09"
        + _nbt_str(name)
        + struct.pack(">bi", item_type, len(payloads))
        + b"".join(payloads)
    )


def _t_compound(name, payload):
    return b"\x0a" + _nbt_str(name) + payload + b"\x00"


def _t_int_array(name, vals):
    return (
        b"\x0b"
        + _nbt_str(name)
        + struct.pack(">i", len(vals))
        + b"".join(struct.pack(">i", v) for v in vals)
    )


def write_schematic(path, data_version=3700, name="Sakura Spawn v2.0", author="FreeMilk Build"):
    used = sorted(set(GRID))
    pal_list = ["minecraft:air"]
    remap = {0: 0}
    for old in used:
        if old == 0:
            continue
        remap[old] = len(pal_list)
        pal_list.append(STATES[old])

    out = bytearray()
    append = out.append
    extend = out.extend
    for y in range(H):
        ybase = y * STRIDE_Y
        for z in range(L):
            base = ybase + z * W
            row = GRID[base : base + W]
            buf = bytearray()
            for v in row:
                i = remap[v]
                if i < 128:
                    buf.append(i)
                else:
                    buf.append((i & 0x7F) | 0x80)
                    buf.append(i >> 7)
            extend(buf)

    pal_payload = b"".join(_t_int(state, i) for i, state in enumerate(pal_list))
    meta = _t_compound(
        "Metadata",
        _t_string("Name", name) + _t_string("Author", author),
    )
    payload = b"".join(
        [
            _t_int("Version", 2),
            _t_int("DataVersion", data_version),
            meta,
            _t_short("Width", W),
            _t_short("Height", H),
            _t_short("Length", L),
            _t_int_array("Offset", [0, 0, 0]),
            _t_int("PaletteMax", len(pal_list)),
            _t_compound("Palette", pal_payload),
            _t_byte_array("BlockData", out),
            _t_list("BlockEntities", 10, list(BLOCK_ENTITIES)),
            _t_list("Entities", 10, []),
        ]
    )
    raw = _t_compound("Schematic", payload)
    with open(path, "wb") as fh:
        fh.write(gzip.compress(raw, 6))
    return len(pal_list), len(out), len(raw)
