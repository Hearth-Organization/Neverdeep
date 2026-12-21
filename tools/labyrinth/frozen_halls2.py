"""Writes the Frozen Halls' floor 2, the Giants' Hold (data/labyrinths/frozen-halls-floor-2.json): about a mile across,
the halls the frost giants cut for themselves long before people came north, everything in them made to their size.

python3 frozen_halls2.py [neverdeep repo dir]

  The Stair Foot (south): the Glacier Stair from the Rime Gate comes down here.
  The Giants' Hall (middle): a hall a quarter mile long cut to the giants' size, steps as tall as a man, pillars thick
      as towers, and the giants' empty throne at the far end under a frozen banner. The floor's landmark.
  The Aurora Cavern (north): a cavern where light shimmers across the roof in green and violet bands over a lake
      frozen as smooth as glass.
  The Ice Bridges (west): a crevasse crossed by arches of blue ice, some broken half-way.
  The Frost Gardens (east): caves where the frost has grown into flowers and ferns of crystal.
  The Hunters' Camp (south-east): a camp of the people of the north round a great fire, hide tents and drying racks.
  The Glass Maze (south-west): carved passages in clear ice, crystals growing at every turn.
  The Hanging Glacier (north-east): a cavern where a mountain of ice hangs from the roof, dripping into the dark.
  The Rime Stair (north): the way down to floor 3.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Frozen Halls, floor 2: the Giants' Hold", 0.8, 8002)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.16, 0.19, 0.25]
F.d["bounce"] = 1.0
F.d["haze"] = [0.5, 0.6, 0.75, 0.0010]
F.d["rock_tint"] = [0.78, 0.88, 1.0]
F.d["stone_tint"] = [0.86, 0.9, 0.96]
F.d["stone_scale"] = 1.6
r2 = random.Random(80022)
FL = -114.0
ICE = [0.55, 0.85, 1.0]
DEEP = [0.35, 0.6, 1.0]
LAMP = [1.0, 0.7, 0.4]
AUR = [[0.35, 1.0, 0.6], [0.6, 0.45, 1.0], [0.3, 0.9, 0.9]]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def icicle(x, y, top, length, radius):
    F.d["spires"].append({"at": [x, y, top], "height": length, "radius": radius, "down": True})


def cluster(x, y, z, size, col=ICE, down=False):
    F.d["crystals"].append({"at": [x, y, z], "count": r2.randint(5, 9), "size": size, "color": col, "down": down})


def arc(pts, r0, r1, rough=0.15):
    def bez(t):
        p = [list(q) for q in pts]
        for k in range(len(p) - 1):
            for i in range(len(p) - 1 - k):
                p[i] = [a + (b - a) * t for a, b in zip(p[i], p[i + 1])]
        return p[0]
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    t = 0.0
    while t <= 1.0:
        F.d["rocks"].append([*bez(t), r0 + (r1 - r0) * t, rough])
        t += max(0.004, (r0 + (r1 - r0) * t) * 0.45 / max(L, 1))


# ---------------- the Stair Foot (south) ----------------
SF = (0.0, -630.0)
F.cave(SF[0], SF[1], FL, 24, "the Stair Foot", "Stair Foot", rough=0.25, height=20)
F.add("stairs", {"what": "the Glacier Stair, down from the Rime Gate", "from": [0.0, -580.0, FL + 4], "to": [0.0, -606.0, FL], "width": 6, "height": 7})
F.places.append((0.0, -580.0, FL + 4, 6, "the Glacier Stair: the way up to floor 1", "Stair Foot"))
fire(SF[0] - 8, SF[1], FL)
fire(SF[0] + 8, SF[1], FL)
for k in range(8):
    icicle(SF[0] + r2.uniform(-16, 16), SF[1] + r2.uniform(-16, 16), FL + 19, r2.uniform(3, 8), r2.uniform(0.5, 1.0))

# ---------------- the Giants' Hall (middle) ----------------
GH = (0.0, -120.0)
GW, GL, GHH = 110.0, 380.0, 70.0
F.hall(GH[0], GH[1], FL, GW, GL, GHH, "the Giants' Hall", "Giants' Hall")
y0 = GH[1] - GL / 2
for k in range(6):                              # the giants' steps up from the door, each as tall as a man
    solid("a giant's step", GH[0] - GW / 2 - 2, y0 + 20 + k * 9, FL, GH[0] + GW / 2 + 2, y0 + 20 + (k + 1) * 9 + 400, FL + 1.8 * (k + 1))
    if k == 0:
        dig("a stair cut for people", GH[0] - 2.5, y0 + 18, FL, GH[0] + 2.5, y0 + 20 + 6 * 9, FL + 12)
        F.add("stairs", {"what": "the people's stair up the giants' steps", "from": [GH[0], y0 + 20, FL], "to": [GH[0], y0 + 20 + 6 * 9, FL + 10.8], "width": 4, "height": 6})
UP = FL + 10.8                                  # the hall's upper floor
for side in (-1, 1):
    for k in range(6):                          # pillars thick as towers, frost climbing them
        x, y = GH[0] + side * 38, y0 + 110 + k * 46
        F.d["pillars"].append({"at": [x, y, UP], "radius": 6.0, "height": GHH - 12})
        cluster(x - side * 6.5, y, UP, 1.6)
        icicle(x - side * 4, y + 4, FL + GHH - 1, r2.uniform(6, 14), 1.2)
        fire(x - side * 9, y, UP)
        glow(x - side * 10, y, UP + 30, ICE, 900, 50)
TY = GH[1] + GL / 2 - 30                        # the giants' throne
solid("the throne's dais", GH[0] - 28, TY - 16, UP, GH[0] + 28, TY + 20, UP + 5)
solid("the giants' throne", GH[0] - 12, TY + 2, UP + 5, GH[0] + 12, TY + 14, UP + 16)
solid("the throne's arms", GH[0] - 13, TY - 4, UP + 16, GH[0] - 9, TY + 14, UP + 22)
solid("the throne's arms", GH[0] + 9, TY - 4, UP + 16, GH[0] + 13, TY + 14, UP + 22)
solid("the throne's back", GH[0] - 12, TY + 10, UP + 16, GH[0] + 12, TY + 14, UP + 48)
solid("the frozen banner", GH[0] - 10, TY + 17, UP + 18, GH[0] + 10, TY + 18.4, UP + 56)
F.add("stairs", {"what": "steps up the dais", "from": [GH[0], TY - 22, UP], "to": [GH[0], TY - 14, UP + 5], "width": 8, "height": 6})
glow(GH[0], TY - 10, UP + 40, ICE, 3000, 90)
glow(GH[0], TY + 2, UP + 8, LAMP, 900, 30)
for k in range(4):
    fire(GH[0] - 20 + k * 13.3, TY - 14, UP + 5)
# a giant's shield and axe left against the walls
solid("a giant's shield", GH[0] - GW / 2 + 1, GH[1] + 20, UP, GH[0] - GW / 2 + 3, GH[1] + 44, UP + 24)
arc([(GH[0] + GW / 2 - 4, GH[1] - 40, UP), (GH[0] + GW / 2 - 4, GH[1] - 30, UP + 20), (GH[0] + GW / 2 - 4, GH[1] - 20, UP + 40)], 1.2, 1.2, 0.05)
solid("the axe's head", GH[0] + GW / 2 - 5, GH[1] - 24, UP + 32, GH[0] + GW / 2 - 3, GH[1] - 12, UP + 44)
F.places.append((GH[0], GH[1], FL, 190, "the Giants' Hall", "Giants' Hall"))

# ---------------- the Aurora Cavern (north) ----------------
AC = (-60.0, 480.0)
F.cave(AC[0], AC[1], FL, 130, "the Aurora Cavern", "Aurora Cavern", rough=0.2, height=56)
F.d["pools"].append({"what": "the glass lake (frozen)", "center": [AC[0], AC[1], FL + 0.2], "size": [150, 120]})
for k in range(5):                              # bands of light across the roof
    col = AUR[k % 3]
    yb = AC[1] - 80 + k * 40
    F.d["mist"].append({"what": "the aurora", "center": [AC[0], yb, FL + 44], "half": [100, 7, 4], "density": 0.06, "color": col})
    for j in range(6):
        glow(AC[0] - 90 + j * 36, yb + r2.uniform(-5, 5), FL + 42, col, 600, 55)
for k in range(30):
    icicle(AC[0] + r2.uniform(-110, 110), AC[1] + r2.uniform(-100, 100), FL + 54, r2.uniform(4, 12), r2.uniform(0.6, 1.4))
for k in range(10):
    a = k / 10 * math.tau
    cluster(AC[0] + math.cos(a) * 100, AC[1] + math.sin(a) * 90, FL, 2.2, AUR[k % 3])
F.places.append((AC[0], AC[1], FL, 120, "the Aurora Cavern", "Aurora Cavern"))

# ---------------- the Ice Bridges (west) ----------------
IB = (-560.0, -40.0)
IBL = 520.0
y = IB[1] - IBL / 2
while y <= IB[1] + IBL / 2:                     # the crevasse
    for z in (FL - 70, FL - 36, FL - 6):
        F.add("rooms", {"what": "the crevasse", "at": [IB[0] + r2.uniform(-5, 5), y, z], "radius": 28 + r2.uniform(-2, 4), "rough": 0.2})
    y += 22
F.d["pools"].append({"what": "black water at the crevasse's foot", "center": [IB[0], IB[1], FL - 92], "size": [70, IBL + 60]})
for k in range(8):                              # arches of blue ice across it; the fourth and seventh broken half-way
    y = IB[1] - IBL / 2 + 40 + k * 62
    if k in (3, 6):
        arc([(IB[0] - 36, y, FL - 1), (IB[0] - 20, y, FL + 3), (IB[0] - 6, y, FL - 2)], 3.0, 2.0, 0.2)
        cluster(IB[0] - 6, y, FL - 3, 1.2)
    else:
        arc([(IB[0] - 36, y, FL - 1), (IB[0], y + r2.uniform(-6, 6), FL + 6), (IB[0] + 36, y, FL - 1)], 3.0, 3.0, 0.2)
    glow(IB[0], y, FL + 8, ICE, 400, 30)
    for j in range(4):
        icicle(IB[0] + r2.uniform(-24, 24), y + r2.uniform(-10, 10), FL - 1, r2.uniform(5, 16), r2.uniform(0.6, 1.2))
for k in range(10):
    glow(IB[0], IB[1] - IBL / 2 + 25 + k * 52, FL - 80, DEEP, 1600, 80)
for side in (-1, 1):                            # the ledges along both rims
    for k in range(9):
        F.cave(IB[0] + side * 42, IB[1] - IBL / 2 + 30 + k * 58, FL, 12, "the crevasse's rim", "Ice Bridges", rough=0.25, height=12)
        fire(IB[0] + side * 46, IB[1] - IBL / 2 + 30 + k * 58, FL)
    for k in range(8):
        F.burrow((IB[0] + side * 42, IB[1] - IBL / 2 + 30 + k * 58, FL), (IB[0] + side * 42, IB[1] - IBL / 2 + 30 + (k + 1) * 58, FL), radius=3.6, rough=0.2, wander=4, what="the rim path")
F.places.append((IB[0], IB[1], FL, 260, "the Ice Bridges", "Ice Bridges"))

# ---------------- the Frost Gardens (east) ----------------
FG = cave_maze(F, random.Random(8031), (330, -220, 790, 260), FL, 14, 90, 14, 24, "a frost garden", "Frost Gardens", rough=0.25, zvar=3, tunnel=3.2)
for x, y, z, r in FG:
    rr = random.Random(int(x * 5 + y))
    for k in range(int(r * 0.6)):               # crystal flowers and ferns
        a, d = rr.uniform(0, math.tau), rr.uniform(0, r * 0.8)
        F.d["crystals"].append({"at": [x + math.cos(a) * d, y + math.sin(a) * d, z], "count": rr.randint(4, 8), "size": rr.uniform(0.3, 0.9), "color": rr.choice([ICE, [0.7, 0.8, 1.0], [0.65, 0.6, 1.0], [0.5, 1.0, 0.9]]), "down": False})
    for k in range(4):
        icicle(x + rr.uniform(-r * 0.6, r * 0.6), y + rr.uniform(-r * 0.6, r * 0.6), z + r * 1.1, rr.uniform(2, 6), 0.6)
    glow(x, y, z + r * 0.7, ICE, 160, r * 1.8)
F.places.append((560, 20, FL, 160, "the Frost Gardens", "Frost Gardens"))

# ---------------- the Hunters' Camp (south-east) ----------------
HC = (470.0, -560.0)
F.cave(HC[0], HC[1], FL, 80, "the Hunters' Camp", "Hunters' Camp", rough=0.22, height=34)
fire(HC[0], HC[1], FL, [1.0, 0.6, 0.3])
glow(HC[0], HC[1], FL + 4, LAMP, 1600, 60)
F.d["rocks"].append([HC[0], HC[1], FL - 0.4, 3.4, 0.4])          # the fire's ring of stones
HIDE = [[0.62, 0.48, 0.35], [0.55, 0.42, 0.32], [0.7, 0.58, 0.42], [0.5, 0.36, 0.28]]
for k in range(9):                              # hide tents round the fire, facing it
    a = k / 9 * math.tau
    x, y = HC[0] + math.cos(a) * 30, HC[1] + math.sin(a) * 30
    F.d["stalls"].append({"at": [x, y, FL], "facing": [-math.cos(a), -math.sin(a)], "width": 7, "color": HIDE[k % 4]})
    glow(x, y, FL + 3, LAMP, 90, 10)
for k in range(5):                              # drying racks: two posts and a line of hides
    a = k / 5 * math.tau + 0.3
    x, y = HC[0] + math.cos(a) * 52, HC[1] + math.sin(a) * 52
    for s in (-1, 1):
        F.d["pillars"].append({"at": [x + s * 4 * math.sin(a), y - s * 4 * math.cos(a), FL], "radius": 0.35, "height": 4})
    F.d["garlands"].append({"from": [x + 4 * math.sin(a), y - 4 * math.cos(a), FL + 3.8], "to": [x - 4 * math.sin(a), y + 4 * math.cos(a), FL + 3.8], "count": 4, "color": [0.9, 0.7, 0.45]})
for k in range(12):
    icicle(HC[0] + r2.uniform(-60, 60), HC[1] + r2.uniform(-60, 60), FL + 33, r2.uniform(3, 8), 0.8)
F.places.append((HC[0], HC[1], FL, 75, "the Hunters' Camp", "Hunters' Camp"))

# ---------------- the Glass Maze (south-west) ----------------
GM = carved_grid(F, random.Random(8041), -800, -790, 10, 9, 30, FL, "the Glass Maze", "Glass Maze", width=3.4, height=6.0, room=0.25)
for i, (x, y, z) in enumerate(GM):
    if i % 2 == 0:
        cluster(x + 1.4, y + 1.4, z, 0.9)
    if i % 3 == 0:
        glow(x, y, z + 5, ICE, 140, 16)
    if i % 5 == 1:
        icicle(x, y, z + 6, 2.5, 0.4)
F.places.append((-665, -670, FL, 140, "the Glass Maze", "Glass Maze"))

# ---------------- the Hanging Glacier (north-east) ----------------
HG = (520.0, 560.0)
F.cave(HG[0], HG[1], FL, 95, "the Hanging Glacier", "Hanging Glacier", rough=0.2, height=70)
for k in range(40):                             # the mountain of ice hanging from the roof
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 34)
    F.d["rocks"].append([HG[0] + math.cos(a) * d, HG[1] + math.sin(a) * d, FL + 58 - d * 0.5, r2.uniform(10, 16), 0.2])
for k in range(26):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 34)
    icicle(HG[0] + math.cos(a) * d, HG[1] + math.sin(a) * d, FL + 46 - d * 0.6, r2.uniform(6, 22), r2.uniform(1.0, 2.4))
F.d["pools"].append({"what": "meltwater under the glacier", "center": [HG[0], HG[1], FL + 0.3], "size": [90, 90]})
for k in range(8):
    a = k / 8 * math.tau
    glow(HG[0] + math.cos(a) * 30, HG[1] + math.sin(a) * 30, FL + 20, DEEP, 1100, 60)
    fire(HG[0] + math.cos(a) * 72, HG[1] + math.sin(a) * 72, FL)
glow(HG[0], HG[1], FL + 36, ICE, 2000, 70)
F.places.append((HG[0], HG[1], FL, 90, "the Hanging Glacier", "Hanging Glacier"))

# ---------------- the Rime Stair (north) ----------------
RS = (240.0, 760.0)
F.cave(RS[0], RS[1], FL, 20, "the Rime Stair's cave", "Rime Stair", rough=0.25, height=18)
F.add("stairs", {"what": "the Rime Stair, down to floor 3", "from": [RS[0], RS[1] - 4, FL], "to": [RS[0] - 60, RS[1] - 4, FL - 40], "width": 6, "height": 7})
F.places.append((RS[0] - 60, RS[1] - 4, FL - 40, 6, "the Rime Stair: the way down to floor 3", "Rime Stair"))
fire(RS[0] + 8, RS[1] + 6, FL)

# ---------------- the ways between ----------------
def link(a, b, radius=3.6):
    F.burrow(a, b, radius=radius, rough=0.22, wander=8)


link((SF[0], SF[1] + 22, FL), (GH[0], y0 - 2, FL), 4.4)
link((GH[0], GH[1] + GL / 2 + 2, UP), (AC[0] + 20, AC[1] - 125, FL), 4.0)
link((GH[0] - GW / 2 - 2, GH[1] - 100, FL), (IB[0] + 42, IB[1] - 60, FL), 3.8)
link((GH[0] + GW / 2 + 2, GH[1], UP), nearest(FG, (330, 0))[:3], 3.8)
link(nearest(FG, (560, -220))[:3], (HC[0], HC[1] + 78, FL), 3.6)
link((HC[0] - 78, HC[1], FL), (SF[0] + 22, SF[1], FL), 3.6)
link(nearest(FG, (620, 260))[:3], (HG[0], HG[1] - 92, FL), 3.6)
link((HG[0] - 92, HG[1] + 20, FL), (AC[0] + 128, AC[1] + 10, FL), 3.6)
link((AC[0] + 80, AC[1] + 100, FL), (RS[0] - 10, RS[1] - 18, FL), 3.4)
link((AC[0] - 128, AC[1], FL), (IB[0] + 42, IB[1] + IBL / 2 - 30, FL), 3.6)
link(nearest(GM, (-500, -540))[:3], (IB[0] - 42, IB[1] - IBL / 2 + 30, FL), 3.2)
link(nearest(GM, (-530, -760))[:3], (SF[0] - 22, SF[1], FL), 3.2)
NW = cave_maze(F, random.Random(8051), (-800, 300, -300, 780), FL, 12, 90, 9, 15, "a snow cave", "Snow Caves", rough=0.28, zvar=3, tunnel=3.0)
for x, y, z, r in NW:                           # snow drifting in on a wind from nowhere
    F.d["mist"].append({"what": "blowing snow", "center": [x, y, z + r * 0.5], "half": [r * 0.8, r * 0.8, r * 0.5], "density": 0.012, "color": [0.9, 0.95, 1.0]})
    glow(x, y, z + r * 0.7, ICE, 200, r * 1.8)
    for k in range(3):
        icicle(x + r2.uniform(-r * 0.5, r * 0.5), y + r2.uniform(-r * 0.5, r * 0.5), z + r * 1.1, r2.uniform(2, 6), 0.6)
F.places.append((-550, 540, FL, 140, "the Snow Caves", "Snow Caves"))
link(nearest(NW, (-300, 500))[:3], (AC[0] - 125, AC[1] + 20, FL), 3.2)
link(nearest(NW, (-560, 300))[:3], (IB[0] - 42, IB[1] + IBL / 2 - 30, FL), 3.2)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] - 4, SF[1] - 14, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 6]},
    "giants-hall": {"eye": [GH[0] + 10, y0 + 76, UP + 4], "look": [GH[0], TY, UP + 22], "float": True},
    "giants-throne": {"eye": [GH[0] + 14, TY - 60, UP + 3], "look": [GH[0], TY + 8, UP + 22], "float": True},
    "aurora-cavern": {"eye": [AC[0], AC[1] - 100, FL + 4], "look": [AC[0], AC[1] + 20, FL + 30], "float": True},
    "ice-bridges": {"eye": [IB[0] + 4, IB[1] - IBL / 2 + 6, FL + 10], "look": [IB[0], IB[1] - IBL / 2 + 180, FL - 6], "float": True},
    "frost-gardens": {"eye": [FG[4][0] - FG[4][3] * 0.2, FG[4][1] - FG[4][3] * 0.2, FG[4][2] + 2.5], "look": [FG[4][0] + FG[4][3], FG[4][1] + FG[4][3] * 0.3, FG[4][2] + 1], "float": True},
    "hunters-camp": {"eye": [HC[0] - 54, HC[1] - 20, FL + 3], "look": [HC[0], HC[1], FL + 2], "float": True},
    "glass-maze": {"eye": [GM[44][0], GM[44][1], FL + 1.7], "look": [GM[44][0] + 30, GM[44][1], FL + 2]},
    "hanging-glacier": {"eye": [HG[0] - 70, HG[1] - 30, FL + 4], "look": [HG[0], HG[1], FL + 34], "float": True},
})
out = f"{REPO}/data/labyrinths/frozen-halls-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
