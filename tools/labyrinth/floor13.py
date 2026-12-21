"""Writes Neverdeep's floor 13, the Silver Wood (data/labyrinths/neverdeep-floor-13.json): about a mile across, a
forest of trees turned to pale stone, lit by the False Moon, a great glowing stone that hangs in the roof of its
middle cavern. Everything here is quiet; even the water is still.

python3 floor13.py [neverdeep repo dir]

  The Stair Foot (south): the Rift Stair from the Hanging City comes down into a small cave of white stone.
  The Silver Wood (middle): a cavern a third of a mile across, full of stone trees with stone leaves, the False Moon
      hanging in its roof and the Moon Lake under it. The floor's landmark: the light of the False Moon reaches every
      path in the wood, so you can always tell which way the middle is.
  The Hushed Village (north): stone houses among the trees, doors open, tables still laid.
  The Thorn Maze (west): a tangle of caves bristling with stone thorns; the ways through them twist back on themselves.
  The Lantern Path (east): a long winding tunnel lined with lantern posts, the only warm light on the floor.
  The Fallen Grove (north-west): a cavern where the stone trees have toppled, their trunks lying across each other.
  The Pale Barrows (south-east): low caves of grassless mounds and standing stones, the wood's old burial ground.
  The Moonwell (north-east): a round well of silver water, the stair down to floor 14 winding round it.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 13: the Silver Wood", 0.8, 1313)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.2, 0.21, 0.25]
F.d["bounce"] = 0.9
F.d["haze"] = [0.35, 0.38, 0.48, 0.0012]
F.d["rock_tint"] = [0.8, 0.8, 0.84]       # pale stone
F.d["stone_tint"] = [0.88, 0.88, 0.9]
F.d["stone_scale"] = 1.0
rng = F.rng
r2 = random.Random(131313)
FL = -740.0
MOON = [0.85, 0.9, 1.0]
SILVER = [0.75, 0.82, 1.0]
LAMP = [1.0, 0.72, 0.42]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def chain(pts, r0, r1, rough=0.12):
    def bez(t):
        p = [list(q) for q in pts]
        for k in range(len(p) - 1):
            for i in range(len(p) - 1 - k):
                p[i] = [a + (b - a) * t for a, b in zip(p[i], p[i + 1])]
        return p[0]
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    t = 0.0
    while t <= 1.0:
        r = r0 + (r1 - r0) * t
        F.d["rocks"].append([*bez(t), r, rough])
        t += max(0.004, r * 0.5 / max(L, 1))


def tree(x, y, z, h, rnd):
    """A tree turned to stone: a leaning trunk, a few branches, stone leaves in clumps at their ends."""
    lean = (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5))
    top = (x + lean[0], y + lean[1], z + h)
    chain([(x, y, z - 0.5), (x + lean[0] * 0.4, y + lean[1] * 0.4, z + h * 0.5), top], 1.5 + h * 0.03, 0.8)
    for k in range(rnd.randint(3, 5)):
        a = rnd.uniform(0, math.tau)
        t = rnd.uniform(0.55, 0.85)
        bx, by, bz = x + lean[0] * t, y + lean[1] * t, z + h * t
        L = rnd.uniform(4, 8)
        ex, ey, ez = bx + math.cos(a) * L, by + math.sin(a) * L, bz + rnd.uniform(2, 5)
        chain([(bx, by, bz), (bx + math.cos(a) * L * 0.5, by + math.sin(a) * L * 0.5, bz + 1.5), (ex, ey, ez)], 0.7, 0.4)
        for j in range(3):
            F.d["rocks"].append([ex + rnd.uniform(-2, 2), ey + rnd.uniform(-2, 2), ez + rnd.uniform(0, 2), rnd.uniform(1.8, 3.0), 0.4])
    for j in range(3):
        F.d["rocks"].append([top[0] + rnd.uniform(-2, 2), top[1] + rnd.uniform(-2, 2), top[2] + rnd.uniform(0.5, 2.5), rnd.uniform(2.2, 3.4), 0.4])


# ---------------- the Stair Foot (south) ----------------
SF = (0.0, -490.0)
F.cave(SF[0], SF[1], FL, 22, "the Stair Foot", "Stair Foot", rough=0.2, height=18)
F.add("stairs", {"what": "the Rift Stair, down from the Hanging City", "from": [0.0, -530.0, FL + 30], "to": [0.0, -505.0, FL], "width": 4, "height": 5})
F.places.append((0.0, -530.0, FL + 30, 6, "the Rift Stair: the way up to floor 12", "Stair Foot"))
fire(SF[0] - 8, SF[1], FL)
fire(SF[0] + 8, SF[1], FL)
glow(SF[0], SF[1], FL + 12, SILVER, 300, 26)

# ---------------- the Silver Wood (middle) ----------------
SW = (0.0, 0.0)
WR, WH = 160.0, 66.0
F.cave(SW[0], SW[1], FL, WR, "the Silver Wood", "Silver Wood", rough=0.2, height=WH)
# the False Moon: a great round stone glowing in the roof, and the lake under it
F.d["rocks"].append([SW[0], SW[1], FL + WH - 6, 9, 0.02])
glow(SW[0], SW[1], FL + WH - 17, MOON, 9000, 230)
F.d["pools"].append({"what": "the Moon Lake", "center": [SW[0], SW[1], FL + 0.3], "size": [70, 60]})
for k in range(16):
    a = k / 16 * math.tau
    glow(SW[0] + math.cos(a) * 110, SW[1] + math.sin(a) * 110, FL + WH - 22, MOON, 1300, 90)
for k in range(40):                             # silver motes drifting among the trees
    a, d = r2.uniform(0, math.tau), r2.uniform(50, WR - 20)
    glow(SW[0] + math.cos(a) * d, SW[1] + math.sin(a) * d, FL + r2.uniform(3, 10), SILVER, 90, 16)
rt = random.Random(1301)
for x, y in scatter(rt, (SW[0] - WR, SW[1] - WR, SW[0] + WR, SW[1] + WR), 120, 17):
    d = math.hypot(x - SW[0], y - SW[1])
    if d > WR - 18 or d < 44:
        continue
    tree(x, y, FL, rt.uniform(11, 22), rt)
for k in range(60):
    a, d = r2.uniform(0, math.tau), r2.uniform(40, WR - 15)
    F.d["mushrooms"].append([SW[0] + math.cos(a) * d, SW[1] + math.sin(a) * d, FL, r2.uniform(0.5, 1.6), r2.uniform(0.5, 1.4), *SILVER])
for k in range(10):                             # a ring of standing stones round the lake
    a = k / 10 * math.tau
    F.d["pillars"].append({"at": [SW[0] + math.cos(a) * 40, SW[1] + math.sin(a) * 36, FL], "radius": 1.3, "height": 5.5})
F.d["mist"].append({"what": "mist over the Moon Lake", "center": [SW[0], SW[1], FL + 2.5], "half": [36, 32, 2.5], "density": 0.04, "color": [0.85, 0.9, 1.0]})

# ---------------- the Hushed Village (north) ----------------
HV = (40.0, 420.0)
F.cave(HV[0], HV[1], FL, 95, "the Hushed Village", "Hushed Village", rough=0.2, height=34)
rv = random.Random(1302)
HOUSES = []
for x, y in scatter(rv, (HV[0] - 80, HV[1] - 70, HV[0] + 80, HV[1] + 70), 22, 26):
    if math.hypot(x - HV[0], y - HV[1]) > 78:
        continue
    w, l, h = rv.uniform(8, 12), rv.uniform(7, 10), rv.uniform(5, 7)
    solid("a stone house", x - w / 2, y - l / 2, FL - 1, x + w / 2, y + l / 2, FL + h)
    F.add("blocks", {"what": "inside a stone house", "min": [x - w / 2 + 0.8, y - l / 2 + 0.8, FL], "max": [x + w / 2 - 0.8, y + l / 2 - 0.8, FL + h - 1]})
    F.add("blocks", {"what": "a door", "min": [x - 1.2, y - l / 2 - 0.2, FL], "max": [x + 1.2, y - l / 2 + 1, FL + 2.8]})
    F.add("blocks", {"what": "a window", "min": [x + w / 4 - 0.7, y - l / 2 - 0.2, FL + 1.6], "max": [x + w / 4 + 0.7, y - l / 2 + 1, FL + 2.8]})
    solid("a table", x - 1.6, y - 0.8, FL - 1, x + 1.6, y + 0.8, FL + 0.9)
    glow(x, y, FL + 2.5, LAMP if rv.random() < 0.3 else SILVER, 40, 7)
    HOUSES.append((x, y))
    if rv.random() < 0.6:
        tree(x + rv.choice((-1, 1)) * (w / 2 + 4), y + rv.uniform(-3, 3), FL, rv.uniform(9, 14), rv)
for k in range(6):
    a = k / 6 * math.tau
    glow(HV[0] + math.cos(a) * 50, HV[1] + math.sin(a) * 50, FL + 24, MOON, 1100, 65)
glow(HV[0], HV[1], FL + 28, MOON, 1600, 90)
fire(HV[0], HV[1], FL)
F.places.append((HV[0], HV[1], FL, 80, "the Hushed Village", "Hushed Village"))

# ---------------- the Thorn Maze (west) ----------------
TM = cave_maze(F, random.Random(1303), (-800, -560, -260, 500), FL, 26, 80, 9, 17, "a thorn cave", "Thorn Maze", rough=0.25, zvar=2, tunnel=3.0, extra=0.35)
for x, y, z, r in TM:
    for k in range(r2.randint(14, 24)):          # stone thorns from floor, walls and roof
        a, d = r2.uniform(0, math.tau), r2.uniform(r * 0.3, r * 0.9)
        if r2.random() < 0.5:
            F.d["spires"].append({"at": [x + math.cos(a) * d, y + math.sin(a) * d, z], "height": r2.uniform(3, 8), "radius": r2.uniform(0.6, 1.2)})
        else:
            F.d["spires"].append({"at": [x + math.cos(a) * d, y + math.sin(a) * d, z + r * 1.05], "height": r2.uniform(3, 9), "radius": r2.uniform(0.6, 1.3), "down": True})
    glow(x, y, z + r * 0.8, SILVER, 260, r * 1.9)
    if r2.random() < 0.3:
        fire(x + r * 0.4, y, z)

# ---------------- the Lantern Path (east) ----------------
lp = [(180, -260), (300, -320), (420, -220), (540, -320), (680, -200), (620, -40), (720, 100), (600, 220), (520, 360)]
for i in range(len(lp) - 1):
    F.burrow((*lp[i], FL), (*lp[i + 1], FL), radius=3.6, rough=0.18, what="the Lantern Path", wander=10)
for i, (x, y) in enumerate(lp):
    F.cave(x, y, FL, 11, "a turn of the Lantern Path", "Lantern Path", rough=0.2, height=10)
    F.d["pillars"].append({"at": [x + 4, y + 2, FL], "radius": 0.35, "height": 3.2})
    glow(x + 4, y + 2, FL + 3.5, LAMP, 160, 22)
    if i % 2 == 0:
        tree(x - 4, y - 3, FL, 8, r2)
for i in range(len(lp) - 1):                    # lantern posts between the turns
    for t in (0.33, 0.66):
        x, y = lp[i][0] + (lp[i + 1][0] - lp[i][0]) * t, lp[i][1] + (lp[i + 1][1] - lp[i][1]) * t
        glow(x, y, FL + 3.0, LAMP, 70, 14)
F.places.append((560, 0, FL, 200, "the Lantern Path", "Lantern Path"))

# ---------------- the Fallen Grove (north-west) ----------------
FG = (-320.0, 800.0)
F.cave(FG[0], FG[1], FL, 80, "the Fallen Grove", "Fallen Grove", rough=0.2, height=34)
rf = random.Random(1305)
for k in range(22):                             # toppled trunks lying every which way, their crowns broken off
    a, d = rf.uniform(0, math.tau), rf.uniform(0, 60)
    x, y = FG[0] + math.cos(a) * d, FG[1] + math.sin(a) * d
    b = rf.uniform(0, math.tau)
    L = rf.uniform(12, 22)
    chain([(x, y, FL + 1.4), (x + math.cos(b) * L * 0.5, y + math.sin(b) * L * 0.5, FL + 1.8 + rf.uniform(0, 2)), (x + math.cos(b) * L, y + math.sin(b) * L, FL + 1.0)], 1.6, 0.9)
    for j in range(2):
        F.d["rocks"].append([x + math.cos(b) * (L + 2) + rf.uniform(-2, 2), y + math.sin(b) * (L + 2) + rf.uniform(-2, 2), FL + 1.5, rf.uniform(1.8, 2.8), 0.4])
for k in range(6):
    tree(FG[0] + rf.uniform(-55, 55), FG[1] + rf.uniform(-55, 55), FL, rf.uniform(10, 16), rf)
for k in range(40):
    a, d = rf.uniform(0, math.tau), rf.uniform(5, 70)
    F.d["mushrooms"].append([FG[0] + math.cos(a) * d, FG[1] + math.sin(a) * d, FL, rf.uniform(0.5, 1.8), rf.uniform(0.5, 1.6), *SILVER])
for k in range(6):
    a = k / 6 * math.tau
    glow(FG[0] + math.cos(a) * 45, FG[1] + math.sin(a) * 45, FL + 22, MOON, 800, 55)
fire(FG[0] + 20, FG[1] - 30, FL)

# ---------------- the Pale Barrows (south-east) ----------------
PB = cave_maze(F, random.Random(1306), (180, -880, 640, -600), FL, 12, 70, 12, 20, "a barrow cave", "Pale Barrows", rough=0.2, zvar=2, tunnel=3.2)
for x, y, z, r in PB:
    for k in range(rf.randint(2, 4)):           # grassless mounds
        F.d["rocks"].append([x + rf.uniform(-r, r) * 0.5, y + rf.uniform(-r, r) * 0.5, z - 1.6, rf.uniform(3, 5), 0.08])
    for k in range(rf.randint(3, 6)):           # standing stones
        a = rf.uniform(0, math.tau)
        F.d["pillars"].append({"at": [x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, z], "radius": 0.9, "height": rf.uniform(2.5, 5)})
    glow(x, y, z + r * 0.8, SILVER, 200, r * 1.8)
    if rf.random() < 0.4:
        fire(x, y + r * 0.4, z)
F.places.append((410, -740, FL, 140, "the Pale Barrows", "Pale Barrows"))

# ---------------- the Moonwell (north-east) ----------------
MW = (520.0, 560.0)
F.cave(MW[0], MW[1], FL, 40, "the Moonwell", "Moonwell", rough=0.2, height=30)
F.add("rooms", {"what": "the Moonwell's shaft", "at": [MW[0], MW[1], FL - 16], "radius": 12, "rough": 0.05})
F.d["pools"].append({"what": "the Moonwell's silver water", "center": [MW[0], MW[1], FL - 6], "size": [20, 20]})
glow(MW[0], MW[1], FL - 7, MOON, 900, 40)
for k in range(8):
    a = k / 8 * math.tau
    F.d["pillars"].append({"at": [MW[0] + math.cos(a) * 18, MW[1] + math.sin(a) * 18, FL], "radius": 1.0, "height": 8})
    glow(MW[0] + math.cos(a) * 18, MW[1] + math.sin(a) * 18, FL + 8.6, SILVER, 80, 12)
F.add("stairs", {"what": "the Moonwell Stair, down to floor 14", "from": [MW[0] + 26, MW[1], FL], "to": [MW[0] + 26, MW[1] + 64, FL - 40], "width": 4, "height": 5})
F.places.append((MW[0] + 26, MW[1] + 64, FL - 40, 6, "the Moonwell Stair: the way down to floor 14", "Moonwell"))
fire(MW[0] + 26, MW[1] - 8, FL)

# ---------------- the ways between ----------------
def link(a, b, radius=3.4):
    F.burrow(a, b, radius=radius, rough=0.2, wander=8)


link((SF[0], SF[1] + 20, FL), (SW[0], SW[1] - WR + 8, FL), 4.0)
link((SW[0] + 10, SW[1] + WR - 8, FL), (HV[0], HV[1] - 92, FL), 4.0)
link((SW[0] - WR + 8, SW[1], FL), nearest(TM, (-260, 0))[:3], 3.6)
link((SW[0] + WR - 8, SW[1] - 40, FL), (*lp[0], FL), 3.6)
link((*lp[-1], FL), (MW[0] - 10, MW[1] - 38, FL), 3.6)
link((HV[0] + 92, HV[1], FL), (MW[0] - 38, MW[1], FL), 3.6)
link(nearest(TM, (-260, 480))[:3], (HV[0] - 92, HV[1], FL), 3.6)
link(nearest(TM, (-400, -560))[:3], (SF[0] - 20, SF[1], FL), 3.6)
link((FG[0] + 78, FG[1] - 10, FL), (HV[0] - 90, HV[1] + 20, FL), 3.4)
link((FG[0] - 20, FG[1] - 78, FL), nearest(TM, (-400, 500))[:3], 3.4)
link(nearest(PB, (180, -600))[:3], (SF[0] + 22, SF[1], FL), 3.4)
link(nearest(PB, (640, -600))[:3], (lp[1][0], lp[1][1], FL), 3.4)
for p in [(-200, -300), (220, -420), (-180, 300), (250, 230)]:   # glades off the ways, a lone tree in each
    F.cave(p[0], p[1], FL, 18, "a stone glade", "Silver Wood", rough=0.2, height=20)
    tree(p[0], p[1], FL, 13, r2)
    glow(p[0], p[1], FL + 15, MOON, 300, 30)
link((-200, -300 + 18, FL), (SW[0] - 90, SW[1] - 120, FL), 3.0)
link((220, -420 + 18, FL), (lp[0][0], lp[0][1], FL), 3.0)
link((-180, 300 - 18, FL), (SW[0] - 80, SW[1] + 130, FL), 3.0)
link((250, 230 - 18, FL), (SW[0] + 100, SW[1] + 110, FL), 3.0)

# ---------------- views for pictures ----------------
H0 = HOUSES[len(HOUSES) // 2]
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] + 6, SF[1] - 8, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 4]},
    "silver-wood": {"eye": [SW[0] - 50, SW[1] - 70, FL + 3], "look": [SW[0] - 120, SW[1] - 62, FL + 12], "float": True},
    "moon-lake": {"eye": [SW[0] - 30, SW[1] - 40, FL + 1.8], "look": [SW[0], SW[1], FL + 30], "float": True},
    "hushed-village": {"eye": [H0[0] + 2, H0[1] - 16, FL + 1.7], "look": [H0[0], H0[1], FL + 2.5]},
    "thorn-maze": {"eye": [TM[6][0] - TM[6][3] * 0.45, TM[6][1] - 2, TM[6][2] + 3], "look": [TM[6][0] + 4, TM[6][1], TM[6][2] + 4], "float": True},
    "lantern-path": {"eye": [lp[3][0] - 3, lp[3][1] - 2, FL + 1.7], "look": [lp[4][0], lp[4][1], FL + 2], "float": True},
    "fallen-grove": {"eye": [FG[0] + 40, FG[1] - 40, FL + 3], "look": [FG[0], FG[1], FL + 4], "float": True},
    "pale-barrows": {"eye": [PB[3][0] - PB[3][3] * 0.6, PB[3][1], PB[3][2] + 2.2], "look": [PB[3][0], PB[3][1], PB[3][2] + 1.5], "float": True},
    "moonwell": {"eye": [MW[0] - 22, MW[1] - 10, FL + 9], "look": [MW[0], MW[1], FL - 6], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-13.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
