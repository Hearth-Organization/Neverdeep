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
  The Taproot Stair (north-west): a stair cut down inside a hollow root, the way down to floor 4.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Rootdeep, floor 3: the Mother Root", 0.8, 6003)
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
        t += max(0.003, r * 0.45 / max(L, 1))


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
    for k in range(25):                         # smooth round bores, curving
        t = k / 24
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
F.add("stairs", {"what": "the Taproot Stair, down to floor 4", "from": [TS[0], TS[1] - 4, FL], "to": [TS[0], TS[1] + 56, FL - 40], "width": 4, "height": 6})
F.places.append((TS[0], TS[1] + 56, FL - 40, 6, "the Taproot Stair: the way down to floor 4", "Taproot Stair"))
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
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
