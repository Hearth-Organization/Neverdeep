"""Writes Neverdeep's floor 10, the Giants' Rest (data/labyrinths/neverdeep-floor-10.json): about a mile across, where
the giants who first dug the Neverdeep are buried, or sleep, or were carved: nobody below the surface agrees which.
Everything here is too big for you.

python3 floor10.py [neverdeep repo dir]

  The Wet Steps (west): the Undertow Stair from the Weeping Deep comes down, still dripping, onto a shore of
      six-sided stone columns.
  The Causeway (west): a field of stone columns of every height, packed side by side like the cells of a comb, a path
      stepping across their tops; lower ways wind between them.
  The Hall of Kings (middle): a carved hall a quarter mile long, two rows of seated giants in robes facing each other
      across the aisle, their hands on their knees, lamps burning at their feet.
  The Sleeper (north): a cavern where a giant lies on its back under a blanket of stone, so big the way north climbs
      over its chest.
  The Hand Bridge (north-east): a chasm crossed by a giant's stone arm, its open hand resting on the far rim.
  The Giants' Quarry (south): a stepped pit where unfinished giants lie in the stone they were cut from.
  The Broken Crown (east): a hall where a crown big enough to stand in lies tipped on its side. The floor's
      landmark. Behind it the Crown Stair, the way down to floor 11.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 10: the Giants' Rest", 0.8, 1010)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.14, 0.13, 0.12]
F.d["bounce"] = 0.7
F.d["haze"] = [0.06, 0.055, 0.05, 0.0018]
F.d["rock_tint"] = [0.5, 0.48, 0.46]       # dark basalt
F.d["stone_tint"] = [0.86, 0.82, 0.74]     # the giants' pale stone
F.d["stone_scale"] = 2.0
rng = F.rng
r2 = random.Random(10101)
FL = -480.0
WARM = [1.0, 0.66, 0.36]
GOLD = [1.0, 0.8, 0.4]


def fire(x, y, z, col=WARM):
    F.d["braziers"].append([x, y, z, *col])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def seated_giant(x, y, z, s, face, what="a seated giant"):
    """A giant in a robe sitting on a block throne, hands on its knees, facing face (a unit step along x or y).
    s is its scale: about 10 * s tall sitting."""
    fx, fy = face
    sx, sy = -fy, fx                                   # its right hand side

    def box(part, f0, f1, r0, r1, z0, z1):            # a box in its own frame: f forward, r to its side
        a = (x + fx * f0 + sx * r0, y + fy * f0 + sy * r0)
        b = (x + fx * f1 + sx * r1, y + fy * f1 + sy * r1)
        solid(f"{what}: {part}", a[0], a[1], z + z0 * s, b[0], b[1], z + z1 * s)

    box("its throne", -2.6 * s, 1.0 * s, -2.6 * s, 2.6 * s, 0, 3.0)
    box("its throne's back", -2.6 * s, -1.8 * s, -2.6 * s, 2.6 * s, 3.0, 9.5)
    box("its robe over its lap", -1.6 * s, 2.6 * s, -1.7 * s, 1.7 * s, 3.0, 4.4)
    box("its robe falling to its feet", 1.6 * s, 2.7 * s, -1.8 * s, 1.8 * s, 0, 4.2)
    box("its feet", 2.2 * s, 3.4 * s, -1.6 * s, 1.6 * s, 0, 0.8)
    box("its body in its robe", -1.6 * s, 0.2 * s, -1.4 * s, 1.4 * s, 4.4, 8.0)
    box("its shoulders", -1.4 * s, 0.1 * s, -1.9 * s, 1.9 * s, 7.2, 8.4)
    for side in (-1, 1):                               # its arms down its sides, hands on its knees
        box("its arm", -0.8 * s, 0.4 * s, side * 1.5 * s, side * 2.2 * s, 4.8, 8.0)
        box("its forearm", 0.0 * s, 2.3 * s, side * 1.2 * s, side * 1.9 * s, 4.4, 5.3)
    box("its neck", -0.8 * s, 0.0 * s, -0.5 * s, 0.5 * s, 8.3, 9.0)
    hx, hy = x + fx * (-0.3 * s), y + fy * (-0.3 * s)
    F.d["rocks"].append([hx, hy, z + 9.8 * s, 1.05 * s, 0.04])   # its head
    box("its hood", -1.3 * s, -0.4 * s, -1.2 * s, 1.2 * s, 8.6, 10.9)


# ---------------- the Wet Steps and the Causeway (west) ----------------
F.add("stairs", {"what": "the Undertow Stair, down from the Weeping Deep", "from": [-1100, 0, FL + 30], "to": [-1040, 0, FL], "width": 4, "height": 6})
CW = (-780.0, 0.0)
F.cave(CW[0], CW[1], FL, 230, "the Causeway, a field of stone columns", "Causeway", rough=0.18, height=60)
F.d["falls"].append({"top": [-1048, 0, FL + 34], "bottom": FL, "width": 5})
F.places.append((-1030, 0, FL, 20, "the Wet Steps", "Causeway"))
PATH = []                                     # the column-top path: a line of tall columns across the field
for t in range(0, 420, 3):
    PATH.append((CW[0] - 200 + t, CW[1] + math.sin(t / 60) * 40))
hexr = 4.2
cols = 0
for i in range(-80, 81):
    for j in range(-90, 91):
        x = CW[0] + i * hexr * 1.5
        y = CW[1] + j * hexr * 1.73 + (i % 2) * hexr * 0.87
        d = math.dist((x, y), CW)
        if d > 200:
            continue
        near = min(math.dist((x, y), p) for p in PATH[::4])
        if near < 6.0:
            h = 9.0 + (math.sin(x * 0.7) + math.cos(y * 0.5)) * 0.6          # the path across the tops, nearly level
        elif r2.random() < 0.22:
            continue                                                         # a gap: the lower ways run here
        else:
            h = r2.uniform(1.0, 16.0) * (0.4 + 0.6 * min(1.0, d / 120))      # lower toward the middle
        solid("a stone column", x - hexr * 0.6, y - hexr * 0.6, FL - 1, x + hexr * 0.6, y + hexr * 0.6, FL + h)
        cols += 1
        if near >= 6.0 and r2.random() < 0.05:
            fire(x, y, FL + h)                                                # a fire bowl left on a column top
for k, (x, y) in enumerate(PATH[::12]):
    fire(x, y, FL + 9.6)
F.add("stairs", {"what": "steps up onto the column path", "from": [-1030, 0, FL], "to": [PATH[2][0] + 6, PATH[2][1], FL + 9], "width": 3, "height": 4})
F.d["glows"].append([CW[0], CW[1], FL + 52, *WARM, 900, 200])
for k in range(6):
    a = k * math.pi / 3
    F.d["glows"].append([CW[0] + math.cos(a) * 120, CW[1] + math.sin(a) * 120, FL + 48, *WARM, 900, 150])
F.d["mist"].append({"what": "spray drifting from the Wet Steps", "center": [CW[0] - 150, 0, FL + 3], "half": [60, 80, 3], "density": 0.02, "color": [0.8, 0.82, 0.85]})
F.places.append((CW[0], CW[1], FL, 200, "the Causeway", "Causeway"))

# ---------------- the Hall of Kings (middle) ----------------
HK = (-260.0, 0.0)
HL, HW, HH = 400.0, 120.0, 90.0
F.hall(HK[0], HK[1], FL, HL, HW, HH, "the Hall of Kings", "Hall of Kings")
for k in range(6):
    x = HK[0] - HL / 2 + 40 + k * 64
    for side in (-1, 1):
        seated_giant(x, HK[1] + side * 46, FL, 6.4, (0, -side), "a seated king")
        fire(x + 14, HK[1] + side * 22, FL, GOLD)
        fire(x - 14, HK[1] + side * 22, FL, GOLD)
for x in range(int(HK[0] - HL / 2 + 10), int(HK[0] + HL / 2), 20):
    F.d["torches"] += [[x, HK[1] + 59.6, FL + 6], [x, HK[1] - 59.6, FL + 6]]
for k in range(5):
    F.d["glows"].append([HK[0] - HL / 2 + 40 + k * 80, HK[1], FL + 70, *GOLD, 2200, 160])
F.places.append((HK[0], HK[1], FL, 200, "the Hall of Kings", "Hall of Kings"))
F.corridor((CW[0] + 195, 0, FL), (HK[0] - HL / 2, 0, FL), 12.0, 20.0, "the Kings' Way")
F.d["arches"].append({"what": "the great door of the Hall of Kings", "at": [HK[0] - HL / 2 + 1, 0, FL], "facing": [1, 0], "width": 10, "height": 18})

# ---------------- the Sleeper (north) ----------------
SL = (-200.0, 560.0)
F.cave(SL[0], SL[1], FL, 190, "the cavern of the Sleeper", "Sleeper", rough=0.2, height=70)
# the giant lies along x, head to the east, under a blanket of stone
s = 9.0
F.d["rocks"].append([SL[0] + 13 * s, SL[1], FL + 1.2 * s, 2.3 * s, 0.05])                      # its head
solid("the Sleeper's pillow", SL[0] + 11 * s, SL[1] - 3.2 * s, FL - 1, SL[0] + 16 * s, SL[1] + 3.2 * s, FL + 0.9 * s)
for k in range(9):                                     # the blanket over its body, highest over its chest
    x = SL[0] + 9 * s - k * 2.3 * s
    hgt = 3.4 * s * (1.0 - abs(k - 2) / 9.0)
    w = 3.4 * s if k < 6 else 2.9 * s
    F.d["rocks"].append([x, SL[1], FL - w * 0.55 + hgt * 0.5, w, 0.06])
for k in range(10):                                     # tall fire posts round the Sleeper, lighting its shape
    a = k * 2 * math.pi / 10
    px, py = SL[0] + math.cos(a) * 140, SL[1] + math.sin(a) * 52
    solid("a fire post by the Sleeper", px - 1.2, py - 1.2, FL - 1, px + 1.2, py + 1.2, FL + 10)
    fire(px, py, FL + 10)
for side in (-1, 1):                                    # its feet under the blanket's end
    F.d["rocks"].append([SL[0] - 12.5 * s, SL[1] + side * 1.4 * s, FL + 0.9 * s, 1.3 * s, 0.06])
    solid("the Sleeper's hand on the blanket", SL[0] + 5 * s, SL[1] + side * 2.6 * s, FL + 2.0 * s, SL[0] + 7.5 * s, SL[1] + side * 1.4 * s, FL + 3.3 * s)
F.add("stairs", {"what": "the steps cut up the Sleeper's side", "from": [SL[0] + 4 * s, SL[1] - 70, FL], "to": [SL[0] + 4 * s, SL[1] - 2 * s, FL + 3.1 * s], "width": 3, "height": 4})
F.add("stairs", {"what": "the steps down the Sleeper's other side", "from": [SL[0] + 4 * s, SL[1] + 2 * s, FL + 3.1 * s], "to": [SL[0] + 4 * s, SL[1] + 70, FL], "width": 3, "height": 4})
for dx in range(-150, 151, 30):
    for side in (-1, 1):
        fire(SL[0] + dx, SL[1] + side * 70, FL)
fire(SL[0] + 4 * s + 2, SL[1], FL + 3.2 * s)
F.d["glows"].append([SL[0], SL[1], FL + 62, *WARM, 1000, 180])
for dx in (-100, 0, 100):
    F.d["glows"].append([SL[0] + dx, SL[1] - 80, FL + 50, *WARM, 1300, 160])
F.places.append((SL[0], SL[1], FL, 190, "the Sleeper", "Sleeper"))
connect(F, (HK[0], HK[1] + HW / 2, FL), (SL[0], SL[1] - 150, FL), carved=True, radius=4.0, wander=4)
connect(F, (CW[0] + 60, CW[1] + 190, FL), (SL[0] - 170, SL[1] - 40, FL), carved=False, radius=3.4)

# ---------------- the Hand Bridge (north-east) ----------------
HB = (260.0, 520.0)
F.cave(HB[0] - 90, HB[1], FL, 60, "the near rim of the Hand Bridge", "Hand Bridge", rough=0.2, height=50)
F.cave(HB[0] + 90, HB[1], FL, 60, "the far rim of the Hand Bridge", "Hand Bridge", rough=0.2, height=50)
F.add("blocks", {"what": "the chasm of the Hand Bridge", "min": [HB[0] - 30, HB[1] - 110, FL - 160], "max": [HB[0] + 30, HB[1] + 110, FL + 50], "rough": 1.2})
# the arm: from a shoulder sunk in the near rim, the forearm across the gap, the hand open on the far rim
solid("the giant's shoulder in the rim", HB[0] - 64, HB[1] - 12, FL - 30, HB[0] - 34, HB[1] + 12, FL + 6)
for t in range(0, 64, 2):
    x = HB[0] - 36 + t
    r = 5.0 - t * 0.02
    F.d["rocks"].append([x, HB[1], FL - r + 0.6, r, 0.04])        # the arm, its top a walkway
solid("the arm's walkway", HB[0] - 40, HB[1] - 2.2, FL - 1, HB[0] + 30, HB[1] + 2.2, FL + 0.4)
solid("the giant's palm", HB[0] + 28, HB[1] - 9, FL - 3, HB[0] + 44, HB[1] + 9, FL + 0.4)
for k in range(4):                                                 # its fingers, spread on the rim
    a = -0.6 + k * 0.4
    for t in range(6):
        F.d["rocks"].append([HB[0] + 46 + math.cos(a) * t * 3, HB[1] + math.sin(a) * t * 3 + (k - 1.5) * 2, FL + 0.8, 2.0 - t * 0.12, 0.05])
F.d["rocks"] += [[HB[0] + 36 + t * 2.2, HB[1] - 10 - t * 1.5, FL + 0.8, 2.1 - t * 0.15, 0.05] for t in range(5)]   # its thumb
for x in (HB[0] - 80, HB[0] - 50, HB[0] + 60, HB[0] + 90):
    for side in (-1, 1):
        fire(x, HB[1] + side * 14, FL)
F.d["glows"].append([HB[0], HB[1], FL - 140, 1.0, 0.45, 0.2, 3000, 200])        # firelight far down in the chasm
for x in range(int(HB[0] - 30), int(HB[0] + 40), 14):                                  # lamps along the arm
    fire(x, HB[1] + 1.6, FL + 0.4)
fire(HB[0] + 36, HB[1] - 4, FL + 0.4)
for x in (HB[0] - 90, HB[0] + 90):
    F.d["glows"].append([x, HB[1], FL + 42, *WARM, 1100, 120])
F.d["mist"].append({"what": "haze in the chasm", "center": [HB[0], HB[1], FL - 60], "half": [28, 100, 50], "density": 0.012, "color": [0.75, 0.6, 0.5]})
F.places.append((HB[0], HB[1], FL, 30, "the Hand Bridge", "Hand Bridge"))
connect(F, (SL[0] + 180, SL[1] - 20, FL), (HB[0] - 140, HB[1], FL), carved=False, radius=3.6)

# ---------------- the Giants' Quarry (south) ----------------
GQ = (-180.0, -560.0)
F.cave(GQ[0], GQ[1], FL, 200, "the cavern of the Giants' Quarry", "Giants' Quarry", rough=0.2, height=80)
for k in range(6):                                     # the pit, cut in steps
    r = 150 - k * 22
    F.add("blocks", {"what": "a step of the Giants' Quarry", "min": [GQ[0] - r, GQ[1] - r * 0.75, FL - (k + 1) * 8], "max": [GQ[0] + r, GQ[1] + r * 0.75, FL]})
for k, (x, y) in enumerate(scatter(r2, (GQ[0] - 90, GQ[1] - 60, GQ[0] + 90, GQ[1] + 60), 5, 50)):
    zz = FL - 48
    # an unfinished giant lying in the stone: a rough block body and a head only roughed out
    solid("an unfinished giant", x - 26, y - 6, zz - 1, x + 10, y + 6, zz + 8)
    F.d["rocks"].append([x + 16, y, zz + 5, 6, 0.3])
    fire(x - 30, y + 10, zz)
for k in range(5):                                     # ladders down the steps
    F.d["ladders"].append({"top": [GQ[0] - 150 + k * 22 + 0.6, GQ[1], FL - k * 8], "depth": 8, "toward": [1, 0]})
for a in range(0, 360, 30):
    fire(GQ[0] + math.cos(math.radians(a)) * 165, GQ[1] + math.sin(math.radians(a)) * 125, FL)
F.d["glows"].append([GQ[0], GQ[1], FL + 70, *WARM, 1200, 200])
for k in range(3):
    F.d["glows"].append([GQ[0] - 60 + k * 60, GQ[1], FL - 20, *WARM, 1400, 140])   # the work-fires' light rising out of the pit
F.places.append((GQ[0], GQ[1], FL - 48, 150, "the Giants' Quarry", "Giants' Quarry"))
connect(F, (HK[0] + 40, HK[1] - HW / 2, FL), (GQ[0], GQ[1] + 190, FL), carved=True, radius=4.0, wander=4)
QC = cave_maze(F, r2, (-760, -1000, 300, -760), FL, 10, 110, 16, 30, "a quarrymen's cave", "Giants' Quarry", rough=0.2)
for x, y, z, r in QC:
    fire(x, y, z)
connect(F, nearest(QC, (GQ[0], -760))[:3], (GQ[0], GQ[1] - 180, FL), carved=False, radius=3.4)
connect(F, nearest(QC, (-760, -900))[:3], (CW[0] - 40, CW[1] - 190, FL), carved=False, radius=3.4)

# ---------------- the Broken Crown (east), and the Crown Stair down ----------------
BC = (480.0, -40.0)
F.hall(BC[0], BC[1], FL, 200, 160, 80, "the hall of the Broken Crown", "Broken Crown")
cr = 26.0                                              # the crown, tipped on its side: a ring standing up, its points along it
for k in range(48):
    a = k * 2 * math.pi / 48
    y, z = BC[1] + math.cos(a) * cr, FL + cr + math.sin(a) * cr - 4
    solid("the Broken Crown's band", BC[0] - 9, y - 2.4, z - 2.4, BC[0] + 9, y + 2.4, z + 2.4)
    if k % 6 == 0:                                     # a point of the crown, sticking out sideways
        solid("a point of the Broken Crown", BC[0] + 9, y - 2, z - 2, BC[0] + 26, y + 2, z + 2)
        F.d["crystals"].append({"at": [BC[0] + 27, y, z], "count": 3, "size": 1.6, "color": [1.0, 0.75, 0.3]})
solid("the floor under the crown", BC[0] - 12, BC[1] - 30, FL - 6, BC[0] + 12, BC[1] + 30, FL)
for a in range(0, 360, 30):
    fire(BC[0] + math.cos(math.radians(a)) * 58, BC[1] + math.sin(math.radians(a)) * 58, FL, GOLD)
for a in range(0, 360, 45):
    fire(BC[0] + 16 + math.cos(math.radians(a)) * 34, BC[1] + math.sin(math.radians(a)) * 34, FL, GOLD)
F.d["glows"].append([BC[0], BC[1], FL + 70, *GOLD, 1200, 150])
F.places.append((BC[0], BC[1], FL, 30, "the Broken Crown", "Broken Crown"))
F.corridor((HK[0] + HL / 2, 0, FL), (BC[0] - 100, 0, FL), 12.0, 20.0, "the way from the Hall of Kings to the Broken Crown")
connect(F, (HB[0] + 140, HB[1] - 30, FL), (BC[0], BC[1] + 80, FL), carved=False, radius=3.6)
F.add("stairs", {"what": "the Crown Stair, down to floor 11", "from": [BC[0] + 100, BC[1], FL], "to": [BC[0] + 170, BC[1], FL - 40], "width": 5, "height": 6})
for z, x in ((FL, BC[0] + 104), (FL - 40, BC[0] + 168)):
    fire(x, BC[1] + 3.5, z)
F.places.append((BC[0] + 170, BC[1], FL - 40, 6, "the Crown Stair: the way down to floor 11", "Broken Crown"))

# ---------------- views for pictures ----------------
F.d["views"].update({
    "causeway": {"eye": [PATH[30][0], PATH[30][1], FL + 11], "look": [PATH[70][0], PATH[70][1], FL + 9], "float": True},
    "hall-of-kings": {"eye": [HK[0] - HL / 2 + 6, 8, FL + 1.7], "look": [HK[0] - 40, 0, FL + 34]},
    "sleeper": {"eye": [SL[0] + 4 * s - 30, SL[1] - 120, FL + 16], "look": [SL[0] - 10, SL[1], FL + 14], "float": True},
    "hand-bridge": {"eye": [HB[0] + 2, HB[1] - 86, FL + 12], "look": [HB[0] + 2, HB[1], FL - 6], "float": True},
    "quarry": {"eye": [GQ[0] - 112, GQ[1] - 12, FL + 12], "look": [GQ[0], GQ[1], FL - 44], "float": True},
    "broken-crown": {"eye": [BC[0] + 72, BC[1] - 46, FL + 1.7], "look": [BC[0], BC[1], FL + 18]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-10.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"monster-folk": ["Giantkin", "Orc"], "undead": ["Bone", "Vermin", "Gravemage"], "elementals": ["Earth"], "goblin-kin": ["Hob", "Tunnels"], "beasts": ["Horn", "Ratkin", "Plague"], "constructs": ["Golem"], "crawlers": ["Coil"], "spirits": ["Haunt"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-9"
G.campers = [("cobbler", "dwarf"), ("mason", "dwarf"), ("minstrel", "human")]
START = (-1097, 0, FL + 28.5)
# the steps up over the Sleeper, built (stairs cut in open air were no stairs)
G.d["stairs"] = [q for q in G.d["stairs"] if "the Sleeper's" not in q["what"]]
for e in (-1, 1): G.steps((SL[0] + 4 * s, SL[1] + e * 13, FL + 28.6), (SL[0] + 4 * s, SL[1] + e * 68, FL), 3.6, FL, "the steps up the Sleeper's side", landing=13.5)
# the path over the column tops, close enough to stride, with steps up to it and down from it
G.d["stairs"] = [q for q in G.d["stairs"] if "column path" not in q["what"]]
P_ = [q for q in PATH if q[0] < -614]
G.dig(-1014, -3.4, FL, -978, 3.4, FL + 15, "the way up on to the column path"); G.dig(P_[-1][0] - 2, P_[-1][1] - 3.4, FL, P_[-1][0] + 40, P_[-1][1] + 3.4, FL + 15, "the way down off the column path")
for x, y in P_: G.dig(x - 3.4, y - 3.4, FL + 8.9, x + 3.4, y + 3.4, FL + 15, "over the column path")
for k, (x, y) in enumerate(P_): G.fill(x - 1.9, y - 2.3, FL - 1, x + 1.9, y + 2.3, FL + 9 + 0.28 * math.sin(k * 1.7), "a stone column of the path", built=False)
G.steps((-981, 0, FL + 9), (-1009, 0, FL), 4, FL, "steps up onto the column path", landing=2); G.steps((P_[-1][0] + 1, P_[-1][1], FL + 9), (P_[-1][0] + 27, P_[-1][1], FL), 4, FL, "steps down off the column path", landing=2)
CANDLE = [1.0, 0.78, 0.42]

# ---- the Giants' Table (south-east): laid for a feast nobody finished; the guardian's hall
G.district("the Giants' Table", "a cavern 1,000 ft across with a stone table in it, 490 ft long, still laid, and seven chairs drawn up", "candlelit, from above", "the Table", (430, -480, FL, 80, "the Giants' Table"), ("monster-folk", "beasts"))
TB = (430, -480)
G.cavern(FL, [(TB[0] - 60, TB[1], 104, 58), (TB[0] + 60, TB[1], 104, 58)], "the Giants' Table", rough=0.1, label=False)
TX0, TX1, TY0, TY1, TT = 356, 506, -510, -450, FL + 15.75
G.fill(TX0, TY0, TT - 3, TX1, TY1, TT, "the Giants' Table", built=True)
for x in (TX0 + 8, TX1 - 8):
    for y in (TY0 + 8, TY1 - 8): G.fill(x - 5, y - 5, FL - 1, x + 5, y + 5, TT - 2, "a leg of the Giants' Table", built=True)
G.steps((TX0 + 1, TB[1] + 10, TT), (TX0 - 34, TB[1] + 10, FL), 4, FL, "the servants' stair up to the Table", landing=3)
for k, x in enumerate((382, 430, 478)):   # the chairs down either side, one lying on its back
    for e in (-1, 1):
        y = TB[1] + e * 46
        if k == 1 and e == 1:
            G.fill(x - 9, y - 6, FL - 1, x + 9, y + 26, FL + 5, "a fallen chair", built=True); continue
        G.fill(x - 9, y - 8, FL - 1, x + 9, y + 8, FL + 9, "a giant's chair", built=True); G.fill(x - 9, y + e * 8 - 2, FL - 1, x + 9, y + e * 8 + 2, FL + 27, "a giant's chair: its back", built=True)
    for e in (-1, 1):   # a plate and a cup at each place
        px, py = x, TB[1] + e * 21
        G.fill(px - 6, py - 6, TT - 0.2, px + 6, py + 6, TT + 0.4, "a stone plate", built=True); G.put("pillars", {"at": [px + 10, py, TT], "radius": 2.4, "height": 5.5})
G.put("rocks", [410, TB[1] - 2, TT + 1, 5.5, 0.12]); G.put("rocks", [420, TB[1] + 1, TT + 1, 4.4, 0.12]); G.put("rocks", [404, TB[1] + 4, TT + 0.8, 3.4, 0.12])   # a loaf, gone to stone
for x in (396, 456, 496):   # candles as thick as towers
    G.put("pillars", {"at": [x, TB[1] + (4 if x != 456 else -5), TT], "radius": 1.8, "height": 10}); G.put("glows", [x, TB[1] + (4 if x != 456 else -5), TT + 12.5, *CANDLE, 1500, 130, 0])
for x, y in ((TB[0] - 96, TB[1] - 50), (TB[0] + 100, TB[1] + 50), (TB[0], TB[1] - 84), (TB[0] - 20, TB[1] + 84)): fire(x, y, FL); G.put("glows", [x, y, FL + 12, *WARM, 300, 70, 0])
G.guardian(TB[0] + 46, TB[1] + 4, TT, 24, "the Last Guest, an Elder Giant who will not leave the table until the host comes back", "monster-folk", "on the Giants' Table itself, among the plates")
G.way([(BC[0] - 10, BC[1] - 78, FL), (464, -160, FL), (436, -230, FL), (430, -300, FL), (424, -388, FL)], "the kitchen passage, from the Broken Crown to the Table", cut=True, width=9, hgt=12, lamps=WARM, gap=36)
G.way([(GQ[0] + 188, GQ[1] + 30, FL), (80, -520, FL), (160, -500, FL), (230, -490, FL), (278, -484, FL)], "the way from the Quarry to the Table", r=3.6)
G.nook([(530, -440, FL), (570, -420, FL), (604, -430, FL - 4), (612, -460, FL - 4)], "a mouse's hoard: giants' crumbs, and one giant's ring you could wear as a belt", CANDLE)

# ---- the Barrow of Names (north-west): dark on purpose
G.district("the Barrow of Names", "a tomb hall 560 ft long, a giant in every stone box and a name cut as long as a street on every lid", "truly dark", "the Open Box", (-800, 540, FL, 60, "the Barrow of Names"), ("undead", "spirits"))
BN = (-800, 540)
G.vaulted(BN[0], BN[1], FL, 84, 172, 32, "the Barrow of Names", along="y", bay=20, lamps=None)
for k in range(6):
    y = BN[1] - 66 + k * 26
    for e in (-1, 1):
        x = BN[0] + e * 11.5
        G.fill(x - 4, y - 9, FL - 1, x + 4, y + 9, FL + 3.2, "a giant's stone box", built=True)
        if (k, e) != (4, 1): G.fill(x - 4.6, y - 9.6, FL + 3.2, x + 4.6, y + 9.6, FL + 4.2, "its lid, a name cut down it", built=True)
        else: G.dig(x - 3, y - 8, FL + 0.4, x + 3, y + 8, FL + 4, "the Open Box"); G.fill(x + 5, y - 9, FL - 0.5, x + 6.2, y + 9, FL + 6, "its lid, leaned on the next", built=True)
G.lair(BN[0], BN[1] + 66, FL, 22, "undead", "Death Knight", "the honour guard, human-sized, who came later and stayed", 9)
G.way([(CW[0] - 24, CW[1] + 190, FL), (-816, 290, FL), (-800, 370, FL), (-800, 456, FL)], "the mourners' road, from the Causeway to the Barrow", cut=True, width=6, hgt=8)
G.way([(SL[0] - 184, SL[1] + 6, FL), (-460, 590, FL), (-560, 600, FL), (-660, 580, FL), (-756, 590, FL)], "the way from the Sleeper to the Barrow", r=3.0)
G.nook([(BN[0] - 40, BN[1] - 60, FL), (-864, 470, FL), (-890, 440, FL + 3), (-884, 410, FL + 3)], "the one name nobody carved, written small on a scrap of hide", BLUE)

# ---- the Lost Boot (east): somewhere to sleep
G.district("the Lost Boot", "a cave with a giant's stone boot in it, on its side, a fire lit in the ankle", "firelit", "the Boot", None, ("goblin-kin",))
G.cavern(FL, [(600, 300, 44, 26), (560, 336, 30, 18)], "the Lost Boot", label=False)
G.fill(588, 288, FL - 1, 626, 314, FL + 12, "the Lost Boot", built=True); G.fill(576, 288, FL - 1, 588, 314, FL + 7, "the Lost Boot: its toe", built=True)
G.dig(592, 291, FL, 628, 311, FL + 9.5, "inside the Lost Boot"); G.dig(604, 286, FL, 607, 292, FL + 3, "a hole in the Lost Boot's sole")
G.camp(612, 301, FL, "the Lost Boot, a safe camp", seats=4)
G.way([(BC[0] + 60, BC[1] + 78, FL), (556, 110, FL), (580, 180, FL), (596, 256, FL), (598, 272, FL)], "the way from the Broken Crown to the Lost Boot", r=2.8)
G.way([(HB[0] + 138, HB[1] - 20, FL), (430, 460, FL), (490, 400, FL), (544, 350, FL)], "the way from the Hand Bridge to the Lost Boot", r=2.8)
G.shortcut([(330, 6, FL), (352, 60, FL), (440, 160, FL), (520, 250, FL), (548, 326, FL)], "the cobbler's short way", "a boulder that rolls only from the Boot's side", r=2.0)

G.exit(BC[0] + 164, BC[1], FL - 38, "the Crown Stair, past the Broken Crown", "floor 11", ("the host's bell on the Giants' Table, rung at last", (TX1 - 5, TB[1] - 14, TT)), facing=0)
G.d["unreached"] += [{"box": [CW[0] - 210, CW[1] - 210, CW[0] + 210, CW[1] + 210], "above": FL + 0.8, "why": "columns of the Causeway too tall to climb; the path crosses the ones that aren't"},
                     {"box": [HK[0] - HL / 2, HK[1] - HW / 2, HK[0] + HL / 2, HK[1] + HW / 2], "above": FL + 1.5, "why": "the seated kings"},
                     {"box": [HB[0] - 34, HB[1] - 114, HB[0] + 34, HB[1] + 114], "below": FL - 2, "why": "the chasm of the Hand Bridge: a deadly drop"},
                     {"box": [TX0 - 40, TB[1] - 60, TX1 + 10, TB[1] + 74], "above": FL + 2, "why": "chairs, cups and candles on the Giants' Table"},
                     {"box": [BC[0] - 40, BC[1] - 40, BC[0] + 40, BC[1] + 40], "above": FL + 2, "why": "the Broken Crown itself"},
                     {"box": [BN[0] - 22, BN[1] - 80, BN[0] + 22, BN[1] + 80], "above": FL + 0.3, "why": "the stone boxes"}]

# ---- who lives where
G.district("the Causeway", "a cavern 1,500 ft across, floored with standing stone columns", "firelit", "the column path", None, ("elementals", "goblin-kin"))
G.lair(CW[0] + 120, CW[1] - 150, FL, 12, "goblin-kin", "Kobold Dragon-Priest", "a village in the cracks between the columns")
G.district("the Hall of Kings", "a hall 1,300 ft long, twelve seated giants down its sides", "gold", "the kings", None, ("monster-folk", "constructs"))
G.lair(HK[0] + 150, HK[1] + 10, FL, 24, "constructs", "Mithril Golem", "the kings' cup-bearers")
G.district("the Sleeper", "a cavern with a giant asleep in it under a blanket of stone", "ringed with fires", "the Sleeper", None, ("beasts", "spirits"))
G.lair(SL[0] + 40, SL[1] + 110, FL, 22, "spirits", "Nightmare", "what the Sleeper is dreaming")
G.district("the Hand Bridge", "two rims and a chasm, a giant's arm laid across it", "red from below", "the Hand Bridge", None, ("monster-folk",))
G.lair(HB[0] + 96, HB[1] - 18, FL, 18, "monster-folk", "Orc King", "tolls, paid in left hands")
G.district("the Giants' Quarry", "a stepped pit 160 ft deep, unfinished giants lying in it", "firelit", "the unfinished", None, ("elementals", "crawlers"))
G.lair(GQ[0], GQ[1], FL - 48, 26, "elementals", "Young Titan", "one of them finished itself")
G.lair(*QC[3][:3], 14, "crawlers", "Deep Crawler", "the quarrymen's caves aren't empty")
G.district("the Broken Crown", "a hall with a crown on its side, wide enough to drive a cart through", "gold", "the Broken Crown", None, ("monster-folk",))
G.rename({"Causeway": "the Causeway", "Hall of Kings": "the Hall of Kings", "Sleeper": "the Sleeper", "Hand Bridge": "the Hand Bridge", "Giants' Quarry": "the Giants' Quarry", "Broken Crown": "the Broken Crown"})
G.view("giants-table", (TX0 + 6, TB[1] - 6, TT + 1.7), (TX0 + 80, TB[1] + 4, TT + 6))
G.view("under-the-table", (330, -500, FL + 1.7), (440, -478, FL + 11))
G.view("barrow-of-names", (BN[0], BN[1] - 80, FL + 1.7), (BN[0] + 4, BN[1], FL + 5), "torch")
G.finish("neverdeep-floor-10", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)}, cols)
