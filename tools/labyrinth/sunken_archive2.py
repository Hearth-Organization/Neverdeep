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
F.solid = True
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
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"oddities": ["Page", "Glass", "Dark"], "undead": ["Gravemage", "Bone"], "spirits": ["Light", "Haunt", "Noise"], "constructs": ["Gears", "Golem", "Hoard"], "crawlers": ["Stinger", "Coil"], "elementals": ["Earth", "Air"], "ooze": ["Shadow", "Sticky"], "plants": ["Spore"], "insects": ["Dust", "Swarm"], "reptiles": ["Coil", "Serpent"]}
G.facing_in, G.came_from = 0, "sunken-archive-floor-1"
G.campers = [("lamplighter", "human"), ("bookbinder", "dwarf"), ("scribe", "elf")]
START = G.entry("the Archivists' Stair, down from the Sand Gate", (100, SF[1] - 4, FL + 24), (145, SF[1] - 4, FL))
cor_ = [b for b in G.d["blocks"] if b["what"] == "a sealed vault"]
for ds in G.d["door_stones"]:   # a door with only rock behind it: sealed for good
    if not any(b["min"][0] <= ds["at"][0] + 2.2 <= b["max"][0] and b["min"][1] <= ds["at"][1] <= b["max"][1] for b in cor_): ds["rolled"] = True
go = G.bend([(-760, -780, -520, -540, 9, 160), (-400, 40, -130, 250, 9, 150), (190, -470, 400, -290, 8, 150)])
GOLD_, STRUCK = [1.0, 0.82, 0.45], [0.55, 0.65, 0.9]
G.d["unreached"] += [{"box": [x - 13, y - 13, x + 13, y + 13], "below": FL - 1.5, "why": "ledges down a scroll well"} for x, y in SW]
G.d["unreached"] += [{"box": [SD[0] - 35, SD[1] - 35, SD[0] + 35, SD[1] + 35], "above": FL + 5, "why": "the orrery"}]

G.d["unreached"] += [{"box": [270, 460, 830, 780], "above": FL + 4.5, "why": "the fallen roof's boulders"}, {"box": [-800, -240, -380, 660], "above": FL + 1.8, "why": "the tops of the river's dunes"}]

# ---- the Unfinished Library (north-west): the guardian's hall
G.district("the Unfinished Library", "a vaulted hall 600 ft long, books piled in towers down both sides, and one open on a stand at the end with a pen moving in it", "lamplit", "the Open Book", (-170, 620, FL, 70, "the Unfinished Library"), ("oddities", "constructs"))
UL = (-170, 620)
G.vaulted(UL[0], UL[1], FL, 184, 66, 36, "the Unfinished Library", along="x", bay=15, lamps=LAMP, every=2)
for k in range(20):   # towers of books, each book a slab set a little askew
    x = UL[0] - 80 + (k // 2) * 15.4; y = UL[1] + (-1) ** k * (11 + (k * 5) % 4); n = 4 + (k * 7) % 9
    for j in range(n): dx, dy = 0.5 * math.sin(j * 2.3 + k), 0.5 * math.cos(j * 1.7 + k); G.fill(x - 1.9 + dx, y - 1.4 + dy, FL + j * 0.9 - 0.3, x + 1.9 + dx, y + 1.4 + dy, FL + (j + 1) * 0.9, "a tower of books", built=True)
zt = G.dais(UL[0] - 70, UL[1], FL, 26, 34, 5, "the Open Book's stand")
for e in (-1, 1):
    for j in range(4): G.fill(UL[0] - 74, UL[1] + e * (0.4 + j * 2.2), zt, UL[0] - 64, UL[1] + e * (2.8 + j * 2.2), zt + 2.0 + 0.5 * math.sin(j * 0.9 + 0.5), "the Open Book", built=True)
G.put("glows", [UL[0] - 66, UL[1], zt + 7, *GOLD_, 1200, 60, 0]); G.put("spires", {"at": [UL[0] - 68, UL[1] + 3, zt + 2.4], "height": 7, "radius": 0.35})
for k in range(4): G.roof_light(UL[0] - 60 + k * 42, UL[1], FL + 28, LAMP, 700, 80)
G.guardian(UL[0] - 44, UL[1], FL, 30, "The Unwritten: the last archivist left one page blank, and this is what moved in", "oddities", "before the Open Book")
G.way([(UL[0] + 90, UL[1], FL), (-40, 612, FL), (0, 580, FL), (4, 500, FL), (2, SD[1] + 48, FL)], "the Star Walk's far end, from the Star Dome to the Library", cut=True, width=5, hgt=7, lamps=LAMP, gap=30)
G.way([(UL[0] - 90, UL[1] - 8, FL), (-300, 600, FL), (-340, 560, FL), (DS[0] + 3, 540, FL)], "the porters' way, from the Library to the Deep Way", cut=True, width=4, hgt=6, lamps=LAMP, gap=30)
G.nook([(UL[0] + 30, UL[1] + 32, FL), (-138, 680, FL), (-110, 704, FL + 3), (-84, 700, FL + 3)], "the blank page, folded very small", GOLD_)

# ---- the Unlit Row (south): the second Hall of Lamps
G.district("the Unlit Row", "a hall like the Hall of Lamps, and just as long a list, but every niche is dark and every name struck out", "truly dark", "the One Lamp", (-110, -580, FL, 60, "the Unlit Row"), ("undead", "spirits", "oddities"))
UR = (-110, -580)
G.hall(UR[0], UR[1], FL, 200, 30, 20, "the Unlit Row")
for e in (-1, 1):
    for row in range(4):
        for k in range(24): x = UR[0] - 94 + k * 8.2; G.dig(x - 1, UR[1] + e * 15 - 0.1, FL + 2.5 + row * 3.6, x + 1, UR[1] + e * 16.2, FL + 4.5 + row * 3.6, "a dark lamp niche")
    for k in range(6): G.put("pillars", {"at": [UR[0] - 80 + k * 32, UR[1] + e * 13.4, FL], "radius": 1.4, "height": 20})
G.put("glows", [UR[0] - 86, UR[1] - 15.4, FL + 3.2, *LAMP, 70, 18, 0])
G.lair(UR[0] - 70, UR[1], FL, 14, "undead", "Necro Adept", "the ones who were struck out, relighting themselves one at a time", 6)
G.vista((UR[0] + 92, UR[1], FL + 1.7), (UR[0] - 86, UR[1] - 14, FL + 3), "one lamp lit, at the far end, out of eight hundred")
G.way([(SF[0] - 12, SF[1] + 11, FL), (130, -640, FL), (60, -600, FL), (UR[0] + 98, UR[1], FL)], "the way nobody signs for, from the Stair Foot to the Unlit Row", cut=True, width=4, hgt=6)
G.way([(UR[0] - 96, UR[1] + 4, FL), (-230, -550, FL), (-250, -500, FL), (-250, -458, FL)], "the way from the Unlit Row to the reading room", cut=True, width=3.6, hgt=5)
G.nook([(UR[0] - 98, UR[1] - 6, FL), (-240, -600, FL), (-270, -620, FL - 4), (-280, -646, FL - 5)], "a chisel, and the list it was working from", STRUCK)

# ---- a camp, a shortcut, and the Sandglass Way's gate
G.district("the Lamp Halls", "reading rooms along the carved ways, desks still set out", "lamplit", "the desks", None, ("oddities",))
G.camp(300, -146, FL, "the Lamplighters' Room, a safe camp", seats=2)
G.shortcut([(SF[0] + 3, -420, FL), (200, -300, FL), (250, -220, FL), (296, -158, FL)], "the lamplighters' cut", "a door hidden behind a desk, bolted from the room", cut=True, width=2.8)
G.dist = "the Sand River"
G.way([(pts[-1][0] + 14, pts[-1][1] - 4, FL), (-392, -212, FL), (-376, -214, FL)], "where the sand river goes into the wall", r=2.6); G.hall(-366, -214, FL, 20, 20, 10, "the Sand Door"); G.gate(-363, -214, FL, "the Sandglass Way", "sunken-archive-floor-2", facing=0)
G.exit(DS[0], DS[1] + 72, FL - 35, "the Deep Stair", "floor 3", ("the last line of the Open Book: finish it, and the Deep Stair's door reads it and lets you by", (UL[0] - 60, UL[1] - 5, zt)), facing=90)

# ---- who lives where
G.district("the Stair Foot", "a plain carved hall", "lamplit", "the two fires", None, ())
G.district("the Hall of Lamps", "a hall 1,180 ft long, four hundred lamps in its walls, one for every archivist who ever served", "lamplit, from the walls", "the lamps", None, ("spirits",))
G.lair(HL[0], HL[1] + 110, FL, 13, "spirits", "Dawn Spirit", "the lamps' own keeper; it only minds if you blow one out", 0)
G.district("the Star Dome", "a round hall under crystal stars, stone worlds on rings round its middle", "starlit", "the orrery", None, ("constructs",))
G.lair(SD[0] + 26, SD[1] + 24, FL, 14, "constructs", "Clockwork Knight", "it winds the orrery, or would if you'd let go of the crank")
G.district("the Sealed Vaults", "a maze of rooms behind rolling stone doors", "mostly dark", "the doors", None, ("constructs", "undead"))
G.lair(*go(SV[36]), 5, "constructs", "Barrel Mimic", "one of these doors is not a door")
G.district("the Scroll Wells", "a columned court 1,180 ft long with five wells of scrolls sunk in it", "lamplit", "the deepest well", None, ("insects", "crawlers"))
G.lair(520, 250, FL, 24, "insects", "Locust Swarm", "they've finished the first two wells")
G.district("the Sand River", "a winding cave with a river of sand down it", "gold", "the biggest fall", None, ("crawlers", "elementals"))
G.lair(pts[3][0], pts[3][1], FL, 20, "crawlers", "Siege Scorpion", "it goes downstream when it's hungry")
G.district("the Paper Gardens", "a cave of pale fungus on heaps of rotted paper", "pale", "the biggest heap", None, ("plants", "ooze"))
G.lair(PG[0] - 20, PG[1] + 20, FL, 22, "plants", "Mold Crawler", "it's read everything in here")
G.district("the Catalogue Stacks", "shelved passages, a lamp over every crossing", "lamplit", "the crossings", None, ("oddities",))
G.lair(*go(CS[43]), 5, "oddities", "Scroll Lord", "it will help you find it; it won't let you take it")
G.district("the Collapsed Wing", "fallen halls, light through the broken roof", "sunlit in shafts", "the standing doorway", None, ("crawlers", "reptiles"))
G.lair(*CW_[5][:3], 16, "reptiles", "Lamia", "she came in through the roof and likes the light")
G.district("the Ink Cisterns", "cisterns of dark ink-water, blue lamps on their rims", "dim blue", "the deepest cistern", None, ("ooze", "oddities"))
G.lair(*IC[4][:3], 10, "ooze", "Phantom Gel", "ink that never got used")
G.district("the Copyists' Cells", "small cells, a desk and a candle in each", "candlelit", "the desks", None, ("spirits",))
G.lair(*go(CC[24]), 5, "spirits", "Wraith", "still copying; the page is about you")
G.rename({"Stair Foot": "the Stair Foot", "Hall of Lamps": "the Hall of Lamps", "Star Dome": "the Star Dome", "Sealed Vaults": "the Sealed Vaults", "Scroll Wells": "the Scroll Wells", "Sand River": "the Sand River", "Paper Gardens": "the Paper Gardens", "Deep Stair": "the Unfinished Library", "Lamp Halls": "the Lamp Halls", "Catalogue Stacks": "the Catalogue Stacks", "Collapsed Wing": "the Collapsed Wing", "Ink Cisterns": "the Ink Cisterns", "Copyists' Cells": "the Copyists' Cells"})
G.d["joins"] += [["the Scroll Wells", "the Collapsed Wing"], ["the Scroll Wells", "the Ink Cisterns"], ["the Scroll Wells", "the Star Dome"]]
G.view("unfinished-library", (UL[0] + 80, UL[1] - 2, FL + 1.7), (UL[0] - 60, UL[1], FL + 8))
G.view("unlit-row", (UR[0] - 30, UR[1] + 6, FL + 1.7), (UR[0] - 90, UR[1] - 10, FL + 5), "torch")
G.view("sand-door", (-374, -219, FL + 1.7), (-362, -213, FL + 3))
G.finish("sunken-archive-floor-2", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
