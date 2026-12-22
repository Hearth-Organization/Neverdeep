"""Writes Rootdeep's floor 1, the Rootways (data/labyrinths/rootdeep-floor-1.json): about a mile across, the top floor
of a labyrinth that was grown, not dug, under the elf forests. The roots of trees older than the elves pushed the earth
apart, and the elves widened what the roots made.

python3 rootdeep1.py [neverdeep repo dir]

  The Root Gate (north): the way in from the surface, down a hollow under a great tree's roots, daylight behind you.
  The Heartroot (middle): a cavern a quarter mile across with one root as thick as a tower coming down through its
      roof, its flares spreading over the floor like the legs of a spider. Every way on the floor leads back to it.
  The Warren (west): a tangle of round root-hollows joined by burrows, roots hanging in every one.
  The Lantern Bulbs (east): wide caves where glowing bulbs hang from the roots on long strands, teal and blue.
  The Weave (south-west): narrow burrows crossed by roots at every height; you duck under some and climb over others.
  The Seed Vault (south-east): a hall the elves carved to keep seeds, niches all round its walls, still lamp-lit.
  The Sap Spring (south): a pool where amber sap seeps from the roots and glows under the water.
  The Hollow Stair (south): a stair winding down inside a hollow root, the way down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Rootdeep, floor 1: the Rootways", 0.8, 6001)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "lichen", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.16, 0.19, 0.13]
F.d["bounce"] = 0.8
F.d["haze"] = [0.12, 0.2, 0.12, 0.0012]
F.d["rock_tint"] = [0.66, 0.52, 0.38]      # dark earth and root-wood
F.d["stone_tint"] = [0.78, 0.7, 0.56]
F.d["stone_scale"] = 1.0
rng = F.rng
r2 = random.Random(60011)
FL = -60.0
SAP = [1.0, 0.68, 0.28]
MOSS = [0.45, 1.0, 0.55]
BULB = [0.4, 0.9, 1.0]
LAMP = [1.0, 0.78, 0.5]
DAY = [1.0, 0.95, 0.8]
ROOTCOL = [0.55, 0.45, 0.3]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, rng_):
    F.d["glows"].append([x, y, z, *col, inten, rng_])


def root(pts, r0, r1, rough=0.3):
    """A root: a chain of balls along a smooth curve through pts (x, y, z), thick r0 at the start, r1 at the end."""
    def bez(t):
        n = len(pts) - 1
        p = [list(q) for q in pts]
        for k in range(n):
            for i in range(n - k):
                p[i] = [a + (b - a) * t for a, b in zip(p[i], p[i + 1])]
        return p[0]
    t = 0.0
    while t <= 1.0:
        r = r0 + (r1 - r0) * t
        x, y, z = bez(t)
        F.d["rocks"].append([x, y, z, r, rough])
        L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
        t += max(0.004, r * 0.5 / max(L, 1))


def hanging(x, y, z, spread, n, col=ROOTCOL, longest=12):
    F.d["roots"].append([x, y, z, spread, n, *col, longest])


def lichen(x, y, z, reach, n, col=MOSS):
    F.d["lichen"].append([x, y, z, reach, n, *col])


# ---------------- the Root Gate (north) ----------------
RG = (0.0, 660.0)
F.cave(RG[0], RG[1], FL, 34, "the Root Gate", "Root Gate", rough=0.35, height=26)
F.burrow((RG[0] + 10, RG[1] + 160, 4), (RG[0], RG[1] + 26, FL + 1), radius=5.5, rough=0.3, what="the hollow down from the surface", wander=8)
glow(RG[0] + 10, RG[1] + 150, -6, DAY, 2400, 120)
glow(RG[0] + 6, RG[1] + 90, FL + 30, DAY, 1200, 70)
glow(RG[0] + 4, RG[1] + 40, FL + 14, DAY, 900, 60)
for k in range(5):                                  # the great tree's roots coming down through the gate's roof
    a = k / 5 * math.tau + 0.3
    root([(RG[0] + math.cos(a) * 8, RG[1] + 30 + math.sin(a) * 6, FL + 30),
          (RG[0] + math.cos(a) * 18, RG[1] + 10 + math.sin(a) * 14, FL + 18),
          (RG[0] + math.cos(a) * 26, RG[1] + math.sin(a) * 22, FL - 1)], 3.2, 1.6)
hanging(RG[0], RG[1], FL + 24, 22, 14)
for dx in (-12, 12):
    fire(RG[0] + dx, RG[1] - 20, FL)
    fire(RG[0] + dx * 1.6, RG[1] + 6, FL)
glow(RG[0], RG[1] - 10, FL + 16, SAP, 700, 45)
glow(RG[0] - 18, RG[1] - 22, FL + 6, MOSS, 200, 25)
glow(RG[0] + 18, RG[1] - 22, FL + 6, MOSS, 200, 25)

# ---------------- the Heartroot (middle) ----------------
HC = (0.0, 100.0)
HH = 62.0                             # a roof of rock kept over it, under the ground
HZ = FL - 22                          # the Heartroot's floor: the ways slope down into it
F.cave(HC[0], HC[1], HZ, 120, "the Heartroot", "Heartroot", rough=0.3, height=HH)
# the trunk: from above the roof to the floor, gnarled
z = HZ - 2
while z < HZ + HH + 10:
    F.d["rocks"].append([HC[0] + r2.uniform(-1.5, 1.5), HC[1] + r2.uniform(-1.5, 1.5), z, 13 + r2.uniform(-1, 1.5), 0.35])
    z += 6
# flares: eight great roots spreading from the trunk over the floor
for k in range(8):
    a = k / 8 * math.tau + r2.uniform(-0.2, 0.2)
    L = r2.uniform(70, 100)
    bend = r2.uniform(-0.4, 0.4)
    root([(HC[0] + math.cos(a) * 9, HC[1] + math.sin(a) * 9, HZ + 16),
          (HC[0] + math.cos(a + bend * 0.3) * L * 0.35, HC[1] + math.sin(a + bend * 0.3) * L * 0.35, HZ + 6),
          (HC[0] + math.cos(a + bend) * L, HC[1] + math.sin(a + bend) * L, HZ - 1.5)], 6.5, 2.0)
    # a glowing seam of sap along it, and lamps where the elves camp between the flares
    for t in (0.35, 0.6, 0.85):
        glow(HC[0] + math.cos(a + bend * t) * L * t, HC[1] + math.sin(a + bend * t) * L * t, HZ + 5.5 - 4 * t, SAP, 90, 14)
    am = a + math.tau / 16
    fire(HC[0] + math.cos(am) * 55, HC[1] + math.sin(am) * 55, HZ)
# roots across the roof, running out from the trunk to the walls
for k in range(10):
    a = k / 10 * math.tau + 0.2
    root([(HC[0] + math.cos(a) * 10, HC[1] + math.sin(a) * 10, HZ + HH - 6),
          (HC[0] + math.cos(a + 0.2) * 60, HC[1] + math.sin(a + 0.2) * 60, HZ + HH - 14),
          (HC[0] + math.cos(a + 0.35) * 112, HC[1] + math.sin(a + 0.35) * 112, HZ + HH - 30)], 3.6, 2.0)
    hanging(HC[0] + math.cos(a + 0.25) * 70, HC[1] + math.sin(a + 0.25) * 70, HZ + HH - 16, 12, 9, longest=20)
    hanging(HC[0] + math.cos(a + 0.4) * 95, HC[1] + math.sin(a + 0.4) * 95, HZ + HH - 24, 8, 5, MOSS, 14)
for k in range(12):                                 # light high in the cavern so the whole root shows
    a = k / 12 * math.tau
    glow(HC[0] + math.cos(a) * 70, HC[1] + math.sin(a) * 70, HZ + HH - 20, MOSS if k % 2 else SAP, 1200, 80)
glow(HC[0], HC[1], HZ + HH - 6, SAP, 2500, 110)
for k in range(30):
    a, d = r2.uniform(0, math.tau), r2.uniform(25, 108)
    F.d["mushrooms"].append([HC[0] + math.cos(a) * d, HC[1] + math.sin(a) * d, HZ, r2.uniform(0.8, 2.6), r2.uniform(0.8, 2.2), *MOSS])

# ---------------- the Sap Spring (south) ----------------
SS = (60.0, -360.0)
F.cave(SS[0], SS[1], FL - 2, 44, "the Sap Spring", "Sap Spring", rough=0.3, height=30)
F.d["pools"].append({"what": "the Sap Spring's pool", "center": [SS[0], SS[1], FL - 1.4], "size": [42, 34]})
for k in range(9):
    glow(SS[0] + r2.uniform(-16, 16), SS[1] + r2.uniform(-12, 12), FL - 2.4, SAP, 260, 22)
for k in range(6):                                  # roots dipping into the pool, dripping sap
    a = k / 6 * math.tau + 0.4
    root([(SS[0] + math.cos(a) * 30, SS[1] + math.sin(a) * 26, FL + 26),
          (SS[0] + math.cos(a) * 26, SS[1] + math.sin(a) * 22, FL + 10),
          (SS[0] + math.cos(a) * 18, SS[1] + math.sin(a) * 14, FL - 2.5)], 2.8, 1.4)
    glow(SS[0] + math.cos(a) * 25, SS[1] + math.sin(a) * 21, FL + 8, SAP, 60, 8)
hanging(SS[0], SS[1], FL + 24, 26, 14, SAP, 14)
glow(SS[0], SS[1], FL + 20, SAP, 1400, 70)
for k in range(4):
    a = k / 4 * math.tau + 0.8
    fire(SS[0] + math.cos(a) * 34, SS[1] + math.sin(a) * 28, FL - 2)

# ---------------- the Hollow Stair (south) ----------------
HS = (0.0, -620.0)
F.cave(HS[0], HS[1], FL, 26, "the Hollow Stair's root", "Hollow Stair", rough=0.25, height=24)
for k in range(14):                                 # the hollow root: a ring of wood standing round the stair
    a = k / 14 * math.tau
    if abs(math.sin(a) - 1) < 0.15:                 # a gap facing north, the way in
        continue
    root([(HS[0] + math.cos(a) * 13, HS[1] + math.sin(a) * 13, FL + 26),
          (HS[0] + math.cos(a) * 12, HS[1] + math.sin(a) * 12, FL + 10),
          (HS[0] + math.cos(a) * 15, HS[1] + math.sin(a) * 15, FL - 1)], 2.8, 3.4)
F.add("stairs", {"what": "the Hollow Stair, down to floor 2", "from": [HS[0], HS[1] + 4, FL], "to": [HS[0], HS[1] - 60, FL - 36], "width": 5, "height": 7})
F.places.append((HS[0], HS[1] - 60, FL - 36, 6, "the Hollow Stair: the way down to floor 2", "Hollow Stair"))
glow(HS[0], HS[1], FL + 18, SAP, 900, 45)
glow(HS[0], HS[1] - 4, FL + 10, SAP, 200, 20)
fire(HS[0] - 6, HS[1] + 10, FL)
fire(HS[0] + 6, HS[1] + 10, FL)
hanging(HS[0], HS[1], FL + 22, 10, 8, MOSS, 12)

# ---------------- the Seed Vault (south-east) ----------------
SV = (520.0, -460.0)
F.hall(SV[0], SV[1], FL, 70, 48, 14, "the Seed Vault", "Seed Vault")
for i in range(7):                                  # niches all round, a seed jar and a lamp in each
    for side in (-1, 1):
        x = SV[0] - 30 + i * 10
        y = SV[1] + side * 24
        F.add("blocks", {"what": "a seed niche", "min": [x - 3, y - (2.5 if side < 0 else 0) - (0 if side < 0 else -0), FL + 1], "max": [x + 3, y + (2.5 if side > 0 else 0), FL + 6]})
        F.d["rocks"].append([x, y + side * 1.2, FL + 2.6, 1.3, 0.05])
        glow(x, y, FL + 5, LAMP, 30, 8)
for i in range(4):
    for j in (-1, 1):
        F.d["pillars"].append({"at": [SV[0] - 24 + i * 16, SV[1] + j * 11, FL], "radius": 1.6, "height": 14})
for i in range(5):
    fire(SV[0] - 28 + i * 14, SV[1], FL)
glow(SV[0], SV[1], FL + 11, LAMP, 600, 50)
for k in range(4):                                  # roots broke in through the vault's roof
    root([(SV[0] - 20 + k * 14, SV[1] + r2.uniform(-15, 15), FL + 18), (SV[0] - 18 + k * 14, SV[1] + r2.uniform(-12, 12), FL + 8),
          (SV[0] - 15 + k * 14, SV[1] + r2.uniform(-12, 12), FL - 0.5)], 2.0, 1.0)

# ---------------- the Warren (west), the Lantern Bulbs (east), the Weave (south-west) ----------------
WR = cave_maze(F, rng, (-800, -180, -330, 560), FL, 24, 72, 10, 20, "a root-hollow of the Warren", "Warren", rough=0.35, zvar=4, tunnel=3.0)
def arch_roots(x, y, z, r, n, thick):
    """Roots that come out of a hollow's wall high up, arch across it and dive into its floor."""
    for k in range(n):
        a = r2.uniform(0, math.tau)
        b = a + math.pi + r2.uniform(-0.9, 0.9)
        root([(x + math.cos(a) * r * 0.95, y + math.sin(a) * r * 0.95, z + r * 0.9),
              (x + math.cos(a) * r * 0.2, y + math.sin(a) * r * 0.2, z + r * 0.85),
              (x + math.cos(b) * r * 0.55, y + math.sin(b) * r * 0.55, z + r * 0.3),
              (x + math.cos(b) * r * 0.7, y + math.sin(b) * r * 0.7, z - 1)], thick, thick * 0.55)


for x, y, z, r in WR:
    arch_roots(x, y, z, r, r2.randint(2, 4), r2.uniform(1.4, 2.4))
    hanging(x, y, z + r * 1.05, r * 0.6, r2.randint(5, 10), ROOTCOL, r * 0.9)
    if r2.random() < 0.5:
        hanging(x, y, z + r * 1.05, r * 0.4, 3, MOSS, r * 0.7)
    glow(x, y, z + r * 0.8, MOSS, 220, r * 1.8)
    for k in range(3):                              # moss lamps: small glowing tufts low on the walls
        a = r2.uniform(0, math.tau)
        glow(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, z + 1.2, MOSS, 25, 6)
    if r2.random() < 0.35:
        fire(x + r * 0.3, y, z)
LB = cave_maze(F, rng, (330, -150, 800, 560), FL, 14, 95, 16, 28, "a cave of the Lantern Bulbs", "Lantern Bulbs", rough=0.3, zvar=3, tunnel=3.4)
for x, y, z, r in LB:
    top = z + r * 1.1
    for k in range(r2.randint(6, 11)):              # bulbs on long strands from the roof
        a, d = r2.uniform(0, math.tau), r2.uniform(0, r * 0.75)
        bx, by = x + math.cos(a) * d, y + math.sin(a) * d
        bz = z + r2.uniform(3, r * 0.7)
        hanging(bx, by, top - 1, 0.6, 1, BULB, top - bz)
        glow(bx, by, bz, BULB, 120, 18)
    for k in range(4):
        a, d = r2.uniform(0, math.tau), r2.uniform(0, r * 0.7)
        F.d["mushrooms"].append([x + math.cos(a) * d, y + math.sin(a) * d, z, r2.uniform(1.5, 4), r2.uniform(1.2, 3.2), *BULB])
WV = cave_maze(F, rng, (-800, -800, -260, -260), FL, 32, 56, 6, 10, "a knot of the Weave", "Weave", rough=0.3, zvar=2, tunnel=2.6, extra=0.35)
for i, j in maze(random.Random(61), WV, extra=0.5, max_len=90):   # roots crossing the burrows at every height
    a, b = WV[i], WV[j]
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    nx, ny = -(b[1] - a[1]), b[0] - a[0]
    L = math.hypot(nx, ny) or 1
    nx, ny = nx / L * 12, ny / L * 12
    h = r2.choice([0.6, 1.2, 2.6, 3.4])
    root([(mx - nx, my - ny, FL + h + 3), (mx, my, FL + h), (mx + nx, my + ny, FL + h + 3)], 1.0, 1.0, 0.2)
for x, y, z, r in WV:
    arch_roots(x, y, z, r, 2, 1.1)
    hanging(x, y, z + r * 1.05, r * 0.6, 5, ROOTCOL, r * 0.9)
    glow(x, y, z + r * 0.7, MOSS if r2.random() < 0.7 else SAP, 90, r * 2)

# ---------------- the ways between ----------------
def link(a, b, radius=3.4):
    F.burrow(a, b, radius=radius, rough=0.3, wander=8)


link((RG[0], RG[1] - 28, FL), (HC[0] + 10, HC[1] + 112, HZ), 4.0)
link((HC[0] - 112, HC[1] + 10, HZ), nearest(WR, (-330, 150))[:3])
link((HC[0] + 112, HC[1] - 10, HZ), nearest(LB, (330, 100))[:3])
link((HC[0] + 20, HC[1] - 112, HZ), (SS[0], SS[1] + 40, FL - 2), 4.0)
link((SS[0] - 10, SS[1] - 40, FL - 2), (HS[0], HS[1] + 22, FL))
link(nearest(WV, (-260, -300))[:3], (SS[0] - 40, SS[1], FL - 2))
link(nearest(WV, (-500, -260))[:3], nearest(WR, (-500, -180))[:3])
link(nearest(LB, (600, -150))[:3], (SV[0], SV[1] + 24, FL))
F.tunnel((SV[0] - 35, SV[1], FL), (SS[0] + 42, SS[1], FL - 2), radius=3.0, carved=True, wander=4, what="the elves' cut way to the vault")
link((RG[0] - 30, RG[1], FL), nearest(WR, (-330, 560))[:3])
link((RG[0] + 30, RG[1], FL), nearest(LB, (330, 560))[:3])
for p in [(-150, 390), (220, 380), (-200, -170), (260, -200)]:   # side roots off the ways, each with a lamp
    F.cave(p[0], p[1], FL, 14, "a side hollow", "Rootways", rough=0.35, height=12)
    hanging(p[0], p[1], FL + 13, 8, 6)
    glow(p[0], p[1], FL + 8, SAP, 150, 22)
link((-150, 390 - 14, FL), (HC[0] - 60, HC[1] + 100, HZ), 2.8)
link((220, 380 - 14, FL), (HC[0] + 60, HC[1] + 100, HZ), 2.8)
link((-200, -170 + 14, FL), (HC[0] - 70, HC[1] - 90, HZ), 2.8)
link((260, -200 + 14, FL), (HC[0] + 70, HC[1] - 90, HZ), 2.8)

# ---------------- views for pictures ----------------
a0 = 0.6
F.d["views"].update({
    "root-gate": {"eye": [RG[0] + 4, RG[1] + 18, FL + 1.7], "look": [RG[0], RG[1] - 30, FL + 8]},
    "heartroot": {"eye": [HC[0] + 20, HC[1] - 104, HZ + 4], "look": [HC[0], HC[1], HZ + 34]},
    "heartroot-low": {"eye": [HC[0] - 45, HC[1] + 75, HZ + 1.7], "look": [HC[0], HC[1], HZ + 14]},
    "warren": {"eye": [WR[5][0] - WR[5][3] * 0.7, WR[5][1] - WR[5][3] * 0.3, WR[5][2] + 2], "look": [WR[5][0], WR[5][1], WR[5][2] + WR[5][3] * 0.5], "float": True},
    "lantern-bulbs": {"eye": [LB[3][0] - LB[3][3] * 0.6, LB[3][1], LB[3][2] + 2], "look": [LB[3][0], LB[3][1], LB[3][2] + LB[3][3] * 0.4], "float": True},
    "weave": {"eye": [WV[10][0] - WV[10][3] * 0.7, WV[10][1], WV[10][2] + 1.8], "look": [WV[10][0], WV[10][1], WV[10][2] + 3], "float": True},
    "seed-vault": {"eye": [SV[0] - 32, SV[1] - 4, FL + 1.7], "look": [SV[0] + 30, SV[1], FL + 4]},
    "sap-spring": {"eye": [SS[0] + 30, SS[1] + 26, FL + 1.7], "look": [SS[0], SS[1], FL]},
    "hollow-stair": {"eye": [HS[0] - 4, HS[1] + 13, FL + 5], "look": [HS[0] + 2, HS[1] - 6, FL + 2], "float": True},
})
out = f"{REPO}/data/labyrinths/rootdeep-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
