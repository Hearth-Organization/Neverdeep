"""Writes Undersky's floor 1, the Sky Wells (data/labyrinths/undersky-floor-1.json): about a mile across, the top floor
of the labyrinth under the raised plateau, where the plateau's rivers fall through holes in the ground into the dark.

python3 undersky1.py [neverdeep repo dir]

  The Sky Well (north): the way in, a winding tunnel round a round shaft open to the sky, a river falling down its
      middle; windows look out over the drop at every turn.
  The Thunder Hall (middle): a cavern a quarter mile across with three rivers pouring through holes in its roof into
      a lake, spray everywhere. A rope bridge crosses the whole hall, high up, from one balcony to the other; the
      floor ways reach the lake shore. The floor's landmark: you hear it from anywhere on the floor.
  The Ledges (west): a canyon 300 ft deep, narrow ledges down its walls joined by ladders, rope bridges across.
  The Echo Galleries (east): a maze of cut galleries where every word comes back to you.
  The Rope Ways (south-west): caves split by deep cracks, crossed on rope bridges.
  The Rain Garden (south-east): a cavern where the plateau's rain drips through in a hundred threads onto green moss.
  The Plunge (south): a shaft a river falls down, with the stair beside it: the way down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Undersky, floor 1: the Sky Wells", 0.8, 9001)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.15, 0.16, 0.17]
F.d["bounce"] = 0.9
F.d["haze"] = [0.4, 0.45, 0.5, 0.0012]
F.d["rock_tint"] = [0.74, 0.7, 0.64]       # pale plateau limestone
F.d["stone_tint"] = [0.84, 0.8, 0.74]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(90011)
FL = -90.0
DAY = [0.9, 0.96, 1.0]
LAMP = [1.0, 0.76, 0.45]
MOSS = [0.5, 1.0, 0.55]
SPRAY = [0.85, 0.92, 1.0]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def shaft(x, y, top, bottom, r, what):
    """A round shaft from top down to bottom, dug as a stack of balls."""
    z = bottom + r * 0.7
    while z < top + r * 0.5:
        F.add("rooms", {"what": what, "at": [x, y, z], "radius": r, "rough": 0.12})
        z += r * 0.8


def river_fall(x, y, top, bottom, width, what):
    F.add("falls", {"what": what, "top": [x, y, top], "bottom": bottom, "width": width})
    F.d["mist"].append({"what": "spray where the river lands", "center": [x, y, bottom + 5], "half": [width * 2.5, width * 2.5, 6], "density": 0.05, "color": SPRAY})


# ---------------- the Sky Well (north) ----------------
SW = (0.0, 660.0)
SR = 20.0
shaft(SW[0], SW[1], 6, FL - 6, SR, "the Sky Well")
F.d["pools"].append({"what": "the Sky Well's pool", "center": [SW[0], SW[1], FL - 4.5], "size": [28, 28]})
river_fall(SW[0] + 4, SW[1] + 6, 0, FL - 4.5, 5, "a river falling down the Sky Well")
glow(SW[0], SW[1], -4, DAY, 3000, 130)
glow(SW[0], SW[1], FL + 30, DAY, 1400, 70)
# the winding way down round the shaft, a window onto the drop at every quarter turn
turns = 3.25
pts = []
n = 52
for i in range(n + 1):
    t = i / n
    a = t * turns * math.tau + math.pi / 2
    pts.append((SW[0] + math.cos(a) * (SR + 9), SW[1] + math.sin(a) * (SR + 9), -2 + (FL - -2) * t))
for i in range(n):
    F.tunnel(pts[i], pts[i + 1], radius=3.4, carved=True, wander=0, what="the Well Path")
for i in range(4, n, 4):
    x, y, z = pts[i]
    F.tunnel((x, y, z), (SW[0] + (x - SW[0]) * 0.55, SW[1] + (y - SW[1]) * 0.55, z), radius=2.4, carved=True, wander=0, what="a window onto the Sky Well")
    glow(x, y, z + 2.5, LAMP, 60, 10)
F.places.append((SW[0], SW[1] + SR + 9, -2, 6, "the way in from the plateau", "Sky Well"))
F.places.append((SW[0], SW[1], FL, SR, "the Sky Well", "Sky Well"))
F.hall(SW[0], SW[1] - 52, FL, 30, 26, 12, "the Well Landing", "Sky Well")
F.corridor(pts[-1], (SW[0], SW[1] - 40, FL), 5.0, 8.0, "the Well Landing's door")
for dx in (-10, 10):
    fire(SW[0] + dx, SW[1] - 52, FL)

# ---------------- the Thunder Hall (middle) ----------------
TH = (0.0, 140.0)
TZ = FL - 40                                    # its floor: the lake shore, far below the balconies
F.cave(TH[0], TH[1], TZ, 118, "the Thunder Hall", "Thunder Hall", rough=0.22, height=76)
F.d["pools"].append({"what": "the Thunder Hall's lake", "center": [TH[0], TH[1], TZ + 0.3], "size": [130, 120]})
for k, (dx, dy, w) in enumerate([(-38, 30, 9), (34, 44, 7), (4, -40, 11)]):
    x, y = TH[0] + dx, TH[1] + dy
    shaft(x, y, 4, TZ + 60, 9, "a hole in the Thunder Hall's roof")
    river_fall(x, y, 0, TZ + 0.3, w, "a river falling into the Thunder Hall")
    glow(x, y, -6, DAY, 2600, 110)
    glow(x, y, TZ + 40, DAY, 1200, 70)
for k in range(10):                             # rocks round the lake shore, lamps among them
    a = k / 10 * math.tau + 0.2
    F.d["rocks"].append([TH[0] + math.cos(a) * 72, TH[1] + math.sin(a) * 66, TZ, r2.uniform(3, 7), 0.2])
    fire(TH[0] + math.cos(a + 0.3) * 80, TH[1] + math.sin(a + 0.3) * 74, TZ)
for k in range(8):
    a = k / 8 * math.tau
    glow(TH[0] + math.cos(a) * 92, TH[1] + math.sin(a) * 92, TZ + 30, SPRAY, 900, 70)
# the balconies and the high bridge across the whole hall
for sx in (-1, 1):
    bx = TH[0] + sx * 104
    F.hall(bx + sx * 8, TH[1], FL, 18, 14, 9, "a balcony over the Thunder Hall", "Thunder Hall")
    solid("a balcony's floor", bx - 10, TH[1] - 7, FL - 6, bx + 10, TH[1] + 7, FL)
    fire(bx + sx * 4, TH[1] + 5, FL)
    fire(bx + sx * 4, TH[1] - 5, FL)
F.add("bridges", {"what": "the Thunder Bridge, across the whole hall", "from": [TH[0] - 96, TH[1], FL], "to": [TH[0] + 96, TH[1], FL], "width": 2.6})
for k in range(1, 8):                           # lanterns hung along it
    glow(TH[0] - 96 + k * 24, TH[1], FL + 3.5, LAMP, 120, 18)

# ---------------- the Ledges (west) ----------------
LX, LY0, LY1 = -540.0, -40.0, 420.0
LW = 64.0
y = LY0 + 20
while y <= LY1 - 20:                            # the canyon: a deep natural cleft, dug as stacked balls
    for z in (FL - 64, FL - 32, FL - 2):
        F.add("rooms", {"what": "the Ledges' canyon", "at": [LX + r2.uniform(-3, 3), y, z], "radius": LW / 2 + r2.uniform(-2, 3), "rough": 0.25})
    y += 22
F.places.append((LX, (LY0 + LY1) / 2, FL, (LY1 - LY0) / 2, "the Ledges", "Ledges"))
F.d["pools"].append({"what": "the river in the canyon's floor", "center": [LX, (LY0 + LY1) / 2, FL - 88], "size": [LW - 2, LY1 - LY0 - 2]})
for lvl, z in enumerate((FL, FL - 30, FL - 60)):        # ledges down both walls, staggered
    for side in (-1, 1):
        for seg in range(4):
            y0 = LY0 + 10 + seg * 112 + (lvl * 30 if side > 0 else 0)
            y1 = y0 + 80
            if y1 > LY1 - 4:
                continue
            x0 = LX + side * (LW / 2 - 9)
            solid("a ledge", x0, y0, z - 4, LX + side * (LW / 2 + 8), y1, z)
            fire(x0 + side * 3, (y0 + y1) / 2, z)
            if lvl < 2:                         # a ladder down to the ledge below
                F.d["ladders"].append({"top": [x0 + side * 2.5, y1 - 4, z], "depth": 30, "toward": [-side, 0]})
for y in (40, 150, 260, 370):                   # rope bridges across at the top
    F.add("bridges", {"what": "a rope bridge across the Ledges", "from": [LX - LW / 2 + 9, y + 40, FL], "to": [LX + LW / 2 - 9, y + 40, FL], "width": 1.8})
for y in (95, 300):
    F.add("bridges", {"what": "a low rope bridge", "from": [LX - LW / 2 + 9, y + 20, FL - 30], "to": [LX + LW / 2 - 9, y + 20, FL - 30], "width": 1.6})
for k in range(8):
    glow(LX, LY0 + 30 + k * 55, FL + 20, DAY, 1100, 65)
    glow(LX, LY0 + 40 + k * 55, FL - 35, LAMP, 400, 40)
    glow(LX, LY0 + 50 + k * 55, FL - 70, SPRAY, 300, 35)
river_fall(LX - 10, LY1 - 20, FL + 28, FL - 88, 6, "a river falling into the canyon's head")
shaft(LX - 10, LY1 - 20, 4, FL + 20, 8, "a hole over the canyon's head")
glow(LX - 10, LY1 - 20, -6, DAY, 2400, 100)

# ---------------- the Echo Galleries (east) ----------------
EG = carved_grid(F, random.Random(9031), 330, 40, 9, 11, 34, FL, "an echo gallery", "Echo Galleries", width=4.0, height=9.0, room=0.35)
for x, y, z in EG:
    if r2.random() < 0.45:
        fire(x + 1.6, y + 1.6, z)
    else:
        glow(x, y, z + 6, LAMP, 50, 12)
    if r2.random() < 0.25:
        F.d["pillars"].append({"at": [x - 3, y - 3, z], "radius": 0.9, "height": 9})
F.places.append((466, 210, FL, 170, "the Echo Galleries", "Echo Galleries"))

# ---------------- the Rope Ways (south-west) ----------------
RW = cave_maze(F, random.Random(9041), (-800, -780, -300, -300), FL, 13, 95, 18, 26, "a cracked cave", "Rope Ways", rough=0.22, zvar=2, tunnel=3.6)
for x, y, z, r in RW:                           # each cave split by a crack, a rope bridge across it
    a = r2.uniform(0, math.pi)
    cx, cy = math.cos(a), math.sin(a)
    for t in range(-6, 7):
        px, py = x + cx * t * r * 0.16, y + cy * t * r * 0.16
        F.add("rooms", {"what": "a crack", "at": [px, py, z - 24], "radius": 4.2, "rough": 0.3})
        dig("a crack", px - 3.2, py - 3.2, z - 34, px + 3.2, py + 3.2, z + 1)
    F.add("bridges", {"what": "a rope bridge over a crack", "from": [x - cy * 8, y + cx * 8, z], "to": [x + cy * 8, y - cx * 8, z], "width": 1.8})
    glow(x, y, z - 26, SPRAY, 120, 20)
    glow(x, y, z + r * 0.8, DAY if r2.random() < 0.4 else LAMP, 300, r * 1.6)
    fire(x - cy * 10, y + cx * 10, z)

# ---------------- the Rain Garden (south-east) ----------------
RG = (520.0, -440.0)
F.cave(RG[0], RG[1], FL, 80, "the Rain Garden", "Rain Garden", rough=0.22, height=40)
for k in range(40):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 70)
    x, y = RG[0] + math.cos(a) * d, RG[1] + math.sin(a) * d
    F.add("falls", {"what": "rain dripping through the roof", "top": [x, y, FL + 44 - d * 0.2], "bottom": FL, "width": 0.35})
for k in range(70):
    a, d = r2.uniform(0, math.tau), r2.uniform(5, 74)
    F.d["mushrooms"].append([RG[0] + math.cos(a) * d, RG[1] + math.sin(a) * d, FL, r2.uniform(0.8, 3.6), r2.uniform(0.8, 3.0), *MOSS])
for k in range(6):
    a, d = r2.uniform(0, math.tau), r2.uniform(10, 55)
    F.d["pools"].append({"what": "a rain pool", "center": [RG[0] + math.cos(a) * d, RG[1] + math.sin(a) * d, FL + 0.3], "size": [r2.uniform(8, 16), r2.uniform(8, 14)]})
for k in range(8):
    a = k / 8 * math.tau
    glow(RG[0] + math.cos(a) * 48, RG[1] + math.sin(a) * 48, FL + 26, MOSS, 800, 55)
glow(RG[0], RG[1], FL + 34, DAY, 1600, 80)

# ---------------- the Plunge (south) ----------------
PL = (0.0, -600.0)
shaft(PL[0], PL[1], 4, FL - 70, 14, "the Plunge")
river_fall(PL[0], PL[1], 0, FL - 68, 7, "a river falling down the Plunge")
F.d["pools"].append({"what": "the Plunge's pool", "center": [PL[0], PL[1], FL - 68], "size": [22, 22]})
glow(PL[0], PL[1], -6, DAY, 2400, 100)
glow(PL[0], PL[1], FL - 40, SPRAY, 600, 50)
F.hall(PL[0], PL[1] + 34, FL, 34, 22, 12, "the Plunge Landing", "Plunge")
F.tunnel((PL[0], PL[1] + 24, FL + 1), (PL[0], PL[1] + 13, FL + 1), radius=3.0, carved=True, wander=0, what="a window onto the Plunge")
fire(PL[0] - 12, PL[1] + 34, FL)
fire(PL[0] + 12, PL[1] + 34, FL)
F.add("stairs", {"what": "the Plunge Stair, down to floor 2", "from": [PL[0] + 22, PL[1] + 30, FL], "to": [PL[0] + 22, PL[1] - 30, FL - 36], "width": 5, "height": 7})
F.places.append((PL[0] + 22, PL[1] - 30, FL - 36, 6, "the Plunge Stair: the way down to floor 2", "Plunge"))

# ---------------- the ways between ----------------
def link(a, b, radius=3.6):
    F.burrow(a, b, radius=radius, rough=0.2, wander=8)


link((SW[0], SW[1] - 66, FL), (TH[0] - 104 - 16, TH[1] + 4, FL), 3.6)                 # to the west balcony
link((SW[0] + 14, SW[1] - 52, FL), (TH[0] + 104 + 16, TH[1] + 4, FL), 3.6)            # to the east balcony
link((TH[0] - 104 - 16, TH[1] - 4, FL), (TH[0] - 60, TH[1] - 100, TZ), 4.0)          # down to the lake shore
link((TH[0] + 104 + 16, TH[1] - 4, FL), (TH[0] + 60, TH[1] - 100, TZ), 4.0)
link((TH[0], TH[1] - 116, TZ), (PL[0], PL[1] + 46, FL), 4.0)
link((SW[0] - 15, SW[1] - 52, FL), (LX + LW / 2, LY1 - 30, FL), 3.6)
link((TH[0] - 104 - 16, TH[1], FL), (LX + LW / 2, TH[1], FL), 3.6)
link((LX - LW / 2 + 3, LY0 + 5, FL - 60), nearest(RW, (-560, -300))[:3], 3.6)        # from the lowest ledge
link((LX + LW / 2, LY0 + 20, FL), nearest(RW, (-300, -400))[:3], 3.6)
link(nearest(RW, (-300, -650))[:3], (PL[0] - 17, PL[1] + 34, FL), 3.6)
link((TH[0] + 104 + 16, TH[1] + 8, FL), nearest(EG, (330, 150)), 3.4)
link(nearest(EG, (600, 40)), (RG[0] + 10, RG[1] + 78, FL), 3.6)
link((RG[0] - 78, RG[1], FL), (PL[0] + 17, PL[1] + 34, FL), 3.6)
for p in [(-250, 460), (260, 470), (-240, -260), (250, -240)]:   # side caves, each lit from a crack to the sky
    F.cave(p[0], p[1], FL, 15, "a sky-lit cave", "Sky Wells", rough=0.22, height=14)
    shaft(p[0] + 3, p[1], 2, FL + 10, 3.0, "a crack to the sky")
    glow(p[0] + 3, p[1], -4, DAY, 900, 60)
    glow(p[0], p[1], FL + 6, DAY, 200, 22)
link((-250, 460 - 15, FL), (TH[0] - 104 - 16, TH[1] + 6, FL), 3.0)
link((260, 470 - 15, FL), (TH[0] + 104 + 16, TH[1] + 6, FL), 3.0)
link((-240, -260 + 15, FL), (TH[0] - 70, TH[1] - 90, TZ), 3.0)
link((250, -240 + 15, FL), (TH[0] + 70, TH[1] - 90, TZ), 3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "sky-well": {"eye": [pts[24][0] + (SW[0] - pts[24][0]) * 0.5, pts[24][1] + (SW[1] - pts[24][1]) * 0.5, pts[24][2] + 1.7], "look": [SW[0], SW[1], pts[24][2] - 10], "float": True},
    "thunder-hall": {"eye": [TH[0] - 78, TH[1] + 0.3, FL + 2.2], "look": [TH[0] + 20, TH[1] + 6, FL - 8], "float": True},
    "ledges": {"eye": [LX + 4, 40 + 6, FL + 1.7], "look": [LX, 260, FL - 30], "float": True},
    "echo-galleries": {"eye": [EG[50][0], EG[50][1], FL + 3], "look": [EG[61][0], EG[61][1], FL + 3], "float": True},
    "rope-ways": {"eye": [RW[2][0] + RW[2][3] * 0.6, RW[2][1], RW[2][2] + 2.5], "look": [RW[2][0], RW[2][1], RW[2][2] - 4], "float": True},
    "rain-garden": {"eye": [RG[0] + 66, RG[1] - 8, FL + 4], "look": [RG[0], RG[1], FL + 10], "float": True},
    "plunge": {"eye": [PL[0] + 5, PL[1] + 7, FL - 30], "look": [PL[0], PL[1], FL + 10], "float": True},
})
out = f"{REPO}/data/labyrinths/undersky-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
