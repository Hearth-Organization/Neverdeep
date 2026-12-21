"""Writes the Sunken Archive's floor 2, the Lamp Halls (data/labyrinths/sunken-archive-floor-2.json): about a mile
across, the older floor under the Sand Gate, where the archivists kept their dead in memory: a lamp for every one of
them, and the records no one was allowed to read.

python3 sunken_archive2.py [neverdeep repo dir]

  The Stair Foot (south): the Archivists' Stair from the Sand Gate comes down here.
  The Hall of Lamps (middle): a hall a quarter mile long, its walls cut into rows of small niches, a lamp burning in
      each one, one for every archivist who ever served. The floor's landmark.
  The Star Dome (north): a round hall under a dome set with crystal stars, an orrery of stone rings turning (once) in
      its middle.
  The Sealed Vaults (south-west): a maze of rooms closed with rolling stone doors, some rolled open, some not.
  The Scroll Wells (east): round wells cut deep into the rock, lined with ledges of scroll niches, ladders between.
  The Sand River (west): a long winding cave where sand runs like water down a channel, pouring in from the floor above.
  The Paper Gardens (south-east): a cave where pale fungus grows on heaps of rotted paper.
  The Deep Stair (north-west): the way down to floor 3.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Sunken Archive, floor 2: the Lamp Halls", 0.8, 5002)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.15, 0.12, 0.09]
F.d["bounce"] = 0.8
F.d["haze"] = [0.2, 0.15, 0.1, 0.0012]
F.d["rock_tint"] = [0.84, 0.72, 0.55]
F.d["stone_tint"] = [0.9, 0.8, 0.63]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(50022)
FL = -70.0
LAMP = [1.0, 0.72, 0.4]
STAR = [0.85, 0.9, 1.0]
SAND = [0.9, 0.75, 0.5]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def sandfall(x, y, top, bottom):
    F.d["mist"].append({"what": "sand falling from a crack", "center": [x, y, (top + bottom) / 2], "half": [1.2, 1.2, (top - bottom) / 2], "density": 0.12, "color": [0.9, 0.75, 0.5]})
    F.d["rocks"].append([x, y, bottom - 2.2, 3.0, 0.15])


# ---------------- the Stair Foot (south) ----------------
SF = (160.0, -690.0)
F.hall(SF[0], SF[1], FL, 30, 26, 12, "the Stair Foot", "Stair Foot")
F.add("stairs", {"what": "the Archivists' Stair, down from the Sand Gate", "from": [160.0, -650.0, FL + 4], "to": [160.0, -677.0, FL], "width": 5, "height": 6})
F.places.append((160.0, -650.0, FL + 4, 6, "the Archivists' Stair: the way up to floor 1", "Stair Foot"))
for dx in (-10, 10):
    fire(SF[0] + dx, SF[1] - 8, FL)

# ---------------- the Hall of Lamps (middle) ----------------
HL = (0.0, -120.0)
HW, HLN, HH = 30.0, 360.0, 22.0
F.hall(HL[0], HL[1], FL, HW, HLN, HH, "the Hall of Lamps", "Hall of Lamps")
for side in (-1, 1):
    x = HL[0] + side * HW / 2
    for row in range(5):                        # rows of niches up the walls, a lamp in each
        z = FL + 2.5 + row * 3.6
        for k in range(44):
            y = HL[1] - HLN / 2 + 6 + k * 8
            dig("a lamp niche", x - (0 if side > 0 else 1.2), y - 1.0, z, x + (1.2 if side > 0 else 0), y + 1.0, z + 2.0)
            if (k + row) % 2 == 0:
                glow(x + side * 0.4, y, z + 0.8, LAMP, 14, 4)
    for k in range(10):                         # buttresses between the bays
        F.d["pillars"].append({"at": [x - side * 1.6, HL[1] - HLN / 2 + 18 + k * 36, FL], "radius": 1.4, "height": HH})
for k in range(9):
    glow(HL[0], HL[1] - HLN / 2 + 20 + k * 40, FL + HH - 3, LAMP, 400, 40)
    fire(HL[0], HL[1] - HLN / 2 + 20 + k * 40, FL)

# ---------------- the Star Dome (north) ----------------
SD = (0.0, 380.0)
F.add("rooms", {"what": "the Star Dome", "at": [SD[0], SD[1], FL + 4], "radius": 52, "rough": 0.02})
solid("the Star Dome's floor", SD[0] - 56, SD[1] - 56, FL - 50, SD[0] + 56, SD[1] + 56, FL)
F.places.append((SD[0], SD[1], FL, 52, "the Star Dome", "Star Dome"))
for k in range(90):                             # crystal stars set in the dome
    a, e = r2.uniform(0, math.tau), r2.uniform(0.25, 1.35)
    F.d["crystals"].append({"at": [SD[0] + math.cos(a) * math.cos(e) * 50, SD[1] + math.sin(a) * math.cos(e) * 50, FL + 4 + math.sin(e) * 50], "count": 3, "size": r2.uniform(0.4, 1.0), "color": STAR, "down": True})
# the orrery: a stone globe on a column, rings of little worlds round it
F.d["pillars"].append({"at": [SD[0], SD[1], FL], "radius": 1.6, "height": 8})
F.d["rocks"].append([SD[0], SD[1], FL + 11, 3.2, 0.02])
for i, (rr, h, n) in enumerate(((9, 10, 1), (15, 11.5, 2), (22, 9.5, 1), (29, 12, 3))):
    for k in range(48):                         # the ring itself, a band of small stones
        a = k / 48 * math.tau
        F.d["rocks"].append([SD[0] + math.cos(a) * rr, SD[1] + math.sin(a) * rr, FL + h, 0.35, 0.0])
    for j in range(n):
        a = r2.uniform(0, math.tau)
        F.d["rocks"].append([SD[0] + math.cos(a) * rr, SD[1] + math.sin(a) * rr, FL + h, 1.2 + i * 0.2, 0.02])
glow(SD[0], SD[1], FL + 22, STAR, 900, 60)
for k in range(12):
    a = k / 12 * math.tau
    fire(SD[0] + math.cos(a) * 40, SD[1] + math.sin(a) * 40, FL)
F.corridor((HL[0], HL[1] + HLN / 2, FL), (SD[0], SD[1] - 52, FL), 8.0, 12.0, "the Starward Walk")

# ---------------- the Sealed Vaults (south-west) ----------------
SV = carved_grid(F, random.Random(5031), -760, -780, 9, 9, 30, FL, "a sealed vault", "Sealed Vaults", width=3.6, height=6.0, room=0.0)
for i, (x, y, z) in enumerate(SV):
    if (i * 7) % 3 == 0:
        s = 6.0
        dig("a vault room", x - s, y - s, z, x + s, y + s, z + 6.5)
        F.d["door_stones"].append({"at": [x + s + 1.0, y, z + 2.4], "facing": [1, 0], "radius": 2.6})
        glow(x, y, z + 5, LAMP, 50, 12)
        for k in range(3):
            solid("a record chest", x - 4 + k * 3, y + s - 2, z - 1, x - 2 + k * 3, y + s - 0.6, z + 1.2)
    elif r2.random() < 0.3:
        fire(x + 1.6, y + 1.6, z)
F.places.append((-640, -660, FL, 130, "the Sealed Vaults", "Sealed Vaults"))

# ---------------- the Scroll Wells (east) ----------------
SW = []
for k, (x, y) in enumerate(((440, 200), (560, 320), (620, 160), (480, 420), (660, 460))):
    SW.append((x, y))
    for z in range(0, 6):                       # the well: a round shaft, ledges stepping down round its wall
        F.add("rooms", {"what": "a scroll well", "at": [x, y, FL - 6 - z * 7], "radius": 10, "rough": 0.03})
    F.add("rooms", {"what": "a scroll well's mouth", "at": [x, y, FL + 3], "radius": 12, "rough": 0.03})
    solid("the well's mouth floor", x - 14, y - 14, FL - 1, x + 14, y + 14, FL)
    dig("the well's opening", x - 7, y - 7, FL - 2, x + 7, y + 7, FL + 0.1)
    for z in range(6):
        for j in range(8):                      # ledges round the wall at every turn
            a = j / 8 * math.tau + z * 0.4
            solid("a niche ledge", x + math.cos(a) * 8.6 - 1.4, y + math.sin(a) * 8.6 - 1.4, FL - 9 - z * 7, x + math.cos(a) * 8.6 + 1.4, y + math.sin(a) * 8.6 + 1.4, FL - 8.4 - z * 7)
        glow(x, y, FL - 8 - z * 7, LAMP, 70, 12)
    F.d["ladders"].append({"top": [x + 6.5, y, FL], "depth": 44, "toward": [-1, 0]})
    fire(x - 12, y + 6, FL)
    F.places.append((x, y, FL, 12, "a scroll well", "Scroll Wells"))
F.hall(550, 310, FL, 300, 360, 14, "the Well Court", "Scroll Wells")
for x, y in SW:                                 # dig the wells again: the court's floor fill must not close them
    dig("the well's opening", x - 7, y - 7, FL - 2, x + 7, y + 7, FL + 0.1)
for i in range(9):                              # the court's columns, kept clear of the wells
    for j in range(11):
        x, y = 430 + i * 30, 150 + j * 32
        if min(math.hypot(x - wx, y - wy) for wx, wy in SW) > 17:
            F.d["pillars"].append({"at": [x, y, FL], "radius": 1.3, "height": 14})
for k in range(10):
    glow(430 + (k % 5) * 60, 200 + (k // 5) * 220, FL + 11, LAMP, 400, 50)

# ---------------- the Sand River (west) ----------------
pts = [(-760, 620), (-640, 520), (-700, 380), (-560, 280), (-640, 140), (-500, 40), (-560, -100), (-420, -200)]
for i in range(len(pts) - 1):
    F.burrow((*pts[i], FL), (*pts[i + 1], FL), radius=12, rough=0.22, what="the Sand River", wander=14)
for i, (x, y) in enumerate(pts):
    F.cave(x, y, FL, 26, "a bend of the Sand River", "Sand River", rough=0.22, height=22)
    for k in range(4):                          # dunes along the channel
        F.d["rocks"].append([x + r2.uniform(-14, 14), y + r2.uniform(-14, 14), FL - 3.5, r2.uniform(5, 9), 0.1])
    SFX = (x + r2.uniform(-6, 6), y + r2.uniform(-6, 6))
    sandfall(SFX[0], SFX[1], FL + 24, FL)
    if i == 2:
        SF2 = SFX
    glow(x, y, FL + 18, SAND, 800, 50)
    glow(x + 10, y - 10, FL + 6, LAMP, 200, 25)
    if i % 2 == 0:
        fire(x + 14, y, FL)
F.places.append((-600, 200, FL, 200, "the Sand River", "Sand River"))

# ---------------- the Paper Gardens (south-east) ----------------
PG = (520.0, -380.0)
F.cave(PG[0], PG[1], FL, 75, "the Paper Gardens", "Paper Gardens", rough=0.22, height=32)
for k in range(30):                             # heaps of rotted paper
    a, d = r2.uniform(0, math.tau), r2.uniform(8, 66)
    F.d["rocks"].append([PG[0] + math.cos(a) * d, PG[1] + math.sin(a) * d, FL - 1.2, r2.uniform(2, 4.5), 0.3])
for k in range(80):
    a, d = r2.uniform(0, math.tau), r2.uniform(5, 70)
    F.d["mushrooms"].append([PG[0] + math.cos(a) * d, PG[1] + math.sin(a) * d, FL, r2.uniform(0.6, 3.0), r2.uniform(0.6, 2.6), 0.95, 0.88, 0.7])
for k in range(7):
    a = k / 7 * math.tau
    glow(PG[0] + math.cos(a) * 40, PG[1] + math.sin(a) * 40, FL + 22, [1.0, 0.92, 0.7], 700, 55)

# ---------------- the Deep Stair (north-west) ----------------
DS = (-380.0, 680.0)
F.hall(DS[0], DS[1], FL, 34, 28, 14, "the Deep Stair's landing", "Deep Stair")
F.add("stairs", {"what": "the Deep Stair, down to floor 3", "from": [DS[0], DS[1] + 14, FL], "to": [DS[0], DS[1] + 74, FL - 36], "width": 5, "height": 6})
F.places.append((DS[0], DS[1] + 74, FL - 36, 6, "the Deep Stair: the way down to floor 3", "Deep Stair"))
for dx in (-12, 12):
    fire(DS[0] + dx, DS[1], FL)

# ---------------- the ways between ----------------
F.corridor((SF[0], SF[1] + 13, FL), (SF[0], HL[1] - HLN / 2 - 40, FL), 6.0, 10.0, "the Mourners' Way")
F.corridor((SF[0] + 3, HL[1] - HLN / 2 - 40, FL), (HL[0], HL[1] - HLN / 2 - 40, FL), 6.0, 10.0, "the Mourners' Way")
F.corridor((HL[0], HL[1] - HLN / 2 - 43, FL), (HL[0], HL[1] - HLN / 2, FL), 6.0, 10.0, "the Mourners' Way")
F.corridor((HL[0] + HW / 2, HL[1] + 40, FL), (400, HL[1] + 40, FL), 6.0, 10.0, "the Wellward Way")
F.corridor((400, HL[1] + 37, FL), (400, 130, FL), 6.0, 10.0, "the Wellward Way")
F.corridor((HL[0] - HW / 2, HL[1] + 20, FL), (-420, HL[1] + 20, FL), 6.0, 10.0, "the Riverward Way")
F.corridor((HL[0] - HW / 2, HL[1] - 140, FL), (-300, HL[1] - 140, FL), 6.0, 10.0, "the Vault Way")
connect(F, (-300, HL[1] - 140, FL), nearest(SV, (-520, -500)), carved=True, radius=3.0, wander=0)
F.corridor((SF[0] + 15, SF[1], FL), (PG[0] - 40, SF[1], FL), 6.0, 10.0, "the Garden Way")
connect(F, (PG[0] - 40, SF[1], FL), (PG[0] - 20, PG[1] - 70, FL), carved=False, radius=3.4, wander=6)
F.corridor((PG[0], PG[1] + 75, FL), (PG[0], 130, FL), 6.0, 10.0, "the Garden Stair")
F.corridor((SD[0] - 52, SD[1], FL), (DS[0], SD[1], FL), 6.0, 10.0, "the Deep Way")
F.corridor((DS[0], SD[1] - 3, FL), (DS[0], DS[1] - 14, FL), 6.0, 10.0, "the Deep Way")
connect(F, (pts[0][0] + 20, pts[0][1], FL), (DS[0] - 17, DS[1], FL), carved=False, radius=3.6, wander=6)
F.corridor((SD[0] + 52, SD[1], FL), (480, SD[1], FL), 6.0, 10.0, "the Star Way")
for p in [(-250, 300), (250, 600), (-250, -450), (300, -150)]:   # reading rooms off the ways
    F.hall(p[0], p[1], FL, 26, 20, 9, "a reading room", "Lamp Halls")
    for k in range(3):
        solid("a reading desk", p[0] - 8 + k * 8 - 2, p[1] - 1, FL - 1, p[0] - 8 + k * 8 + 2, p[1] + 1, FL + 1.0)
        fire(p[0] - 8 + k * 8, p[1], FL + 1.0)
F.corridor((-250, 300 - 10, FL), (-250, HL[1] + HLN / 2 - 30, FL), 5.0, 9.0, "a side way")
F.corridor((-253, HL[1] + HLN / 2 - 30, FL), (HL[0] - HW / 2, HL[1] + HLN / 2 - 30, FL), 5.0, 9.0, "a side way")
F.corridor((250, 600 - 10, FL), (250, SD[1], FL), 5.0, 9.0, "a side way")
F.corridor((-250, -450 + 10, FL), (-250, HL[1] - 140, FL), 5.0, 9.0, "a side way")
F.corridor((300 - 13, -150, FL), (HL[0] + HW / 2, -150, FL), 5.0, 9.0, "a side way")

# ---------------- more districts, so no part of the floor is empty ----------------
INK = [0.35, 0.45, 1.0]
CS = carved_grid(F, random.Random(5061), -400, 40, 10, 8, 30, FL, "the Catalogue Stacks", "Catalogue Stacks", width=3.4, height=9.0, room=0.25)
for i, (x, y, z) in enumerate(CS):           # shelves line the passages; a lamp on every third crossing
    if i % 3 == 1:
        fire(x + 1.4, y + 1.4, z)
    glow(x, y, z + 7.5, LAMP, 150, 22)               # a lamp hung over every crossing
F.places.append((-265, 145, FL, 140, "the Catalogue Stacks", "Catalogue Stacks"))
F.corridor((-400, 40, FL), (-420, 40, FL), 5.0, 9.0, "a side way")
F.corridor((-420, 43, FL), (-420, HL[1] + 20, FL), 5.0, 9.0, "a side way")

CW_ = cave_maze(F, random.Random(5071), (300, 500, 760, 740), FL, 14, 74, 16, 26, "a fallen hall", "Collapsed Wing", rough=0.3, zvar=2, tunnel=3.2)
for x, y, z, r in CW_:                        # where the roof fell: sand drifts, broken pillars, light through cracks
    F.d["rocks"].append([x + r * 0.4, y - r * 0.3, z - 1.5, r * 0.45, 0.35])
    F.d["pillars"].append({"at": [x - r * 0.5, y + r * 0.2, z], "radius": 1.4, "height": r * 0.7})
    sandfall(x, y + r * 0.3, z + r * 1.1, z)
    F.d["mist"].append({"what": "light through the broken roof", "center": [x, y + r * 0.3, z + r * 0.55], "half": [3.5, 3.5, r * 0.55], "density": 0.05, "color": [1.0, 0.85, 0.6]})
    glow(x, y + r * 0.3, z + r * 1.0, [1.0, 0.85, 0.6], 700, r * 2.2)
    glow(x, y, z + r * 0.5, SAND, 200, r * 1.6)
    fire(x - r * 0.3, y - r * 0.4, z)
    fire(x + r * 0.5, y + r * 0.5, z)
    rc = random.Random(int(x * 7 + y))
    for k in range(5):                          # fallen dressed stones, tumbled where they landed
        bx, by, bs = x + rc.uniform(-r * 0.7, r * 0.7), y + rc.uniform(-r * 0.7, r * 0.7), rc.uniform(1.2, 2.6)
        solid("a fallen block", bx - bs, by - bs * 0.6, z - 1, bx + bs, by + bs * 0.6, z + rc.uniform(0.8, 2.4))
    a = rc.uniform(0, math.tau)                 # a piece of the old hall wall still standing, its doorway open
    wx, wy = x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45
    solid("a standing wall", wx - 6, wy - 0.8, z - 1, wx + 6, wy + 0.8, z + r * 0.6)
    dig("its doorway", wx - 1.6, wy - 1.2, z, wx + 1.6, wy + 1.2, z + 4.2)
F.places.append((530, 620, FL, 120, "the Collapsed Wing", "Collapsed Wing"))
connect(F, (480, SD[1], FL), nearest(CW_, (480, 500))[:3], carved=False, radius=3.4, wander=5)
connect(F, (550, 490, FL), nearest(CW_, (600, 520))[:3], carved=False, radius=3.4, wander=5)
connect(F, (250, 600, FL), nearest(CW_, (330, 600))[:3], carved=False, radius=3.0, wander=5)

IC = cave_maze(F, random.Random(5081), (620, -170, 830, 170), FL, 10, 62, 9, 15, "an ink cistern", "Ink Cisterns", rough=0.25, zvar=1.5, tunnel=3.0)
for x, y, z, r in IC:                         # cisterns of dark ink-water, blue lamps on the rims
    F.d["pools"].append({"what": "ink-water", "center": [x, y, z + 0.4], "size": [r * 1.3, r * 1.3]})
    glow(x, y, z + r * 0.8, INK, 220, r * 1.8)
    fire(x + r * 0.6, y, z, [0.5, 0.6, 1.0])
F.places.append((725, 0, FL, 110, "the Ink Cisterns", "Ink Cisterns"))
connect(F, (550 + 150, 130, FL), nearest(IC, (700, 170))[:3], carved=False, radius=3.2, wander=5)
connect(F, nearest(IC, (650, -170))[:3], (PG[0] + 30, PG[1] + 70, FL), carved=False, radius=3.2, wander=5)

CC = carved_grid(F, random.Random(5091), 190, -470, 8, 7, 30, FL, "a copyist's cell", "Copyists' Cells", width=3.0, height=5.0, room=0.35)
for i, (x, y, z) in enumerate(CC):           # small cells with a desk and a candle
    if i % 3 == 0:
        solid("a copying desk", x - 1.5, y + 2.5, FL - 1, x + 1.5, y + 3.4, FL + 1.0)
        fire(x, y + 3, FL + 1.0)
F.places.append((295, -380, FL, 110, "the Copyists' Cells", "Copyists' Cells"))
F.corridor((SF[0], -470, FL), (190, -470, FL), 5.0, 9.0, "a side way")
F.corridor((400, -380, FL), (PG[0] - 60, -380, FL), 5.0, 9.0, "a side way")

# ---------------- views for pictures ----------------
F.d["views"].update({
    "catalogue-stacks": {"eye": [CS[22][0], CS[22][1], FL + 1.7], "look": [CS[22][0], CS[22][1] + 40, FL + 3]},
    "collapsed-wing": {"eye": [CW_[3][0] - CW_[3][3] * 0.35, CW_[3][1] - CW_[3][3] * 0.2, FL + 3], "look": [CW_[3][0] + CW_[3][3] * 0.5, CW_[3][1] + CW_[3][3] * 0.3, FL + 5], "float": True},
    "ink-cisterns": {"eye": [IC[2][0] - IC[2][3] * 0.5, IC[2][1], FL + 2], "look": [IC[2][0] + 8, IC[2][1], FL + 1], "float": True},
    "stair-foot": {"eye": [SF[0] + 4, SF[1] - 10, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 4]},
    "hall-of-lamps": {"eye": [HL[0] + 4, HL[1] - HLN / 2 + 8, FL + 1.7], "look": [HL[0], HL[1], FL + 6]},
    "lamp-niches": {"eye": [HL[0] - 6, HL[1], FL + 3], "look": [HL[0] + HW / 2, HL[1] + 30, FL + 8]},
    "star-dome": {"eye": [SD[0] + 8, SD[1] - 44, FL + 1.7], "look": [SD[0], SD[1], FL + 14]},
    "sealed-vaults": {"eye": [SV[30][0] - 4, SV[30][1] - 4, FL + 2], "look": [SV[30][0] + 6, SV[30][1], FL + 2], "float": True},
    "scroll-well": {"eye": [SW[0][0] + 6, SW[0][1] + 2, FL + 1.5], "look": [SW[0][0] - 3, SW[0][1] - 1, FL - 40], "float": True},
    "sand-river": {"eye": [SF2[0] + 16, SF2[1] - 10, FL + 3], "look": [SF2[0], SF2[1], FL + 8], "float": True},
    "paper-gardens": {"eye": [PG[0] + 55, PG[1] - 15, FL + 2], "look": [PG[0], PG[1], FL + 4], "float": True},
})
out = f"{REPO}/data/labyrinths/sunken-archive-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
