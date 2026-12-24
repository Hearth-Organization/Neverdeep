#!/usr/bin/env python3
"""Draws region files from above, in a painted map's colours, to look them over without building the game.

    python3 tools/draw_square.py out.png square.json [square.json ...] [--px 1000] [--names] [--edges]

Several squares are set side by side by their places (a block of neighbours shows whether they meet). --px is a
square's width in the picture. --names writes the names of the towns, castles, roads and rivers; --edges draws the squares'
edges. The hills are shaded from the file's ridges and hills and, where it has one, its `lift`.
Needs numpy, opencv-python and pillow."""
import argparse, json, math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIDE = 31680.0
# ground, its drier patches, its shade, wood floor, tree, water, shore, rock, fields
LOOKS = {
    "valdmere": ((139, 168, 88), (186, 180, 110), (70, 104, 60), (62, 98, 52), (86, 130, 60), (74, 138, 168), (222, 208, 160), (142, 134, 130)),
    "mordessa": ((82, 68, 70), (108, 74, 60), (40, 32, 38), (50, 34, 38), (122, 30, 36), (52, 44, 62), (70, 62, 66), (62, 58, 66)),
    "sahrun": ((228, 194, 130), (240, 214, 158), (176, 128, 80), (150, 150, 82), (94, 140, 58), (60, 146, 150), (240, 222, 176), (190, 130, 88)),
    "elunwyr": ((104, 156, 78), (150, 180, 102), (48, 92, 60), (44, 84, 50), (68, 140, 74), (66, 144, 164), (230, 224, 200), (150, 158, 152)),
    "kaelthos": ((92, 164, 72), (170, 176, 100), (38, 98, 52), (36, 88, 44), (48, 142, 64), (44, 168, 184), (246, 236, 200), (92, 90, 92)),
    "hrimgard": ((216, 224, 238), (196, 206, 224), (140, 156, 190), (150, 168, 176), (44, 82, 70), (62, 100, 130), (120, 122, 130), (92, 96, 108)),
    "aurelan": ((186, 178, 100), (212, 190, 116), (124, 118, 84), (120, 130, 72), (118, 148, 66), (62, 128, 176), (206, 190, 150), (160, 138, 140)),
}
CROPS = {"wheat": [(222, 190, 96), (204, 168, 80), (156, 178, 84)], "green": [(128, 172, 76), (146, 186, 92), (206, 188, 104)], "mixed": [(222, 190, 96), (128, 172, 76), (150, 114, 78), (164, 188, 98)], "meadow": [(150, 190, 96), (134, 176, 86)], "vines": [(150, 160, 88), (128, 140, 78)]}
WOODS = {"pine": (46, 92, 66), "dead": (92, 82, 80), "blood": (134, 30, 38), "palm": (104, 150, 64), "giant": (52, 122, 72)}


def noise(x, y, size, seed, octaves=3):
    out, amp, tot = 0, 1.0, 0
    for o in range(octaves):
        u, v = x / size + 977.3, y / size + 431.7
        i, j = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
        f, g = u - i, v - j
        f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)

        def h(a, b):
            k = (a * 374761393 + b * 668265263 + (seed + o) * 2147483647) & 0xFFFFFFFF
            k = ((k ^ (k >> 13)) * 1274126177) & 0xFFFFFFFF
            return ((k ^ (k >> 16)) & 0xFFFF) / 65535.0
        out = out + amp * ((h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g)
        tot, amp, size = tot + amp, amp / 2, size / 2
    return out / tot


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def draw(d, n, off):
    """One square, n by n pixels; `off` is its middle on the whole picture (feet), so the painted grain runs on."""
    pal = [np.array(c, np.float32) for c in LOOKS.get(d["look"], LOOKS["valdmere"])]
    ground, dry, shade, floor, tree, water, shore, rock = pal
    k = n / SIDE
    s = 4  # finer points inside a pixel
    px = lambda pts: np.array([[(p[0] + SIDE / 2) * k * s, (SIDE / 2 - p[1]) * k * s] for p in pts], np.float64).round().astype(np.int32)
    sh = 2
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xs + .5) / k - SIDE / 2, SIDE / 2 - (ys + .5) / k
    X, Y = x + off[0], y + off[1]

    def mask(ring):
        m = np.zeros((n, n), np.uint8)
        cv2.fillPoly(m, [px(ring)], 255, cv2.LINE_AA, sh)
        return m.astype(np.float32) / 255

    def line(pts, wide, wide2=None):
        m = np.zeros((n, n), np.uint8)
        q = px(pts)
        L = max(1, len(q) - 1)
        for i in range(len(q) - 1):
            w = wide if wide2 is None else wide + (wide2 - wide) * (i + .5) / L
            cv2.line(m, tuple(int(v) for v in q[i]), tuple(int(v) for v in q[i + 1]), 255, max(1, int(round(w * k))), cv2.LINE_AA, sh)
        return m.astype(np.float32) / 255

    def off_line(pts):
        m = np.full((n * 2, n * 2), 255, np.uint8)
        q = np.array([[(p[0] + SIDE) * k, (SIDE - p[1]) * k] for p in pts]).round().astype(np.int32)
        cv2.polylines(m, [q], False, 0, 1)
        if m.min() == 255:
            return None
        return cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)[n // 2:n // 2 + n, n // 2:n // 2 + n] / k

    # the heights, as region_view shapes them (roughly)
    h = (noise(X, Y, 5600, 11, 4) - .5) * d.get("rolling", 50) * 2
    lift = d.get("lift")
    if lift:
        h = h + cv2.resize(np.array(lift, np.float32)[::-1], (n, n), interpolation=cv2.INTER_CUBIC)
    stone = np.zeros((n, n), np.float32)
    for r in d.get("ridges", []):
        w = r["width"]
        if r.get("far") or "(far)" in r["name"]:
            continue
        dist = off_line(r["points"])
        if dist is None or dist.min() > w * 1.3:
            continue
        f = 1 - smooth(0, w * 1.25, dist + (noise(X, Y, 2950, 41) - .5) * w * .5)
        if r.get("mesa"):
            e = smooth(.33, .37, f) * .62 + smooth(.57, .61, f) * .38
            h = h + r["height"] * e
            stone = np.maximum(stone, smooth(.02, .3, e) * .8)
        else:
            peaks = 1 - np.abs(2 * noise(X, Y, 10500, 47, 5) - 1)
            h = h + r["height"] * f ** (1.2 + r["sharp"] * .6) * (1 - r["sharp"] * .45 + r["sharp"] * .9 * peaks ** 2)
    for q in d.get("hills", []):
        d2 = ((x - q["at"][0]) ** 2 + (y - q["at"][1]) ** 2) / q["radius"] ** 2
        h = h + q["height"] * np.exp(-np.minimum(d2, 20) * 1.6)
    for q in d.get("dunes", []):
        a, sp = math.radians(q["angle"]), q["spacing"]
        u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        ph = (u + (noise(v, u / 2, sp * 2.2, 401) - .5) * sp * 1.6) / sp
        f = ph - np.floor(ph)
        h = h + q["height"] * np.where(f < .76, (f / .76) ** 2, 1 - (np.maximum(f - .76, 0) / .24) ** .65) * (.5 + .7 * noise(v, u, sp * 3, 407)) * cv2.blur(mask(q["outline"]), (max(1, int(900 * k)),) * 2)
    gy, gx = np.gradient(h, 1 / k)
    light = np.clip(1 + (gx * -.62 + gy * -.62) * 1.15, .5, 1.2)
    slope = np.hypot(gx, gy)

    # the ground
    t = noise(X, Y, 9000, 151, 4)[..., None]
    img = ground + (dry - ground) * smooth(.46, .66, t)
    img = img + (shade - ground) * .22 * smooth(.5, .75, noise(X, Y, 2600, 163, 3))[..., None]
    high = h + d.get("base", 0)
    snow = {"valdmere": 12500, "mordessa": 9500, "elunwyr": 12500, "aurelan": 15000, "hrimgard": -999}.get(d["look"], 1e9)
    rk = np.maximum(smooth(.38, .62, slope), stone if d["look"] in ("sahrun", "aurelan") else 0)[..., None]
    img = img + (rock - img) * rk * .85
    if d["look"] != "hrimgard":
        sn = (smooth(snow - 700, snow + 500, high + (noise(X, Y, 2300, 61) - .5) * 1800) * (1 - smooth(.7, 1.0, slope)))[..., None]
        img = img + (np.array((222, 228, 242)) - img) * sn
    img = img * light[..., None]
    rng = np.random.RandomState(abs(int(off[0] * 7 + off[1])) % 2 ** 31)

    # fields
    for f in d.get("farmland") or []:
        m = mask(f["outline"])
        if m.max() == 0:
            continue
        a = math.radians(f["angle"])
        size = max(f["density"], 200)
        b = (noise(X, Y, 2950, 85, 2) - .5) * .5
        v = (-X * math.sin(a) + Y * math.cos(a)) / size + b
        iv = np.floor(v)
        r1 = np.modf(np.sin(iv * 12.9898 + 4.1) * 43758.5453)[0] % 1
        long = 1.4 + 1.8 * np.abs(r1)
        u = (X * math.cos(a) + Y * math.sin(a)) / (size * long) + np.abs(r1) * 7 + b * .6
        iu = np.floor(u)
        pick = np.abs(np.modf(np.sin(iu * 78.233 + iv * 37.719) * 43758.5453)[0])
        crops = np.array(CROPS.get(f["kind"], CROPS["mixed"]) if d["look"] not in ("mordessa",) else [(110, 44, 42), (92, 54, 70), (70, 52, 50)], np.float32)
        c = crops[(pick * len(crops)).astype(int) % len(crops)]
        rows = 1 + .05 * np.sin((-X * math.sin(a) + Y * math.cos(a)) / 26)[..., None]
        edge = np.minimum(np.minimum(v - iv, 1 - v + iv) * size, np.minimum(u - iu, 1 - u + iu) * size * long)
        c = c * rows * (1 - .28 * (1 - smooth(8, 42, edge)))[..., None]
        img = img + (c * (light[..., None] * .5 + .5) - img) * m[..., None] * .94 * (1 - rk)
    # marshes
    for w in d.get("marshes") or []:
        m = mask(w["outline"])
        size = w.get("size") or 300
        q = noise(X, Y, size * 1.6, 451, 4) < .5 - .12 + (w.get("pools") or .45) * .25
        img = img + (np.where(q[..., None], water * .8 + 14, (126, 130, 74)) - img) * m[..., None] * .92
    # woods: a floor, then the crowns
    crowns = []
    stands = {}  # (a wood may come in pieces that overlap)
    for w in d.get("woods") or []:
        key = w["kind"], w["density"]
        m = mask(w["outline"])
        stands[key] = np.maximum(stands[key], m) if key in stands else m
    for (kind, close), m in stands.items():
        if m.max() == 0:
            continue
        img = img + (floor * (.55 + .45 * light[..., None]) - img) * m[..., None] * .8
        many = int(m.sum() / k / k / 95 / 95 * (.35 + close * .75))
        jy, jx = np.nonzero(m > .5)
        take = rng.randint(0, max(1, len(jy)), min(many, 60000)) if len(jy) else []
        crowns += [(jx[i] + rng.rand(), jy[i] + rng.rand(), kind) for i in take]
    # water
    for q in d.get("lakes") or []:
        m = mask(q["outline"])
        big = cv2.dilate(m, np.ones((max(3, int(150 * k)) | 1,) * 2))
        img = img + ((np.array((60, 40, 40)) if q.get("lava") else shore * .85) - img) * big[..., None] * .55
        img = img + ((np.array((255, 122, 34)) if q.get("lava") else water) - img) * m[..., None]
    for r in sorted(d.get("rivers") or [], key=lambda r: r["width"][1]):
        a, b = max(r["width"][0], 34), max(r["width"][1], 34)
        img = img + ((np.array((44, 30, 32)) if r.get("lava") else shore * .8) - img) * line(r["points"], a + 170 if r.get("lava") else a + 60, b + 60)[..., None] * .5
        img = img + ((np.array((255, 122, 34)) if r.get("lava") else water) - img) * line(r["points"], a, b)[..., None]
    if d.get("coast"):
        land = mask(d["coast"]["outline"])
        for i in d.get("islands") or []:
            land = np.maximum(land, mask(i["outline"]))
        dist = np.minimum(cv2.distanceTransform((land < .5).astype(np.uint8), cv2.DIST_L2, 5), 1e6) / k
        inn = np.minimum(cv2.distanceTransform((land >= .5).astype(np.uint8), cv2.DIST_L2, 5), 1e6) / k
        img = img + (shore - img) * ((1 - smooth(60, 330, inn)) * land)[..., None] * .8
        deep = water * np.array((.62, .78, .92))
        sea = np.array((150, 214, 216)) + (water - np.array((150, 214, 216))) * smooth(0, 1100, dist)[..., None]
        sea = sea + (deep - sea) * smooth(1500, 9000, dist)[..., None]
        foam = (np.sin(dist / 120 + noise(X, Y, 900, 5) * 4) > .93) * (dist < 900)
        sea = sea + foam[..., None] * 26
        img = np.where(land[..., None] > .5, img, sea)
    img = np.clip(img, 0, 255).astype(np.uint8).copy()
    # crowns, shaded from the north-west
    r0 = max(1.0, 52 * k)
    order = sorted(crowns, key=lambda c: c[1])
    for cx, cy, kind in order:
        c = np.array(WOODS.get(kind, tuple(tree)) if kind != "mixed" or rng.rand() > .4 else WOODS["pine"], np.float32) * (.84 + rng.rand() * .3)
        r = r0 * (1.6 if kind == "giant" and rng.rand() < .2 else .8 + rng.rand() * .5)
        cv2.circle(img, (int(cx * 8 + r * 3), int(cy * 8 + r * 4)), int(r * 8), tuple(int(v) for v in c * .5), -1, cv2.LINE_AA, 3)
        cv2.circle(img, (int(cx * 8), int(cy * 8)), int(r * 8), tuple(int(min(255, v)) for v in c), -1, cv2.LINE_AA, 3)
        if r > 1.6:
            cv2.circle(img, (int(cx * 8 - r * 2.4), int(cy * 8 - r * 2.8)), int(r * 4), tuple(int(min(255, v * 1.2 + 8)) for v in c), -1, cv2.LINE_AA, 3)
    # water over whatever leaned into it
    for r in d.get("rivers") or []:
        a, b = max(r["width"][0], 34), max(r["width"][1], 34)
        m = line(r["points"], a, b)[..., None]
        land_ = 1 if not d.get("coast") else (land > .5)[..., None]
        img = (img + ((np.array((255, 122, 34)) if r.get("lava") else water) - img) * m * land_).astype(np.uint8)
    for r in d.get("roads") or []:
        w = max(r["width"], 44 if r["kind"] == "paved" else 30)
        c = np.array((214, 196, 158) if r["kind"] == "paved" else (190, 158, 112), np.float32)
        if d["look"] == "mordessa":
            c = c * .72
        for wide, colour, much in ((w + 46, c * .45, .7), (w, c, 1)):
            m = line(r["points"], wide)[..., None] * much
            img = (img + (colour - img) * m).astype(np.uint8)
    img = img.copy()

    # what's built
    def box(at, w, dd, turn, colour):
        a = math.radians(turn)
        c, si = math.cos(a), math.sin(a)
        q = [(at[0] + u * c - v * si, at[1] + u * si + v * c) for u, v in ((-w / 2, -dd / 2), (w / 2, -dd / 2), (w / 2, dd / 2), (-w / 2, dd / 2))]
        low = px([(p[0] + 14, p[1] - 18) for p in q])
        cv2.fillPoly(img, [low], (40, 36, 40), cv2.LINE_AA, sh)
        cv2.fillPoly(img, [px(q)], colour, cv2.LINE_AA, sh)
    roof = {"valdmere": (186, 86, 62), "mordessa": (74, 50, 66), "sahrun": (236, 214, 178), "elunwyr": (120, 176, 160), "kaelthos": (214, 172, 108), "hrimgard": (120, 92, 72), "aurelan": (232, 224, 206)}.get(d["look"], (186, 86, 62))
    for t in d.get("towns") or []:
        R, at = t["radius"], t["at"]
        if t.get("walls"):
            a = np.linspace(0, 2 * math.pi, 60)
            ring = [(at[0] + math.cos(v) * R, at[1] + math.sin(v) * R) for v in a]
            m = mask(ring)[..., None] * .75
            img[:] = (img + (np.array((206, 188, 156)) * (.6 if d["look"] == "mordessa" else 1) - img) * m).astype(np.uint8)
            cv2.polylines(img, [px(ring)], True, (112, 104, 100), max(2, int(44 * k)), cv2.LINE_AA, sh)
        lines = [r["points"] for r in d["roads"]]
        for i in range(t.get("rings", 0)):
            rr = R * (.3 + .62 * (i + 1) / (t["rings"] + .6))
            lines.append([(at[0] + math.cos(v) * rr, at[1] + math.sin(v) * rr) for v in np.linspace(0, 6.283, 48)])
        for i in range(6 if t.get("rings") else 0):
            v = (i + .5) / 6 * 6.283 + (t["seed"] % 7) * .1
            lines.append([(at[0] + math.cos(v) * R * .12, at[1] + math.sin(v) * R * .12), (at[0] + math.cos(v) * R * .9, at[1] + math.sin(v) * R * .9)])
        for pts in lines:
            for a, b in zip(pts, pts[1:]):
                L = math.dist(a, b)
                if L < 1:
                    continue
                ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                for q in np.arange(20, L, 58):
                    for side in (-1, 1):
                        g = 44 + rng.rand() * 10
                        p = (a[0] + ux * q - uy * side * g, a[1] + uy * q + ux * side * g)
                        if math.dist(p, at) < R * .96 and rng.rand() < .9:
                            box(p, 36 + rng.rand() * 14, 34, math.degrees(math.atan2(uy, ux)), tuple(int(c * (.85 + rng.rand() * .3)) if c * 1.15 < 255 else 250 for c in roof))
    for c in d.get("castles") or []:
        w = 460 * c["size"]
        box(c["at"], w, w, c["facing"], (150, 146, 150))
        box(c["at"], w * .8, w * .8, c["facing"], (196, 190, 184))
        box(c["at"], w * .42, w * .42, c["facing"], (92, 104, 142))
    for t in d.get("things") or []:
        kind, at = t["kind"], t["at"]
        if kind == "temple":
            box(at, 60, 110, t["facing"], (238, 232, 220))
        elif kind == "windmill":
            box(at, 44, 44, t["facing"], (240, 234, 220))
            for a in (45, 135):
                box(at, 130, 12, a, (250, 246, 236))
        elif kind == "ruins":
            for i in range(9):
                a = i / 9 * 6.28
                box((at[0] + math.cos(a) * 100, at[1] + math.sin(a) * 70), 26, 26, i * 40, (212, 200, 178))
        elif kind in ("boat", "wreck", "iceberg"):
            box(at, 90, 40, t["facing"], (240, 246, 252) if kind == "iceberg" else (120, 78, 48))
        elif kind == "pier":
            box(at, 22, 230, t["facing"], (150, 110, 72))
        elif kind == "mine":
            box(at, 50, 50, t["facing"], (60, 52, 50))
        else:
            box(at, 44, 36, t["facing"], tuple(int(c) for c in roof))
            if kind == "farm":
                a = math.radians(t["facing"])
                box((at[0] + 60 * math.cos(a), at[1] + 60 * math.sin(a)), 54, 40, t["facing"], tuple(int(c * .85) for c in roof))
    dot = lambda at, r, c: cv2.circle(img, tuple(int(v) for v in px([at])[0]), max(3, int(r * k)) * 4, c, -1, cv2.LINE_AA, sh)
    for l in d.get("lairs") or []:
        dot(l["at"], 130, (60, 36, 50))
        dot(l["at"], 78, (196, 52, 58))
    for l in d.get("eggs") or []:
        dot(l["at"], 70, (60, 48, 30))
        dot(l["at"], 44, (250, 214, 92))
    for l in d.get("floating") or []:
        dot(l["at"], l["size"] / 2 + 40, (92, 82, 88))
        dot((l["at"][0] - 30, l["at"][1] + 40), l["size"] / 2, (176, 190, 104))
    for l in d.get("stacks") or []:
        dot(l["at"], l["radius"] * 1.3, (90, 84, 84))
        dot((l["at"][0] - 15, l["at"][1] + 15), l["radius"], (176, 168, 158))
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("square", nargs="+")
    ap.add_argument("--px", type=int, default=1000)
    ap.add_argument("--names", action="store_true")
    ap.add_argument("--edges", action="store_true")
    a = ap.parse_args()
    ds = [json.load(open(f, encoding="utf8")) for f in a.square]
    deg = 180 / 2073  # a square's height in degrees
    for d in ds:  # each on its own square of the planet (a region built by hand stands on the nearest)
        lat = (math.floor((d["place"][1] + 90) / deg) + .5) * deg - 90
        n = round(2 * 2073 * math.cos(math.radians(lat)))
        d["place"] = [(math.floor((d["place"][0] + 180) / 360 * n) + .5) * 360 / n - 180, lat]
    la0, lo0 = (sum(d["place"][i] for d in ds) / len(ds) for i in (1, 0))
    at = [((d["place"][0] - lo0) * math.cos(math.radians(la0)) / deg * SIDE, (d["place"][1] - la0) / deg * SIDE) for d in ds]
    x0, x1 = min(p[0] for p in at) - SIDE / 2, max(p[0] for p in at) + SIDE / 2
    y0, y1 = min(p[1] for p in at) - SIDE / 2, max(p[1] for p in at) + SIDE / 2
    k = a.px / SIDE
    big = np.full((int(round((y1 - y0) * k)), int(round((x1 - x0) * k)), 3), 24, np.uint8)
    put = []
    for d, p in zip(ds, at):
        img = draw(d, a.px, ((d["place"][0]) * 303000, d["place"][1] / deg * SIDE))
        i, j = int(round((p[0] - SIDE / 2 - x0) * k)), int(round((y1 - p[1] - SIDE / 2) * k))
        part = big[j:j + a.px, i:i + a.px]
        part[:] = img[:part.shape[0], :part.shape[1]]
        if a.edges:
            cv2.rectangle(big, (i, j), (i + a.px - 1, j + a.px - 1), (255, 255, 255), 1)
        put.append((d, i, j))
    pic = Image.fromarray(big)
    if a.names:
        g = ImageDraw.Draw(pic)
        size = max(13, a.px // 62)
        try:
            font, small = ImageFont.truetype("DejaVuSerif-Bold.ttf", size), ImageFont.truetype("DejaVuSerif.ttf", int(size * .8))
        except OSError:
            font = small = ImageFont.load_default()
        seen = set()
        for d, i, j in put:
            to = lambda q: (i + (q[0] + SIDE / 2) * k, j + (SIDE / 2 - q[1]) * k)
            say = [(t["name"], t["at"], font, t["radius"]) for t in d.get("towns") or []] + [(t["name"], t["at"], small, 160) for t in (d.get("castles") or []) + (d.get("lairs") or []) + [t for t in d.get("things") or [] if t["kind"] in ("temple", "ruins", "mine", "windmill")]]
            say += [(r["name"], r["points"][len(r["points"]) // 2], small, 60) for r in (d.get("roads") or []) + [r for r in d.get("rivers") or [] if r["width"][1] > 24]]
            say += [(r["name"], r["at"] if "at" in r else r["points"][len(r["points"]) // 2] if "points" in r else np.mean(r["outline"], 0), small, 0) for r in (d.get("lakes") or []) + [r for r in d.get("ridges") or [] if not r.get("far")] if r["name"]]
            for name, q, f, r in say:
                x, y = to(q)
                if name in seen or not (i <= x < i + a.px and j <= y < j + a.px):
                    continue
                seen.add(name)
                w = g.textlength(name, font=f)
                g.text((min(max(x - w / 2, i + 4), i + a.px - w - 4), y + r * k + 4), name, font=f, fill=(34, 26, 24), stroke_width=2, stroke_fill=(250, 244, 226))
    pic.save(a.out, quality=92)
    print(a.out, pic.size)


if __name__ == "__main__":
    main()
