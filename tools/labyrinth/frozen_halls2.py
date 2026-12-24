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
  The Rime Stair (north): the way down to the Heart of Winter.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Frozen Halls, floor 2: the Giants' Hold", 0.8, 8002)
F.solid = True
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
F.add("stairs", {"what": "the Rime Stair, down to the Heart of Winter", "from": [RS[0], RS[1] - 4, FL], "to": [RS[0] - 60, RS[1] - 4, FL - 40], "width": 6, "height": 7})
F.places.append((RS[0] - 60, RS[1] - 4, FL - 40, 6, "the Rime Stair: the way down to the Heart of Winter", "Rime Stair"))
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
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"elementals": ["Ice", "Air", "Water"], "beasts": ["Horn", "Pack", "Moonhop", "Kin"], "undead": ["Gravemage", "Bone", "Hunger"], "spirits": ["Haunt", "Pack", "Noise"], "constructs": ["Golem", "Blade"], "monster-folk": ["Giantkin"], "insects": ["Dust"], "oddities": ["Glass"]}
G.facing_in, G.came_from = 90, "frozen-halls-floor-1"
G.campers = [("tanner", "beastfolk"), ("brewer", "human"), ("trader", "dwarf")]
START = G.entry("the Glacier Stair, down from the Rime Gate", (0, -692, FL + 22), (0, -652, FL), 6, 7)
G.dig(-3, -652.6, FL, 3, -638, FL + 6, "the Glacier Stair's foot", 0.4)
go = G.bend([(-800, -790, -530, -550, 11, 165)])
PALE_, NIGHT = [0.8, 0.92, 1.0], [0.35, 0.5, 0.9]
# the ice arches made walkable: a flat way over each whole one, its feet on the rims
for k in range(8):
    y = IB[1] - IBL / 2 + 40 + k * 62
    if k not in (3, 6):
        G.d["rocks"] = [q for q in G.d["rocks"] if not (abs(q[0] - IB[0]) < 40 and abs(q[1] - y) < 5 and abs(q[2] - FL) < 9 and abs(q[3] - 3.0) < 0.01)]
        G.fill(IB[0] - 42, y - 2.2, FL - 2.4, IB[0] + 42, y + 2.2, FL, "an arch of blue ice, its walk", built=False); G.fill(IB[0] - 38, y - 3, FL - 5, IB[0] - 26, y + 3, FL - 0.8, "an arch's foot", built=False); G.fill(IB[0] + 26, y - 3, FL - 5, IB[0] + 38, y + 3, FL - 0.8, "an arch's foot", built=False)
        for e in (-1, 1): G.dig(IB[0] + e * 24, y - 2.4, FL, IB[0] + e * 42, y + 2.4, FL + 4.5, "the way on to an ice arch", 0.4)
G.d["unreached"] += [{"box": [IB[0] - 44, IB[1] - IBL / 2 - 44, IB[0] + 44, IB[1] + IBL / 2 + 44], "below": FL - 1.2, "why": "the crevasse: a deadly drop"},
                     {"box": [GH[0] - GW / 2 - 4, TY - 18, GH[0] + GW / 2 + 4, TY + 24], "above": UP + 6, "why": "the giants' throne"},
                     {"box": [HG[0] - 60, HG[1] - 60, HG[0] + 60, HG[1] + 60], "above": FL + 6, "why": "the Hanging Glacier"}]

G.steps((GH[0], TY - 15, UP + 5), (GH[0], TY - 26, UP), 8, UP, "steps up the giants' dais", landing=2)

# ---- the Heart of Winter (under the Rime Stair): the last hall
G.district("the Heart of Winter", "a hall of clear ice 600 ft long, and in the ice, in its walls, everyone who came to ask her for something", "blue-white", "the Heart", (60, 756, FL - 40, 70, "the Heart of Winter"), ("elementals", "spirits"))
HW = (66, 756); HZ = FL - 40
G.vaulted(HW[0], HW[1], HZ, 184, 78, 40, "the Heart of Winter", along="x", bay=17, lamps=PALE_, every=1)
for k in range(14):
    x = HW[0] + 76 - k * 11.4
    for e in (-1, 1): G.put("crystals", {"at": [x, HW[1] + e * 36.5, HZ], "count": 5, "size": 1.8, "color": ICE}); 
    if k % 2: icicle(x, HW[1] + (-1) ** (k // 2) * 6, HZ + 39, 5 + k % 5, 1.1)
zt = G.dais(HW[0] - 70, HW[1], HZ, 30, 40, 5, "the Heart's steps")
G.put("crystals", {"what": "the Heart", "at": [HW[0] - 76, HW[1], zt], "count": 16, "size": 5.5, "color": [0.6, 0.85, 1.0]}); G.put("glows", [HW[0] - 70, HW[1], zt + 8, 0.6, 0.85, 1.0, 2400, 110, 0])
for k in range(4): G.roof_light(HW[0] - 60 + k * 42, HW[1], HZ + 30, ICE, 900, 90)
G.guardian(HW[0] - 36, HW[1], HZ, 32, "the Lady of the Hold, a Lady of Endless Winter; the giants didn't leave, they're in the walls", "elementals", "before the Heart of Winter")
G.gate(HW[0] - 62, HW[1] - 34, HZ, "the Whale Road", "frozen-halls-floor-2", facing=270, opened_by=("the giants' horn on the arm of their empty throne: blow it, and the ice in the low arch cracks", (GH[0] + 18, TY - 10, UP + 5)))
G.dig(HW[0] + 86, RS[1] - 7, HZ, RS[0] - 58, RS[1] - 1, HZ + 7, "the Rime Stair's last door")
G.hall(HW[0] - 62, HW[1] - 46, HZ, 16, 18, 10, "the low arch")

# ---- the Standing Herd (south-east of the hall): they were crossing when it froze
G.district("the Standing Herd", "a cavern 700 ft long and nine mammoths in it, mid-stride, ice to the shoulder; the calf is looking back", "pale", "the Matriarch", (230, -390, FL, 60, "the Standing Herd"), ("beasts", "monster-folk"))
G.cavern(FL, [(160, -400, 48, 28), (230, -380, 64, 36), (300, -400, 48, 26)], "the Standing Herd", rough=0.13, label=False)
def mammoth(x, y, s, a):   # head toward a
    c, n = math.cos(a), math.sin(a); P = lambda f, r, z: (x + c * f - n * r, y + n * f + c * r, FL + z)
    for f, z, r in ((-2.6, 5.0, 2.7), (-0.6, 5.6, 3.1), (1.6, 5.9, 2.9)): p = P(f * s, 0, z * s); G.put("rocks", [*p, r * s, 0.1])
    p = P(4.6 * s, 0, 6.7 * s); G.put("rocks", [*p, 1.9 * s, 0.08])
    for f in (-2.8, 2.2):
        for r in (-1.5, 1.5):
            p = P(f * s + 0.5 * r, r * s, 0); G.put("pillars", {"at": list(p), "radius": 0.85 * s, "height": 4.6 * s})
    arc([P(6.0 * s, 0, 6.2 * s), P(7.2 * s, 0, 3.6 * s), P(6.8 * s, 0, 1.2 * s)], 0.75 * s, 0.35 * s, 0.05)
    for r in (-1, 1): arc([P(5.8 * s, r * 0.9 * s, 5.4 * s), P(8.4 * s, r * 1.5 * s, 3.4 * s), P(9.4 * s, r * 0.5 * s, 5.8 * s)], 0.4 * s, 0.16 * s, 0.0)
for x, y, s, a in ((236, -376, 2.0, 0.2), (196, -400, 1.5, 0.1), (206, -350, 1.35, 0.3), (160, -388, 1.4, 0.0), (152, -420, 1.2, 0.2), (268, -412, 1.4, -0.1), (286, -372, 1.25, 0.1), (314, -404, 1.3, 0.0), (254, -432, 0.6, 3.0)): mammoth(x, y, s, a)
for x, y in ((160, -400), (230, -380), (300, -400)): G.roof_light(x, y, FL + 24, PALE_, 700, 80)
for k in range(8): cluster(130 + k * 26, -440 + 8 * math.sin(k * 2.1), FL, 1.4)
G.lair(306, -384, FL, 20, "monster-folk", "Cave Troll", "they've been waiting for one to thaw", 5)
G.way([(SF[0] + 16, SF[1] + 16, FL), (60, -560, FL), (110, -490, FL), (140, -440, FL)], "the herd road, from the Stair Foot", r=3.2)
G.way([(336, -384, FL), (380, -330, FL), (400, -270, FL), tuple(nearest(FG, (440, -220))[:3])], "the way from the Herd to the Frost Gardens", r=2.8)
G.way([(182, -352, FL), (130, -300, FL), (90, -280, FL), (GW / 2 - 2, GH[1] - 182, FL)], "the drovers' door, from the Giants' Hall", r=2.6)
G.nook([(262, -440, FL), (270, -470, FL), (300, -490, FL), (326, -484, FL + 2)], "what the calf was looking back at: a child's sled, and a rope", LAMP)

# ---- the Blind Crevasse (west of the hall)
G.district("the Blind Crevasse", "black ice, a black drop, and a wind that puts lamps out; two bridges, one of which is honest", "truly dark", "the Honest Bridge", (-290, 90, FL, 50, "the Blind Crevasse"), ("undead", "spirits", "elementals"))
G.cavern(FL, [(-350, 60, 48, 22), (-290, 110, 60, 28), (-230, 70, 50, 24)], "the Blind Crevasse", rough=0.16)
G.chasm(-300, 10, -280, 190, FL, 80, "the Blind Crevasse's drop", glow=[0.12, 0.2, 0.5], roof=14, rough=2.2)
G.stone_bridge((-306, 90), (-274, 90), FL, 3, "the Honest Bridge", rail=False, thick=3)
G.stone_bridge((-306, 130), (-294, 130), FL, 3, "the other bridge, which stops", rail=False, thick=3)
for k in range(14): icicle(-370 + k * 12, 80 + 30 * math.sin(k * 1.9), FL + 22, 5 + k % 6, 0.9)
G.put("glows", [-212, 50, FL + 2, 0.6, 0.85, 1.0, 60, 18, 0])
G.lair(-222, 66, FL, 22, "undead", "Bone Necromancer", "a lamp on the far side, held low, by someone who wants company", 7)
G.vista((-352, 74, FL + 1.7), (-212, 50, FL + 2), "a small steady light across the drop")
G.way([(IB[0] + 46, IB[1] + 70, FL), (-460, 40, FL), (-420, 50, FL), (-390, 56, FL)], "the way from the Ice Bridges to the Blind Crevasse", r=2.6)
G.way([(-188, 58, FL), (-150, 40, FL), (-100, -20, FL), (-92, -200, FL), (-GW / 2 + 2, y0 + 12, FL)], "the servants' passage, from the Blind Crevasse to the Giants' Hall", r=2.4)
G.nook([(-240, 118, FL), (-230, 150, FL), (-200, 170, FL - 4), (-180, 160, FL - 5)], "a lamp that wind can't put out", ICE)

# ---- the Hunters' Camp, and the Night Orchard's gate
G.district("the Hunters' Camp", "hide tents round a great fire", "firelit", "the fire", None, ())
G.note_camp(HC[0] + 8, HC[1] - 8, FL, "the Hunters' Camp, a safe camp"); G.folk(HC[0] - 14, HC[1] + 12, FL, [("elder", "beastfolk"), ("minstrel", "human"), ("tailor", "beastfolk")])
G.district("the Frost Gardens", "caves where frost has grown into flowers", "pale", "the biggest fern", None, ("elementals", "insects"))
q = max(FG, key=lambda e: e[1]); gy = q[1] + q[3] + 26
G.way([(q[0], q[1] + q[3] * 0.6, q[2]), (q[0], gy - 8, q[2])], "the passage where the frost flowers turn to real ones", r=2.6); G.hall(q[0], gy, q[2], 20, 20, 10, "the Orchard Door"); G.gate(q[0], gy + 3, q[2], "the Night Orchard", "frozen-halls-floor-2", facing=90)
G.lair(*FG[5][:3], 15, "elementals", "Blizzard Spirit", "the gardener")
G.shortcut([tuple(max(FG, key=lambda e: e[0] - e[1])[:3]), (780, -240, FL), (740, -340, FL), (640, -480, FL), (HC[0] + 60, HC[1] + 40, FL)], "the hunters' run", "a hide curtain, laced on the camp's side", r=2.0)

G.d["unreached"].append({"box": [110, -450, 350, -330], "above": FL + 1.8, "why": "the mammoths' backs"})
# ---- who lives where
G.district("the Stair Foot", "a cave hung with icicles", "firelit", "the fires", None, ())
G.district("the Giants' Hall", "a hall 1,250 ft long cut to the giants' size", "pale, firelit", "the giants' throne", None, ("monster-folk", "constructs"))
G.lair(GH[0], GH[1] + 60, UP, 26, "constructs", "Iron Golem", "footstools, by the giants' measure")
G.district("the Aurora Cavern", "light moving in bands across the roof, over a frozen lake", "green and violet", "the aurora", None, ("spirits", "beasts"))
G.lair(AC[0] + 60, AC[1] + 50, FL, 26, "spirits", "Spirit Pack", "they came down out of the lights")
G.district("the Ice Bridges", "a crevasse crossed by arches of blue ice, two of them broken", "blue", "the third arch", None, ("elementals", "beasts"))
G.lair(IB[0] - 46, IB[1] - 100, FL, 8, "beasts", "Dire Wolf", "they know which arches are broken")
G.district("the Glass Maze", "passages in clear ice", "pale", "the turns", None, ("oddities", "constructs"))
G.lair(*go(GM[44]), 5, "oddities", "Portrait Ghost", "a face behind every wall, and it's one face")
G.district("the Hanging Glacier", "a mountain of ice hung from a cavern's roof", "deep blue", "the Hanging Glacier", None, ("elementals",))
G.lair(HG[0] + 60, HG[1] - 30, FL, 18, "elementals", "Glacier Spirit", "it's what's holding the mountain up")
G.district("the Snow Caves", "caves with a wind and no door it could come from", "dim white", "the drifts", None, ("beasts", "undead"))
G.lair(*NW[6][:3], 10, "undead", "Ghoul Hunter", "last winter's hunters")
G.district("the Rime Stair", "a small cave and a stair", "firelit", "the stair", None, ())
G.rename({"Stair Foot": "the Stair Foot", "Giants' Hall": "the Giants' Hall", "Aurora Cavern": "the Aurora Cavern", "Ice Bridges": "the Ice Bridges", "Frost Gardens": "the Frost Gardens", "Hunters' Camp": "the Hunters' Camp", "Glass Maze": "the Glass Maze", "Hanging Glacier": "the Hanging Glacier", "Snow Caves": "the Snow Caves", "Rime Stair": "the Rime Stair"})
G.view("heart-of-winter", (HW[0] + 84, HW[1] - 4, HZ + 1.7), (HW[0] - 76, HW[1], HZ + 9))
G.view("standing-herd", (178, -430, FL + 1.7), (236, -376, FL + 9))
G.view("blind-crevasse", (-342, 88, FL + 1.7), (-270, 90, FL + 1), "torch")
G.finish("frozen-halls-floor-2", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
