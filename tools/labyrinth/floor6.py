"""Writes Neverdeep's floor 6, Lanternhold, at full size (data/labyrinths/neverdeep-floor-6.json): a safe floor about
half a mile across, a whole town of an older people carved under the Cinder Forge, where no monsters come.

python3 floor6.py [neverdeep repo dir]

  The Market (west, hand-made: data/labyrinths/parts/floor-6-lanternhold-market.json): the stone door from floor 5,
      the broad stair, the market street, the well and the terraces. Its far door, the Low Gate, opens on the town.
  The Lantern Ward (middle): streets of carved houses, lit windows, lanterns strung across the lanes. Landmark: the
      Great Lantern on its post in the Lantern Square.
  The Lantern Lake (north): a still underground lake with piers and islands, paper lanterns floating on it. Landmark:
      the Lamp Isle and its tower.
  The Hold (east): the town's keep, a great hall of columns up a stair behind a gate, the Undying Fire at its end.
  The Glow Farms (south): fields of small glowing mushrooms under the False Sun, a cluster of warm crystals in the roof.
  The Undercity (far east): old, half-forgotten passages round the town's edge, dim and quiet. At their far end the
      Deep Gate, the way down to floor 7.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-6-lanternhold-market.json"))
F = Floor("The Neverdeep, floor 6: Lanternhold", 0.65, 606, base)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
rng = F.rng
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "remains", "mist", "arches", "pillars", "braziers", "stairs",
          "halls", "blocks", "rooms", "garlands", "stalls", "door_stones", "torches", "mushrooms"):
    F.d.setdefault(k, [])
FL = -150.0
WARM = [1.0, 0.6, 0.28]
AWNINGS = [[0.72, 0.2, 0.16], [0.26, 0.52, 0.24], [0.2, 0.36, 0.62], [0.8, 0.62, 0.2], [0.5, 0.28, 0.55]]


def fire(x, y, z):
    F.d["braziers"].append([x, y, z, *WARM])


def house(x, y, w, l, h, door_side, lit=True):
    """A carved stone house standing on the floor: walls, a doorway on door_side (x-, x+, y-, y+), a window in each
    other wall, a fire inside that shows through them."""
    F.add("blocks", {"what": "a house", "min": [x - w / 2, y - l / 2, FL - 1], "max": [x + w / 2, y + l / 2, FL + h], "fill": True})
    F.add("blocks", {"what": "inside a house", "min": [x - w / 2 + 1.2, y - l / 2 + 1.2, FL], "max": [x + w / 2 - 1.2, y + l / 2 - 1.2, FL + min(h - 1.5, 6.5)]})
    for side in ("x-", "x+", "y-", "y+"):
        sx = {"x-": -1, "x+": 1}.get(side, 0); sy = {"y-": -1, "y+": 1}.get(side, 0)
        cx, cy = x + sx * w / 2, y + sy * l / 2
        if side == door_side:
            F.add("blocks", {"what": "a house's doorway", "min": [cx - (1.6 if sx else 1.2), cy - (1.6 if sy else 1.2), FL], "max": [cx + (1.6 if sx else 1.2), cy + (1.6 if sy else 1.2), FL + 3.2]})
            # a torch beside the door
            F.d["torches"].append([cx + sx * 0.4 + (0 if sx else 2.2), cy + sy * 0.4 + (2.2 if sx else 0), FL + 2.6])
        else:
            F.add("blocks", {"what": "a house's window", "min": [cx - (1.6 if sx else 0.9), cy - (1.6 if sy else 0.9), FL + 2.4], "max": [cx + (1.6 if sx else 0.9), cy + (1.6 if sy else 0.9), FL + 4.0]})
    if lit:
        fire(x, y, FL)


F.places.append((440, 35, FL, 40, "the Market", "Market"))

# ---------------- the Lantern Ward (middle) ----------------
WX0, WY0, WX1, WY1 = 530, -90, 770, 160
SQ = (650, 35)
F.tunnel((516, 35, FL), (WX0 + 4, 35, FL), radius=3.5, carved=True)
F.add("blocks", {"what": "the cavern of the Lantern Ward", "min": [WX0, WY0, FL - 3], "max": [WX1, WY1, FL + 28], "rough": 1.2})
# bays dug out past the cavern's sides, so its walls don't run straight
BAYS = []
for _ in range(7):
    side = rng.randrange(4)
    a = rng.uniform(0.15, 0.85); d = rng.uniform(14, 30); L = rng.uniform(30, 60)
    if side < 2:
        x = WX0 + a * (WX1 - WX0); y0, y1 = (WY1 - 6, WY1 + d) if side == 0 else (WY0 - d, WY0 + 6)
        b = (x - L / 2, y0, x + L / 2, y1)
    else:
        y = WY0 + a * (WY1 - WY0); x0, x1 = (WX1 - 6, WX1 + d) if side == 2 else (WX0 - d, WX0 + 6)
        b = (x0, y - L / 2, x1, y + L / 2)
    if abs((b[1] + b[3]) / 2 - 35) < L / 2 + 8 and side >= 2:
        continue   # not across the ways in from the market and to the Hold
    F.add("blocks", {"what": "a bay of the Lantern Ward's cavern", "min": [b[0], b[1], FL - 3], "max": [b[2], b[3], FL + rng.uniform(16, 26)], "rough": 1.4})
    BAYS.append(b)
F.add("blocks", {"what": "the Ward's paved floor", "min": [WX0 + 2, WY0 + 2, FL - 4], "max": [WX1 - 2, WY1 - 2, FL], "fill": True})
for b in BAYS:
    F.add("blocks", {"what": "a bay's floor", "min": [b[0] + 2, b[1] + 2, FL - 4], "max": [b[2] - 2, b[3] - 2, FL], "fill": True})
for gx in range(WX0 + 32, WX1 - 10, 28):   # fire bowls down the main street, both sides
    if abs(gx - SQ[0]) > 24:
        fire(gx, 21.5, FL); fire(gx, 29.5, FL)
lots = {}
for i, gx in enumerate(range(WX0 + 18, WX1 - 10, 28)):
    for j, gy in enumerate(range(WY0 + 18, WY1 - 10, 28)):
        if math.dist((gx, gy), SQ) < 30 or (abs(gy - 35) < 14 and (gx < WX0 + 40 or gx > WX1 - 40)) or rng.random() < 0.15:
            continue
        w, l, h = rng.uniform(9, 21), rng.uniform(9, 21), rng.uniform(6, 15)
        gx, gy = gx + rng.uniform(-5, 5), gy + rng.uniform(-5, 5)   # not quite in rows
        if gy + l / 2 > 20 and gy - l / 2 < 31:   # keep the main street clear
            gy = gy - (gy + l / 2 - 20) if gy < 26 else gy + (31 - (gy - l / 2))
        dx, dy = SQ[0] - gx, SQ[1] - gy   # doors face the way to the square
        side = ("x+" if dx > 0 else "x-") if abs(dx) > abs(dy) else ("y+" if dy > 0 else "y-")
        house(gx, gy, w, l, h, side, lit=rng.random() < 0.8)
        lots[(i, j)] = (gx, gy, w, l, h)
for (i, j), (gx, gy, w, l, h) in lots.items():   # lanterns strung across the lanes, house to house
    n = lots.get((i, j + 1))
    if n and rng.random() < 0.55:
        z = FL + min(h, n[4]) - 0.6
        F.d["garlands"].append({"from": [gx, gy + l / 2, z], "to": [n[0], n[1] - n[3] / 2, z], "count": 7})
    n = lots.get((i + 1, j))
    if n and rng.random() < 0.3:
        z = FL + min(h, n[4]) - 0.6
        F.d["garlands"].append({"from": [gx + w / 2, gy, z], "to": [n[0] - n[2] / 2, n[1], z], "count": 7})
# the Lantern Square and the Great Lantern
F.d["pillars"].append({"at": [SQ[0], SQ[1], FL + 1], "radius": 1.2, "height": 14})
F.add("blocks", {"what": "the Great Lantern's cap", "min": [SQ[0] - 1.8, SQ[1] - 1.8, FL + 18.2], "max": [SQ[0] + 1.8, SQ[1] + 1.8, FL + 18.8], "fill": True})
F.d["glows"].append([SQ[0], SQ[1], FL + 16.6, 1.0, 0.68, 0.32, 1400, 85])
for (i, j), (gx, gy, w, l, h) in lots.items():
    if math.dist((gx, gy), SQ) < 48:
        F.d["garlands"].append({"from": [SQ[0], SQ[1], FL + 14.5], "to": [gx - math.copysign(w / 2, gx - SQ[0]) * 0, gy, FL + h - 0.6], "count": 10})
for k in range(6):
    a = k * math.pi / 3 + 0.3
    x, y = SQ[0] + math.cos(a) * 15, SQ[1] + math.sin(a) * 15
    F.d["stalls"].append({"at": [x, y, FL + 1], "facing": [-math.cos(a), -math.sin(a)], "width": 3.0, "color": AWNINGS[k % 5]})
for a in range(0, 360, 90):
    fire(SQ[0] + math.cos(math.radians(a)) * 6, SQ[1] + math.sin(math.radians(a)) * 6, FL)
F.places.append((SQ[0], SQ[1], FL, 20, "the Lantern Square and the Great Lantern", "Lantern Ward"))
F.places.append(((WX0 + WX1) / 2, (WY0 + WY1) / 2, FL, 100, "the Lantern Ward", "Lantern Ward"))

# ---------------- the Lantern Lake (north) ----------------
LX0, LY0, LX1, LY1 = 470, 175, 800, 390
F.corridor((650, WY1 - 2, FL), (650, LY0 + 4, FL), 7.0, 7.0, "the lane north to the lake")
F.add("blocks", {"what": "the cavern of the Lantern Lake", "min": [LX0 + 20, LY0, FL - 6], "max": [LX1 - 20, LY1 - 15, FL + 30], "rough": 1.6})
for _ in range(8):   # the cavern's edge, bay by bay, so the shore and walls wander
    x, y = rng.uniform(LX0, LX1), rng.uniform(LY0 + 40, LY1)
    w, l = rng.uniform(40, 90), rng.uniform(30, 70)
    F.add("blocks", {"what": "a bay of the Lantern Lake", "min": [max(LX0 - 10, x - w / 2), y - l / 2, FL - 6], "max": [min(LX1 + 10, x + w / 2), min(LY1 + 10, y + l / 2), FL + rng.uniform(18, 28)], "rough": 1.8})
F.d["pools"].append({"what": "the Lantern Lake", "center": [(LX0 + LX1) / 2, (LY0 + LY1 + 40) / 2, FL - 0.8], "size": [LX1 - LX0 + 30, LY1 - LY0]})
# the south shore: a beach of stone whose edge goes in and out
shore = []
x = LX0 + 20
while x < LX1 - 20:
    w = rng.uniform(25, 50); d = rng.uniform(18, 40)
    F.add("blocks", {"what": "the lake's south shore", "min": [x, LY0, FL - 7], "max": [min(x + w, LX1 - 20), LY0 + d, FL], "fill": True})
    shore.append((x + w / 2, LY0 + d))
    x += w
for x, y in shore[1::2]:   # a pier off every other stretch of shore
    F.add("blocks", {"what": "a pier", "min": [x - 1.6, y - 1, FL - 7], "max": [x + 1.6, y + 30, FL - 0.2], "fill": True})
    fire(x - 1.0, y + 29, FL - 0.2); fire(x + 1.0, y + 29, FL - 0.2)
PIER = shore[1::2]
ISLES = []
for x, y in scatter(rng, (LX0 + 30, LY0 + 90, LX1 - 30, LY1 - 30), 5, 70):
    for k in range(3):   # an island: a few rocks run together
        s_, t_ = rng.uniform(5, 14), rng.uniform(5, 14)
        ox, oy = rng.uniform(-6, 6), rng.uniform(-6, 6)
        F.add("blocks", {"what": "an island in the lake", "min": [x + ox - s_ / 2, y + oy - t_ / 2, FL - 7], "max": [x + ox + s_ / 2, y + oy + t_ / 2, FL + rng.uniform(0.3, 2.5)], "fill": True})
    ISLES.append((x, y))
li = (700, 320)
for ox, oy, hs, ht in ((0, 0, 11, 0.6), (-8, 5, 7, 0.4), (7, -6, 8, 0.5), (4, 9, 5, 1.4)):
    F.add("blocks", {"what": "the Lamp Isle", "min": [li[0] + ox - hs, li[1] + oy - hs, FL - 7], "max": [li[0] + ox + hs, li[1] + oy + hs, FL + ht], "fill": True})
for half, top in ((5, FL + 10), (3.6, FL + 17)):
    F.add("blocks", {"what": "the Lamp Isle's tower", "min": [li[0] - half, li[1] - half, FL], "max": [li[0] + half, li[1] + half, top], "fill": True})
for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    wx, wy = li[0] + dx * 3.6, li[1] + dy * 3.6
    F.add("blocks", {"what": "the lamp room's window", "min": [wx - (0.5 if dx else 1.1), wy - (1.1 if dx else 0.5), FL + 13.5], "max": [wx + (0.5 if dx else 1.1), wy + (1.1 if dx else 0.5), FL + 15.8]})
F.d["glows"].append([li[0], li[1], FL + 14.6, 1.0, 0.7, 0.35, 1300, 120])
for x, y in scatter(rng, (LX0 + 10, LY0 + 34, LX1 - 10, LY1 - 10), 45, 14):   # paper lanterns floating on the water
    F.d["glows"].append([x, y, FL - 0.3, 1.0, 0.62, 0.3, 35, 11])
F.places.append((li[0], li[1], FL, 14, "the Lamp Isle", "Lantern Lake"))
F.places.append(((LX0 + LX1) / 2, 290, FL, 120, "the Lantern Lake", "Lantern Lake"))

# ---------------- the Hold (east) ----------------
HX0, HY0, HX1, HY1 = 800, -30, 900, 100
hy = 35
F.corridor((WX1 - 4, hy, FL), (786, hy, FL), 9.0, 9.0, "the lane east to the Hold")
F.add("stairs", {"what": "the Hold's stair", "from": [786, hy, FL], "to": [HX0 + 2, hy, FL + 3], "width": 8, "height": 9})
F.add("blocks", {"what": "the Hold's great hall", "min": [HX0, HY0, FL + 3], "max": [HX1, HY1, FL + 34]})
F.d["arches"].append({"what": "the Hold's gate", "at": [HX0 + 1, hy, FL + 3], "facing": [1, 0], "width": 7, "height": 9})
for x in range(HX0 + 14, HX1 - 6, 13):
    for y in (hy - 28, hy + 28):
        F.d["pillars"].append({"at": [x, y, FL + 4], "radius": 2.0, "height": 0})
        fire(x, y + (3.5 if y < hy else -3.5), FL + 3)
F.add("blocks", {"what": "the council table", "min": [835, hy - 2.2, FL + 3], "max": [875, hy + 2.2, FL + 4.0], "fill": True})
F.add("blocks", {"what": "the Undying Fire's hearth", "min": [HX1, hy - 8, FL + 3], "max": [HX1 + 7, hy + 8, FL + 16]})
for dy in (-5, -2.5, 0, 2.5, 5):
    fire(HX1 + 3.5, hy + dy, FL + 3)
F.d["glows"].append([HX1 + 4, hy, FL + 10, 1.0, 0.55, 0.22, 1200, 95])
F.places.append(((HX0 + HX1) / 2, hy, FL + 3, 50, "the Hold", "Hold"))
F.places.append((HX1, hy, FL + 3, 6, "the Undying Fire", "Hold"))

# ---------------- the Glow Farms (south) ----------------
GX0, GY0, GX1, GY1 = 500, -340, 800, -125
F.corridor((650, WY0 + 2, FL), (650, GY1 - 4, FL), 7.0, 7.0, "the lane south to the farms")
F.add("blocks", {"what": "the cavern of the Glow Farms", "min": [GX0, GY0, FL - 3], "max": [GX1, GY1, FL + 32], "rough": 1.4})
F.add("blocks", {"what": "the farms' level ground", "min": [GX0 + 2, GY0 + 2, FL - 4], "max": [GX1 - 2, GY1 - 2, FL], "fill": True})
FIELD = [[0.55, 1.0, 0.5], [0.4, 0.9, 0.9], [1.0, 0.85, 0.4]]
for x in range(GX0 + 20, GX1 - 15, 34):
    for y in range(GY0 + 20, GY1 - 15, 34):
        c = FIELD[rng.randrange(3)]
        for k in range(14):   # one field: a plot of small mushrooms in rows
            px, py = x + (k % 7) * 3.6 - 11, y + (k // 7) * 9 - 4.5
            h = rng.uniform(0.9, 1.8)
            F.d["mushrooms"].append([round(px, 2), round(py, 2), FL, round(h, 2), round(h * 0.45, 2), *c])
F.d["crystals"].append({"at": [650, -232, FL + 31], "count": 16, "size": 5.0, "color": [0.55, 0.42, 0.22], "down": True})
F.d["glows"].append([650, -232, FL + 27, 1.0, 0.82, 0.5, 2600, 180])
for x, y in ((540, -160), (760, -300), (540, -300)):
    house(x, y, 16, 12, 9, "y+" if y < -200 else "y-")
F.places.append((650, -232, FL, 100, "the Glow Farms", "Glow Farms"))

# ---------------- the Undercity (far east) ----------------
UX0, UY0, S = 930, -310, 30
cells = [(i, j) for i in range(5) for j in range(24) if UY0 + j * S <= 380]
U = [(UX0 + i * S, UY0 + j * S, FL) for i, j in cells]
for a, b in maze(rng, U, extra=0.12, max_len=S * 1.05):
    F.corridor(U[a], U[b], 3.0, 4.0, "an Undercity passage")
ufire = set()
for p in U:
    if rng.random() < 0.18:
        F.add("blocks", {"what": "an Undercity cellar", "min": [p[0] - 5, p[1] - 5, FL], "max": [p[0] + 5, p[1] + 5, FL + 4.5]})
    if rng.random() < 0.08:
        fire(p[0] + 1.2, p[1] + 1.2, FL)
        ufire.add(p)
F.tunnel((HX1 - 30, HY1 - 4, FL + 3), (HX1 - 30, HY1 + 20, FL), radius=2.6, carved=True)
F.corridor((HX1 - 30, HY1 + 20, FL), (UX0, HY1 + 20, FL), 3.0, 4.0, "a back way from the Hold")
F.corridor((LX1 - 4, 300, FL), (UX0, 300, FL), 3.0, 4.0, "an old way from the lake")
F.corridor((GX1 - 4, -250, FL), (UX0, -250, FL), 3.0, 4.0, "an old way from the farms")
F.places.append((UX0 + 2 * S, 30, FL, 100, "the Undercity", "Undercity"))
dg = (UX0 + 4 * S + 40, UY0)
F.corridor((UX0 + 4 * S, UY0, FL), dg, 5.0, 7.0, "the way to the Deep Gate")
F.d["door_stones"].append({"at": [dg[0] - 2, dg[1] + 5.2, FL + 3.4], "facing": [1, 0], "radius": 3.4})
F.add("blocks", {"what": "the Deep Gate's hall", "min": [dg[0] - 1, dg[1] - 3, FL], "max": [dg[0] + 30, dg[1] + 3, FL + 6]})
F.d["arches"].append({"what": "the Deep Gate", "at": [dg[0] - 6, dg[1], FL], "facing": [1, 0], "width": 5.2, "height": 7})
fire(dg[0] - 8, dg[1] - 2, FL); fire(dg[0] - 8, dg[1] + 2, FL)
F.places.append((dg[0], dg[1], FL, 6, "the Deep Gate, the way down to floor 7", "Undercity"))

# ---------------- views ----------------
lp = min(PIER, key=lambda p: abs(p[0] - li[0]))
uc = next(p for p in U[3:] if p not in ufire and (p[0], p[1] + S, FL) in U and (p[0], p[1] + S, FL) not in ufire and p[1] > 0)
F.d["views"].update({
    "ward": {"eye": [WX0 + 46, 26, FL + 1.7], "look": [SQ[0], SQ[1], FL + 8]},
    "square": {"eye": [SQ[0] - 22, SQ[1] - 10, FL + 1.7], "look": [SQ[0], SQ[1], FL + 10]},
    "lake": {"eye": [lp[0], lp[1] + 22, FL + 1.5], "look": [li[0], li[1], FL + 7]},
    "hold": {"eye": [HX0 + 6, hy + 4, FL + 4.7], "look": [HX1, hy, FL + 9]},
    "farms": {"eye": [650, GY1 - 8, FL + 1.7], "look": [650, -232, FL + 8]},
    "undercity": {"eye": [uc[0], uc[1], FL + 1.7], "look": [uc[0], uc[1] + 30, FL + 1.7]},
    "deep-gate": {"eye": [dg[0] - 26, dg[1] - 0.8, FL + 1.7], "look": [dg[0], dg[1], FL + 3]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-6.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
