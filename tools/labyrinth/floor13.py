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
F.solid = True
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
        t += max(0.004, r * 0.8 / max(L, 1))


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
F.add("stairs", {"what": "the Rift Stair, down from the Hanging City", "from": [0.0, -560.0, FL + 30], "to": [0.0, -505.0, FL], "width": 4, "height": 5})
F.places.append((0.0, -560.0, FL + 30, 6, "the Rift Stair: the way up to floor 12", "Stair Foot"))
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
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"plants": ["Grove", "Wood", "Bloom", "Thorn", "Maw"], "insects": ["Dust", "Silk"], "beasts": ["Moonhop", "Tails", "Shrine", "Kin"], "spirits": ["Pack", "Haunt", "Light", "Fallen"], "undead": ["Vermin", "Bone", "Gravemage"], "elementals": ["Earth", "Air"], "ooze": ["Shadow"], "crawlers": ["Hunter"]}
G.facing_in, G.came_from = 90, "neverdeep-floor-12"
G.campers = [("gardener", "elf"), ("candle maker", "beastfolk"), ("apothecary", "human")]
START = (0, -556, FL + 27.8)
rs = random.Random(1399)

# ---- the Pale Court (east, inside the Lantern Path's loop): the guardian's hall
G.district("the Pale Court", "a round court 600 ft across, three rings of stone seats under silver trees, and one throne grown, not carved", "moonlit", "the Grown Throne", (430, -10, FL, 70, "the Pale Court"), ("insects", "plants"))
PC = (430, -10)
G.cavern(FL, [(PC[0], PC[1], 94, 52)], "the Pale Court", rough=0.1, label=False)
for ring, (r, hgt) in enumerate(((44, 0.8), (54, 1.6), (64, 2.4))):   # the seats, in rings, four ways left open between them
    n = int(r * 6.283 / 4.2)
    for k in range(n):
        a = k / n * 6.283
        if abs(math.sin(2 * a)) < 0.22: continue
        x, y = PC[0] + r * math.cos(a), PC[1] + r * math.sin(a); G.fill(x - 2.6, y - 2.6, FL - 1, x + 2.6, y + 2.6, FL + hgt, "a ring of the Pale Court's seats", built=True)
for k in range(8): a = k / 8 * 6.283 + 0.39; tree(PC[0] + 76 * math.cos(a), PC[1] + 76 * math.sin(a), FL, 15 + 3 * (k % 3), rs)
zt = G.dais(PC[0] + 8, PC[1], FL, 24, 24, 4, "the Grown Throne's step")
G.fill(PC[0] + 11, PC[1] - 2.4, zt, PC[0] + 15, PC[1] + 2.4, zt + 1.4, "the Grown Throne", built=True)
for e in (-1, 1):   # its back: two trunks grown together over it
    chain([(PC[0] + 16, PC[1] + e * 5, FL), (PC[0] + 17, PC[1] + e * 4, FL + 9), (PC[0] + 14, PC[1] + e * 0.5, FL + 17), (PC[0] + 8, PC[1] - e * 7, FL + 23)], 1.8, 0.7)
    chain([(PC[0] + 16.5, PC[1] + e * 3.5, FL + 8), (PC[0] + 15, PC[1] + e * 12, FL + 14), (PC[0] + 9, PC[1] + e * 17, FL + 18)], 0.9, 0.4)
G.put("crystals", {"at": [PC[0] + 13, PC[1], FL + 17], "count": 7, "size": 1.5, "color": SILVER, "down": True})
G.roof_light(PC[0], PC[1], FL + 42, MOON, 2600, 170); G.caps(PC[0], PC[1], FL, 84, 24, SILVER, tall=3.4, seed=5)
G.guardian(PC[0] - 10, PC[1], FL, 34, "the Pale Queen, a Moth Queen; every light on this floor is one she hasn't eaten yet", "insects", "the floor of the Pale Court")
G.way([(338, -10, FL), (290, -4, FL), (240, -30, FL), (SW[0] + WR - 8, 6, FL)], "the Queen's Walk, from the Silver Wood to the Pale Court", r=3.4)
G.way([(430, -100, FL), (424, -150, FL), (*lp[2], FL)], "the south gate of the Pale Court", r=2.8)
G.way([(522, -14, FL), (566, -20, FL), (*lp[5], FL)], "the east gate of the Pale Court", r=2.8)
G.nook([(430, 82, FL), (440, 120, FL), (470, 140, FL + 3), (490, 130, FL + 3)], "a jar with the Queen's name in it, still beating its wings", SILVER)

# ---- the Fallen Moon (north): there were two
G.district("the Fallen Moon", "a cavern 800 ft long where the other moon came down: a white ball 130 ft across, cracked in two, still faintly lit inside", "white, from the crack", "the Fallen Moon", (260, 750, FL, 70, "the Fallen Moon"), ("beasts", "spirits"))
FM = (270, 750)
G.cavern(FL, [(FM[0] - 80, FM[1] - 10, 48, 26), (FM[0], FM[1], 80, 54), (FM[0] + 84, FM[1] + 6, 50, 28)], "the Fallen Moon", rough=0.13, label=False)
for e in (-1, 1): G.put("rocks", [FM[0] + e * 17, FM[1] + e * 4, FL + 8 - e * 2, 19.5, 0.03])
G.dig(FM[0] - 2.6, FM[1] - 30, FL, FM[0] + 2.6, FM[1] + 30, FL + 34, "the crack in the Fallen Moon")   # (rocks go in after: the crack is where the halves don't meet)
for k in range(12): a = k * 0.52; q = 34 + 14 * (k % 3); G.put("rocks", [FM[0] + q * math.cos(a), FM[1] + q * math.sin(a), FL, 1.4 + (k % 4) * 0.9, 0.12])
for z in (3, 12, 24): G.put("glows", [FM[0], FM[1], FL + z, *MOON, 700, 60, 0])
G.roof_light(FM[0], FM[1], FL + 46, MOON, 1500, 140); G.roof_light(FM[0] - 80, FM[1], FL + 20, SILVER, 350, 70); G.roof_light(FM[0] + 84, FM[1], FL + 22, SILVER, 350, 70)
for x, y in ((180, 712), (206, 790), (350, 720), (372, 780), (322, 812)): tree(x, y, FL, 11, rs)
G.lair(FM[0] + 80, FM[1], FL, 26, "beasts", "Lunar Lord", "hares, and what the moon made of them")
q = (HV[0] + 40, HV[1] + 84, FL); G.way([q, (110, 560, FL), (150, 640, FL), (176, 700, FL)], "the way from the Hushed Village to the Fallen Moon", r=3)
G.way([(MW[0] - 14, MW[1] + 34, FL), (490, 650, FL), (450, 720, FL), (400, 750, FL)], "the way from the Moonwell to the Fallen Moon", r=2.8)
G.way([(FG[0] + 76, FG[1] + 6, FL), (-140, 800, FL), (0, 770, FL), (110, 750, FL), (146, 744, FL)], "the way from the Fallen Grove to the Fallen Moon", r=2.8)
G.dist = "the Fallen Moon"; G.cavern(FL + 2, [(250, 868, 17, 9)], "the Wishers' Hollow", label=False); G.way([(256, 824, FL), (252, 842, FL + 1), (250, 856, FL + 2)], "the way up to the Wishers' Hollow", r=1.9)
G.camp(250, 868, FL + 2, "the Wishers' Hollow, a safe camp", seats=4)

# ---- the Unlit Wood (south-west): the part the moon never reached
G.district("the Unlit Wood", "stone trees set close in a black cavern 1,000 ft long; the paths between them don't stay where they were", "truly dark", "the Hanging Tree", (-560, -760, FL, 70, "the Unlit Wood"), ("plants", "spirits", "beasts"))
UW = [(-420, -700, 50, 22), (-500, -760, 66, 26), (-600, -740, 64, 26), (-690, -790, 50, 22)]
G.cavern(FL, UW, "the Unlit Wood", rough=0.16)
for x, y in scatter(rs, (-740, -830, -370, -650), 46, 19):
    if any(math.dist((x, y), c[:2]) < c[2] - 9 for c in UW) and math.dist((x, y), (-600, -740)) > 20: G.put("spires", {"at": [x, y, FL - 0.4], "height": 18, "radius": 1.5}); G.put("roots", [x, y, FL + 13, 5, 6, 0.3, 0.3, 0.34, 7])
chain([(-600, -740, FL), (-603, -738, FL + 9), (-596, -743, FL + 17)], 3.4, 1.6)
for k in range(6): a = k * 1.05; chain([(-598, -742, FL + 12), (-598 + 7 * math.cos(a), -742 + 7 * math.sin(a), FL + 16), (-598 + 13 * math.cos(a), -742 + 13 * math.sin(a), FL + 12)], 0.8, 0.4); G.put("ropes", {"top": [-598 + 12 * math.cos(a), -742 + 12 * math.sin(a), FL + 12], "length": 6 + k})
G.put("glows", [-690, -790, FL + 2, 0.9, 0.35, 0.3, 60, 18, 0])
G.lair(-604, -724, FL, 22, "plants", "The Hungry Forest", "one of the trees; it isn't stone", 9)
G.vista((-392, -690, FL + 1.7), (-690, -790, FL + 2), "one red light between the trunks, a long way in")
G.way([(SF[0] - 20, SF[1] - 6, FL), (-90, -560, FL), (-200, -640, FL), (-320, -680, FL), (-374, -694, FL)], "the unlit way from the Stair Foot", r=2.8)
q = nearest(TM, (-700, -500)); G.way([(-690, -746, FL), (-710, -680, FL), (-700, -600, FL), tuple(q[:3])], "the way from the Thorn Maze to the Unlit Wood", r=2.6)
G.nook([(-734, -800, FL), (-770, -820, FL), (-792, -800, FL - 3), (-800, -772, FL - 3)], "the red lamp's owner, or his coat", [0.9, 0.35, 0.3])
G.shortcut([(-470, -700, FL), (-440, -640, FL), (-400, -560, FL), (-330, -490, FL), (-206, -316, FL)], "the poachers' run", "a thorn hedge that can only be cut from the dark side", r=2.0)

G.exit(MW[0] + 26, MW[1] + 63, FL - 39.5, "the Moonwell Stair, under the silver water", "floor 14", ("the Queen's lamp beside the Grown Throne: put it out and the Moonwell drains", (PC[0] + 12, PC[1] - 8, zt)), facing=90)

G.d["unreached"] += [{"box": [FM[0] - 40, FM[1] - 30, FM[0] + 40, FM[1] + 30], "above": FL + 2, "why": "the Fallen Moon's back"}, {"box": [FG[0] - 80, FG[1] - 80, FG[0] + 80, FG[1] + 80], "above": FL + 1.2, "why": "the backs of fallen trunks"}]
G.d["unreached"].append({"box": [-950, -500, 900, 900], "above": FL + 4, "why": "the crowns of stone trees, and the houses' roofs"})
# ---- who lives where
G.district("the Stair Foot", "a small cave, two fires, silver light beyond", "firelit", "the fires", None, ())
G.district("the Silver Wood", "a forest turned to stone under a false moon", "moonlit", "the False Moon", None, ("beasts", "insects", "plants"))
G.lair(SW[0] - 96, SW[1] + 60, FL, 24, "plants", "Mother of the Wood", "she remembers leaves")
G.district("the Hushed Village", "twenty stone houses, every table laid, nobody speaking", "moonlit", "the well", None, ("spirits",))
G.lair(HV[0] + 60, HV[1] - 40, FL, 16, "spirits", "Terror Incarnate", "it's why they're quiet")
G.district("the Thorn Maze", "caves grown shut with stone thorns", "dim silver", "the thorns", None, ("plants", "crawlers"))
G.lair(*TM[8][:3], 12, "plants", "Thorn Champion", "it pruned the maze to suit itself")
G.lair(*TM[17][:3], 12, "crawlers", "Brood Mother", "what the thorns are holding up")
G.district("the Lantern Path", "a winding way, a lantern at every turn", "lamplit", "the lanterns", None, ("beasts",))
G.lair(lp[6][0], lp[6][1], FL, 9, "beasts", "Nine-Tails", "it lights the lanterns, and moves them")
G.district("the Fallen Grove", "a cavern of toppled stone trees", "moonlit", "the longest trunk", None, ("beasts", "elementals"))
G.lair(FG[0] - 30, FG[1] - 20, FL, 24, "elementals", "Continent Titan", "what knocked them down")
G.district("the Pale Barrows", "mounds and standing stones in low caves", "dim silver", "the stones", None, ("undead",))
G.lair(*PB[4][:3], 14, "undead", "Bone Warlord", "the first of the barrow-kings")
G.lair(*PB[9][:3], 14, "undead", "Ossuary Wyrm", "a dragon buried with honours it didn't want")
G.district("the Moonwell", "a ring of pillars round a well of silver water", "silver", "the Moonwell", None, ())
G.rename({"Stair Foot": "the Stair Foot", "Silver Wood": "the Silver Wood", "Hushed Village": "the Hushed Village", "Thorn Maze": "the Thorn Maze", "Lantern Path": "the Lantern Path", "Fallen Grove": "the Fallen Grove", "Pale Barrows": "the Pale Barrows", "Moonwell": "the Moonwell"})
G.view("pale-court", (PC[0] - 60, PC[1] - 4, FL + 1.7), (PC[0] + 12, PC[1], FL + 10))
G.view("fallen-moon", (FM[0] - 4, FM[1] - 66, FL + 1.7), (FM[0], FM[1], FL + 14))
G.view("unlit-wood", (-570, -765, FL + 1.7), (-598, -741, FL + 9), "torch")
G.finish("neverdeep-floor-13", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
