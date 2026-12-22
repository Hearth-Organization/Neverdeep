"""Writes the Sunken Archive's floor 1, the Sand Gate (data/labyrinths/sunken-archive-floor-1.json): about a mile across,
the top floor of a city of halls the desert swallowed, built to keep every book its people ever wrote.

python3 sunken_archive1.py [neverdeep repo dir]

  The Sand Gate (north): the way in from the surface, down a stair half buried in sand, under a great carved lintel.
  The Drift Halls (north-west): long halls the sand has poured into, dunes up to the capitals of the columns, sand
      still falling in thin streams from cracks in the roof. You walk on the dunes, not the floors.
  The Stacks (middle): a grid of narrow aisles between stone shelves three storeys tall, ladders and walkways along
      them. Every aisle looks like the last, so readers chalked marks on the shelf ends.
  The Reading Dome (middle): a round hall under a dome with a ring of windows that once let in daylight through shafts;
      now lamps burn where the light fell. The floor's landmark.
  The Scriptorium (east): rows of stone desks where copyists worked, their lamps still on the desks.
  The Catalogue (south-west): a maze of small rooms lined with drawers, each room holding one letter of the old script.
  The Archivists' Stair (south): behind the Keeper's Hall, the way down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Sunken Archive, floor 1: the Sand Gate", 0.8, 5001)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.17, 0.14, 0.1]
F.d["bounce"] = 0.8
F.d["haze"] = [0.2, 0.16, 0.1, 0.0012]
F.d["rock_tint"] = [0.86, 0.74, 0.56]      # sandstone
F.d["stone_tint"] = [0.94, 0.84, 0.66]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(50011)
FL = -30.0
LAMP = [1.0, 0.72, 0.4]
SUN = [1.0, 0.85, 0.6]
SAND = [0.85, 0.7, 0.45]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def sandfall(x, y, top, bottom):
    F.d["mist"].append({"what": "sand falling from a crack", "center": [x, y, (top + bottom) / 2], "half": [1.2, 1.2, (top - bottom) / 2], "density": 0.12, "color": [0.9, 0.75, 0.5]})
    F.d["rocks"].append([x, y, bottom - 2.2, 3.0, 0.15])           # the little cone it has piled up


# ---------------- the Sand Gate (north) ----------------
SG = (0.0, 640.0)
F.add("stairs", {"what": "the buried stair down from the surface", "from": [SG[0], SG[1] + 120, 2], "to": [SG[0], SG[1] + 20, FL], "width": 10, "height": 10})
F.hall(SG[0], SG[1], FL, 60, 40, 22, "the Sand Gate", "Sand Gate")
solid("the Sand Gate's lintel", SG[0] - 14, SG[1] + 18, FL + 14, SG[0] + 14, SG[1] + 22, FL + 18)
for sx in (-1, 1):
    F.d["pillars"].append({"at": [SG[0] + sx * 12, SG[1] + 19, FL], "radius": 1.8, "height": 14})
    for k in range(3):
        F.d["pillars"].append({"at": [SG[0] + sx * 24, SG[1] - 14 + k * 14, FL], "radius": 1.4, "height": 22})
for k in range(6):
    F.d["rocks"].append([SG[0] + r2.uniform(-25, 25), SG[1] + r2.uniform(-15, 15), FL - 3, r2.uniform(4, 8), 0.1])   # sand drifted in
F.d["glows"].append([SG[0], SG[1] + 100, 0, *SUN, 2500, 110])     # daylight down the stair
F.d["glows"].append([SG[0], SG[1] + 34, FL + 12, *SUN, 1400, 60])
F.d["glows"].append([SG[0], SG[1] - 5, FL + 18, *LAMP, 700, 50])
for dx in (-20, 0, 20):
    fire(SG[0] + dx, SG[1] - 16, FL)
F.places.append((SG[0], SG[1] + 120, 0, 10, "the way in from the surface", "Sand Gate"))
F.places.append((SG[0], SG[1], FL, 30, "the Sand Gate", "Sand Gate"))

# ---------------- the Drift Halls (north-west) ----------------
DH = []
for i in range(3):
    for j in range(2):
        cx, cy = -620 + i * 170, 300 + j * 190
        DH.append((cx, cy))
        F.hall(cx, cy, FL, 130, 50, 26, "a drift hall", "Drift Halls")
        for k in range(6):                                   # its colonnade, half drowned in sand
            for sy in (-1, 1):
                F.d["pillars"].append({"at": [cx - 55 + k * 22, cy + sy * 16, FL], "radius": 1.6, "height": 26})
        for k in range(8):                                   # the dunes
            F.d["rocks"].append([cx + r2.uniform(-55, 55), cy + r2.uniform(-18, 18), FL - r2.uniform(2, 6), r2.uniform(7, 13), 0.12])
        for k in range(3):
            sandfall(cx + r2.uniform(-50, 50), cy + r2.uniform(-15, 15), FL + 25.5, FL)
        for k in range(4):
            fire(cx - 45 + k * 30, cy + r2.choice((-22, 22)), FL + 2)
        F.d["glows"].append([cx, cy, FL + 20, *LAMP, 900, 80])
for (a, b) in [(0, 1), (2, 3), (4, 5), (0, 2), (2, 4), (1, 3), (3, 5)]:
    F.corridor((DH[a][0], DH[a][1], FL), (DH[b][0], DH[b][1], FL), 6.0, 10.0, "a drowned passage")
F.places.append((-450, 395, FL, 250, "the Drift Halls", "Drift Halls"))
F.corridor((SG[0] - 30, SG[1], FL), (DH[5][0] + 65, SG[1], FL), 8.0, 12.0, "the Gate Road")
F.corridor((DH[5][0] + 65, SG[1], FL), (DH[5][0] + 65, DH[5][1], FL), 8.0, 12.0, "the Gate Road")

# ---------------- the Stacks (middle) ----------------
SX0, SY0, NA, AL = -260.0, -260.0, 14, 300.0      # aisles run north-south, NA of them, AL long
dig("the Stacks", SX0 - 6, SY0 - 6, FL, SX0 + NA * 14 + 6, SY0 + AL + 6, FL + 24)
for i in range(NA + 1):                                  # the shelves, broken by cross-aisles
    x = SX0 + i * 14
    for k in range(int(AL / 50) + 1):
        y0 = SY0 + (k * 50 - 25 if k else 0) + (i % 3) * 8 + (2 if k else 0)
        y1 = min(SY0 + AL, SY0 + 25 + k * 50 + (i % 3) * 8 - 2)
        if y1 > y0:
            solid("a stone shelf", x - 2, y0, FL - 1, x + 2, y1, FL + 16)
            for z in (FL + 5.3, FL + 10.6):             # its shelves: dark slots where the books stand
                dig("a shelf's books", x - 2.1, y0 + 1, z, x + 2.1, y1 - 1, z + 3.6)
for i in range(NA):
    x = SX0 + 7 + i * 14
    for k in range(int(AL / 50)):
        fire(x, SY0 + 10 + k * 50, FL, LAMP)
    if i % 3 == 1:
        F.d["ladders"].append({"top": [x - 4.8, SY0 + 40, FL + 16], "depth": 16, "toward": [-1, 0]})
for k in range(4):
    F.d["glows"].append([SX0 + 30 + k * 45, SY0 + AL / 2, FL + 21, *LAMP, 1000, 120])
F.places.append((SX0 + NA * 7, SY0 + AL / 2, FL, 150, "the Stacks", "Stacks"))

# ---------------- the Reading Dome (middle) ----------------
RD = (40.0, 160.0)
# the dome: part of a great ball whose middle lies far below the floor, so it is wide and low (66 ft to the crown)
# and its top stays under the sand
F.add("rooms", {"what": "the Reading Dome", "at": [RD[0], RD[1], FL - 32], "radius": 52, "rough": 0.03})
solid("the Reading Dome's floor", RD[0] - 56, RD[1] - 56, FL - 90, RD[0] + 56, RD[1] + 56, FL)
for k in range(16):
    a = k * 2 * math.pi / 16
    F.d["pillars"].append({"at": [RD[0] + math.cos(a) * 26, RD[1] + math.sin(a) * 26, FL], "radius": 1.5, "height": 14})
    wx, wy = RD[0] + math.cos(a) * 30, RD[1] + math.sin(a) * 30
    F.d["glows"].append([wx, wy, FL + 9, *SUN, 260, 26])             # lamps where the daylight fell
for k in range(10):                                   # reading tables round the middle
    a = k * 2 * math.pi / 10
    tx, ty = RD[0] + math.cos(a) * 18, RD[1] + math.sin(a) * 18
    solid("a reading table", tx - 3, ty - 1.2, FL - 1, tx + 3, ty + 1.2, FL + 1.0)
    fire(tx, ty, FL + 1.0)
F.d["crystals"].append({"at": [RD[0], RD[1], FL], "count": 8, "size": 1.8, "color": [1.0, 0.85, 0.5]})
F.d["glows"].append([RD[0], RD[1], FL + 12, *SUN, 2500, 90])
F.places.append((RD[0], RD[1], FL, 42, "the Reading Dome", "Reading Dome"))
F.corridor((SG[0], SG[1] - 20, FL), (SG[0], RD[1] + 140, FL), 8.0, 12.0, "the Long Walk")
F.corridor((SG[0] - 4, RD[1] + 140, FL), (RD[0] + 4, RD[1] + 140, FL), 8.0, 12.0, "the Long Walk")
F.corridor((RD[0], RD[1] + 140, FL), (RD[0], RD[1] + 40, FL), 8.0, 12.0, "the Long Walk")
F.corridor((RD[0] - 42, RD[1], FL), (SX0 + NA * 7, RD[1], FL), 8.0, 12.0, "the way into the Stacks")
F.corridor((SX0 + NA * 7, RD[1], FL), (SX0 + NA * 7, SY0 + AL, FL), 8.0, 12.0, "the way into the Stacks")
F.corridor((DH[0][0] + 65, DH[0][1], FL), (DH[0][0] + 160, DH[0][1], FL), 6.0, 10.0, "a drowned passage")
F.corridor((DH[0][0] + 160, DH[0][1] + 3, FL), (DH[0][0] + 160, SY0 + AL - 20, FL), 6.0, 10.0, "a drowned passage")
F.corridor((DH[0][0] + 157, SY0 + AL - 20, FL), (SX0 - 4, SY0 + AL - 20, FL), 6.0, 10.0, "a drowned passage")

# ---------------- the Scriptorium (east) ----------------
SC = (560.0, 120.0)
F.hall(SC[0], SC[1], FL, 160, 110, 18, "the Scriptorium", "Scriptorium")
for i in range(8):
    for j in range(6):
        dx, dy = SC[0] - 66 + i * 19, SC[1] - 42 + j * 17
        solid("a copyist's desk", dx - 2.6, dy - 1.2, FL - 1, dx + 2.6, dy + 1.2, FL + 1.1)
        solid("a copyist's stool", dx - 0.6, dy - 3.2, FL - 1, dx + 0.6, dy - 2.2, FL + 0.6)
        if (i + j) % 3 == 0:
            fire(dx + 1.6, dy, FL + 1.1)
for k in range(4):
    F.d["glows"].append([SC[0] - 60 + k * 40, SC[1], FL + 15, *LAMP, 700, 60])
for x in range(int(SC[0] - 70), int(SC[0] + 71), 20):
    F.d["pillars"].append({"at": [x, SC[1] - 55, FL], "radius": 1.2, "height": 18})
    F.d["pillars"].append({"at": [x, SC[1] + 55, FL], "radius": 1.2, "height": 18})
F.places.append((SC[0], SC[1], FL, 80, "the Scriptorium", "Scriptorium"))
F.corridor((RD[0] + 42, RD[1], FL), (SC[0] - 80, RD[1], FL), 8.0, 12.0, "the Copyists' Way")

# ---------------- the Catalogue (south-west) ----------------
CT = carved_grid(F, r2, -760, -760, 10, 10, 26, FL, "a room of the Catalogue", "Catalogue", width=3.2, height=5.0, room=0.5)
for x, y, z in CT:
    if r2.random() < 0.6:
        fire(x + 1.2, y + 1.2, z)
    else:
        F.d["glows"].append([x, y, z + 4.5, *LAMP, 35, 12])
F.places.append((-643, -643, FL, 140, "the Catalogue", "Catalogue"))
connect(F, nearest(CT, (-520, -520)), (SX0 - 6, SY0 + 20, FL), carved=True, radius=3.0, wander=0)
connect(F, nearest(CT, (-760, -520)), (DH[0][0], DH[0][1] - 25, FL), carved=True, radius=3.0, wander=0)

# ---------------- the Keeper's Hall and the Archivists' Stair (south) ----------------
KH = (160.0, -560.0)
F.hall(KH[0], KH[1], FL, 80, 60, 20, "the Keeper's Hall", "Keeper's Hall")
solid("the Keeper's seat", KH[0] - 4, KH[1] + 22, FL - 1, KH[0] + 4, KH[1] + 28, FL + 6)
for dx in (-30, -10, 10, 30):
    F.d["pillars"].append({"at": [KH[0] + dx, KH[1], FL], "radius": 1.6, "height": 20})
    fire(KH[0] + dx, KH[1] - 20, FL)
F.d["glows"].append([KH[0], KH[1], FL + 16, *LAMP, 800, 60])
F.add("stairs", {"what": "the Archivists' Stair, down to floor 2", "from": [KH[0], KH[1] - 30, FL], "to": [KH[0], KH[1] - 90, FL - 36], "width": 5, "height": 6})
fire(KH[0] + 3, KH[1] - 88, FL - 36)
F.places.append((KH[0], KH[1], FL, 40, "the Keeper's Hall", "Keeper's Hall"))
F.places.append((KH[0], KH[1] - 90, FL - 36, 6, "the Archivists' Stair: the way down to floor 2", "Keeper's Hall"))
F.corridor((SX0 + NA * 14 + 6, SY0 + 20, FL), (KH[0], SY0 + 20, FL), 6.0, 10.0, "the Keeper's Way")
F.corridor((KH[0], SY0 + 20, FL), (KH[0], KH[1] + 30, FL), 6.0, 10.0, "the Keeper's Way")
connect(F, (SC[0], SC[1] - 55, FL), (KH[0] + 40, KH[1] + 10, FL), carved=True, radius=3.4, wander=6)

# ---------------- the Buried Street (north-east) ----------------
BS = (430.0, 520.0)
F.add("blocks", {"what": "the Buried Street", "min": [BS[0] - 220, BS[1] - 16, FL], "max": [BS[0] + 220, BS[1] + 16, FL + 22]})
F.places.append((BS[0], BS[1], FL, 220, "the Buried Street", "Buried Street"))
for i in range(12):                                   # houses along both sides, their doors open on the street
    for side in (-1, 1):
        hx = BS[0] - 200 + i * 36 + r2.uniform(-3, 3)
        hy = BS[1] + side * (16 + 8)
        w, l = r2.uniform(16, 24), r2.uniform(12, 16)
        if r2.random() < 0.8:
            F.add("blocks", {"what": "a buried house", "min": [hx - w / 2, hy - l / 2, FL], "max": [hx + w / 2, hy + l / 2, FL + r2.uniform(7, 11)]})
            F.add("blocks", {"what": "a house door", "min": [hx - 1.6, min(hy, BS[1]) - 1, FL], "max": [hx + 1.6, max(hy, BS[1]) + 1, FL + 3.4]})
            if r2.random() < 0.5:
                fire(hx, hy, FL)
            else:
                F.d["glows"].append([hx, hy, FL + 4, *LAMP, 50, 12])
        # the facade above the doors: a lintel and two short columns
        F.d["pillars"].append({"at": [hx - 4, BS[1] + side * 15.2, FL], "radius": 0.8, "height": 8})
        F.d["pillars"].append({"at": [hx + 4, BS[1] + side * 15.2, FL], "radius": 0.8, "height": 8})
        solid("a house front's lintel", hx - 5, BS[1] + side * 15.0 - 0.6, FL + 8, hx + 5, BS[1] + side * 15.0 + 0.6, FL + 9.2)
        solid("a house front's upper wall", hx - 6, BS[1] + side * 15.6 - 0.4, FL + 9.2, hx + 6, BS[1] + side * 15.6 + 0.4, FL + 16)
        F.d["glows"].append([hx, BS[1] + side * 14, FL + 12, *LAMP, 30, 9])    # a window lamp
for k in range(10):                                   # sand poured into the street, and still pouring
    F.d["rocks"].append([BS[0] - 200 + k * 44 + r2.uniform(-8, 8), BS[1] + r2.uniform(-5, 5), FL - 4, r2.uniform(6, 9), 0.1])
for k in range(5):
    sandfall(BS[0] - 180 + k * 90 + r2.uniform(-10, 10), BS[1] + r2.uniform(-6, 6), FL + 21.5, FL)
for k in range(9):
    F.d["glows"].append([BS[0] - 200 + k * 50, BS[1], FL + 19, *SUN, 600, 50])
F.corridor((SG[0] + 30, SG[1], FL), (BS[0] - 200, SG[1], FL), 6.0, 10.0, "the Street Gate")
F.corridor((BS[0] - 200, SG[1] + 3, FL), (BS[0] - 200, BS[1], FL), 6.0, 10.0, "the Street Gate")
F.corridor((BS[0] + 200, BS[1], FL), (BS[0] + 200, SC[1] + 55, FL), 6.0, 10.0, "the Street's end, down to the Scriptorium")

# ---------------- the Map Room (south-east) ----------------
MR = (560.0, -260.0)
F.hall(MR[0], MR[1], FL - 6, 120, 90, 26, "the Map Room", "Map Room")
# a gallery all round, six metres up, and the map of the old city carved in the floor below it
solid("the Map Room's gallery", MR[0] - 60, MR[1] - 45, FL - 6, MR[0] + 60, MR[1] - 37, FL)
solid("the Map Room's gallery", MR[0] - 60, MR[1] + 37, FL - 6, MR[0] + 60, MR[1] + 45, FL)
solid("the Map Room's gallery", MR[0] - 60, MR[1] - 45, FL - 6, MR[0] - 52, MR[1] + 45, FL)
solid("the Map Room's gallery", MR[0] + 52, MR[1] - 45, FL - 6, MR[0] + 60, MR[1] + 45, FL)
for k in range(70):                                   # the city in little: blocks of houses, towers, a wall
    bx, by = MR[0] + r2.uniform(-44, 44), MR[1] + r2.uniform(-30, 30)
    if math.hypot((bx - MR[0]) / 44, (by - MR[1]) / 30) > 0.95:
        continue
    w, l, h = r2.uniform(1.5, 5), r2.uniform(1.5, 5), r2.uniform(0.4, 2.2)
    solid("a house of the stone map", bx - w / 2, by - l / 2, FL - 7, bx + w / 2, by + l / 2, FL - 6 + h)
for k in range(24):
    a = k / 24 * math.tau
    solid("the stone map's city wall", MR[0] + math.cos(a) * 42 - 1, MR[1] + math.sin(a) * 28 - 1, FL - 7, MR[0] + math.cos(a) * 42 + 1, MR[1] + math.sin(a) * 28 + 1, FL - 3.6)
F.d["crystals"].append({"at": [MR[0], MR[1], FL - 6], "count": 6, "size": 1.4, "color": [1.0, 0.85, 0.5]})
for k in range(8):
    a = k / 8 * math.tau
    F.d["glows"].append([MR[0] + math.cos(a) * 50, MR[1] + math.sin(a) * 36, FL + 14, *LAMP, 500, 50])
    fire(MR[0] + math.cos(a) * 56, MR[1] + math.sin(a) * 41, FL)
for x in range(int(MR[0] - 50), int(MR[0] + 51), 20):
    F.d["pillars"].append({"at": [x, MR[1] - 41, FL], "radius": 1.2, "height": 20})
    F.d["pillars"].append({"at": [x, MR[1] + 41, FL], "radius": 1.2, "height": 20})
F.places.append((MR[0], MR[1], FL - 6, 60, "the Map Room", "Map Room"))
F.corridor((MR[0], MR[1] + 45, FL), (MR[0], SC[1] - 55, FL), 6.0, 10.0, "the Surveyors' Way")
F.corridor((MR[0] - 60, MR[1], FL), (KH[0] + 40, MR[1], FL), 6.0, 10.0, "the Surveyors' Way")
F.corridor((KH[0] + 40, MR[1] - 3, FL), (KH[0] + 40, KH[1] + 30, FL), 6.0, 10.0, "the Surveyors' Way")

# ---------------- the Fallen Wing (west) ----------------
FW = cave_maze(F, random.Random(5077), (-800, -440, -340, 60), FL, 16, 70, 12, 20, "a fallen hall", "Fallen Wing", rough=0.2, zvar=1.5, tunnel=3.2)
for x, y, z, r in FW:
    for k in range(r2.randint(3, 6)):             # broken columns and their drums on the sand
        a, d = r2.uniform(0, math.tau), r2.uniform(0, r * 0.7)
        F.d["pillars"].append({"at": [x + math.cos(a) * d, y + math.sin(a) * d, z], "radius": 1.4, "height": r2.uniform(2, 9)})
    for k in range(3):
        F.d["rocks"].append([x + r2.uniform(-r, r) * 0.6, y + r2.uniform(-r, r) * 0.6, z + 0.6, r2.uniform(1.0, 2.0), 0.05])
    F.d["rocks"].append([x + r2.uniform(-4, 4), y + r2.uniform(-4, 4), z - 3, r * 0.5, 0.1])
    fire(x + r * 0.3, y, z)
    F.d["glows"].append([x, y, z + r * 0.8, *SUN, 300, r * 1.8])
    if r2.random() < 0.5:
        sandfall(x - r * 0.3, y + r * 0.2, z + r * 1.1, z)
connect(F, nearest(FW, (-560, 60))[:3], (DH[0][0], DH[0][1] - 25, FL), radius=3.2)
connect(F, nearest(FW, (-340, -200))[:3], (SX0 - 6, SY0 + 100, FL), radius=3.2)
connect(F, nearest(FW, (-640, -440))[:3], nearest(CT, (-640, -530)), radius=3.2)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "sand-gate": {"eye": [SG[0] + 6, SG[1] - 16, FL + 1.7], "look": [SG[0], SG[1] + 40, FL + 12]},
    "drift-hall": {"eye": [DH[2][0] - 58, DH[2][1] + 2, FL + 6], "look": [DH[2][0] + 30, DH[2][1], FL + 6], "float": True},
    "stacks": {"eye": [SX0 + 7 + 5 * 14, SY0 + 4, FL + 1.7], "look": [SX0 + 7 + 5 * 14, SY0 + 60, FL + 6]},
    "reading-dome": {"eye": [RD[0] - 30, RD[1] - 20, FL + 1.7], "look": [RD[0], RD[1], FL + 10]},
    "scriptorium": {"eye": [SC[0] - 75, SC[1] - 48, FL + 1.7], "look": [SC[0], SC[1], FL + 3]},
    "catalogue": {"eye": [CT[33][0], CT[33][1], FL + 3.0], "look": [CT[23][0], CT[23][1], FL + 1.8], "float": True},
    "buried-street": {"eye": [BS[0] - 196, BS[1] - 6, FL + 3], "look": [BS[0] - 60, BS[1] + 4, FL + 6]},
    "map-room": {"eye": [MR[0] - 50, MR[1] - 38, FL + 1.7], "look": [MR[0] + 10, MR[1] + 5, FL - 6]},
    "fallen-wing": {"eye": [FW[7][0] + 3, FW[7][1] - FW[7][3] * 0.85, FW[7][2] + 6], "look": [FW[7][0], FW[7][1] + FW[7][3], FW[7][2] + 2], "float": True},
    "keepers-hall": {"eye": [KH[0] + 6, KH[1] + 16, FL + 1.7], "look": [KH[0], KH[1] - 30, FL - 4]},
})
out = f"{REPO}/data/labyrinths/sunken-archive-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
