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
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
