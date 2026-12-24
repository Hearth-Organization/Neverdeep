"""Writes Neverdeep's floor 8, the Clockwork Deep (data/labyrinths/neverdeep-floor-8.json): about a mile across, the
works of the old people's last engineers, below the Hollow Sky. The machines stopped long ago; some of them still move.

python3 floor8.py [neverdeep repo dir]

  The Landing (west): the Abyss Stair from the Hollow Sky comes down into a hall of iron doors.
  The Piston Halls (west): a grid of carved halls where great stone pistons stand at every height, some down and
      closing a way, some up; a maze you have to learn, since every hall looks like the next.
  The Great Wheel (middle): a toothed wheel as tall as a church standing in a long hall, its axle on two piers, the
      gear it drives half sunk in the floor. The floor's landmark: every main way meets at it.
  The Boiler Hall (north-east): a cavern of huge round boilers and tanks, steam leaking, pipes on piers between them.
  The Chain Pits (north): round shafts falling away into the dark, catwalks across them, chains hanging from the roof.
  The Copper Grove (east): a cavern of trees made of copper, green with age, their leaves small glowing plates.
  The Clock Tower (south): a stone tower in its own cavern, a great clock face on it that still keeps time. At its foot
      the Gear Stair, the way down to floor 9.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 8: the Clockwork Deep", 0.7, 808)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.08, 0.07, 0.06]
F.d["bounce"] = 0.7
F.d["rock_tint"] = [0.58, 0.52, 0.46]
F.d["stone_tint"] = [0.9, 0.78, 0.6]      # the old engineers' stone: a warm, brassy sandstone
F.d["stone_scale"] = 1.4
rng = F.rng
FL = -360.0
BRASS = [1.0, 0.72, 0.35]
TEAL = [0.35, 0.95, 0.8]
STEAM = [0.92, 0.9, 0.88]


def fire(x, y, z, col=BRASS):
    F.d["braziers"].append([x, y, z, *col])


def piston(x, y, w, z0, z1, what="a stone piston"):
    """A square stone piston standing from the floor (z0) to z1, a collar round its head."""
    F.add("blocks", {"what": what, "min": [x - w, y - w, z0 - 1], "max": [x + w, y + w, z1], "fill": True})
    F.add("blocks", {"what": f"{what}: its collar", "min": [x - w - 0.6, y - w - 0.6, z1 - 1.2], "max": [x + w + 0.6, y + w + 0.6, z1], "fill": True})


# ---------------- the Landing (west) ----------------
F.add("stairs", {"what": "the Abyss Stair, down from the Hollow Sky", "from": [-760, 0, FL + 26], "to": [-700, 0, FL], "width": 4, "height": 5})
F.hall(-670, 0, FL, 60, 30, 12, "the Landing, a hall of iron doors", "Landing")
for dx in range(-24, 25, 12):
    for sy in (-1, 1):
        F.d["arches"].append({"what": "an iron door, shut", "at": [-670 + dx, sy * 15, FL], "facing": [0, -sy], "width": 4, "height": 6})
        fire(-670 + dx + 4, sy * 12.5, FL)
F.places.append((-670, 0, FL, 30, "the Landing", "Landing"))

# ---------------- the Piston Halls (west): a grid of halls, pistons at every height ----------------
PX0, PY0, PS = -1060, -420, 44
PN = [(PX0 + i * PS, PY0 + j * PS, FL) for i in range(8) for j in range(20)]
PE = set()
for a, b in maze(rng, PN, extra=0.22, max_len=PS * 1.05):
    p, q = PN[a], PN[b]
    PE.add((a, b)); PE.add((b, a))
    F.corridor(p, q, 7.0, 11.0, "a piston hall")
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2   # a pair of wall lamps halfway along every hall
    if p[1] == q[1]:
        F.d["torches"] += [[mx, my + 3.3, FL + 4.0], [mx, my - 3.3, FL + 4.0]]
    else:
        F.d["torches"] += [[mx + 3.3, my, FL + 4.0], [mx - 3.3, my, FL + 4.0]]
OPEN = []   # crossings with no piston
PH = {}     # crossing -> the height of its piston
for x, y, z in PN:
    F.add("blocks", {"what": "a piston hall's crossing", "min": [x - 6, y - 6, FL], "max": [x + 6, y + 6, FL + 12]})
    h = rng.choice((2.0, 5.0, 8.0, 11.0))   # down (a step), half up, high (a low way under it is gone), closed
    if rng.random() < 0.6:
        piston(x, y, 2.4, FL, FL + h)
        PH[(x, y)] = h
    else:
        OPEN.append((x, y, z))
    if rng.random() < 0.45:
        fire(x + 5, y + 5, FL)
    else:
        F.d["glows"].append([x + 5, y - 5, FL + 10.5, *TEAL, 90, 18])
F.places.append((PX0 + 3.5 * PS, PY0 + 9.5 * PS, FL, 300, "the Piston Halls", "Piston Halls"))
pe = nearest(PN, (PX0 + 7 * PS, 0))
F.corridor((-700, 0, FL), (pe[0], 0, FL), 6.0, 9.0, "the way into the Piston Halls")
F.corridor((pe[0], 0, FL), pe, 6.0, 9.0, "the way into the Piston Halls")

# ---------------- the Great Wheel (middle) ----------------
GW = (-200.0, 0.0)
F.hall(GW[0], GW[1], FL, 150, 92, 74, "the hall of the Great Wheel", "Great Wheel")
WR = 32.0                      # the wheel's radius; it stands in the hall's long way (x and z), its axle north-south
cz = FL + WR + 6
for k in range(72):            # the rim: blocks round a circle in the x-z plane
    a = k * 2 * math.pi / 72
    x, z = GW[0] + math.cos(a) * WR, cz + math.sin(a) * WR
    F.add("blocks", {"what": "the Great Wheel's rim", "min": [x - 2.2, GW[1] - 3.2, z - 2.2], "max": [x + 2.2, GW[1] + 3.2, z + 2.2], "fill": True})
    if k % 3 == 0:             # a tooth
        tx, tz = GW[0] + math.cos(a) * (WR + 3.2), cz + math.sin(a) * (WR + 3.2)
        F.add("blocks", {"what": "a tooth of the Great Wheel", "min": [tx - 1.6, GW[1] - 3.2, tz - 1.6], "max": [tx + 1.6, GW[1] + 3.2, tz + 1.6], "fill": True})
for k in range(8):             # its spokes
    a = k * math.pi / 4
    for t in range(3, int(WR), 3):
        x, z = GW[0] + math.cos(a) * t, cz + math.sin(a) * t
        F.add("blocks", {"what": "a spoke of the Great Wheel", "min": [x - 1.3, GW[1] - 1.3, z - 1.3], "max": [x + 1.3, GW[1] + 1.3, z + 1.3], "fill": True})
F.add("blocks", {"what": "the Great Wheel's hub", "min": [GW[0] - 5, GW[1] - 4, cz - 5], "max": [GW[0] + 5, GW[1] + 4, cz + 5], "fill": True})
F.add("blocks", {"what": "the Great Wheel's axle", "min": [GW[0] - 2, GW[1] - 22, cz - 2], "max": [GW[0] + 2, GW[1] + 22, cz + 2], "fill": True})
for sy in (-1, 1):             # the piers that carry the axle
    F.add("blocks", {"what": "a pier of the Great Wheel", "min": [GW[0] - 5, GW[1] + sy * 18 - 3, FL - 1], "max": [GW[0] + 5, GW[1] + sy * 18 + 3, cz + 3], "fill": True})
# the gear it drives, lying flat and half sunk in the floor beside it
G2 = (GW[0] + 52, GW[1] + 4)
F.add("blocks", {"what": "the pit of the driven gear", "min": [G2[0] - 15, G2[1] - 15, FL - 4], "max": [G2[0] + 15, G2[1] + 15, FL]})
for k in range(24):
    a = k * 2 * math.pi / 24
    r = 12 if k % 2 else 14
    F.add("blocks", {"what": "the driven gear", "min": [G2[0] + math.cos(a) * r - 1.8, G2[1] + math.sin(a) * r - 1.8, FL - 4], "max": [G2[0] + math.cos(a) * r + 1.8, G2[1] + math.sin(a) * r + 1.8, FL - 1.5], "fill": True})
for dx in range(-66, 67, 22):
    for sy in (-1, 1):
        fire(GW[0] + dx, GW[1] + sy * 42, FL)
F.d["glows"].append([GW[0], GW[1], FL + 66, *BRASS, 1800, 120])
F.d["glows"].append([GW[0], GW[1] - 10, cz, *TEAL, 300, 30])   # a teal light in the hub, where it was powered
F.places.append((GW[0], GW[1], FL, 30, "the Great Wheel", "Great Wheel"))
F.corridor((-640, 0, FL), (GW[0] - 75, 0, FL), 8.0, 12.0, "the Long Way to the Great Wheel")
for x in range(-620, int(GW[0] - 80), 30):
    F.d["torches"] += [[x, 3.8, FL + 3.2], [x + 15, -3.8, FL + 3.2]]

# ---------------- the Boiler Hall (north-east): huge round boilers, steam, pipes ----------------
r2 = random.Random(8088)
BH = (180.0, 420.0)
F.cave(BH[0], BH[1], FL, 150, "the Boiler Hall", "Boiler Hall", rough=0.15, height=44)
BOIL = []
for x, y in scatter(r2, (BH[0] - 120, BH[1] - 120, BH[0] + 120, BH[1] + 120), 34, 30):
    if math.dist((x, y), BH) > 118:
        continue
    r = r2.uniform(7, 12)
    tall = r2.random() < 0.4
    if tall:                                                            # an upright tank: a tall pill of stone-iron
        r *= 0.75
        for k in range(5):
            F.d["rocks"].append([x, y, FL + r + k * r * 0.7, r, 0.0])
        top = FL + r + 4 * r * 0.7 + r
    else:                                                               # a boiler: a great smooth ball of stone-iron
        F.d["rocks"].append([x, y, FL + r * 0.8, r, 0.0])
        top = FL + r * 1.8
    F.add("blocks", {"what": "a boiler's cradle", "min": [x - r * 0.6, y - r * 0.6, FL - 1], "max": [x + r * 0.6, y + r * 0.6, FL + r * 0.3], "fill": True})
    F.add("blocks", {"what": "a boiler's band", "min": [x - r * 1.02, y - 0.7, FL + r * 0.3], "max": [x + r * 1.02, y + 0.7, top - r * 0.6], "fill": True})
    BOIL.append((x, y, r))
    lava = r2.random() < 0.5
    # its firebox glowing under it, and a lamp on its cradle
    F.d["glows"].append([x + r * 0.7, y, FL + 1.2, 1.0, 0.45, 0.15, 500 if lava else 250, 26])
    fire(x - r * 0.75, y - r * 0.75, FL)
    F.d["mist"].append({"what": "steam leaking from a boiler", "center": [x, y, top + 4], "half": [3, 3, 5], "density": 0.012, "color": STEAM})
for (ax, ay, ar), (bx, by, br) in [(BOIL[i], BOIL[j]) for i, j in maze(r2, [(b[0], b[1], 0) for b in BOIL], extra=0.2, max_len=80)]:
    d = math.dist((ax, ay), (bx, by))
    for t in range(1, int(d / 9)):   # a pipe on piers between two boilers
        x, y = ax + (bx - ax) * t * 9 / d, ay + (by - ay) * t * 9 / d
        F.add("blocks", {"what": "a pier under a pipe", "min": [x - 0.6, y - 0.6, FL - 1], "max": [x + 0.6, y + 0.6, FL + 6], "fill": True})
    F.d["bridges"].append({"from": [ax, ay, FL + 6.5], "to": [bx, by, FL + 6.5], "width": 1.8})   # a catwalk along the pipe
F.d["glows"].append([BH[0], BH[1], FL + 40, 1.0, 0.7, 0.4, 1600, 160])
F.d["mist"].append({"what": "steam hanging under the Boiler Hall's roof", "center": [BH[0], BH[1], FL + 34], "half": [120, 120, 8], "density": 0.02, "color": STEAM})
F.places.append((BH[0], BH[1], FL, 150, "the Boiler Hall", "Boiler Hall"))
F.corridor((GW[0] + 30, 23, FL), (GW[0] + 30, 120, FL), 6.0, 9.0, "the way north from the Great Wheel")
connect(F, (GW[0] + 30, 120, FL), (BH[0] - 140, BH[1] - 20, FL), carved=True, radius=3.4, wander=4)

# ---------------- the Chain Pits (north-west): round shafts, catwalks, hanging chains ----------------
CP = []
for x, y in scatter(r2, (-560, 380, -140, 820), 9, 120):
    CP.append((x, y))
    F.cave(x, y, FL, 34, "a chain pit's gallery", "Chain Pits", rough=0.12, height=40)
    F.add("blocks", {"what": "a chain pit", "min": [x - 16, y - 16, FL - 120], "max": [x + 16, y + 16, FL + 0.5], "rough": 0.7})
    F.d["bridges"].append({"from": [x - 22, y, FL], "to": [x + 22, y, FL], "width": 2.2})        # the catwalks across
    F.d["bridges"].append({"from": [x, y - 22, FL], "to": [x, y + 22, FL], "width": 2.2})
    for k in range(4):                                                                         # chains hanging down
        a = k * math.pi / 2 + math.pi / 4
        F.d["ropes"].append({"top": [x + math.cos(a) * 9, y + math.sin(a) * 9, FL + 38], "length": 90})
    F.d["glows"].append([x, y, FL - 100, 1.0, 0.4, 0.15, 900, 110])                             # something glowing far down
    for k, dz in enumerate((14, 30, 48, 70, 95)):                                              # lamp ledges down the shaft wall
        a = k * 2.2
        lx, ly = x + math.cos(a) * 13.5, y + math.sin(a) * 13.5
        F.add("blocks", {"what": "a lamp ledge in a chain pit", "min": [lx - 2.5, ly - 2.5, FL - dz - 1.4], "max": [lx + 2.5, ly + 2.5, FL - dz], "fill": True})
        fire(lx, ly, FL - dz)
    for a in range(0, 360, 90):
        fire(x + math.cos(math.radians(a)) * 28, y + math.sin(math.radians(a)) * 28, FL)
for i, j in maze(r2, [(x, y, FL) for x, y in CP], extra=0.3, max_len=200):
    F.tunnel((CP[i][0], CP[i][1], FL), (CP[j][0], CP[j][1], FL), radius=3.2, carved=True, wander=6)
F.places.append((-350, 600, FL, 250, "the Chain Pits", "Chain Pits"))
connect(F, nearest([(x, y, FL) for x, y in CP], (GW[0] - 60, 400)), (GW[0] - 60, 23, FL), carved=True, radius=3.4)
connect(F, nearest([(x, y, FL) for x, y in CP], (-900, 400)), nearest(PN, (-760, 420)), carved=True, radius=3.0)

# ---------------- the Copper Grove (east) ----------------
CG = (560.0, -60.0)
F.cave(CG[0], CG[1], FL, 130, "the Copper Grove", "Copper Grove", rough=0.25, height=40)
COPPER = [0.35, 0.85, 0.65]
for x, y in scatter(r2, (CG[0] - 100, CG[1] - 100, CG[0] + 100, CG[1] + 100), 30, 26):
    if math.dist((x, y), CG) > 104:
        continue
    h = r2.uniform(12, 24)
    F.d["spires"].append({"at": [x, y, FL], "height": h, "radius": r2.uniform(1.0, 1.8)})                   # the trunk
    for k in range(4):                                                                                        # its branches
        a = k * math.pi / 2 + r2.uniform(0, 1.5)
        F.d["spires"].append({"at": [x + math.cos(a) * 3, y + math.sin(a) * 3, FL + h * 0.55], "height": h * 0.45, "radius": 0.5})
    F.d["crystals"].append({"at": [x, y, FL + h], "count": 7, "size": 0.9, "color": COPPER, "down": True})  # glowing leaf-plates
    for k in range(5):                                                                                        # its crown of leaf-plates
        a = k * 2 * math.pi / 5 + r2.uniform(0, 1)
        F.d["crystals"].append({"at": [x + math.cos(a) * 3.5, y + math.sin(a) * 3.5, FL + h * r2.uniform(0.75, 0.95)], "count": 4, "size": 0.7, "color": COPPER, "down": True})
    F.d["glows"].append([x + 1.5, y - 1.5, FL + 2.5, 1.0, 0.55, 0.28, 60, 9])                               # warm light on its copper trunk
gt = (CG[0] + 10, CG[1] + 10)
F.d["spires"].append({"what": "the Mother Tree of copper", "at": [gt[0], gt[1], FL], "height": 34, "radius": 4.2})
F.d["crystals"].append({"at": [gt[0], gt[1], FL + 34], "count": 16, "size": 1.8, "color": COPPER, "down": True})
F.d["glows"].append([CG[0], CG[1], FL + 34, 1.0, 0.62, 0.38, 900, 140])
F.d["mist"].append({"what": "green haze among the copper trees", "center": [CG[0], CG[1], FL + 4], "half": [100, 100, 4], "density": 0.02, "color": [0.75, 0.78, 0.7]})
F.places.append((gt[0], gt[1], FL, 10, "the Mother Tree of copper", "Copper Grove"))
F.places.append((CG[0], CG[1], FL, 130, "the Copper Grove", "Copper Grove"))
F.corridor((GW[0] + 75, 0, FL), (CG[0] - 128, 0, FL), 6.0, 9.0, "the way east from the Great Wheel")
connect(F, (CG[0] - 40, CG[1] + 120, FL), (BH[0] + 120, BH[1] - 80, FL), carved=False, radius=3.4)

# ---------------- the Clock Tower (south), and the Gear Stair down to floor 9 ----------------
CT = (40.0, -560.0)
F.cave(CT[0], CT[1], FL, 120, "the cavern of the Clock Tower", "Clock Tower", rough=0.2, height=70)
F.add("blocks", {"what": "the Clock Tower", "min": [CT[0] - 9, CT[1] - 9, FL - 1], "max": [CT[0] + 9, CT[1] + 9, FL + 56], "fill": True})
F.add("blocks", {"what": "inside the Clock Tower", "min": [CT[0] - 7, CT[1] - 7, FL], "max": [CT[0] + 7, CT[1] + 7, FL + 52]})
F.add("blocks", {"what": "the Clock Tower's door", "min": [CT[0] - 1.6, CT[1] - 10, FL], "max": [CT[0] + 1.6, CT[1] - 6, FL + 4.5]})
F.add("blocks", {"what": "the Clock Tower's face", "min": [CT[0] - 8, CT[1] - 10.5, FL + 38], "max": [CT[0] + 8, CT[1] - 9, FL + 54], "fill": True})
for k in range(12):   # its hours, in glowing crystal round the face
    a = k * math.pi / 6
    F.d["crystals"].append({"at": [CT[0] + math.cos(a) * 6.2, CT[1] - 10.8, FL + 46 + math.sin(a) * 6.2], "count": 1, "size": 0.7, "color": TEAL})
F.add("blocks", {"what": "the clock's hour hand", "min": [CT[0] - 0.8, CT[1] - 12.0, FL + 46], "max": [CT[0] + 0.8, CT[1] - 10.5, FL + 50.5], "fill": True})
F.add("blocks", {"what": "the clock's minute hand", "min": [CT[0], CT[1] - 12.0, FL + 45.2], "max": [CT[0] + 5.6, CT[1] - 10.5, FL + 46.8], "fill": True})
F.d["glows"].append([CT[0], CT[1] - 16, FL + 46, *TEAL, 500, 40])
F.d["glows"].append([CT[0], CT[1], FL + 64, *BRASS, 900, 120])
for a in range(0, 360, 30):
    fire(CT[0] + math.cos(math.radians(a)) * 24, CT[1] + math.sin(math.radians(a)) * 24, FL)
F.places.append((CT[0], CT[1], FL, 12, "the Clock Tower", "Clock Tower"))
F.corridor((GW[0] + 10, -23, FL), (GW[0] + 10, -200, FL), 6.0, 9.0, "the way south from the Great Wheel")
connect(F, (GW[0] + 10, -200, FL), (CT[0] - 100, CT[1] + 60, FL), carved=True, radius=3.4, wander=4)
# the side caverns of the clockmakers' workshops, a maze round the tower's cavern
WS = cave_maze(F, r2, (-480, -900, 420, -700), FL, 12, 70, 8, 14, "a clockmaker's workshop cave", "Clock Tower", rough=0.15, zvar=1.0)
for x, y, z, r in WS:
    if r2.random() < 0.6:
        fire(x, y, z)
connect(F, nearest(WS, (CT[0], -700)), (CT[0], CT[1] - 110, FL), carved=False, radius=3.0)
connect(F, nearest(WS, (-480, -800)), nearest(PN, (-760, -420)), carved=False, radius=3.0)
# the Gear Stair, down from inside the tower
F.add("stairs", {"what": "the Gear Stair, down to floor 9", "from": [CT[0] + 4, CT[1] + 4, FL], "to": [CT[0] + 4, CT[1] + 60, FL - 30], "width": 3.5, "height": 4.5})
F.add("halls", {"from": [CT[0] + 4, CT[1] + 60, FL - 30], "to": [CT[0] + 4, CT[1] + 80, FL - 30], "radius": 3.0, "floor": 3.0, "carved": True})
F.d["glows"].append([CT[0] + 4, CT[1] + 74, FL - 27, *TEAL, 150, 20])
F.places.append((CT[0] + 4, CT[1] + 76, FL - 30, 6, "the Gear Stair: the way down to floor 9", "Clock Tower"))

# ---------------- views for pictures ----------------
def _run(i):   # how far a crossing's hall runs straight east
    n = 0
    while (i + n * 20, i + (n + 1) * 20) in PE:
        n += 1
    return n
_pi = [i for i in range(len(PN) - 20) if (i, i + 20) in PE and PH.get(PN[i + 20][:2]) in (5.0, 8.0)]
pv = PN[max(_pi, key=lambda i: (_run(i + 20), -abs(PN[i][1])))]
pv = (pv[0] + PS - 18, pv[1], FL)
_bv = min(BOIL, key=lambda b: math.dist(b[:2], (BH[0] - 20, BH[1] - 20)))
F.d["views"].update({
    "landing": {"eye": [-692, 0, FL + 1.7], "look": [-650, 0, FL + 3]},
    "piston-halls": {"eye": [pv[0], pv[1], FL + 1.7], "look": [pv[0] + 30, pv[1], FL + 4], "float": True},
    "great-wheel": {"eye": [GW[0] - 44, GW[1] - 40, FL + 1.7], "look": [GW[0], GW[1], cz + 2]},
    "boiler-hall": {"eye": [_bv[0] - 34, _bv[1] - 30, FL + 6.5], "look": [_bv[0], _bv[1], FL + 10], "float": True},
    "chain-pit": {"eye": [CP[0][0] - 8, CP[0][1] + 0.4, FL + 1.9], "look": [CP[0][0] + 14, CP[0][1] + 2, FL - 45], "float": True},
    "copper-grove": {"eye": [gt[0] - 40, gt[1] - 18, FL + 1.7], "look": [gt[0], gt[1], FL + 14], "float": True},
    "clock-tower": {"eye": [CT[0] + 16, CT[1] - 62, FL + 5], "look": [CT[0], CT[1], FL + 40], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-8.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"constructs": ["Gears", "Golem", "Strings", "Blade", "Hoard", "Steel"], "undead": ["Bone", "Hunger"], "spirits": ["Haunt", "Noise"], "elementals": ["Fire", "Air"], "ooze": ["Metal"], "crawlers": ["Hunter", "Colony"], "insects": ["Horn", "Hive"]}
G.facing_in, G.came_from = 270, "neverdeep-floor-7"
G.campers = [("smith's hand", "dwarf"), ("glassblower", "human"), ("messenger", "beastfolk")]
START = G.entry("the Abyss Stair, down from the Hollow Sky", (-670, 62, FL + 26), (-670, 15, FL), 4, 6)
go = G.bend([(PX0, PY0, PX0 + 7 * PS, PY0 + 19 * PS, 18, 260)], hold=[])
OIL = [1.0, 0.72, 0.3]
for h_ in G.d["halls"]:   # the way on from the Gear Stair, cut a man's height too low for the stair's foot
    if h_["from"][2] == h_["to"][2] == FL - 30: h_["from"][2] += h_["floor"]; h_["to"][2] += h_["floor"]
for a_ in G.d["arches"]:   # the Landing's doors that stay shut (the middle one on the north side is the way in)
    if a_["what"] == "an iron door, shut" and not (a_["at"][1] > 0 and abs(a_["at"][0] + 670) < 1): a_["rolled"] = True
for x, y in CP:   # firm footing at both ends of every catwalk over the chain pits
    for dx, dy in ((22, 0), (-22, 0), (0, 22), (0, -22)): G.dig(x + dx - 3, y + dy - 3, FL, x + dx + 3, y + dy + 3, FL + 4, "a catwalk's footing", 0.4); G.fill(x + dx * 1.02 - 3, y + dy * 1.02 - 3, FL - 2, x + dx * 1.02 + 3, y + dy * 1.02 + 3, FL, "a catwalk's footing: its floor")
G.d["unreached"].append({"box": [G2[0] - 17, G2[1] - 17, G2[0] + 17, G2[1] + 17], "below": FL - 0.8, "why": "under the driven gear"})
# the boilers' catwalks: from a landing on one boiler's side to a landing on the next's, clear of the pipes' piers
G.d["blocks"] = [b for b in G.d["blocks"] if b["what"] != "a pier under a pipe"]
def _side(b, u):   # where a catwalk leaves a boiler: 21 ft up its side
    k = math.sqrt(max(b[2] ** 2 - (6.5 - 0.8 * b[2]) ** 2, 4)) if b[2] >= 6.9 else b[2]
    return b[0] + u[0] * (k + 1.6), b[1] + u[1] * (k + 1.6)
for br in [b for b in G.d["bridges"] if abs(b["from"][2] - FL - 6.5) < 0.01 and math.dist(b["from"][:2], BH) < 150]:
    A, B = (min(BOIL, key=lambda q: math.dist(q[:2], br[e][:2])) for e in ("from", "to"))
    d = math.dist(A[:2], B[:2]); u = ((B[0] - A[0]) / d, (B[1] - A[1]) / d); p, q = _side(A, u), _side(B, (-u[0], -u[1])); L = math.dist(p, q)
    if L < 5 or L > 46 or (q[0] - p[0]) * u[0] + (q[1] - p[1]) * u[1] < 0: G.d["bridges"].remove(br); continue
    for x, y in (p, q): G.fill(x - 1.7, y - 1.7, FL + 5.6, x + 1.7, y + 1.7, FL + 6.5, "a catwalk's landing", built=True)
    br.update({"what": "a catwalk between the boilers", "from": [p[0] + u[0] * 1.2, p[1] + u[1] * 1.2, FL + 6.5], "to": [q[0] - u[0] * 1.2, q[1] - u[1] * 1.2, FL + 6.5]})
    for t in range(1, int(L / 9)):
        G.fill(p[0] + u[0] * t * 9 - 0.6, p[1] + u[1] * t * 9 - 0.6, FL - 1, p[0] + u[0] * t * 9 + 0.6, p[1] + u[1] * t * 9 + 0.6, FL + 5.4 - 0.06 * L * math.sin(math.pi * t * 9 / L), "a pier under a pipe", built=True)
G.d["unreached"].append({"box": [BH[0] - 155, BH[1] - 155, BH[0] + 155, BH[1] + 155], "above": FL + 7.2, "why": "the boilers' round tops"})

# ---- the Hand Foundry (between the Great Wheel and the Piston Halls): the line where the workers were made; the guardian's hall
G.district("the Hand Foundry", "a carved hall 620 ft long, a stopped belt down its middle and a row of stone workers on it, each a little less finished than the last", "dim, brass", "the Line", (-440, -300, FL, 70, "the Hand Foundry"), ("constructs",))
HF = (-440, -300)
G.vaulted(HF[0], HF[1], FL, 190, 64, 34, "the Hand Foundry", along="x", bay=14, lamps=OIL, every=3)
for x0, x1 in ((-524, -478), (-470, -424), (-416, -352)): G.fill(x0, HF[1] - 3.2, FL - 1, x1, HF[1] + 3.2, FL + 1.1, "the Line, a belt of stone plates", built=True)
for k in range(13):   # the workers: feet, then legs, then a body, then a head
    x = -520 + k * 13; y = HF[1]; n = min(4, 1 + k // 3)
    if x in (-468,) or -478 < x < -470 or -424 < x < -416: continue
    for e in (-1, 1): G.fill(x - 0.8, y + e * 1.3 - 0.7, FL + 1, x + 0.8, y + e * 1.3 + 0.7, FL + 1.4 + min(n, 2) * 1.1, "an unfinished worker's leg", built=True)
    if n > 2: G.fill(x - 1.1, y - 2.1, FL + 3.5, x + 1.1, y + 2.1, FL + 6.6, "an unfinished worker's body", built=True)
    if n > 3: G.fill(x - 0.9, y - 0.9, FL + 6.6, x + 0.9, y + 0.9, FL + 8.3, "an unfinished worker's head", built=True); G.put("crystals", {"at": [x + 1.0, y, FL + 7.6], "count": 1, "size": 0.35, "color": TEAL})
zt = G.dais(-358, HF[1] + 20, FL, 18, 14, 4, "the Foreman's stand")
for k in range(4): G.roof_light(-510 + k * 46, HF[1], FL + 28, OIL, 700, 90)
G.guardian(-372, HF[1] - 14, FL, 28, "the Foreman, a Machine Herald that has been waiting four hundred years for the shift to start", "constructs", "the head of the Line, in the Hand Foundry")
G.way([(GW[0] + 10, -150, FL), (-230, -190, FL), (-270, -250, FL), (-320, -290, FL), (-344, -298, FL)], "the workers' gate, from the Great Wheel to the Foundry", cut=True, width=5, hgt=6, lamps=OIL, gap=34)
q = go(nearest(PN, (-752, -290))); G.way([(-536, -300, FL), (-590, -300, FL), (-650, -280, FL), (-700, -284, FL), q], "the parts road from the Piston Halls", cut=True, width=5, hgt=6, lamps=OIL, gap=40)
G.shortcut([(-440, -14, FL), (-446, -60, FL), (-438, -150, FL), (-440, -276, FL)], "the Foreman's door on to the Long Way", "barred on the Foundry's side", cut=True, width=3.4)
G.way([(-440, -4, FL), (-440, -16, FL)], "the Foreman's door", cut=True, width=3.4)

# ---- the Spring House (south-east): the mainspring that drove everything, a coil of iron-stone you walk between
G.district("the Spring House", "a round cavern 640 ft across; a wall of iron-stone 30 ft high winds round it to the middle, and it still hums", "lamps in the coil", "the Mainspring", (500, -560, FL, 60, "the Spring House"), ("constructs", "ooze"))
SP = (500, -560)
G.cavern(FL, [(SP[0], SP[1], 98, 44)], "the Spring House", rough=0.08, label=False)
t = 0.6
while t < 0.6 + 6.283 * 3.35:   # the coil, its strips laid close
    r = 14 + 19.5 * (t - 0.6) / 6.283; x, y = SP[0] + math.cos(t) * r, SP[1] + math.sin(t) * r
    G.fill(x - 1.3, y - 1.3, FL - 1, x + 1.3, y + 1.3, FL + 9 + 1.5 * math.sin(t * 0.5), "the Mainspring", built=True)
    t += 1.9 / r
for k in range(20):
    t = 1.2 + k * 0.98; r = 14 + 19.5 * (t - 0.6) / 6.283 + 9.6; fire(SP[0] + math.cos(t) * r, SP[1] + math.sin(t) * r, FL)
G.fill(SP[0] - 2, SP[1] - 2, FL - 1, SP[0] + 2, SP[1] + 2, FL + 30, "the Mainspring's arbor", built=True)
for z in (6, 14, 22): G.fill(SP[0] - 3.2, SP[1] - 3.2, FL + z, SP[0] + 3.2, SP[1] + 3.2, FL + z + 2, "the arbor's collar", built=True)
G.put("crystals", {"at": [SP[0], SP[1], FL + 30], "count": 8, "size": 2.0, "color": TEAL}); G.roof_light(SP[0], SP[1], FL + 38, TEAL, 1300, 150)
for a in (0.4, 2.0, 3.6, 5.2): G.roof_light(SP[0] + 60 * math.cos(a), SP[1] + 60 * math.sin(a), FL + 36, OIL, 500, 90)
G.lair(SP[0] + 6, SP[1] - 6, FL, 8, "constructs", "Clockwork Knight", "the winders, still walking their round", 2)
G.way([(CG[0] - 20, CG[1] - 122, FL), (530, -240, FL), (548, -330, FL), (530, -420, FL), (516, -470, FL)], "the drive-shaft road, from the Copper Grove to the Spring House", cut=True, width=5, hgt=6, lamps=OIL, gap=36)
G.way([(CT[0] + 104, CT[1] + 6, FL), (220, -540, FL), (300, -566, FL), (380, -556, FL), (408, -558, FL)], "the way from the Clock Tower to the Spring House", r=2.8)
q = min(WS, key=lambda w: math.dist(w[:2], (400, -800))); G.way([(480, -652, FL), (470, -700, FL), (440, -760, FL), tuple(q[:3])], "the winders' back way", r=2.2)

# ---- the Dead Shift (north-east): where the workers slept. Nobody turned the lamps back on
G.district("the Dead Shift", "three black galleries of sleeping-cells, forty doors, all open but the last", "truly dark", "the Night Office", (560, 420, FL, 60, "the Dead Shift"), ("undead", "spirits"))
rows = [(380, 480, 676), (430, 470, 690), (480, 486, 668)]
for y, x0, x1 in rows:
    G.dig(x0, y - 2.6, FL, x1, y + 2.6, FL + 6, "a gallery of the Dead Shift")
    for k in range(int((x1 - x0 - 10) / 13)):
        x = x0 + 10 + k * 13
        for e in (-1, 1):
            G.dig(x - 3.4, y + e * 4.0, FL, x + 3.4, y + e * 10.5, FL + 3.8, "a sleeping-cell"); G.dig(x - 0.9, y + e * 2.2, FL, x + 0.9, y + e * 4.4, FL + 2.8, "a cell's door")
            G.fill(x - 3.2, y + e * 8.7, FL - 0.2, x + 3.2, y + e * 10.4, FL + 0.8, "a stone bunk", built=True)
            if (k * 3 + e) % 5 == 0: G.put("remains", [x + 1, y + e * 7.2, FL + 0.4])
for x, y0, y1 in ((500, 380, 480), (580, 380, 430), (642, 430, 480)): G.dig(x - 2, y0, FL, x + 2, y1, FL + 5, "a cross-passage of the Dead Shift")
G.hall(700, 430, FL, 26, 34, 10, "the Muster Room"); G.lair(700, 432, FL, 11, "undead", "Feaster", "the last shift, still hungry", 8)
G.way([(BH[0] + 134, BH[1] + 10, FL), (350, 440, FL), (410, 420, FL), (474, 430, FL)], "the way from the Boiler Hall to the Dead Shift", cut=True, width=4, hgt=5)
G.way([(700, 414, FL), (704, 340, FL), (676, 240, FL), (640, 140, FL), (612, 56, FL)], "the way from the Muster Room to the Copper Grove", r=2.7)
G.hall(590, 536, FL, 22, 18, 7, "the Night Office"); G.way([(580, 482, FL), (584, 505, FL), (588, 528, FL)], "the stair-passage to the Night Office", cut=True, width=2.6)
G.camp(590, 538, FL, "the Night Office, a safe camp with a door that locks", seats=4)
G.nook([(486, 480, FL), (470, 500, FL), (452, 530, FL + 3), (430, 536, FL + 3)], "forty pay envelopes, never opened", [1.0, 0.85, 0.5])
G.nook([(400, -470, FL), (372, -440, FL), (350, -396, FL - 4), (330, -380, FL - 4)], "the Mainspring's spare key, the size of an oar", TEAL)
G.vista((GW[0] - 60, 30, FL + 1.7), (GW[0], GW[1], cz), "the Great Wheel, 230 ft high, its hub still lit")

G.way([(-60, -470, FL), (-90, -420, FL), (-120, -340, FL), (GW[0] + 14, -230, FL)], "a cracked gallery between the Clock Tower and the south way", r=2.2)
G.exit(CT[0] + 4, CT[1] + 76, FL - 30, "the Gear Stair, under the Clock Tower", "floor 9", ("the winding-lever at the Mainspring's heart", (SP[0] - 6, SP[1] + 7, FL)), facing=90)

G.d["unreached"] += [{"box": [SP[0] - 86, SP[1] - 86, SP[0] + 86, SP[1] + 86], "above": FL + 3, "why": "the top of the Mainspring"}]
# ---- who lives where
G.district("the Landing", "a hall of iron doors, all shut", "firelit", "the iron doors", None, ())
G.district("the Piston Halls", "a maze of halls with a stone piston at every crossing, stopped at whatever height it had reached", "lamplit", "the pistons", None, ("constructs", "ooze"))
G.lair(*go(PN[6 * 20 + 14]), 7, "ooze", "Steel Jelly", "what the pistons leaked")
G.lair(*go(PN[2 * 20 + 4]), 7, "constructs", "Spear Storm", "the crossing guard")
G.district("the Great Wheel", "a hall 490 ft long with a wheel standing in it", "bright brass", "the Great Wheel", None, ("constructs",))
G.lair(GW[0] - 40, GW[1] - 26, FL, 14, "constructs", "Rune Golem", "the wheel's turners")
G.district("the Boiler Hall", "thirty boilers, half of them hot, and pipes overhead", "firelit through steam", "the boilers", None, ("elementals", "constructs"))
G.lair(BH[0] - 10, BH[1] + 100, FL, 16, "elementals", "Magma Spirit", "a boiler that got out")
G.district("the Chain Pits", "round shafts 390 ft deep, crossed by catwalks, chains hanging from the dark", "red from far below", "the pits", None, ("spirits", "insects"))
G.lair(CP[4][0] + 26, CP[4][1] + 10, FL, 7, "insects", "Hornet Captain", "a nest slung in the chains")
G.district("the Copper Grove", "trees of copper with glowing plates for leaves", "green and warm", "the Mother Tree", None, ("insects", "constructs"))
G.lair(CG[0] - 40, CG[1] - 50, FL, 24, "insects", "Beetle Knight", "leaf-cutters, but for metal")
G.district("the Clock Tower", "a cavern round a tower whose clock runs backward", "teal and brass", "the Clock Tower", None, ("constructs", "crawlers"))
G.lair(*WS[5][:3], 9, "crawlers", "Mantis", "it learned to stand still from the machines")
G.rename({"Landing": "the Landing", "Piston Halls": "the Piston Halls", "Great Wheel": "the Great Wheel", "Boiler Hall": "the Boiler Hall", "Chain Pits": "the Chain Pits", "Copper Grove": "the Copper Grove", "Clock Tower": "the Clock Tower"})
G.d["unreached"] += [{"box": [x - 22, y - 22, x + 22, y + 22], "below": FL - 2, "why": "the lamp ledges down a chain pit"} for x, y in CP]
G.d["unreached"].append({"box": [GW[0] - 45, -24, GW[0] + 45, 24], "above": FL + 1.5, "why": "the Great Wheel itself"})
G.view("hand-foundry", (-528, HF[1] - 12, FL + 1.7), (-440, HF[1] + 2, FL + 5))
G.view("mainspring", (SP[0] + 30, SP[1] + 84, FL + 14), (SP[0], SP[1], FL + 20), float_=True)
G.view("dead-shift", (476, 430, FL + 1.7), (560, 430, FL + 1.5), "torch")
G.finish("neverdeep-floor-8", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
