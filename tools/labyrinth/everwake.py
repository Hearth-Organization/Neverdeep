"""What the three floors of Everwake share: its white stone and gold, its kneeling giants, its tables and tombs.

Everwake is the great tomb-fortress of Valdmere, sunk in a clearing of the Hush Wood. The king who built it swore he would
wake again. Nine hundred years on, his household still keeps every lamp lit and every bed made, and waits."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor  # noqa: E402

GOLD = [1.0, 0.78, 0.42]
CANDLE = [1.0, 0.70, 0.40]
PALE = [0.78, 0.86, 1.0]
MOON = [0.62, 0.74, 1.0]
ROSE = [1.0, 0.55, 0.62]
MARBLE = [0.93, 0.91, 0.87]
KEYS = ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs", "bridges", "ropes",
        "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands", "sculpts", "dress", "coffins", "cover", "trunks")


def floor(name, seed, doc, ambient, haze, sight=None):
    F = Floor(name, 0.8, seed)
    F.solid = True
    F.d["about"] = doc.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
    for k in KEYS:
        F.d.setdefault(k, [])
    F.d.update(ambient=ambient, bounce=0.55, haze=haze, rock_tint=[0.74, 0.74, 0.80], stone_tint=[0.86, 0.85, 0.84], stone_scale=1.6)
    if sight: F.d["sight"] = sight
    return F


def dress(G, what, x, y, z, w, l, hgt, toward, style="temple", seed=1, **more):
    """A carved hall and all that dresses one: marble floor, carpet, pilasters, statues in niches, columns, the altar at its far end."""
    G.hall(x, y, z, w, l, hgt, what)
    G.put("dress", {"what": what, "min": [x - w / 2, y - l / 2, z], "max": [x + w / 2, y + l / 2, z + hgt], "toward": list(toward), "style": style, "seed": seed, **more})


def giant(G, x, y, z, s, face, what="a kneeling giant of white stone"):
    """A knight of the household, twenty-odd feet of white stone, kneeling with both hands on a sword's hilt. `s` its size
    (1: 22 ft to the crown), `face` which way it looks (degrees)."""
    a = math.radians(face); fx, fy = math.cos(a), math.sin(a)
    def P(f, r, u, rad):   # forward, to its right, up
        return [round(x + (fx * f + fy * r) * s, 3), round(y + (fy * f - fx * r) * s, 3), round(z + u * s, 3), round(rad * s, 3)]
    part = lambda pts, **k: {"points": [P(*p) for p in pts], "blend": 0.12 * s, **k}
    parts = [
        # the body in plate: hips, a narrow waist, a broad chest, the gorget
        part([(-0.25, 0, 1.75, 0.82), (-0.05, 0, 2.75, 0.62), (0.10, 0, 3.75, 0.86), (0.12, 0, 4.45, 0.74)]),
        part([(0.14, 0, 4.75, 0.40), (0.18, 0, 5.15, 0.34)]),
        # a closed helm bowed over the hands: skull, a ridge down it, the dark of the eye slit, the pointed visor
        part([(0.26, 0, 5.45, 0.42), (0.22, 0, 5.85, 0.44), (0.10, 0, 6.10, 0.30)], blend=0.06),
        part([(0.52, 0, 5.35, 0.24), (0.86, 0, 5.18, 0.05)], blend=0.10),
        {**part([(0.62, -0.34, 5.66, 0.055), (0.80, 0, 5.62, 0.055), (0.62, 0.34, 5.66, 0.055)], blend=0.0), "cut": True},
        part([(0.60, 0, 6.02, 0.05), (0.18, 0, 6.42, 0.07), (-0.40, 0, 6.22, 0.05)], blend=0.03),
        # two tall wings on the helm, swept back
        *[part([(0.10, e * 0.40, 5.85, 0.14), (-0.30, e * 0.66, 6.75, 0.17), (-0.95, e * 0.82, 7.55, 0.03)], blend=0.05, flat=0.62, flat_axis=[round(fy * 0.97, 3), round(-fx * 0.97, 3), 0.2]) for e in (-1, 1)],
        # layered shoulder plates, sharp at the edge
        *[part([(0.10, e * 0.95, 4.62, 0.50), (0.08, e * 1.42, 4.42, 0.44)], blend=0.05) for e in (-1, 1)],
        *[part([(0.08, e * 1.30, 4.12, 0.42), (0.08, e * 1.62, 3.92, 0.34)], blend=0.03) for e in (-1, 1)],
        # arms down to the hilt, elbows out
        *[part([(0.12, e * 1.38, 4.05, 0.30), (0.42, e * 1.52, 3.15, 0.25), (1.62, e * 0.24, 2.98, 0.19)], blend=0.05) for e in (-1, 1)],
        *[part([(0.40, e * 1.62, 3.12, 0.33), (0.36, e * 1.78, 3.12, 0.10)], blend=0.03) for e in (-1, 1)],
        # one knee up, its plate standing off it; one down
        part([(-0.10, -0.50, 1.75, 0.52), (1.42, -0.80, 1.95, 0.40)], blend=0.08), part([(1.42, -0.80, 1.90, 0.40), (1.50, -0.80, 0.55, 0.32), (1.86, -0.80, 0.20, 0.24), (2.25, -0.80, 0.14, 0.12)], blend=0.08),
        part([(1.62, -0.80, 2.10, 0.36), (1.92, -0.80, 2.18, 0.05)], blend=0.04),
        part([(-0.10, 0.55, 1.55, 0.52), (0.85, 0.78, 0.45, 0.42), (-0.95, 0.80, 0.34, 0.32), (-1.45, 0.80, 0.30, 0.18)], blend=0.08),
        # the cloak, off the shoulders and out along the ground, in folds
        *[part([(-0.55, q, 4.55, 0.30), (-1.05, q * 1.25, 2.9, 0.34), (-1.55, q * 1.7, 0.9, 0.42), (-2.15, q * 1.9, 0.16, 0.24)], blend=0.22) for q in (-0.85, -0.42, 0.0, 0.42, 0.85)],
        # the great sword, point down: pommel, grip, crossguard, a broad blade
        part([(1.78, 0, 3.72, 0.17), (1.78, 0, 3.74, 0.17)], blend=0.02), part([(1.78, 0, 3.6, 0.09), (1.78, 0, 2.75, 0.09)], blend=0.02),
        part([(1.78, -0.95, 2.62, 0.10), (1.78, 0, 2.70, 0.13), (1.78, 0.95, 2.62, 0.10)], blend=0.02),
        part([(1.78, 0, 2.6, 0.34), (1.78, 0, 0.9, 0.29), (1.78, 0, 0.02, 0.05)], blend=0.02, flat=0.72, flat_axis=[fx, fy, 0.0]),
    ]
    G.put("sculpts", {"what": what, "parts": parts, "color": MARBLE, "step": round(0.085 * s, 3)})
    G.d["unreached"].append({"box": [x - 2.4 * s, y - 2.4 * s, x + 2.4 * s, y + 2.4 * s], "above": z + 1.2, "why": "the giant's lap"})


def plinth(G, x, y, z, r, tall, what="a plinth"):
    G.fill(x - r, y - r, z - 0.4, x + r, y + r, z + tall, what, built=True)


def cloth(G, x0, y0, x1, y1, z, color=(0.93, 0.91, 0.86)):
    """A tablecloth: a thin white sheet over a table's top, hanging a little past its edges."""
    ax = x1 - x0 > y1 - y0; w = ((y1 - y0) if ax else (x1 - x0)) / 2 + 0.16
    n = max(1, round(max(x1 - x0, y1 - y0) / 18))
    for k in range(n):
        lo, hi = ((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q) for q in (k / n, (k + 1) / n))
        a, b = ((lo[0], (y0 + y1) / 2), (hi[0], (y0 + y1) / 2)) if ax else (((x0 + x1) / 2, lo[1]), ((x0 + x1) / 2, hi[1]))
        G.put("sculpts", {"what": "a tablecloth", "color": list(color), "step": 0.14, "parts": [{"points": [[round(a[0], 2), round(a[1], 2), z, round(w, 2)], [round(b[0], 2), round(b[1], 2), z, round(w, 2)]], "flat": 0.88, "flat_axis": [0, 0, 1], "blend": 0.0}]})


def table(G, x0, y0, x1, y1, z, what="a long table, laid"):
    """A long table on its trestles, along x or y, candles down the middle."""
    G.fill(x0, y0, z, x1, y1, z + 0.95, what, built=True)
    cloth(G, x0, y0, x1, y1, z + 0.93)
    L = max(x1 - x0, y1 - y0); n = max(2, round(L / 7))
    for k in range(n):
        t = (k + 0.5) / n
        p = (x0 + (x1 - x0) * t, (y0 + y1) / 2) if x1 - x0 > y1 - y0 else ((x0 + x1) / 2, y0 + (y1 - y0) * t)
        G.put("glows", [p[0], p[1], z + 2.1, *CANDLE, 26, 9, 0])
        G.put("sculpts", {"what": "a candlestick", "color": [1.0, 0.78, 0.34], "step": 0.05, "parts": [{"points": [[p[0], p[1], z + 1.05, 0.22], [p[0], p[1], z + 1.14, 0.07], [p[0], p[1], z + 1.75, 0.06], [p[0], p[1], z + 1.82, 0.17]], "blend": 0.03}]})
    G.d["unreached"].append({"box": [x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5], "above": z + 0.5, "why": "the tables' tops"})


def door(G, a, b, z, wide, tall, what):
    """An opening cut from a to b (along x or y) between two halls, its floor laid."""
    w = wide / 2; ax = abs(b[0] - a[0]) > abs(b[1] - a[1])
    x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
    if ax: y0 -= w; y1 += w
    else: x0 -= w; x1 += w
    G.fill(x0, y0, z - 1.5, x1, y1, z, f"{what}: its floor")
    G.dig(x0, y0, z, x1, y1, z + tall, what)


def tomb(G, x, y, z, side, what, seed, open_=True):
    """One of the household's own rooms: a small hall off a wall (`side`: which way it lies, x or y with a sign), its coffin, a lamp."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[side]
    w, l = (13, 9) if dx else (9, 13)
    cx, cy = x + dx * 11.5, y + dy * 11.5
    G.hall(cx, cy, z, w, l, 6.5, what)
    door(G, (x - dx * 1.5, y - dy * 1.5), (x + dx * 7, y + dy * 7), z, 3.4, 3.8, f"the door of {what}")
    G.put("arches", {"what": f"the door of {what}", "at": [x + dx * 0.4, y + dy * 0.4, z], "facing": [dx, dy], "width": 3.2, "height": 3.8})
    plinth(G, cx + dx * 1.5, cy + dy * 1.5, z, 1.7, 0.5, "a tomb's step")
    G.put("coffins", [cx + dx * 1.5, cy + dy * 1.5, z + 1.0, 90 if dy else 0])
    for e in (-1, 1):
        G.put("braziers", [cx + dx * 4.4 + (0 if dx else e * 3.2), cy + dy * 4.4 + (0 if dy else e * 3.2), z, *CANDLE])
    G.put("glows", [cx, cy, z + 4.6, *(GOLD if seed % 3 else PALE), 60, 16, 0])
    return cx - dx * 3, cy - dy * 3


LEAF = [[0.30, 0.47, 0.20], [0.36, 0.52, 0.22], [0.25, 0.42, 0.20]]
BLOSSOM = [[0.96, 0.66, 0.76], [0.98, 0.76, 0.82], [0.93, 0.56, 0.70]]


def tree(G, x, y, z, h, crown, rnd, colors=LEAF, lean=1.2):
    """A garden tree: a barked trunk, a few boughs, and a clipped crown of rounded clumps."""
    lx, ly = rnd.uniform(-lean, lean), rnd.uniform(-lean, lean)
    top = (x + lx, y + ly, z + h)
    r = 0.25 + h * 0.035
    G.put("trunks", {"what": "a garden tree", "points": [[*top, r * 0.45], [x + lx * 0.5, y + ly * 0.5, z + h * 0.5, r * 0.75], [x, y, z - 0.3, r]], "bark": [0.42, 0.32, 0.25], "flare": 0.6})
    clumps = [(top[0], top[1], top[2] + crown * 0.25, crown * 0.72)]
    n = 5 + int(crown)
    for k in range(n):
        a = k / n * math.tau + rnd.uniform(-0.3, 0.3); q = crown * rnd.uniform(0.55, 0.8)
        px, py, pz = top[0] + math.cos(a) * q, top[1] + math.sin(a) * q, top[2] + crown * rnd.uniform(-0.25, 0.2)
        clumps.append((px, py, pz, crown * rnd.uniform(0.40, 0.55)))
        if k % 2 == 0:
            G.put("trunks", {"what": "a bough", "points": [[px, py, pz, r * 0.15], [(px + x + lx * 0.7) / 2, (py + y + ly * 0.7) / 2, z + h * 0.78, r * 0.3], [x + lx * 0.6, y + ly * 0.6, z + h * 0.62, r * 0.42]], "bark": [0.42, 0.32, 0.25]})
    c = colors[rnd.randrange(len(colors))]
    parts = [{"points": [[round(a, 2), round(b, 2), round(d, 2), round(e, 2)], [round(a + 0.1, 2), round(b, 2), round(d + e * 0.15, 2), round(e * 0.96, 2)]], "blend": round(crown * 0.10, 2)} for a, b, d, e in clumps]
    G.put("sculpts", {"what": "a tree's crown", "parts": parts, "color": c, "step": round(max(0.16, crown * 0.045), 3)})


def hedge(G, pts, z, h=2.3, r=0.85, color=LEAF[2]):
    """A clipped hedge along points: rounded, too high to see over."""
    for a, b in zip(pts, pts[1:]):
        G.put("sculpts", {"what": "a clipped hedge", "parts": [{"points": [[a[0], a[1], z + k, r], [b[0], b[1], z + k, r]], "blend": 0.5} for k in (r * 0.6, h * 0.55, h - r * 0.8)], "color": color, "step": 0.2})
        ax = abs(b[0] - a[0]) > abs(b[1] - a[1]); w = r * 0.55
        G.fill(min(a[0], b[0]) - (0 if ax else w), min(a[1], b[1]) - (w if ax else 0), z - 0.3, max(a[0], b[0]) + (0 if ax else w), max(a[1], b[1]) + (w if ax else 0), z + h * 0.72, "a clipped hedge", built=True)


def heap(G, x, y, z, r, rnd, color=(1.0, 0.74, 0.26)):
    """A heap of the king's gold."""
    parts = [{"points": [[x, y, z - r * 0.25, r * 0.62], [x, y, z + r * 0.18, r * 0.34]], "blend": r * 0.35}]
    for k in range(6):
        a = k / 6 * math.tau + rnd.uniform(-0.4, 0.4); q = r * rnd.uniform(0.45, 0.75); s = r * rnd.uniform(0.22, 0.36)
        parts.append({"points": [[x + math.cos(a) * q, y + math.sin(a) * q, z - s * 0.5, s], [x + math.cos(a) * q, y + math.sin(a) * q, z + s * 0.1, s * 0.7]], "blend": r * 0.25})
    G.put("sculpts", {"what": "a heap of the king's gold", "parts": parts, "color": list(color), "step": round(max(0.09, r * 0.05), 3)})
    G.put("glows", [x, y, z + r * 1.1, *GOLD, 40, 9, 0])
    G.d["unreached"].append({"box": [x - r * 1.3, y - r * 1.3, x + r * 1.3, y + r * 1.3], "above": z + 0.6, "why": "a heap of gold's top"})
