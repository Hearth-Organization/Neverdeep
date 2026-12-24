"""Writes Rootdeep's floor 3, the Mother Root (data/labyrinths/rootdeep-floor-3.json): about a mile across, where the
greatest of all the roots comes down through the rock, wider than a tower, and every lesser root on the floor grows
out of it.

python3 rootdeep3.py [neverdeep repo dir]

  The Stair Foot (south-east): the Spiral Stair from the Underbloom comes down here.
  The Mother Root (middle): a cavern 300 ft tall with one root as thick as a tower coming down through its roof into
      a lake, a stair cut winding round its bark. The floor's landmark.
  The Amber Halls (north): halls where old sap hardened into amber walls, glowing gold, shapes caught inside.
  The Worm Tunnels (west): smooth round tunnels bored by something long gone, a maze.
  The Spore Fields (south-west): a low wide cavern where glowing spores drift over beds of moss.
  The Root Shrine (east): roots grown into an arch round a still pool, where the elves of the deep come to pray.
  The Lantern Roots (north-east): caves hung with roots ending in glowing bulbs.
  The Taproot Stair (north-west): a stair cut down inside a hollow root, the way down to the Cradle.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Rootdeep, floor 3: the Mother Root", 0.8, 6003)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.17, 0.18, 0.13]
F.d["bounce"] = 0.85
F.d["haze"] = [0.15, 0.2, 0.14, 0.0012]
F.d["rock_tint"] = [0.62, 0.5, 0.38]
F.d["stone_tint"] = [0.78, 0.7, 0.56]
F.d["stone_scale"] = 1.0
r2 = random.Random(60033)
FL = -200.0
SAP = [1.0, 0.68, 0.28]
AMBER = [1.0, 0.62, 0.15]
MOSS = [0.45, 1.0, 0.55]
LAMP = [1.0, 0.78, 0.5]
ROOTCOL = [0.55, 0.45, 0.3]
BLOOM = [[1.0, 0.45, 0.75], [0.75, 0.45, 1.0], [0.6, 0.55, 1.0], [0.5, 1.0, 0.8]]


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
        t += max(0.003, r * 0.7 / max(L, 1))


def hanging(x, y, z, spread, n, col=ROOTCOL, longest=12):
    F.d["roots"].append([x, y, z, spread, n, *col, longest])


# ---------------- the Stair Foot (south-east) ----------------
SF = (516.0, -690.0)
F.cave(SF[0], SF[1], FL, 22, "the Stair Foot", "Stair Foot", rough=0.3, height=18)
F.add("stairs", {"what": "the Spiral Stair, down from the Underbloom", "from": [516.0, -640.0, FL + 4], "to": [516.0, -666.0, FL], "width": 5, "height": 7})
F.places.append((516.0, -640.0, FL + 4, 6, "the Spiral Stair: the way up to floor 2", "Stair Foot"))
fire(SF[0] - 6, SF[1] - 6, FL)
fire(SF[0] + 6, SF[1] - 6, FL)
hanging(SF[0], SF[1], FL + 17, 12, 10)

# ---------------- the Mother Root (middle) ----------------
MR = (0.0, -40.0)
MH = 92.0
F.cave(MR[0], MR[1], FL, 170, "the Mother Root's cavern", "Mother Root", rough=0.22, height=MH)
F.d["pools"].append({"what": "the lake round the Mother Root", "center": [MR[0], MR[1], FL + 0.4], "size": [150, 150]})
TRUNK = []
for k in range(12):                             # the root itself, as thick as a tower, out of the roof into the lake
    z = FL + MH + 6 - k * 9
    x, y, r = MR[0] + math.sin(k * 0.6) * 2, MR[1] + math.cos(k * 0.5) * 2, 16 - k * 0.3
    F.d["rocks"].append([x, y, z, r, 0.08])
    TRUNK.append([x, y, z, r * 1.07])
TRUNK.append([MR[0] + math.sin(11.5 * 0.6) * 2, MR[1] + math.cos(11.5 * 0.5) * 2, FL + 1, 15.5])
TRUNK.append([MR[0] + math.sin(12 * 0.6) * 2, MR[1] + math.cos(12 * 0.5) * 2, FL - 4, 18.0])
F.d.setdefault("trunks", []).append({"what": "the Mother Root's bark", "points": TRUNK, "bark": [0.5, 0.38, 0.27], "flare": 0.55})
for k in range(8):                              # its great feet spreading out under the water and up the shore
    if k == 0:
        continue                                # none on the east: the winding stair comes down there
    a = k / 8 * math.tau + 0.2
    pts = [(MR[0] + math.cos(a) * 6, MR[1] + math.sin(a) * 6, FL + 14), (MR[0] + math.cos(a) * 36, MR[1] + math.sin(a) * 36, FL + 1),
           (MR[0] + math.cos(a) * 95, MR[1] + math.sin(a) * 95, FL - 3.0)]
    root(pts, 7.0, 1.2, 0.12)
    feet = []
    for q in range(9):                          # the same curve for the bark over it
        t = q / 8
        p0 = [(1 - t) ** 2 * pts[0][i] + 2 * (1 - t) * t * pts[1][i] + t * t * pts[2][i] for i in range(3)]
        feet.append([*p0, (7.0 + (1.5 - 7.0) * t) * 1.12 * (1.0 + 0.6 * (1 - t) ** 3)])
    # its tip: on along the same way, thinning, diving under the shore so no cut end shows
    for dist, dz, rr in ((6.0, -4.0, 1.1), (11.0, -5.2, 0.6), (15.0, -6.2, 0.25)):
        feet.append([MR[0] + math.cos(a) * (95 + dist), MR[1] + math.sin(a) * (95 + dist), FL + dz, rr])
    F.d["trunks"].append({"what": "a foot of the Mother Root", "points": feet, "bark": [0.48, 0.37, 0.27]})
    # a web of root between this foot and the next, filling the fork where they part under the trunk
    w = a + math.tau / 16
    web = [(MR[0] + math.cos(w) * 10, MR[1] + math.sin(w) * 10, FL + 9), (MR[0] + math.cos(w) * 22, MR[1] + math.sin(w) * 22, FL + 2.5),
           (MR[0] + math.cos(w) * 32, MR[1] + math.sin(w) * 32, FL - 2.5)]
    if k < 7:
        F.d["trunks"].append({"what": "the web of root where two feet part", "points": [[*web[0], 9.0], [*web[1], 6.0], [*web[2], 2.5]], "bark": [0.48, 0.37, 0.27]})
    for side in (-1, 1):                        # small roots running off each foot over the shore
        b = a + side * 0.18
        q0 = (MR[0] + math.cos(a) * 60 + math.cos(b + 1.57 * side) * 2, MR[1] + math.sin(a) * 60 + math.sin(b + 1.57 * side) * 2, FL - 0.2)
        q1 = (q0[0] + math.cos(b) * 22, q0[1] + math.sin(b) * 22, FL - 0.6)
        q2 = (q0[0] + math.cos(b + side * 0.4) * 40, q0[1] + math.sin(b + side * 0.4) * 40, FL - 1.0)
        q3 = (q2[0] + math.cos(b + side * 0.5) * 6, q2[1] + math.sin(b + side * 0.5) * 6, FL - 1.9)
        F.d["trunks"].append({"what": "a small root over the shore", "points": [[*q0, 1.3], [*q1, 0.9], [*q2, 0.5], [*q3, 0.15]], "bark": [0.48, 0.37, 0.27]})
F.d.setdefault("helices", []).append({"what": "the stair winding round the Mother Root's bark: wooden treads on brackets, a rope rail, lanterns",
                                     "center": [MR[0], MR[1]], "radius": 18.4, "from_z": FL + 1.5, "to_z": FL + MH - 18, "turns": 3, "width": 3.0})
F.d.setdefault("cover", []).extend([      # the shore: moss, ferns and grass, glowing ferns here and there, pebbles
    {"what": "the Mother Root's shore", "center": [MR[0], MR[1], FL], "radius": 165, "kind": "ferns,ferns,ferns,grass,grass,moss,glowferns,pebbles", "density": 0.6},
    {"what": "moss thick round the root's feet", "center": [MR[0], MR[1], FL], "radius": 75, "kind": "moss,moss,moss,ferns,grass", "density": 0.7},
])
for k in range(10):                             # cool light from the lake's edge, against the lamps' warm
    a = k / 10 * math.tau + 0.15
    glow(MR[0] + math.cos(a) * 72, MR[1] + math.sin(a) * 72, FL + 1.2, [0.35, 0.85, 0.8], 420, 46)
for k in range(5):
    a = k / 5 * math.tau + 0.5
    glow(MR[0] + math.cos(a) * 110, MR[1] + math.sin(a) * 110, FL + MH * 0.7, [0.5, 0.55, 1.0], 500, 70)
for k in range(12):                             # the far walls: a faint cool glow on them, glowing lichen, so the dark has depth
    a = k / 12 * math.tau + 0.1
    glow(MR[0] + math.cos(a) * 150, MR[1] + math.sin(a) * 150, FL + 18 + (k % 3) * 14, [0.4, 0.75, 0.6] if k % 2 else [0.45, 0.5, 0.95], 900, 75)
    F.d["mushrooms"].extend([[MR[0] + math.cos(a + d * 0.02) * 158, MR[1] + math.sin(a + d * 0.02) * 158, FL + 0.2, 0.6, 1.2, 0.4, 1.0, 0.75] for d in range(-4, 5)])
for k in range(5):                              # the far side, behind the trunk from the shore path: light so it isn't black
    a = math.pi / 2 + (k - 2) * 0.28
    glow(MR[0] + math.cos(a) * 128, MR[1] + math.sin(a) * 128, FL + 22 + (k % 2) * 20, [0.45, 0.6, 0.95] if k % 2 else [0.4, 0.78, 0.62], 1300, 95)
F.d["haze"] = [0.12, 0.17, 0.16, 0.0035]
F.d["ambient"] = [0.14, 0.17, 0.16]
for k in range(30):                             # lesser roots hanging from the roof all round it
    a, d = r2.uniform(0, math.tau), r2.uniform(40, 150)
    hanging(MR[0] + math.cos(a) * d, MR[1] + math.sin(a) * d, FL + MH - 4, 10, 10, ROOTCOL if k % 3 else MOSS, 40)
glow(MR[0], MR[1], FL + MH - 20, SAP, 4000, 180)
glow(MR[0], MR[1] - 60, FL + 30, SAP, 2500, 110)
glow(MR[0] + 50, MR[1] - 40, FL + 20, MOSS, 1500, 80)
for k in range(10):
    a = k / 10 * math.tau
    glow(MR[0] + math.cos(a) * 120, MR[1] + math.sin(a) * 120, FL + 40, MOSS if k % 2 else SAP, 1200, 90)
    glow(MR[0] + math.cos(a) * 60, MR[1] + math.sin(a) * 60, FL + 1, MOSS, 300, 30)
F.places.append((MR[0], MR[1], FL, 160, "the Mother Root", "Mother Root"))

# ---------------- the Amber Halls (north) ----------------
AH = cave_maze(F, random.Random(6081), (-260, 300, 260, 600), FL, 10, 90, 14, 22, "an amber hall", "Amber Halls", rough=0.2, zvar=2, tunnel=3.4, height=1.2)
for x, y, z, r in AH:
    for k in range(6):                          # amber set into the walls, glowing gold, a shape caught in some
        a = k / 6 * math.tau
        ax, ay = x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85
        F.d["crystals"].append({"at": [ax, ay, z + r * 0.3], "count": 5, "size": 2.0, "color": AMBER, "down": False})
    glow(x, y, z + r * 0.6, AMBER, 500, r * 2)
F.places.append((0, 450, FL, 200, "the Amber Halls", "Amber Halls"))

# ---------------- the Worm Tunnels (west) ----------------
WT = []
rw = random.Random(6091)
for x, y in scatter(rw, (-800, -500, -420, 300), 26, 70):
    WT.append((x, y, FL + rw.uniform(-3, 3)))
for i, j in maze(rw, WT, extra=0.35, max_len=120):
    a, b = WT[i], WT[j]
    m = ((a[0] + b[0]) / 2 + rw.uniform(-20, 20), (a[1] + b[1]) / 2 + rw.uniform(-20, 20), (a[2] + b[2]) / 2)
    N = max(24, round((math.dist(a, m) + math.dist(m, b)) / 2.4))
    for k in range(N + 1):                      # smooth round bores, curving
        t = k / N
        p = [(1 - t) ** 2 * a[q] + 2 * (1 - t) * t * m[q] + t ** 2 * b[q] for q in range(3)]
        F.add("rooms", {"what": "a worm tunnel", "at": [p[0], p[1], p[2] + 3], "radius": 3.6, "rough": 0.04})
for x, y, z in WT:
    F.add("rooms", {"what": "a worm tunnel's knot", "at": [x, y, z + 4], "radius": 6, "rough": 0.05})
    glow(x, y, z + 4, MOSS, 120, 14)
F.places.append((-610, -100, FL, 200, "the Worm Tunnels", "Worm Tunnels"))

# ---------------- the Spore Fields (south-west) ----------------
SPF = (-280.0, -560.0)
F.cave(SPF[0], SPF[1], FL, 140, "the Spore Fields", "Spore Fields", rough=0.22, height=26)
for k in range(150):                            # moss beds and the spores drifting over them
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 125)
    F.d["mushrooms"].append([SPF[0] + math.cos(a) * d, SPF[1] + math.sin(a) * d, FL, 0.4, r2.uniform(1.5, 3.5), *MOSS])
for k in range(90):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 120)
    glow(SPF[0] + math.cos(a) * d, SPF[1] + math.sin(a) * d, FL + r2.uniform(2, 14), r2.choice([MOSS, [0.8, 1.0, 0.5]]), 20, 5)
for k in range(8):
    a = k / 8 * math.tau
    glow(SPF[0] + math.cos(a) * 70, SPF[1] + math.sin(a) * 70, FL + 18, MOSS, 700, 60)
F.places.append((SPF[0], SPF[1], FL, 130, "the Spore Fields", "Spore Fields"))

# ---------------- the Root Shrine (east) ----------------
RS = (520.0, -60.0)
F.cave(RS[0], RS[1], FL, 70, "the Root Shrine", "Root Shrine", rough=0.22, height=40)
F.d["pools"].append({"what": "the still pool", "center": [RS[0], RS[1] + 14, FL + 0.3], "size": [30, 30]})
for k in range(5):                              # roots grown into an arch over the pool, one behind the other
    y = RS[1] + 2 + k * 6
    root([(RS[0] - 16, y, FL - 1), (RS[0] - 14, y, FL + 14), (RS[0], y, FL + 22 - k), (RS[0] + 14, y, FL + 14), (RS[0] + 16, y, FL - 1)], 1.8, 1.8, 0.2)
for k in range(8):
    a = k / 8 * math.tau
    fire(RS[0] + math.cos(a) * 26, RS[1] + 14 + math.sin(a) * 26, FL)
glow(RS[0], RS[1] + 14, FL + 18, [0.85, 0.9, 1.0], 1400, 50)
glow(RS[0], RS[1] + 14, FL + 0.8, [0.6, 0.8, 1.0], 300, 20)
F.places.append((RS[0], RS[1], FL, 65, "the Root Shrine", "Root Shrine"))

# ---------------- the Lantern Roots (north-east) ----------------
LR = cave_maze(F, random.Random(6101), (300, 260, 790, 760), FL, 12, 95, 12, 20, "a lantern-root cave", "Lantern Roots", rough=0.25, zvar=3, tunnel=3.2, height=1.4)
for x, y, z, r in LR:
    for k in range(6):
        a = k / 6 * math.tau
        bx, by = x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5
        hanging(bx, by, z + r * 1.4, 1, 3, ROOTCOL, r * 0.9)
        glow(bx, by, z + r * 0.5, BLOOM[k % 4], 110, 10)
    glow(x, y, z + r, SAP, 200, r * 2)
F.places.append((545, 510, FL, 200, "the Lantern Roots", "Lantern Roots"))

# ---------------- the Taproot Stair (north-west) ----------------
TS = (-560.0, 600.0)
for k in range(9):                              # a hollow root standing out of the floor: a ring of bark, open at the south
    for j in range(22):
        a = j / 22 * math.tau
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.35 and k < 2:
            continue                            # its doorway
        F.d["rocks"].append([TS[0] + math.cos(a) * 9, TS[1] + math.sin(a) * 9, FL + 1 + k * 5, 2.8, 0.3])
F.cave(TS[0], TS[1] - 10, FL, 40, "the Taproot's cave", "Taproot Stair", rough=0.25, height=50)
F.add("stairs", {"what": "the Taproot Stair, down to the Cradle", "from": [TS[0], TS[1] - 4, FL], "to": [TS[0], TS[1] + 56, FL - 40], "width": 4, "height": 6})
F.places.append((TS[0], TS[1] + 56, FL - 40, 6, "the Taproot Stair: the way down to the Cradle", "Taproot Stair"))
fire(TS[0] - 4, TS[1] - 16, FL)
fire(TS[0] + 4, TS[1] - 16, FL)
glow(TS[0], TS[1] - 30, FL + 20, SAP, 900, 40)

# ---------------- the ways between ----------------
def link(a, b, radius=3.6):
    F.burrow(a, b, radius=radius, rough=0.25, wander=8)


link((SF[0] - 20, SF[1] + 10, FL), (MR[0] + 120, MR[1] - 120, FL), 4.0)
link((MR[0], MR[1] + 168, FL), nearest(AH, (0, 300))[:3], 4.0)
link((MR[0] - 168, MR[1], FL), nearest(WT, (-420, -40)), 3.8)
link((MR[0] - 110, MR[1] - 125, FL), (SPF[0] + 100, SPF[1] + 90, FL), 3.8)
link((MR[0] + 168, MR[1], FL), (RS[0] - 68, RS[1], FL), 3.8)
link((RS[0], RS[1] + 68, FL), nearest(LR, (520, 260))[:3], 3.6)
link((RS[0], RS[1] - 68, FL), (SF[0], SF[1] + 20, FL), 3.6)
link(nearest(AH, (260, 450))[:3], nearest(LR, (300, 450))[:3], 3.4)
link(nearest(AH, (-260, 450))[:3], (TS[0] + 28, TS[1] - 40, FL), 3.4)
link(nearest(WT, (-560, 300)), (TS[0], TS[1] - 68, FL), 3.4)
link(nearest(WT, (-600, -500)), (SPF[0] - 135, SPF[1], FL), 3.4)
link((SPF[0] + 138, SPF[1] - 20, FL), (SF[0] - 22, SF[1], FL), 3.4)

WN = min((j for j in range(len(WT)) if j != 5 and any({a, b} == {5, j} for a, b in maze(random.Random(6091), WT, extra=0.35, max_len=120))), key=lambda j: math.dist(WT[j][:2], WT[5][:2]), default=0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] + 4, SF[1] - 12, FL + 1.7], "look": [SF[0] - 20, SF[1] + 30, FL + 6]},
    "mother-root": {"eye": [MR[0] + 30, MR[1] - 140, FL + 6], "look": [MR[0], MR[1], FL + 40], "float": True},
    "root-stair": {"eye": [MR[0] + 34, MR[1] - 30, FL + 6], "look": [MR[0], MR[1], FL + 30], "float": True},
    "amber-halls": {"eye": [AH[2][0] - AH[2][3] * 0.5, AH[2][1], AH[2][2] + 2.5], "look": [AH[2][0] + AH[2][3], AH[2][1], AH[2][2] + 4], "float": True},
    "worm-tunnels": {"eye": [WT[5][0], WT[5][1], WT[5][2] + 3.5], "look": [WT[WN][0], WT[WN][1], WT[WN][2] + 3.5], "float": True},
    "spore-fields": {"eye": [SPF[0] + 70, SPF[1] + 30, FL + 2.5], "look": [SPF[0], SPF[1], FL + 4], "float": True},
    "root-shrine": {"eye": [RS[0] + 4, RS[1] - 30, FL + 3], "look": [RS[0], RS[1] + 14, FL + 8], "float": True},
    "lantern-roots": {"eye": [LR[3][0] - LR[3][3] * 0.2, LR[3][1], LR[3][2] + 2.5], "look": [LR[3][0] + LR[3][3], LR[3][1], LR[3][2] + LR[3][3] * 0.7], "float": True},
    "taproot-stair": {"eye": [TS[0] + 6, TS[1] - 26, FL + 4], "look": [TS[0], TS[1], FL + 16], "float": True},
})
out = f"{REPO}/data/labyrinths/rootdeep-floor-3.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"plants": ["Wood", "Bloom", "Grove", "Spore", "Thorn", "Maw"], "insects": ["Dust", "Silk", "Horn"], "crawlers": ["Coil", "Weaver", "Colony"], "elementals": ["Water", "Earth"], "reptiles": ["Coil", "Serpent"], "ooze": ["Sticky", "Jelly", "Acid"], "spirits": ["Light", "Haunt"], "undead": ["Rot"], "beasts": ["Shrine", "Moonhop"]}
G.facing_in, G.came_from = 180, "rootdeep-floor-2"
G.campers = [("candle maker", "elf"), ("gardener", "elf"), ("apothecary", "elf")]
START = G.entry("the Spiral Stair, down from the Underbloom", (576, -692, FL + 22), (536, -692, FL), 5, 7)
G.dig(520, -695, FL, 539, -689, FL + 6, "the Spiral Stair's foot", 0.4)
HONEY = [1.0, 0.75, 0.35]; CZ = FL - 40
# the lake round the Mother Root, waded; the great feet are walked over or round
G.d["unreached"] += [{"box": [MR[0] - 100, MR[1] - 100, MR[0] + 100, MR[1] + 100], "above": FL + 1.5, "why": "the Mother Root's feet and bark"}]

G.fill(MR[0] + 14, MR[1] - 4, FL - 1, MR[0] + 26, MR[1] + 3, FL + 1.1, "the winding stair's landing", built=False); G.fill(MR[0] + 26, MR[1] - 4, FL - 1, MR[0] + 28, MR[1] + 3, FL + 0.6, "the winding stair's landing", built=False)
G.fill(MR[0] + 12, MR[1] - 0.4, FL + MH - 19.5, MR[0] + 26, MR[1] + 7, FL + MH - 18, "the ledge at the top of the winding stair", built=False)
G.dist = "the Mother Root"; G.reward(MR[0] + 21, MR[1] + 4, FL + MH - 18, "a nest of one of the first elves' lamps, still lit, where the whole cavern can be seen", HONEY)

# ---- the Cradle (under the Taproot): the last hall
G.district("the Cradle", "a cavern 850 ft long the shape of the thing that sleeps curled in it, its walls worn as smooth as a bowl", "green gold, breathing", "the Coil", (-470, 780, CZ, 70, "the Cradle"), ("crawlers", "plants"))
G.cavern(CZ, [(-560, 720, 48, 30), (-500, 780, 78, 48), (-400, 800, 66, 38)], "the Cradle", rough=0.08, label=False)
for k in range(46):   # the coils of its last skin, as high as a house, lying round the wall
    a = 0.5 + k * 0.105; G.put("rocks", [-478 + 88 * math.cos(a) * 1.0, 786 + 50 * math.sin(a), CZ + 1.6 + 1.2 * math.sin(k * 0.9), 4.2 - 0.03 * k, 0.05])
for k in range(11): a = k * 2.4; G.put("rocks", [-396 + 5 * (k % 4) * math.cos(a), 802 + 5 * (k % 4) * math.sin(a), CZ + 0.8, 1.7, 0.02]); G.put("glows", [-396 + 5 * (k % 4) * math.cos(a), 802 + 5 * (k % 4) * math.sin(a), CZ + 3, *HONEY, 60, 12, 0])
G.roof_light(-500, 780, CZ + 40, SAP, 1500, 140); G.roof_light(-400, 800, CZ + 30, HONEY, 900, 100); G.roof_light(-560, 720, CZ + 24, MOSS, 500, 70)
G.d["unreached"].append({"box": [TS[0] - 30, TS[1] - 30, TS[0] + 30, TS[1] + 30], "above": FL + 15, "why": "the broken top of the hollow Taproot"})
G.d["unreached"].append({"box": [-600, 720, -340, 850], "above": CZ + 2.5, "why": "the backs of the shed coils"})
G.guardian(-500, 776, CZ, 40, "the Old Mother, a World Root Centipede: she dug the way to the desert, and every worm on the way is hers", "crawlers", "the middle of the Cradle")
G.dig(TS[0] - 2.4, TS[1] + 54, CZ, TS[0] + 2.4, TS[1] + 88, CZ + 6, "the Taproot Stair's last door")
G.way([(-344, 806, CZ), (-320, 810, CZ), (-296, 810, CZ)], "the widest bore of all", r=3.6); G.hall(-286, 810, CZ, 22, 22, 12, "the Rootsand's mouth")
G.gate(-281, 810, CZ, "the Rootsand", "rootdeep-floor-3", facing=0, opened_by=("the still pool in the Root Shrine: pour it out, and the roots over the bore drink and part", (RS[0], RS[1] - 6, FL)))

# ---- the Grafting House (south-east): where the elves tried to make another
G.district("the Grafting House", "a vaulted hall grown rather than built, 520 ft long, beds down both sides with a cutting of the Mother Root in each, every one a little wrong", "gold, over the beds", "the Ninth Cutting", (390, -290, FL, 60, "the Grafting House"), ("plants", "elementals"))
GF = (390, -290)
G.vaulted(GF[0], GF[1], FL, 158, 60, 28, "the Grafting House", along="x", bay=13, lamps=HONEY, every=2)
for k in range(9):
    x = GF[0] - 64 + k * 16; e = (-1) ** k; y = GF[1] + e * 9
    G.fill(x - 5, y - 3, FL - 0.5, x + 5, y + 3, FL + 0.8, "a grafting bed", built=True); H = 5 + 1.7 * k
    root([(x, y, FL + 0.5), (x + 2 * math.sin(k), y, FL + H * 0.5), (x + (k % 3 - 1) * 3, y - e * 2, FL + H)], 0.8 + 0.1 * k, 0.3, 0.2); G.put("mushrooms", [x + (k % 3 - 1) * 3, y - e * 2, FL + H - 0.6, 1.2, 2.4 + 0.2 * k, *(BLOOM[k % 4])]); G.put("glows", [x, y, FL + 4, *BLOOM[k % 4], 90, 14, 0])
G.lair(GF[0] + 64, GF[1] + 6, FL, 14, "plants", "Rose Alraune", "the ninth cutting took", 3)
q = G.on(250, -340); G.way([(q[0], q[1], q[2]), (272, -322, FL), (296, -300, FL), (314, -292, FL)], "the nursery road, off the way to the Mother Root", r=3)
G.way([(466, -284, FL), (490, -240, FL), (504, -180, FL), (RS[0] - 6, RS[1] - 64, FL)], "the way from the Grafting House to the Root Shrine", cut=True, width=4, hgt=5, lamps=HONEY, gap=26)
G.nook([(390, -322, FL), (394, -350, FL), (420, -372, FL - 3), (446, -370, FL - 3)], "a seed in a silver cage", HONEY)

# ---- the Rot (north-west of the Mother Root): the foot that died
G.district("the Rot", "a black cavern where one of the Mother Root's feet came down dead; the floor gives, and it's warm", "truly dark", "the Dead Foot", (-290, 210, FL, 50, "the Rot"), ("undead", "ooze", "plants"))
G.cavern(FL, [(-340, 210, 42, 22), (-285, 224, 54, 28), (-230, 200, 42, 22)], "the Rot", rough=0.19)
root([(-320, 262, FL + 22), (-296, 226, FL + 9), (-272, 206, FL + 2), (-232, 190, FL - 2)], 6.5, 2.0, 0.35)
for k in range(18): a = k * 2.4; q = 10 + 32 * ((k * 5) % 9) / 9; G.put("mushrooms", [-286 + 1.4 * q * math.cos(a), 212 + 0.8 * q * math.sin(a), FL + 0.1, 0.8, 1.0, 0.35, 0.4, 0.3])
G.lake(-346, 190, -322, 212, FL, "a black pool in the Rot", [0.05, 0.06, 0.04], deep=1.2)
G.lair(-262, 226, FL, 26, "undead", "Stitched Brute", "it isn't stitched with thread", 8)
G.put("glows", [-226, 190, FL + 2, 0.6, 1.0, 0.3, 50, 14, 0])
G.way([(MR[0] - 118, MR[1] + 118, FL), (-150, 110, FL), (-184, 150, FL), (-206, 176, FL)], "the way from the Mother Root into the Rot", r=2.6)
q = nearest(WT, (-430, 200)); G.way([(-372, 214, FL), (-400, 216, FL), (q[0] + 4, q[1], q[2] - 1.5 + 1.5)], "a bore out of the Rot into the Worm Tunnels", r=2.4)
G.nook([(-300, 272, FL), (-310, 300, FL), (-340, 316, FL + 4), (-366, 306, FL + 4)], "the one live bud on the dead root", [0.6, 1.0, 0.3])

G.dist = "the Root Shrine"; G.cavern(FL + 1, [(640, -110, 20, 11)], "the Pilgrims' Hollow", label=False); G.way([(RS[0] + 62, RS[1] - 14, FL), (604, -90, FL), (624, -104, FL + 1)], "the way to the Pilgrims' Hollow", r=2.1)
G.camp(640, -110, FL + 1, "the Pilgrims' Hollow, a safe camp", seats=4)
G.shortcut([(SF[0] + 10, SF[1] + 18, FL), (590, -580, FL), (650, -420, FL), (660, -260, FL), (646, -126, FL + 1)], "the pilgrims' stairless way", "a curtain of living root that opens from the Hollow", r=2.1)

# ---- who lives where
G.district("the Stair Foot", "a root-hung cave", "firelit", "the fires", None, ())
G.district("the Mother Root", "a cavern 300 ft tall round one root as thick as a tower, a lake at its foot", "gold and green", "the Mother Root", None, ("plants", "elementals", "insects"))
G.lair(MR[0] + 116, MR[1] + 40, FL, 26, "elementals", "Mountain Spirit", "what the root is standing on")
G.district("the Amber Halls", "halls with walls of old sap, a shape in most of them", "amber", "the biggest shape", None, ("ooze", "insects"))
G.lair(*AH[4][:3], 14, "ooze", "Mimic Slime", "one of the shapes has got out and is wearing another")
G.district("the Worm Tunnels", "smooth round tunnels, no two level", "dark, a green glow at the knots", "the knots", None, ("crawlers",))
G.lair(*WT[9], 5, "crawlers", "Bone Centipede", "small, for one of hers"); G.lair(*WT[19], 5, "crawlers", "Tunnel Centipede", "smaller still, and more of them")
G.district("the Spore Fields", "a low wide cavern of moss, spores drifting over it", "green", "the drifts", None, ("plants",))
G.lair(SPF[0] - 30, SPF[1] + 20, FL, 30, "plants", "Fungal Knight", "a patrol that lay down for a rest")
G.district("the Root Shrine", "roots grown into an arch over a still pool", "candlelit", "the still pool", None, ("beasts", "spirits"))
G.lair(RS[0] - 34, RS[1] + 34, FL, 12, "beasts", "Fox Priestess", "she'll let you pray first")
G.district("the Lantern Roots", "caves hung with glowing bulbs", "every colour", "the bulbs", None, ("insects", "spirits"))
G.lair(*LR[6][:3], 14, "insects", "Ghost Moth", "bulbs that follow you")
G.district("the Taproot Stair", "a hollow root with a stair inside", "gold", "the Taproot", None, ())
G.rename({"Stair Foot": "the Stair Foot", "Mother Root": "the Mother Root", "Amber Halls": "the Amber Halls", "Worm Tunnels": "the Worm Tunnels", "Spore Fields": "the Spore Fields", "Root Shrine": "the Root Shrine", "Lantern Roots": "the Lantern Roots", "Taproot Stair": "the Taproot Stair"})
G.view("cradle", (-556, 712, CZ + 1.7), (-470, 786, CZ + 7))
G.view("grafting-house", (GF[0] - 74, GF[1], FL + 1.7), (GF[0] + 30, GF[1], FL + 9))
G.view("the-rot", (-236, 178, FL + 1.7), (-292, 222, FL + 7), "torch")
G.finish("rootdeep-floor-3", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
