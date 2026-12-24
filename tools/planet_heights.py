#!/usr/bin/env python3
"""Writes the whole planet's land and heights small enough for the game to carry (heights.bin), from the world map.

    python3 tools/planet_heights.py /mnt/user-data/outputs/rv/planet/heights.bin

The file is an asset: it never goes in this repo. Land and heights are hearth-workspace's world_map.py's own (each
continent from its own closer view, as in check_world.py; the views are kept in CACHE until the map changes).

heights.bin, little endian:
    8 bytes   "NDPLNT1\\0"
    u32 u32   the heights' width and height (3600, 1800)
    i16 ...   heights, rows from the north, each from longitude -180, a sample in the middle of its 0.1 degree:
              feet above the sea on land (1 or more); at sea, less than 0 (feet down, by how far the shore is)
    u32 u32   the coast's width and height (14400, 7200)
    rows      u16 how many times the row turns between sea and land, then the u16 columns where it turns; every row
              starts as sea
    u32 u32   the continents' width and height (720, 360)
    u8 ...    whose land is nearest: 0 valdmere, 1 mordessa, 2 sahrun, 3 elunwyr, 4 kaelthos, 5 hrimgard, 6 aurelan
    u32       bytes of JSON after it: "rivers", "lava" (lines), "areas" (name: outline), "lava_lakes", "lava_fields"
              (outlines), every point [latitude, longitude], rounded as the map draws them

Needs numpy and opencv-python. WORLD_MAP and CACHE as in check_world.py."""
import ast, hashlib, json, os, struct, subprocess, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.environ.get("WORLD_MAP", os.path.join(os.path.dirname(HERE), "hearth-workspace/anime-game/notes/world-map/world_map.py"))
CACHE = os.environ.get("CACHE", "/dev/shm/neverdeep-world")
LANDS = ["valdmere", "mordessa", "sahrun", "elunwyr", "kaelthos", "hrimgard", "aurelan"]
HW, HH, CW, CH, TW, TH = 3600, 1800, 14400, 7200, 720, 360


def rounded(p, closed, n=4):
    """The map's own corner rounding (its smooth)."""
    for _ in range(n):
        out = [] if closed else [p[0]]
        for i in range(len(p) if closed else len(p) - 1):
            a, b = p[i], p[(i + 1) % len(p)]
            out += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        p = out if closed else out + [p[-1]]
    return p


def view(name, stamp):
    f = os.path.join(CACHE, f"{name}-{stamp}.npz")
    if not os.path.exists(f):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run([sys.executable, "-W", "ignore", os.path.join(HERE, "tools", "check_world.py"), "--build", name, f], check=True)
    z = np.load(f)
    return z["land"], z["h"], z["ext"]


def main(out):
    src = open(MAP, encoding="utf8").read()
    stamp = hashlib.sha1(src.encode()).hexdigest()[:10]
    g = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("CONTINENTS", "ISLES", "FORESTS", "MARSHES", "FIELDS", "LAVA", "LAVA_LAKES", "LAVA_FIELDS"):
            g[node.targets[0].id] = eval(compile(ast.Expression(node.value), MAP, "eval"), {})

    # whose land is nearest
    lands = np.zeros((TH, TW), np.uint8)
    at = lambda lon, lat, w, h: ((lon + 180) / 360 * w, (90 - lat) / 180 * h)
    for c in g["CONTINENTS"]:
        cv2.fillPoly(lands, [np.array([at(*p, TW, TH) for p in rounded(c[2], True)], np.float32).round().astype(np.int32)], LANDS.index(c[1]) + 1)
    for lon, lat, r, theme in g["ISLES"]:
        x, y = at(lon, lat, TW, TH)
        cv2.circle(lands, (int(x), int(y)), int(r * 1.6 * TW / 360) + 1, LANDS.index(theme) + 1, -1)
    # (round the back of the world too)
    wide = np.concatenate([lands, lands, lands], 1)
    _, lab = cv2.distanceTransformWithLabels((wide == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros(lab.max() + 1, np.uint8)
    lut[lab[wide > 0]] = wide[wide > 0]
    whose = (lut[lab] - 1)[:, TW:2 * TW].astype(np.uint8)

    coast = np.zeros((CH, CW), np.uint8)
    high = np.zeros((HH, HW), np.float32)
    theme = cv2.resize(whose, (CW, CH), interpolation=cv2.INTER_NEAREST)
    small = cv2.resize(whose, (HW, HH), interpolation=cv2.INTER_NEAREST)
    cx, cy = -180 + (np.arange(CW, dtype=np.float32) + .5) * 360 / CW, 90 - (np.arange(CH, dtype=np.float32) + .5) * 180 / CH
    hx, hy = -180 + (np.arange(HW, dtype=np.float32) + .5) * 360 / HW, 90 - (np.arange(HH, dtype=np.float32) + .5) * 180 / HH
    for name in ["world"] + LANDS:
        land, h, (L0, L1, A0, A1, P, Q) = view(name, stamp)
        mx, my = np.clip(((cx - L0) * P).astype(np.int32), -1, land.shape[1]), np.clip(((A1 - cy) * Q).astype(np.int32), -1, land.shape[0])
        okx, oky = (cx > L0) & (cx < L1), (cy > A0) & (cy < A1)
        ix, iy = np.nonzero(okx)[0], np.nonzero(oky)[0]
        part = land[np.ix_(np.clip(my[iy], 0, land.shape[0] - 1), np.clip(mx[ix], 0, land.shape[1] - 1))].astype(np.uint8)
        box = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]
        mine = np.ones(part.shape, bool) if name == "world" else theme[box] == LANDS.index(name)
        coast[box][mine] = part[mine]
        # the heights, each the middle of its own 0.1 degree of land
        k = (max(1, int(round(P * .1))) | 1, max(1, int(round(Q * .1))) | 1)
        lf = land.astype(np.float32)
        soft = cv2.blur(h.astype(np.float32) * lf, k) / np.maximum(cv2.blur(lf, k), 1e-3)
        ok = (hx > L0) & (hx < L1), (hy > A0) & (hy < A1)
        ix, iy = np.nonzero(ok[0])[0], np.nonzero(ok[1])[0]
        mpx, mpy = np.meshgrid(((hx[ix] - L0) * P - .5).astype(np.float32), ((A1 - hy[iy]) * Q - .5).astype(np.float32))
        part = cv2.remap(soft, mpx, mpy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        box = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]
        mine = np.ones(part.shape, bool) if name == "world" else small[box] == LANDS.index(name)
        high[box][mine] = part[mine]
    # at sea: how far the shore is (miles, about: degrees are taken as they are at the middle of the picture)
    here = cv2.resize(coast, (HW, HH), interpolation=cv2.INTER_AREA) > 0
    off = cv2.distanceTransform((~here).astype(np.uint8), cv2.DIST_L2, 5) * 6.9
    ft = np.where(here, np.clip(high, 1, 32000), -np.clip(30 + off * 45, 30, 14000)).astype("<i2")

    parts = [b"NDPLNT1\0", struct.pack("<II", HW, HH), ft.tobytes(), struct.pack("<II", CW, CH)]
    turns = np.diff(np.concatenate([np.zeros((CH, 1), np.uint8), coast], 1).astype(np.int8), axis=1) != 0
    for row in turns:
        c = np.nonzero(row)[0].astype("<u2")
        parts += [struct.pack("<H", len(c)), c.tobytes()]
    parts += [struct.pack("<II", TW, TH), whose.tobytes()]
    line = lambda p, closed: [[round(y, 4), round(x, 4)] for x, y in rounded(p, closed, 3)]
    tail = {
        "rivers": [line(r, False) for c in g["CONTINENTS"] for r in c[5]],
        "lava": [line(r, False) for r in g["LAVA"]],
        "areas": {a[0]: line(a[1], True) for k in ("FORESTS", "MARSHES", "FIELDS") for a in g[k]},
        "lava_lakes": [line(p, True) for p in g["LAVA_LAKES"]],
        "lava_fields": [line(p, True) for p in g["LAVA_FIELDS"]],
    }
    tail = json.dumps(tail, separators=(",", ":")).encode()
    parts += [struct.pack("<I", len(tail)), tail]
    data = b"".join(parts)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "wb").write(data)
    print(f"{out}: {len(data) / 1e6:.1f} MB, {coast.mean():.1%} of the picture is land, highest {ft.max():,} ft")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
