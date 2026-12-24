"""Writes Neverdeep's floor 6, Lanternhold, at full size (data/labyrinths/neverdeep-floor-6.json): a safe floor about
a mile across, a whole town of an older people carved under the Cinder Forge, where no monsters come.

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
  The High Town (north): houses on five terraces up a cavern's slope. Landmark: the Temple of the Lamp at the top.
  The Guild Quarter (far south): workshop lanes. Landmark: the Proving Pit, where delvers train.
  The Chasm Docks (east): an underground river far below, docks reached by ladders. Landmark: the Great Bridge.
  The Far Bank (beyond the chasm): the Lamplighters' Road, lit all the way, to two places:
    the Old Town (north-east), the first Lanternhold, left dark after a roof fall: ruined streets closed by fallen rock,
      with one lit cross of streets, the Lamp Walk. Landmark: the Founders' Lamp, never lit again, in a shaft of light.
    the Mushroom Orchards (south-east), caves of tended mushrooms in rows, a keeper's hut in each. Landmark: the Cold Spring.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-6-lanternhold-market.json"))
F = Floor("The Neverdeep, floor 6: Lanternhold", 0.65, 606, base)
F.solid = True   # full size: no hollows left in the rock under the caves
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


HOUSES = []


def eave(h):
    """How high a house's eaves come (as the viewer builds it): two storeys from 7.5 m up, each at most 3.5 m."""
    h = min(h, 10.0)
    n = 2 if h >= 7.5 else 1
    return 0.7 + n * min((h - 0.7) / n, 3.5)


def house(x, y, w, l, h, door_side, lit=True, z=None, open=False):
    """A town house standing on the floor: a stone footing, plastered walls in a timber frame (two storeys when it's
    tall enough), shuttered windows lit from inside, a door on door_side (x-, x+, y-, y+) with a lamp beside it, a
    steep tiled roof and a chimney. The viewer builds it (houses)."""
    Z = FL if z is None else z
    # never into another house: shrink a little to fit, or leave the lot empty (each upper storey juts 0.45 m)
    def clash(w, l):
        for o in HOUSES:
            if abs(o["at"][2] - (Z + 1.0)) > 3:
                continue
            ox, oy = o["at"][0], o["at"][1]
            if abs(ox - x) < (o["size"][0] + w * 0.8) / 2 + 1.6 and abs(oy - y) < (o["size"][1] + l * 0.8) / 2 + 1.6:
                return True
        return False
    for _ in range(6):
        if not clash(w, l):
            break
        w, l = w * 0.9, l * 0.9
    else:
        return False
    if w * 0.8 < 6 or l * 0.8 < 6:
        return False
    HOUSES.append({"what": "a house", "at": [x, y, Z + 1.0], "size": [w * 0.8, l * 0.8, min(h, 10.0)], "door": door_side, "lit": lit, "seed": len(HOUSES) * 7 + 3})
    # rooms inside you can walk into (glass windows, the door shut or ajar): every house but about one in seven, which
    # stay locked; a two-storey house of a middling size gets the full layout, the rest a cottage room (and a loft)
    sw, sl = w * 0.8, l * 0.8
    lockd = (int(x * 7.3 + y * 13.1) % 7) == 0
    if open or (sw >= 5.0 and sl >= 5.0 and not lockd):
        HOUSES[-1]["open"] = True
    if open:   # the house shown first: its door stands open
        HOUSES[-1]["door_open"] = True
    return True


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
        if math.dist((gx, gy), SQ) < 46 or (abs(gy - 35) < 14 and (gx < WX0 + 40 or gx > WX1 - 40)) or rng.random() < 0.15:
            continue
        w, l, h = rng.uniform(9, 21), rng.uniform(9, 21), rng.uniform(6, 15)
        gx, gy = gx + rng.uniform(-5, 5), gy + rng.uniform(-5, 5)   # not quite in rows
        if gy + l / 2 > 20 and gy - l / 2 < 31:   # keep the main street clear
            gy = gy - (gy + l / 2 - 20) if gy < 26 else gy + (31 - (gy - l / 2))
        dx, dy = SQ[0] - gx, SQ[1] - gy   # doors face the way to the square
        side = ("x+" if dx > 0 else "x-") if abs(dx) > abs(dy) else ("y+" if dy > 0 else "y-")
        if house(gx, gy, w, l, h, side, lit=rng.random() < 0.8):
            lots[(i, j)] = (gx, gy, HOUSES[-1]["size"][0] / 0.8, HOUSES[-1]["size"][1] / 0.8, h)
for (i, j), (gx, gy, w, l, h) in lots.items():   # lanterns strung across the lanes, house to house
    n = lots.get((i, j + 1))
    if n and rng.random() < 0.55:
        z = FL + min(eave(h), eave(n[4])) - 0.6
        F.d["garlands"].append({"from": [gx, gy + l / 2, z], "to": [n[0], n[1] - n[3] / 2, z], "count": 7})
    n = lots.get((i + 1, j))
    if n and rng.random() < 0.3:
        z = FL + min(eave(h), eave(n[4])) - 0.6
        F.d["garlands"].append({"from": [gx + w / 2, gy, z], "to": [n[0] - n[2] / 2, n[1], z], "count": 7})
# the Lantern Square, closed in on all sides by tall houses facing it, with a gap for the lane north and the lane
# south, and the main street running through its south part east to west
for dx, dy, side in [(-14, 27, "y-"), (14, 27, "y-"), (-13.5, -27, "y+"), (13.5, -27, "y+"),
                     (27.5, 13, "x-"), (-27.5, 13, "x+"), (27.5, -27, "x-"), (-27.5, -27, "x+")]:
    house(SQ[0] + dx, SQ[1] + dy, 15, 15, rng.uniform(11, 14), side, lit=True, open=(dx, dy) == (14, 27))
    lots[(1000 + dx, 1000 + dy)] = (SQ[0] + dx, SQ[1] + dy, 15, 15, 10)
# the Great Lantern
F.d["pillars"].append({"at": [SQ[0], SQ[1], FL + 1], "radius": 1.2, "height": 14})
F.add("blocks", {"what": "the Great Lantern's cap", "min": [SQ[0] - 1.1, SQ[1] - 1.1, FL + 18.6], "max": [SQ[0] + 1.1, SQ[1] + 1.1, FL + 19.0], "fill": True})
F.d["glows"].append([SQ[0], SQ[1], FL + 15.6, 1.0, 0.68, 0.32, 420, 70])
for (i, j), (gx, gy, w, l, h) in lots.items():
    if math.dist((gx, gy), SQ) < 48:
        # to the middle of the house's face towards the square, under its eaves (never into the house)
        dx, dy = SQ[0] - gx, SQ[1] - gy
        t = min((w * 0.4 + 0.3) / abs(dx) if dx else 1e9, (l * 0.4 + 0.3) / abs(dy) if dy else 1e9)
        F.d["garlands"].append({"from": [SQ[0], SQ[1], FL + 14.5], "to": [gx + dx * t, gy + dy * t, FL + eave(h) - 0.5], "count": 10})
for k in range(6):
    a = k * math.pi / 3 + 0.3
    x, y = SQ[0] + math.cos(a) * 15, SQ[1] + math.sin(a) * 15
    F.d["stalls"].append({"at": [x, y, FL + 1], "facing": [-math.cos(a), -math.sin(a)], "width": 3.0, "color": AWNINGS[k % 5]})
for a in range(0, 360, 90):
    fire(SQ[0] + math.cos(math.radians(a)) * 6, SQ[1] + math.sin(math.radians(a)) * 6, FL)
F.places.append((SQ[0], SQ[1], FL, 20, "the Lantern Square and the Great Lantern", "Lantern Ward"))
F.places.append(((WX0 + WX1) / 2, (WY0 + WY1) / 2, FL, 100, "the Lantern Ward", "Lantern Ward"))
F.d.setdefault("paving", []).append({"what": "the Lantern Ward's cobbled streets and square", "min": [WX0 + 2, WY0 + 2], "max": [WX1 - 2, WY1 - 2]})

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

# ================= the outer floor (a mile across): drawn from a second stream, so the middle stays as it was ======
import random  # noqa: E402
r2 = random.Random(6066)

# ---------------- the High Town (north): houses on terraces climbing a cavern's slope ----------------
TX0, TY0, TX1 = 460, 440, 900
F.cave((TX0 + TX1) / 2, 640, FL, 230, "the cavern of the High Town", "High Town", rough=0.2, height=46)
TERR = []
for k in range(5):   # five terraces, each 6 m above the last, going north
    y0, y1, z = TY0 + k * 70, TY0 + k * 70 + 70, FL + k * 6.0
    F.add("blocks", {"what": f"a terrace of the High Town, {k + 1} up", "min": [TX0, y0, FL - 4], "max": [TX1, y1, z], "fill": True}) if k else None
    for x in range(TX0 + 22, TX1 - 15, 30):
        if r2.random() < 0.8:
            house(x + r2.uniform(-4, 4), y0 + 40 + r2.uniform(-4, 4), r2.uniform(11, 17), r2.uniform(11, 16), r2.uniform(7, 12), "y-", lit=r2.random() < 0.85, z=z)
    for x in range(TX0 + 40, TX1 - 20, 90):   # a stair up to the next terrace
        if k < 4:
            F.add("stairs", {"what": "a stair between terraces", "from": [x, y1 - 14, z], "to": [x, y1 + 1, z + 6], "width": 4, "height": 5})
        fire(x - 3, y0 + 12, z); fire(x + 3, y0 + 12, z)
    for x in range(TX0 + 30, TX1 - 30, 60):
        F.d["garlands"].append({"from": [x, y0 + 8, z + 6], "to": [x + 30, y0 + 8, z + 6], "count": 8})
    TERR.append((TX0 + 200, y0 + 20, z))
tl = ((TX0 + TX1) / 2, TY0 + 4 * 70 + 45, FL + 24)
F.add("blocks", {"what": "the Temple of the Lamp", "min": [tl[0] - 24, tl[1] - 16, tl[2]], "max": [tl[0] + 24, tl[1] + 16, tl[2] + 18]})
for x in range(int(tl[0] - 18), int(tl[0] + 19), 9):
    for y in (tl[1] - 10, tl[1] + 10):
        F.d["pillars"].append({"at": [x, y, tl[2] + 1], "radius": 1.2, "height": 0})
F.d["arches"].append({"what": "the Temple of the Lamp's door", "at": [tl[0], tl[1] - 16, tl[2]], "facing": [0, -1], "width": 6, "height": 9})
F.d["glows"].append([tl[0], tl[1] + 6, tl[2] + 6, 1.0, 0.75, 0.4, 1600, 70])
F.d["crystals"].append({"at": [tl[0], tl[1] + 6, tl[2]], "count": 10, "size": 2.6, "color": [1.0, 0.72, 0.35]})
F.d["glows"].append([(TX0 + TX1) / 2, 640, FL + 44, 1.0, 0.7, 0.4, 2600, 260])
F.places.append((tl[0], tl[1], tl[2], 20, "the Temple of the Lamp", "High Town"))
F.places.append(((TX0 + TX1) / 2, 600, FL, 220, "the High Town", "High Town"))
F.corridor((LX0 + 40, LY1 - 4, FL), (LX0 + 40, TY0 + 4, FL), 6.0, 7.0, "a lane from the lake up to the High Town")
F.corridor((LX1 - 40, LY1 - 4, FL), (LX1 - 40, TY0 + 4, FL), 6.0, 7.0, "a lane from the lake up to the High Town")

# ---------------- the Guild Quarter (far south): workshops, and the Proving Pit where delvers train ----------------
GQ = carved_grid(F, r2, 480, -980, 10, 8, 34, FL, "a guild lane", "Guild Quarter", width=7.0, height=9.0, room=0.0)
for x, y, z in GQ:
    if r2.random() < 0.65:
        side = r2.choice(("x-", "x+", "y-", "y+"))
        dx = {"x-": 11, "x+": -11}.get(side, 0); dy = {"y-": 11, "y+": -11}.get(side, 0)
        F.add("blocks", {"what": "a guild hall", "min": [x + dx - 8, y + dy - 8, FL], "max": [x + dx + 8, y + dy + 8, FL + 8]})
        fire(x + dx, y + dy, FL)
        F.d["stalls"].append({"at": [x + dx * 0.5, y + dy * 0.5, FL + 1], "facing": [-dx / 11 if dx else 0, -dy / 11 if dy else 0], "width": 3.0, "color": r2.choice(AWNINGS)})
pp = (820, -760)
F.cave(pp[0], pp[1], FL, 36, "the Proving Pit", "Guild Quarter", rough=0.05, height=24)
F.add("blocks", {"what": "the Proving Pit, dug down", "min": [pp[0] - 31, pp[1] - 31, FL - 4], "max": [pp[0] + 31, pp[1] + 31, FL]})
for k, rr in enumerate((18, 22.5, 27, 31.5)):   # tiers of seats stepping up round the pit to the floor
    for a in range(0, 360, 8):
        x, y = pp[0] + math.cos(math.radians(a)) * rr, pp[1] + math.sin(math.radians(a)) * rr
        F.add("blocks", {"what": "a tier of seats", "min": [x - 2.6, y - 2.6, FL - 5], "max": [x + 2.6, y + 2.6, FL - 3 + k * 1.0], "fill": True})
for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):   # the corners back up to the floor
    F.add("blocks", {"what": "the floor round the pit", "min": [pp[0] + dx * 31 - (8 if dx > 0 else 0), pp[1] + dy * 31 - (8 if dy > 0 else 0), FL - 5], "max": [pp[0] + dx * 31 + (8 if dx < 0 else 0), pp[1] + dy * 31 + (8 if dy < 0 else 0), FL], "fill": True})
for a in range(0, 360, 45):
    fire(pp[0] + math.cos(math.radians(a)) * 31, pp[1] + math.sin(math.radians(a)) * 31, FL)
F.d["glows"].append([pp[0], pp[1], FL + 20, 1.0, 0.7, 0.4, 1000, 60])
F.places.append((pp[0], pp[1], FL, 18, "the Proving Pit", "Guild Quarter"))
F.places.append((630, -860, FL, 160, "the Guild Quarter", "Guild Quarter"))
F.corridor((650, GY0 + 4, FL), (650, -980 + 7 * 34, FL), 7.0, 8.0, "the lane south from the farms")
connect(F, (pp[0] - 36, pp[1], FL), nearest(GQ, (pp[0] - 60, pp[1])), carved=True)
connect(F, (UX0, UY0, FL), (pp[0] + 30, pp[1] + 20, FL), carved=True)

# ---------------- the Chasm Docks (far east): a river far below the town, reached by stairs and lifts ----------------
CDX, CDY0, CDY1 = 1260, -320, 420
F.add("blocks", {"what": "the chasm", "min": [CDX - 30, CDY0, FL - 50], "max": [CDX + 30, CDY1, FL + 28], "rough": 1.5})
F.add("blocks", {"what": "the chasm's riverbed", "min": [CDX - 30, CDY0, FL - 54], "max": [CDX + 30, CDY1, FL - 50], "fill": True})
F.d["pools"].append({"what": "the underground river", "center": [CDX, (CDY0 + CDY1) / 2, FL - 48], "size": [40, CDY1 - CDY0]})
F.add("blocks", {"what": "the Great Bridge", "min": [CDX - 32, 40, FL - 6], "max": [CDX + 32, 54, FL], "fill": True})
for x in range(CDX - 28, CDX + 29, 14):
    fire(x, 41.5, FL); fire(x, 52.5, FL)
for k, y in enumerate(range(CDY0 + 40, CDY1 - 30, 110)):   # docks on the river, stairs down the chasm wall to each
    side = 1 if k % 2 else -1
    F.add("blocks", {"what": "a dock", "min": [CDX + side * 30 - (16 if side > 0 else 0), y - 10, FL - 54], "max": [CDX + side * 30 + (0 if side < 0 else 0) + (0 if side > 0 else 16), y + 10, FL - 47.5], "fill": True})
    F.d["ladders"] = F.d.get("ladders", [])
    F.d["ladders"].append({"top": [CDX + side * 29.4, y, FL], "depth": 47, "toward": [-side, 0]})
    fire(CDX + side * 26, y, FL - 47.5)
    F.d["glows"].append([CDX, y, FL - 40, 0.9, 0.7, 0.45, 500, 60])
F.d["mist"].append({"what": "mist over the river", "center": [CDX, (CDY0 + CDY1) / 2, FL - 45], "half": [28, (CDY1 - CDY0) / 2, 4], "density": 0.03, "color": [0.7, 0.7, 0.75]})
F.places.append((CDX, 47, FL, 20, "the Great Bridge", "Chasm Docks"))
F.places.append((CDX, 50, FL - 48, 300, "the Chasm Docks", "Chasm Docks"))
connect(F, (UX0 + 4 * S, 47, FL), (CDX - 32, 47, FL), carved=True, wander=3)
connect(F, (CDX + 32, 47, FL), (CDX + 120, 47, FL), carved=True, wander=6)
F.cave(CDX + 140, 47, FL, 18, "a watch post beyond the chasm", "Chasm Docks", rough=0.15)
fire(CDX + 140, 47, FL)

# ---------------- the Far Bank (beyond the chasm, east): the Lamplighters' Road, the Old Town, the Mushroom Orchards ----------------
FB = (CDX + 140, 47, FL)   # the watch post at the far end of the Great Bridge


def road(a, b, every=26.0, wander=5):
    """The Lamplighters' Road: a carved road between two places, a lamp every so often along its line."""
    connect(F, a, b, carved=True, radius=3.4, wander=wander)
    n = max(1, int(math.dist(a[:2], b[:2]) / every))
    for k in range(1, n):
        t = k / n
        F.d["torches"].append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, FL + 2.6])


def ruin(x, y, w, l, h, door_side):
    """A house of the Old Town, roofless and dark: its walls stand, its doorway open, rubble inside."""
    F.add("blocks", {"what": "a ruined house", "min": [x - w / 2, y - l / 2, FL - 1], "max": [x + w / 2, y + l / 2, FL + h], "fill": True})
    F.add("blocks", {"what": "inside a ruined house", "min": [x - w / 2 + 1.2, y - l / 2 + 1.2, FL], "max": [x + w / 2 - 1.2, y + l / 2 - 1.2, FL + h + 1]})
    sx = {"x-": -1, "x+": 1}.get(door_side, 0); sy = {"y-": -1, "y+": 1}.get(door_side, 0)
    cx, cy = x + sx * w / 2, y + sy * l / 2
    F.add("blocks", {"what": "a ruined doorway", "min": [cx - (1.6 if sx else 1.4), cy - (1.6 if sy else 1.4), FL], "max": [cx + (1.6 if sx else 1.4), cy + (1.6 if sy else 1.4), FL + 3.4]})
    if r2.random() < 0.5:   # a wall half fallen
        F.add("blocks", {"what": "a fallen wall", "min": [x - w / 2 - 0.5, y - l / 2 - 0.5 if sy >= 0 else y, FL + h * 0.4], "max": [x + w / 2 + 0.5, y if sy >= 0 else y + l / 2 + 0.5, FL + h + 1]})
        for _ in range(3):   # its stones heaped at its foot
            F.d["rocks"].append([x + r2.uniform(-w, w) * 0.4, y + (-l / 2 - 1.5 if sy >= 0 else l / 2 + 1.5), FL, r2.uniform(0.9, 1.5)])
    F.d["rocks"].append([x + r2.uniform(-w, w) * 0.25, y + r2.uniform(-l, l) * 0.25, FL, r2.uniform(0.8, 1.6)])


# the Old Town (north-east): the first Lanternhold, left after a roof fall; ruined streets in a great dark cavern
OT = (1690, 560)
F.cave(OT[0], OT[1], FL, 230, "the cavern of the Old Town", "Old Town", rough=0.2, height=40)
for i in range(-6, 7):
    for j in range(-6, 7):
        x, y = OT[0] + i * 34 + r2.uniform(-5, 5), OT[1] + j * 34 + r2.uniform(-5, 5)
        if math.dist((x, y), OT) > 190 or math.dist((x, y), OT) < 40 or r2.random() < 0.3:
            continue
        ruin(x, y, r2.uniform(11, 18), r2.uniform(11, 16), r2.uniform(5, 10), r2.choice(("x-", "x+", "y-", "y+")))
        if r2.random() < 0.45:   # a lamplighters' fire left burning in the street
            fire(x + 12, y + r2.uniform(-4, 4), FL)
# where the roof came down: heaps of fallen rock that close streets, so the old town is a maze
for _ in range(16):
    a, d = r2.uniform(0, 2 * math.pi), r2.uniform(50, 200)
    x, y = OT[0] + math.cos(a) * d, OT[1] + math.sin(a) * d
    for _ in range(r2.randint(4, 8)):
        F.d["rocks"].append([x + r2.uniform(-12, 12), y + r2.uniform(-12, 12), FL + r2.uniform(-2, 2), r2.uniform(3, 7)])
# the Founders' Lamp in the old square: a great lamp on a stone post, never lit again; a little pale light from a crack
F.add("blocks", {"what": "the old square", "min": [OT[0] - 34, OT[1] - 34, FL - 0.5], "max": [OT[0] + 34, OT[1] + 34, FL + 1.0], "fill": True})
F.d["pillars"].append({"at": [OT[0], OT[1], FL + 1], "radius": 1.6, "height": 14})
F.d["crystals"].append({"at": [OT[0], OT[1], FL + 15], "count": 8, "size": 2.2, "color": [0.35, 0.4, 0.5]})
F.d["glows"].append([OT[0], OT[1], FL + 36, 0.6, 0.7, 0.9, 900, 120])
F.d["mist"].append({"what": "dust in the light over the old square", "center": [OT[0], OT[1], FL + 18], "half": [6, 6, 18], "density": 0.04, "color": [0.7, 0.75, 0.85]})
for a in range(0, 360, 60):   # the lamplighters keep a ring of fires round the old square
    fire(OT[0] + math.cos(math.radians(a)) * 30, OT[1] + math.sin(math.radians(a)) * 30, FL + 1.0)
for _ in range(16):   # faint light through other cracks in the roof
    a, d = r2.uniform(0, 2 * math.pi), r2.uniform(50, 190)
    F.d["glows"].append([OT[0] + math.cos(a) * d, OT[1] + math.sin(a) * d, FL + 22, 0.55, 0.65, 0.85, 900, 130])
# the Lamp Walk: the one way the lamplighters keep lit through the ruins, a cross of streets to the old square;
# off it the town is dark. The fallen rock is cleared from it.
WALK = [(OT[0] + 17, OT[1] + d) for d in range(-190, 191, 4)] + [(OT[0] + d, OT[1] + 17) for d in range(-190, 191, 4)]
F.d["rocks"] = [r for r in F.d["rocks"] if not any(math.dist(r[:2], w) < r[3] + 3.0 for w in WALK if abs(w[0] - r[0]) < 12 and abs(w[1] - r[1]) < 12)]
for d in range(-180, 181, 22):
    if abs(d) > 36:
        fire(OT[0] + 13.5, OT[1] + d, FL); fire(OT[0] + d, OT[1] + 13.5, FL)
F.places.append((OT[0], OT[1], FL, 20, "the Founders' Lamp", "Old Town"))
F.places.append((OT[0], OT[1], FL, 230, "the Old Town", "Old Town"))

# the Mushroom Orchards (south-east): caves of tended giant mushrooms in rows, the town's food
MO = cave_maze(F, r2, (1440, -900, 1960, -180), FL, 12, 120, 22, 36, "an orchard cave", "Mushroom Orchards", rough=0.15, zvar=1.0, tunnel=3.2, height=0.8)
CAPS = [[0.95, 0.55, 0.25], [0.85, 0.8, 0.35], [0.9, 0.45, 0.4]]
for x, y, z, r in MO:
    col = r2.choice(CAPS)
    for u in range(-int(r * 0.6), int(r * 0.6) + 1, 9):   # rows of mushrooms, as an orchard is planted, a walk between rows
        for v in range(-int(r * 0.6), int(r * 0.6) + 1, 6):
            if u * u + v * v < (r * 0.62) ** 2 and math.dist((x + u, y + v), (x + r * 0.55, y - r * 0.55)) > 9 and (r < 30 or u * u + v * v > 160):
                F.d["mushrooms"].append([x + u + r2.uniform(-0.5, 0.5), y + v + r2.uniform(-0.5, 0.5), z, r2.uniform(2.6, 4.2), r2.uniform(1.4, 2.2), *col])
    house(x + r * 0.55, y - r * 0.55, 8, 8, 5.5, "x-", z=z)   # the keeper's hut
    F.d["glows"].append([x, y, z + r * 0.75, *col, 220, r * 1.4])
cs = max(MO, key=lambda c: c[3])
F.add("blocks", {"what": "the Cold Spring", "min": [cs[0] - 9, cs[1] - 9, cs[2] - 2.5], "max": [cs[0] + 9, cs[1] + 9, cs[2] + 0.3], "rough": 0.8})
F.d["pools"].append({"what": "the Cold Spring", "center": [cs[0], cs[1], cs[2] - 0.3], "size": [18, 18]})
F.d["glows"].append([cs[0], cs[1], cs[2] - 1.0, 0.6, 0.85, 1.0, 900, 40])
F.d["mist"].append({"what": "cold mist off the spring", "center": [cs[0], cs[1], cs[2] + 1.5], "half": [10, 10, 1.6], "density": 0.05, "color": [0.8, 0.9, 1.0]})
F.places.append((cs[0], cs[1], cs[2], 12, "the Cold Spring", "Mushroom Orchards"))
F.places.append((1700, -540, FL, 300, "the Mushroom Orchards", "Mushroom Orchards"))

# the Lamplighters' Road: from the watch post north to the Old Town, south to the orchards, and on round the far bank
road((FB[0] + 18, FB[1], FL), (OT[0] - 200, OT[1] - 120, FL))
road((FB[0], FB[1] - 18, FL), nearest(MO, (FB[0] + 60, -200))[:3])
road((OT[0] + 120, OT[1] - 190, FL), nearest(MO, (1880, -200))[:3], wander=8)
F.places.append((1600, 47, FL, 30, "the Lamplighters' Road", "Far Bank"))

# a street of the Old Town clear of fallen rock for 50 m, to look along
def clear(x, y0, y1):
    return all(not (abs(r[0] - x) < r[3] + 2.5 and min(y0, y1) - r[3] < r[1] < max(y0, y1) + r[3]) for r in F.d["rocks"])


osx, osy = next((OT[0] + i * 34 + 17, OT[1] + j) for j in (110, 140, 80, -60, -90) for i in (0, 1, -1, 2, -2, 3, -3)
                if clear(OT[0] + i * 34 + 17, OT[1] + j, OT[1] + j - 50 * (1 if j > 0 else -1)))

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
F.d["views"].update({
    "high-town": {"eye": [(TX0 + TX1) / 2 - 40, TY0 + 34, FL + 1.7], "look": [tl[0], tl[1], tl[2] + 4]},
    "temple": {"eye": [tl[0] - 4, tl[1] - 12, tl[2] + 1.7], "look": [tl[0], tl[1] + 8, tl[2] + 3]},
    "proving-pit": {"eye": [pp[0] - 20, pp[1] - 2, FL - 0.5], "look": [pp[0] + 10, pp[1] + 2, FL - 3], "float": True},
    "great-bridge": {"eye": [CDX, 53.5, FL + 1.7], "look": [CDX, 170, FL - 46], "float": True},
    "old-streets": {"eye": [OT[0] + 17, OT[1] + 130, FL + 1.7], "look": [OT[0] + 17, OT[1], FL + 5], "float": True},
    "old-town": {"eye": [OT[0] - 26, OT[1] - 22, FL + 2.7], "look": [OT[0], OT[1], FL + 10], "float": True},
    "orchards": {"eye": [cs[0] - cs[3] * 0.5, cs[1] - 4, cs[2] + 1.7], "look": [cs[0], cs[1], cs[2] + 2], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-6.json"
F.d["houses"] = HOUSES
# the Lantern Ward's roof: lumen crystals grown in it, a cool light over the warm streets
r6 = random.Random(6061)
for k in range(14):
    x, y = r6.uniform(WX0 + 20, WX1 - 20), r6.uniform(WY0 + 20, WY1 - 20)
    F.d["crystals"].append({"at": [x, y, FL + 27.5], "count": r6.randint(5, 9), "size": r6.uniform(1.2, 2.4), "color": [0.45, 0.75, 1.0], "down": True})
    F.d["glows"].append([x, y, FL + 22, 0.45, 0.7, 1.0, 260, 45])
F.d["ambient"] = [0.05, 0.065, 0.1]
F.d["rock_tint"] = [0.8, 0.74, 0.68]
F.d["haze"] = [0.07, 0.08, 0.12, 0.004]

# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.facing_in, G.came_from = 0, "neverdeep-floor-5"
START = (386, 35, -135.4)
go = G.bend([(925, -320, 1056, 400, 9, 125), (475, -990, 800, -730, 9, 140)], hold=[(dg[0], dg[1], 46), (pp[0], pp[1], 46), (650, -742, 10)])
# the High Town's stairs were cut in open air and never stood: built up now, terrace to terrace
F.d["stairs"] = [s for s in F.d["stairs"] if s.get("what") != "a stair between terraces"]
for k in range(4):
    for x in range(TX0 + 40, TX1 - 20, 90):
        y1, z = TY0 + k * 70 + 70, FL + k * 6.0
        G.steps((x, y1, z + 6), (x, y1 - 11, z), 4, z, "a stair between terraces", landing=1.0)
# the Dockers' Walks: a ledge down each side of the chasm at the town's level, and the ladders hung from them
F.d["ladders"] = []
F.d["door_stones"][-1]["rolled"] = True   # the Deep Gate's stone, standing open beside it
for e in (-1, 1):
    G.dig(CDX + e * 27.5, CDY0 + 4, FL, CDX + e * 33.5, CDY1 - 4, FL + 7, "the Dockers' Walk")
    G.fill(CDX + e * 27.5, CDY0 + 4, FL - 2.5, CDX + e * 34, CDY1 - 4, FL, "the Dockers' Walk", built=True)
for k, y in enumerate(range(CDY0 + 40, CDY1 - 30, 110)):
    e = 1 if k % 2 else -1
    G.put("ladders", {"what": "a ladder down to a dock", "top": [CDX + e * 26.6, y, FL], "depth": 47.5, "toward": [e, 0]})
    fire(CDX + e * 31, y + 2.5, FL)

G.d["unreached"].append({"box": [OT[0] - 240, OT[1] - 240, OT[0] + 240, OT[1] + 240], "above": FL + 4.5, "why": "the tops of the Old Town's ruins and rock-falls"})

# ---- the Moth Garden (north of the Undercity): the town's one wood, all of it fungus, white moths in it
G.district("the Moth Garden", "a cavern of tall pale caps and paths between them, white moths round every lamp", "soft, bright", "the Moth Lamp", (1080, 610, -150, 40, "the Moth Garden"))
MG = FL
G.cavern(MG, [(994, 548, 46, 27), (1072, 604, 66, 36), (1112, 706, 48, 28), (1150, 560, 40, 24)], "the Moth Garden", rough=0.12)
for x, y, r, n in ((994, 548, 36, 12), (1072, 604, 54, 22), (1112, 706, 38, 13), (1150, 560, 30, 9)): G.caps(x, y, MG, r, n, [0.85, 0.85, 1.0], 10, int(x) % 7)
G.put("pillars", {"at": [1072, 604, MG + 1], "radius": 1.0, "height": 8}); G.put("crystals", {"at": [1072, 604, MG + 9], "count": 10, "size": 1.8, "color": [1.0, 0.92, 0.7]})
G.put("glows", [1072, 604, MG + 11, 1.0, 0.9, 0.7, 900, 90, 0])
for x, y in ((994, 548), (1112, 706), (1150, 560)): G.roof_light(x, y, MG + 22, [0.7, 0.75, 1.0], 420, 80)
G.note_camp(1072, 596, MG, "the benches under the Moth Lamp")
G.way([(888, 622, FL + 12), (918, 610, -142), (940, 580, -147), (956, 562, MG)], "the garden stair from the High Town", cut=True, width=4, hgt=5, lamps=FIRE, gap=22)
q = go((UX0 + 2 * S, UY0 + 22 * S, FL)); G.way([q, (992, 420, FL), (990, 470, FL), (992, 510, MG)], "the way from the Undercity to the Moth Garden", r=2.3)
G.way([(1178, 540, MG), (1204, 500, FL), (1214, 440, FL), (1222, 408, FL), (1230, 402, FL)], "the river window: a way that comes out over the chasm", cut=True, width=3.6, hgt=4.6)
G.vista((1230, 404, FL + 1.7), (1260, 47, FL + 2), "the Great Bridge lit from end to end, a fifth of a mile down the chasm")

# ---- the Ferrymen's Hall (south, between the Guild Quarter and the orchards)
G.district("the Ferrymen's Hall", "a carved hall 560 ft long where boats were built, hulls of stone still on the slips", "firelit", "the stone hulls", None)
FH = (1112, -640, FL)
G.vaulted(FH[0], FH[1], FL, 170, 50, 24, "the Ferrymen's Hall", along="x", bay=12, label=True)
for k, x in enumerate((-56, -18, 20)):   # three hulls on the slips, cut from the rock and never finished
    for s in range(9):
        t = (s - 4) / 4.0; w = 3.6 * (1 - t * t * 0.86)
        G.fill(FH[0] + x + s * 2.6 - 11.7, FH[1] - w, FL - 0.4, FH[0] + x + s * 2.6 - 9.0, FH[1] + w, FL + 1.6 + 1.3 * t * t, "a stone hull", built=True)
        if k: G.dig(FH[0] + x + s * 2.6 - 11.7, FH[1] - w + 0.9, FL + 0.8, FH[0] + x + s * 2.6 - 9.0, FH[1] + w - 0.9, FL + 4, "inside a stone hull") if abs(t) < 0.8 else None
G.way([(pp[0] + 34, pp[1] + 12, FL), (900, -730, FL), (970, -690, FL), (1010, -652, FL), (1030, -645, FL)], "the boatbuilders' road from the Proving Pit", cut=True, width=5, hgt=6, lamps=FIRE, gap=34)
G.way([(1186, -622, FL), (1212, -590, FL), (1228, -480, FL), (1230, -370, FL), (1230, -330, FL), (1230, -312, FL)], "the haulers' road to the river", cut=True, width=5, hgt=6, lamps=FIRE, gap=34)
q = nearest(MO, (1452, -689)); G.way([(1190, -650, FL), (1240, -672, FL), (1340, -690, FL), ((q[0] + 1340) / 2, (q[1] - 690) / 2 + 6, FL), q[:3]], "the pickers' road to the Mushroom Orchards", r=2.9)
G.nook([(1112, -664, FL), (1114, -690, FL), (1130, -716, FL - 1), (1120, -738, FL - 1)], "a ferryman's strongbox, and the tide-tables of a river that has no tides")

# ---- the parts of the town
G.guardian(dg[0] - 12, dg[1], FL, 6, "the Gatewarden, a Warden Armor the town sets at the Deep Gate: it only asks where you're going, and whether anyone will look for you", "constructs", "the Deep Gate")
G.d["guardian"]["friendly"] = True   # no monsters come here
G.exit(dg[0] + 26, dg[1], FL, "the Deep Gate, the way down to floor 7", "floor 7")
G.district("the Market", "a market street, terraces of houses, a well", "lantern-lit", "the well", (440, 35, FL, 30, "the Market"))
G.district("the Lantern Ward", "streets of houses, lanterns strung across them", "lantern-lit", "the Great Lantern", (650, 35, FL, 20, "the Lantern Ward"))
G.note_camp(650, 28, FL, "the Lantern Square: inns, stalls, no monsters")
G.district("the Lantern Lake", "a still lake, piers, paper lanterns afloat", "lantern-lit", "the Lamp Isle", (640, 270, FL, 40, "the Lantern Lake"))
G.district("the Hold", "the town's keep", "firelit", "the Undying Fire", (850, 60, FL, 30, "the Hold"))
G.district("the Glow Farms", "fields of small glowing mushrooms", "bright as an overcast day", "the False Sun", (650, -232, FL, 50, "the Glow Farms"))
G.district("the Undercity", "old passages round the town's edge", "dark", "the Deep Gate", (990, 100, FL, 30, "the Undercity"))
G.reward(*go((UX0, UY0 + 23 * S, FL)), "a founder's key, at the far end of a passage nobody sweeps") if (UX0, UY0 + 23 * S, FL) in U else None
G.district("the High Town", "houses on five terraces", "lantern-lit", "the Temple of the Lamp", (680, 600, FL, 40, "the High Town"))
G.district("the Guild Quarter", "workshop lanes", "firelit", "the Proving Pit", (630, -860, FL, 40, "the Guild Quarter"))
G.district("the Chasm Docks", "a river 160 ft down, docks, ladders", "dim", "the Great Bridge", (1260, 120, FL, 20, "the Chasm Docks"))
G.district("the Far Bank", "the Lamplighters' Road", "a lamp every 85 ft", "the watch post", (1500, 160, FL, 20, "the Lamplighters' Road"))
G.district("the Old Town", "the first Lanternhold, ruined and dark, one lit cross of streets", "dark off the Lamp Walk", "the Founders' Lamp", (OT[0], OT[1], FL, 60, "the Old Town"))
G.district("the Mushroom Orchards", "caves of tended mushrooms in rows", "warm, dim", "the Cold Spring", (1700, -540, FL, 40, "the Mushroom Orchards"))
G.rename({"High Town": "the High Town", "Guild Quarter": "the Guild Quarter", "Chasm Docks": "the Chasm Docks", "Old Town": "the Old Town", "Mushroom Orchards": "the Mushroom Orchards", "Undercity": "the Undercity"})
TOWN = [  # who you meet where: (district, x, y, z, [(trade, people), ...])
    ("the Market", 430, 35, FL, [("trader", "human"), ("baker", "human"), ("fishmonger", "beastfolk"), ("porter", "beastfolk"), ("of the watch", "dwarf")]),
    ("the Market", 470, 34, FL, [("cobbler", "human"), ("cooper", "dwarf"), ("weaver", "elf"), ("trader", "demon")]),
    ("the Lantern Ward", 650, 22, FL, [("innkeeper", "human"), ("lamplighter", "human"), ("minstrel", "elf"), ("trader", "dwarf"), ("washer", "human"), ("messenger", "beastfolk")]),
    ("the Lantern Ward", 600, 26, FL, [("tailor", "human"), ("scribe", "elf"), ("candle maker", "human"), ("of the watch", "human")]),
    ("the Lantern Ward", 700, 26, FL, [("apothecary", "elf"), ("bookbinder", "human"), ("clerk", "dwarf")]),
    ("the Lantern Lake", 640, 192, FL, [("ferryman", "beastfolk"), ("fishmonger", "human"), ("rope maker", "human"), ("lamplighter", "human")]),
    ("the Hold", 850, 50, FL + 3, [("elder", "dwarf"), ("elder", "human"), ("of the castle", "human"), ("clerk", "human"), ("of the watch", "dwarf"), ("of the watch", "beastfolk")]),
    ("the Glow Farms", 650, -190, FL, [("gardener", "human"), ("gardener", "beastfolk"), ("carter", "human"), ("gardener", "elf")]),
    ("the High Town", 640, 470, FL, [("weaver", "human"), ("dyer", "human"), ("potter", "dwarf")]),
    ("the High Town", 680, 744, FL + 24, [("elder", "elf"), ("candle maker", "human"), ("lamplighter", "human")]),
    ("the Guild Quarter", 650, -760, FL, [("smith's hand", "dwarf"), ("mason", "dwarf"), ("carpenter", "human"), ("glassblower", "demon"), ("tanner", "beastfolk")]),
    ("the Proving Pit", 790, -750, FL, [("of the watch", "human"), ("trader", "beastfolk"), ("brewer", "dwarf")]),
    ("the Chasm Docks", 1229, 55, FL, [("porter", "beastfolk"), ("ferryman", "human"), ("rope maker", "dwarf")]),
    ("the Ferrymen's Hall", 1130, -628, FL, [("ferryman", "human"), ("carpenter", "dwarf"), ("cooper", "human")]),
    ("the Far Bank", 1400, 50, FL, [("of the watch", "dwarf"), ("lamplighter", "human"), ("lamplighter", "beastfolk")]),
    ("the Old Town", OT[0] + 17, OT[1] - 22, FL + 1, [("lamplighter", "human"), ("scribe", "elf")]),
    ("the Mushroom Orchards", cs[0] + 14, cs[1], cs[2], [("gardener", "human"), ("gardener", "dwarf"), ("carter", "beastfolk")]),
    ("the Undercity", dg[0] - 22, dg[1], FL, [("of the watch", "dwarf"), ("clerk", "human")])]
for dist_, x_, y_, z_, who_ in TOWN:
    G.dist = dist_; G.folk(x_, y_, z_, who_)
G.view("moth-garden", (1006, 566, MG + 1.7), (1072, 604, MG + 9))
G.view("river-window", (1229, 400, FL + 1.7), (1260, 60, FL - 6), None, True)
G.view("ferrymens-hall", (FH[0] - 80, FH[1] + 10, FL + 1.7), (FH[0] + 30, FH[1], FL + 6))
G.finish("neverdeep-floor-6", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
