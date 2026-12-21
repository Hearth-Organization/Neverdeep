"""Writes Rootdeep's floor 2, the Underbloom (data/labyrinths/rootdeep-floor-2.json): about a mile across, where the
great roots reach water and flower in the dark, and where the elves who followed them down built a town among them.

python3 rootdeep2.py [neverdeep repo dir]

  The Stair Foot (south): the Hollow Stair from the Rootways comes down here.
  The Root Bridges (middle): a chasm a third of a mile long, crossed only by roots that grew from wall to wall; you
      walk on their backs. The floor's landmark.
  The Hollow Town (north): an elf town built among the roots, houses wrapped in them, lamps in the windows.
  The Bloom Cavern (west): a cavern of great glowing flowers, pink and violet, their pollen drifting like sparks.
  The Seepways (east): narrow wet tunnels, pools in every hollow, glowing threads hanging from the roots.
  The Root Spiral (south-east): a root as thick as a road winding down round a shaft; the way down to floor 3 is at
      its foot.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Rootdeep, floor 2: the Underbloom", 0.8, 6002)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.16, 0.18, 0.13]
F.d["bounce"] = 0.8
F.d["haze"] = [0.14, 0.2, 0.14, 0.0012]
F.d["rock_tint"] = [0.66, 0.52, 0.38]
F.d["stone_tint"] = [0.78, 0.7, 0.56]
F.d["stone_scale"] = 1.0
rng = F.rng
r2 = random.Random(60022)
FL = -100.0
SAP = [1.0, 0.68, 0.28]
MOSS = [0.45, 1.0, 0.55]
BLOOM = [[1.0, 0.45, 0.75], [0.75, 0.45, 1.0], [1.0, 0.6, 0.9], [0.6, 0.55, 1.0]]
LAMP = [1.0, 0.78, 0.5]
ROOTCOL = [0.55, 0.45, 0.3]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def root(pts, r0, r1, rough=0.3):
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
        t += max(0.003, r * 0.45 / max(L, 1))


def hanging(x, y, z, spread, n, col=ROOTCOL, longest=12):
    F.d["roots"].append([x, y, z, spread, n, *col, longest])


# ---------------- the Stair Foot (south) ----------------
SF = (0.0, -700.0)
F.cave(SF[0], SF[1], FL, 22, "the Stair Foot", "Stair Foot", rough=0.3, height=18)
F.add("stairs", {"what": "the Hollow Stair, down from the Rootways", "from": [0.0, -660.0, FL + 30], "to": [0.0, -686.0, FL], "width": 5, "height": 7})
F.places.append((0.0, -660.0, FL + 30, 6, "the Hollow Stair: the way up to floor 1", "Stair Foot"))
fire(SF[0] - 6, SF[1] - 6, FL)
fire(SF[0] + 6, SF[1] - 6, FL)
hanging(SF[0], SF[1], FL + 17, 12, 10)

# ---------------- the Root Bridges (middle) ----------------
CX, CY0, CY1, CW = 0.0, -320.0, 320.0, 64.0
F.places.append((CX, 0, FL, 320, "the Root Bridges", "Root Bridges"))
RB = []
for k in range(9):                              # roots grown across, thick enough to walk on their backs
    y = CY0 + 40 + k * 70 + r2.uniform(-10, 10)
    z = FL - r2.choice([2, 2, 2, 20, 34])
    a, b = (CX - CW / 2 - 8, y + r2.uniform(-10, 10)), (CX + CW / 2 + 8, y + r2.uniform(-10, 10))
    sag = r2.uniform(3, 8)
    root([(a[0], a[1], z), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z - sag), (b[0], b[1], z)], 3.2, 3.2, 0.25)
    RB.append(((a[0], a[1], z), (b[0], b[1], z)))
    for t in (0.25, 0.5, 0.75):
        glow(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + 3.5 - sag * math.sin(math.pi * t), SAP, 70, 12)
for k in range(30):                             # roots hanging into the chasm, down out of sight
    hanging(CX + r2.uniform(-24, 24), r2.uniform(CY0, CY1), FL + 26, 6, 6, ROOTCOL if k % 3 else MOSS, 40)
for k in range(12):
    glow(CX, CY0 + 20 + k * 54, FL - 90, MOSS, 2600, 110)           # a green glow far below
    glow(CX + r2.choice((-22, 22)), CY0 + 40 + k * 54, FL + 14, SAP, 2400, 90)   # sap-lamps hung from the roof roots
    glow(CX, CY0 + 30 + k * 54, FL - 40, MOSS, 900, 70)
for side in (-1, 1):                            # the rim paths
    for k in range(9):
        y = CY0 + 30 + k * 72
        F.cave(CX + side * (CW / 2 + 12), y, FL, 13, "the chasm's rim", "Root Bridges", rough=0.28, height=12)
        fire(CX + side * (CW / 2 + 16), y + 4, FL)
    for k in range(8):
        F.burrow((CX + side * (CW / 2 + 12), CY0 + 30 + k * 72, FL), (CX + side * (CW / 2 + 12), CY0 + 30 + (k + 1) * 72, FL), radius=4.0, rough=0.25, wander=6, what="the rim path")
y = CY0
while y <= CY1:                                 # the chasm, dug after the rim caves so they can't refill it
    for z in (FL - 80, FL - 46, FL - 12):
        F.add("rooms", {"what": "the Root Chasm", "at": [CX + r2.uniform(-4, 4), y, z], "radius": CW / 2 + r2.uniform(-2, 4), "rough": 0.28})
    y += 24

# ---------------- the Hollow Town (north) ----------------
HT = (0.0, 560.0)
F.cave(HT[0], HT[1], FL, 135, "the Hollow Town", "Hollow Town", rough=0.22, height=50)
rh = random.Random(6031)
for x, y in scatter(rh, (HT[0] - 85, HT[1] - 85, HT[0] + 85, HT[1] + 85), 34, 22):
    if math.hypot(x - HT[0], y - HT[1]) > 82 or math.hypot(x - HT[0], y - HT[1]) < 14:
        continue
    w, l, h = rh.uniform(8, 12), rh.uniform(7, 10), rh.uniform(6, 9)
    solid("a root-wrapped house", x - w / 2, y - l / 2, FL - 1, x + w / 2, y + l / 2, FL + h)
    F.add("blocks", {"what": "inside the house", "min": [x - w / 2 + 0.8, y - l / 2 + 0.8, FL], "max": [x + w / 2 - 0.8, y + l / 2 - 0.8, FL + h - 1]})
    F.add("blocks", {"what": "a door", "min": [x - 1.2, y - l / 2 - 0.2, FL], "max": [x + 1.2, y - l / 2 + 1, FL + 2.8]})
    solid("the house's upper storey", x - w / 2 + 1.6, y - l / 2 + 1.6, FL + h - 0.5, x + w / 2 - 1.6, y + l / 2 - 1.6, FL + h + 3)
    for wx in (-w / 4 - 0.4, w / 4 + 0.4):
        F.add("blocks", {"what": "a window", "min": [x + wx - 1.1, y - l / 2 - 0.2, FL + 3.2], "max": [x + wx + 1.1, y - l / 2 + 1, FL + 5.4]})
    glow(x, y, FL + 3, LAMP, 90, 9)
    glow(x, y - l / 2 - 2, FL + 3.2, LAMP, 160, 14)              # the lamp by the door
    for j in range(2):                          # roots wrapping over the roof and down the walls
        a = rh.uniform(0, math.pi)
        root([(x + math.cos(a) * (w / 2 + 2), y + math.sin(a) * (l / 2 + 2), FL - 0.5),
              (x + math.cos(a) * w * 0.3, y + math.sin(a) * l * 0.3, FL + 2 * (h + 4.6) + 0.5),
              (x - math.cos(a) * (w / 2 + 2), y - math.sin(a) * (l / 2 + 2), FL - 0.5)], 1.5, 1.3, 0.25)
for k in range(10):
    a = k / 10 * math.tau
    glow(HT[0] + math.cos(a) * 60, HT[1] + math.sin(a) * 60, FL + 34, SAP if k % 2 else MOSS, 1000, 70)
    hanging(HT[0] + math.cos(a) * 70, HT[1] + math.sin(a) * 70, FL + 44, 10, 10, ROOTCOL, 24)
for k in range(5):                              # great roots standing through the town, roof to floor
    a = k / 5 * math.tau + 0.3
    x, y = HT[0] + math.cos(a) * 40, HT[1] + math.sin(a) * 40
    root([(x, y, FL + 48), (x + 2, y - 2, FL + 24), (x, y, FL - 1)], 5.0, 6.5, 0.3)
fire(HT[0], HT[1], FL)
glow(HT[0], HT[1], FL + 40, LAMP, 1400, 90)
F.places.append((HT[0], HT[1], FL, 100, "the Hollow Town", "Hollow Town"))

# ---------------- the Bloom Cavern (west) ----------------
BC = (-520.0, 120.0)
F.cave(BC[0], BC[1], FL, 95, "the Bloom Cavern", "Bloom Cavern", rough=0.28, height=44)
for k in range(70):                             # the great flowers: tall stalks, broad bright heads
    a, d = r2.uniform(0, math.tau), r2.uniform(6, 86)
    c = r2.choice(BLOOM)
    F.d["mushrooms"].append([BC[0] + math.cos(a) * d, BC[1] + math.sin(a) * d, FL, r2.uniform(2.5, 8), r2.uniform(2, 5), *c])
for k in range(60):                             # pollen drifting like sparks
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 80)
    glow(BC[0] + math.cos(a) * d, BC[1] + math.sin(a) * d, FL + r2.uniform(4, 20), r2.choice(BLOOM), 25, 6)
for k in range(8):
    a = k / 8 * math.tau
    glow(BC[0] + math.cos(a) * 50, BC[1] + math.sin(a) * 50, FL + 30, BLOOM[k % 4], 900, 60)
    hanging(BC[0] + math.cos(a) * 60, BC[1] + math.sin(a) * 60, FL + 40, 10, 8, MOSS, 20)

# ---------------- the Seepways (east) ----------------
SW = cave_maze(F, random.Random(6041), (330, -460, 800, 360), FL, 22, 78, 8, 15, "a seep hollow", "Seepways", rough=0.3, zvar=3, tunnel=2.8, extra=0.3)
for x, y, z, r in SW:
    F.d["pools"].append({"what": "a seep pool", "center": [x, y, z + 0.3], "size": [r * 1.1, r]})
    F.d["roots"].append([x, y, z + r * 1.05, r * 0.6, 10, 0.4, 0.9, 0.6, r * 0.9])         # glowing threads
    glow(x, y, z + r * 0.8, MOSS, 180, r * 1.6)
    glow(x, y, z - 0.4, MOSS, 60, r)
    if r2.random() < 0.3:
        fire(x + r * 0.5, y, z)

# ---------------- the Root Spiral (south-east) and the way down ----------------
RS = (420.0, -640.0)
for z in range(0, 7):                           # the shaft
    F.add("rooms", {"what": "the Root Spiral's shaft", "at": [RS[0], RS[1], FL - 4 - z * 10], "radius": 44, "rough": 0.25})
F.add("rooms", {"what": "the Root Spiral's mouth", "at": [RS[0], RS[1], FL + 6], "radius": 40, "rough": 0.25})
pts = []
for i in range(121):                            # the root winding down round it, wide enough to walk
    t = i / 120
    a = t * 2.2 * math.tau
    pts.append((RS[0] + math.cos(a) * 34, RS[1] + math.sin(a) * 34, FL - 1.5 - t * 62))
for i in range(0, 120, 2):
    root([pts[i], pts[i + 1], pts[i + 2]], 3.8, 3.8, 0.2)
solid("the Spiral's floor", RS[0] - 50, RS[1] - 50, FL - 130, RS[0] + 50, RS[1] + 50, FL - 67)
F.d["pools"].append({"what": "water at the Spiral's foot", "center": [RS[0], RS[1], FL - 66], "size": [120, 120]})
for k in range(10):
    glow(pts[k * 12][0], pts[k * 12][1], pts[k * 12][2] + 4, SAP, 260, 24)
glow(RS[0], RS[1], FL - 60, MOSS, 2000, 80)
glow(RS[0], RS[1], FL - 20, SAP, 1200, 70)
F.add("stairs", {"what": "the Spiral Stair, down to floor 3", "from": [RS[0] + 36, RS[1], FL - 66], "to": [RS[0] + 96, RS[1], FL - 96], "width": 5, "height": 7})
F.places.append((RS[0] + 96, RS[1], FL - 96, 6, "the Spiral Stair: the way down to floor 3", "Root Spiral"))
F.places.append((RS[0], RS[1], FL, 30, "the Root Spiral", "Root Spiral"))

# ---------------- the ways between ----------------
def link(a, b, radius=3.4):
    F.burrow(a, b, radius=radius, rough=0.25, wander=8)


link((SF[0], SF[1] + 20, FL), (CX - CW / 2 - 12, CY0 + 30, FL), 3.6)
link((SF[0] + 20, SF[1], FL), (CX + CW / 2 + 12, CY0 + 30, FL), 3.6)
link((CX - CW / 2 - 12, CY1 - 10, FL), (HT[0] - 40, HT[1] - 104, FL), 3.8)
link((CX + CW / 2 + 12, CY1 - 10, FL), (HT[0] + 40, HT[1] - 104, FL), 3.8)
link((CX - CW / 2 - 24, 30, FL), (BC[0] + 92, BC[1], FL), 3.6)
link((CX + CW / 2 + 24, -40, FL), nearest(SW, (330, -40))[:3], 3.6)
link(nearest(SW, (500, -460))[:3], (RS[0], RS[1] + 30, FL), 3.6)
link((BC[0], BC[1] + 92, FL), (HT[0] - 105, HT[1], FL), 3.6)
link((HT[0] + 105, HT[1], FL), nearest(SW, (800, 360))[:3], 3.6)
link((BC[0] + 20, BC[1] - 92, FL), (SF[0] - 20, SF[1], FL), 3.6)
for p in [(-300, -420), (250, 300), (-700, -300), (720, -600), (-300, 420)]:   # side hollows, roots hanging in each
    F.cave(p[0], p[1], FL, 15, "a root hollow", "Underbloom", rough=0.3, height=14)
    hanging(p[0], p[1], FL + 14, 9, 8)
    glow(p[0], p[1], FL + 9, SAP, 200, 22)
link((-300, -420 + 15, FL), (CX - CW / 2 - 12, CY0 + 102, FL), 3.0)
link((250, 300 - 15, FL), (CX + CW / 2 + 12, CY1 - 10, FL), 3.0)
link((-700, -300 + 15, FL), (BC[0] - 40, BC[1] - 85, FL), 3.0)
link((720 - 15, -600, FL), (RS[0] + 28, RS[1] + 10, FL), 3.0)
link((-300, 420 - 15, FL), (BC[0] + 60, BC[1] + 70, FL), 3.0)

# ---------------- more districts, so no part of the floor is empty ----------------
RC = carved_grid(F, random.Random(6051), -640, -660, 12, 9, 32, FL, "the Root Cellars", "Root Cellars", width=3.2, height=5.0, room=0.3)
for i, (x, y, z) in enumerate(RC):            # the elves' stores: barrels along the walls, a lamp at every other turn
    if i % 2 == 0:
        glow(x, y, z + 4.2, LAMP, 70, 14)
    if i % 3 == 1:
        for k in range(3):
            F.d["rocks"].append([x - 1.2 + k * 1.2, y + 1.3, z + 0.6, 0.6, 0.05])
    if i % 5 == 0:
        hanging(x, y, z + 5, 1.5, 4, ROOTCOL, 3)
F.places.append((-464, -532, FL, 180, "the Root Cellars", "Root Cellars"))
link(nearest(RC, (-290, -660))[:3], (SF[0] - 20, SF[1], FL), 3.2)
link(nearest(RC, (-460, -400))[:3], (-300, -420 - 15, FL), 3.0)

MG = cave_maze(F, random.Random(6061), (-760, -330, -260, -40), FL, 11, 80, 11, 18, "a mushroom glade", "Mushroom Glade", rough=0.28, zvar=2, tunnel=3.0)
for x, y, z, r in MG:                         # mushrooms as tall as trees, glowing gold and green
    rr = random.Random(int(x * 3 + y))
    for k in range(int(r * 0.6)):
        a, d = rr.uniform(0, math.tau), rr.uniform(0, r * 0.7)
        F.d["mushrooms"].append([x + math.cos(a) * d, y + math.sin(a) * d, z, rr.uniform(2, 7), rr.uniform(1.5, 4), *rr.choice([SAP, MOSS, [0.9, 1.0, 0.5]])])
    glow(x, y, z + r * 0.8, SAP, 220, r * 1.8)
F.places.append((-510, -185, FL, 150, "the Mushroom Glade", "Mushroom Glade"))
link(nearest(MG, (-520, -40))[:3], (BC[0], BC[1] - 92, FL), 3.2)
link(nearest(MG, (-700, -330))[:3], (-700, -300 + 15, FL), 3.0)
link(nearest(MG, (-460, -330))[:3], nearest(RC, (-460, -400))[:3], 3.0)

HGd = cave_maze(F, random.Random(6071), (110, -340, 310, 440), FL, 9, 80, 12, 20, "a hanging garden", "Hanging Gardens", rough=0.28, zvar=3, tunnel=3.2, height=1.4)
for x, y, z, r in HGd:                        # roots hung with glowing bulbs, curtains of them from the roof
    for k in range(5):
        a = k / 5 * math.tau
        hanging(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, z + r * 1.4, r * 0.3, 7, ROOTCOL, r * 1.1)
        glow(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, z + r * 0.5, BLOOM[k % 4], 90, 10)
    glow(x, y, z + r, SAP, 260, r * 2)
F.places.append((210, 50, FL, 150, "the Hanging Gardens", "Hanging Gardens"))
link(nearest(HGd, (110, -300))[:3], (CX + CW / 2 + 12, CY0 + 30 + 72, FL), 3.2)
link(nearest(HGd, (110, 300))[:3], (CX + CW / 2 + 12, CY1 - 10, FL), 3.2)
link(nearest(HGd, (310, 0))[:3], nearest(SW, (330, 0))[:3], 3.2)
link(nearest(HGd, (250, 440))[:3], (250, 300 - 15, FL), 3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "mushroom-glade": {"eye": [MG[2][0] - MG[2][3] * 0.4, MG[2][1], FL + 2.5], "look": [MG[2][0] + MG[2][3], MG[2][1], FL + 4], "float": True},
    "hanging-gardens": {"eye": [HGd[3][0] - HGd[3][3] * 0.6, HGd[3][1] - HGd[3][3] * 0.2, FL + 2.5], "look": [HGd[3][0] + HGd[3][3] * 0.3, HGd[3][1] + HGd[3][3] * 0.3, FL + HGd[3][3] * 0.9], "float": True},
    "root-cellars": {"eye": [RC[50][0], RC[50][1], FL + 1.7], "look": [RC[50][0], RC[50][1] + 30, FL + 2]},
    "stair-foot": {"eye": [SF[0] + 4, SF[1] - 10, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 6]},
    "root-bridges": {"eye": [CX + 2, -200, FL + 8], "look": [CX, -60, FL - 6], "float": True},
    "on-a-root": {"eye": [RB[4][0][0] + 12, RB[4][0][1], RB[4][0][2] + 5.5], "look": [RB[4][1][0], RB[4][1][1], RB[4][1][2] + 3], "float": True},
    "hollow-town": {"eye": [HT[0] - 4, HT[1] - 70, FL + 5], "look": [HT[0], HT[1], FL + 2], "float": True},
    "bloom-cavern": {"eye": [BC[0] + 50, BC[1] - 10, FL + 3.5], "look": [BC[0], BC[1], FL + 8], "float": True},
    "seepways": {"eye": [SW[5][0] - SW[5][3] * 0.6, SW[5][1], SW[5][2] + 2], "look": [SW[5][0], SW[5][1], SW[5][2] + 2], "float": True},
    "root-spiral": {"eye": [RS[0] - 30, RS[1] - 12, FL + 14], "look": [RS[0] + 20, RS[1] + 6, FL - 50], "float": True},
})
out = f"{REPO}/data/labyrinths/rootdeep-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
