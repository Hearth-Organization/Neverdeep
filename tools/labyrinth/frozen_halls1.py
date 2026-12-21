"""Writes the Frozen Halls' floor 1, the Rime Gate (data/labyrinths/frozen-halls-floor-1.json): about a mile across, the
top floor of ice caverns under the far north, where the glacier's meltwater carved halls and then froze in them.

python3 frozen_halls1.py [neverdeep repo dir]

  The Rime Gate (north): the way in down a crevasse in the glacier, blue daylight behind you.
  The Frozen Falls (middle): a cavern a quarter mile across where a waterfall froze as it fell, a curtain of ice from
      roof to floor with a way behind it. The floor's landmark: from anywhere in the cavern you can see it.
  The Icicle Forest (west): a cavern whose roof bristles with icicles longer than a house, some reaching the floor.
  The Half-Frozen Lake (east): black water, frozen into plates at its edges, a path of ice floes across it.
  The Sleepers (north-east): great woolly beasts frozen in the walls, tusks and all, standing where the cold caught them.
  The Wind Tunnels (south-west): long tunnels where the wind never stops and the snow blows sideways.
  The Hearth Hall (south): a refuge hall cut by the people of the north, its great fire always kept lit.
  The Crystal Vaults (south-east): a maze of cut rooms where ice has grown into crystal.
  The Glacier Stair (south): behind the Hearth Hall, the way down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Frozen Halls, floor 1: the Rime Gate", 0.8, 8001)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.15, 0.18, 0.24]
F.d["bounce"] = 1.0
F.d["haze"] = [0.5, 0.6, 0.75, 0.0010]
F.d["rock_tint"] = [0.78, 0.88, 1.0]       # ice and frosted stone
F.d["stone_tint"] = [0.86, 0.9, 0.96]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(80011)
FL = -70.0
ICE = [0.55, 0.85, 1.0]
DEEP = [0.35, 0.6, 1.0]
LAMP = [1.0, 0.7, 0.4]
DAY = [0.85, 0.95, 1.0]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def icicle(x, y, top, length, radius):
    F.d["spires"].append({"at": [x, y, top], "height": length, "radius": radius, "down": True})


def ice(x, y, z, size, col=ICE, down=False):
    F.d["crystals"].append({"at": [x, y, z], "count": r2.randint(5, 9), "size": size, "color": col, "down": down})


def chain(pts, r0, r1, rough=0.05):
    """A smooth curve of balls through pts (x, y, z), r0 thick at the start, r1 at the end."""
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
        t += max(0.004, r * 0.45 / max(L, 1))


# ---------------- the Rime Gate (north) ----------------
RG = (0.0, 680.0)
F.cave(RG[0], RG[1], FL, 34, "the Rime Gate", "Rime Gate", rough=0.2, height=26)
F.burrow((RG[0] + 14, RG[1] + 180, 2), (RG[0], RG[1] + 28, FL + 1), radius=6, rough=0.15, what="the crevasse down from the glacier", wander=6)
glow(RG[0] + 14, RG[1] + 170, -6, DAY, 2600, 120)
glow(RG[0] + 6, RG[1] + 80, FL + 34, DAY, 1400, 80)
glow(RG[0], RG[1], FL + 16, ICE, 700, 45)
for k in range(14):
    a, d = r2.uniform(0, math.tau), r2.uniform(4, 28)
    icicle(RG[0] + math.cos(a) * d, RG[1] + math.sin(a) * d, FL + 26, r2.uniform(3, 9), r2.uniform(0.5, 1.2))
for dx in (-10, 10):
    fire(RG[0] + dx, RG[1] - 22, FL)

# ---------------- the Frozen Falls (middle) ----------------
FF = (0.0, 140.0)
FH = 70.0
FZ = FL - 18                                   # the cavern's floor: the ways slope down into it
F.cave(FF[0], FF[1], FZ, 125, "the Frozen Falls", "Frozen Falls", rough=0.2, height=FH)
# the frozen fall: a curtain of ice from the roof to a frozen pool, bulging where the water piled as it froze
for i in range(-6, 7):
    x = FF[0] + i * 4.2
    sway = 3 * math.sin(i * 0.7)
    chain([(x, FF[1] - 40 + sway, FZ + FH - 4), (x + r2.uniform(-2, 2), FF[1] - 44 + sway, FZ + FH * 0.5),
           (x + r2.uniform(-2, 2), FF[1] - 52 + sway, FZ + 6), (x, FF[1] - 60 + sway, FZ - 1)], 3.4, 4.8 + abs(i) * 0.2)
for i in range(-7, 8):                          # icicle fringe at its lip
    icicle(FF[0] + i * 4.0, FF[1] - 36, FZ + FH - 6, r2.uniform(6, 16), r2.uniform(0.8, 1.6))
F.d["pools"].append({"what": "the frozen pool at the foot of the falls", "center": [FF[0], FF[1] - 68, FZ + 0.2], "size": [70, 18]})
for k in range(12):                             # its frozen plates
    solid("ice plates on the pool", FF[0] - 32 + k * 5.6, FF[1] - 74 + r2.uniform(-3, 3), FZ - 1, FF[0] - 28 + k * 5.6, FF[1] - 66 + r2.uniform(-3, 3), FZ + 0.4)
for k in range(10):                             # the light caught inside the ice
    glow(FF[0] - 24 + k * 5.3, FF[1] - 48, FZ + 4 + (k % 3) * 14, ICE, 300, 28)
glow(FF[0], FF[1] - 30, FZ + 10, DEEP, 900, 50)   # behind the curtain: the way through glows blue
for k in range(12):
    a = k / 12 * math.tau
    glow(FF[0] + math.cos(a) * 85, FF[1] + math.sin(a) * 85, FZ + FH - 16, ICE if k % 2 else DAY, 1300, 85)
glow(FF[0], FF[1], FZ + FH - 8, ICE, 2400, 110)
for k in range(60):                             # icicles over the whole roof
    a, d = r2.uniform(0, math.tau), r2.uniform(10, 105)
    icicle(FF[0] + math.cos(a) * d, FF[1] + math.sin(a) * d, FZ + FH - 2 - d * 0.2, r2.uniform(4, 14), r2.uniform(0.6, 1.6))
for k in range(24):                             # ice boulders and crystal along the floor
    a, d = r2.uniform(0, math.tau), r2.uniform(30, 110)
    if r2.random() < 0.5:
        F.d["rocks"].append([FF[0] + math.cos(a) * d, FF[1] + math.sin(a) * d, FZ, r2.uniform(2, 5), 0.15])
    else:
        ice(FF[0] + math.cos(a) * d, FF[1] + math.sin(a) * d, FZ, r2.uniform(1.2, 2.6))
for k in range(8):
    a = k / 8 * math.tau + 0.2
    fire(FF[0] + math.cos(a) * 60, FF[1] + 20 + math.sin(a) * 50, FZ)

# ---------------- the Icicle Forest (west) ----------------
IF = (-520.0, 200.0)
F.cave(IF[0], IF[1], FL, 90, "the Icicle Forest", "Icicle Forest", rough=0.2, height=42)
for k in range(140):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 84)
    top = FL + 44 - d * 0.18
    L = r2.uniform(6, 22) if r2.random() < 0.85 else top - FL + 1          # some reach the floor: ice pillars
    icicle(IF[0] + math.cos(a) * d, IF[1] + math.sin(a) * d, top, L, r2.uniform(0.7, 2.2) if L < 30 else r2.uniform(1.6, 2.8))
for k in range(30):
    a, d = r2.uniform(0, math.tau), r2.uniform(5, 80)
    F.d["spires"].append({"at": [IF[0] + math.cos(a) * d, IF[1] + math.sin(a) * d, FL], "height": r2.uniform(2, 7), "radius": r2.uniform(0.6, 1.4)})
for k in range(9):
    a = k / 9 * math.tau
    glow(IF[0] + math.cos(a) * 50, IF[1] + math.sin(a) * 50, FL + 28, ICE, 900, 65)
glow(IF[0], IF[1], FL + 34, DAY, 1600, 90)
for k in range(5):
    fire(IF[0] + r2.uniform(-60, 60), IF[1] + r2.uniform(-60, 60), FL)

# ---------------- the Half-Frozen Lake (east) ----------------
HL = (520.0, 160.0)
F.cave(HL[0], HL[1], FL - 2, 95, "the Half-Frozen Lake", "Half-Frozen Lake", rough=0.2, height=36)
F.d["pools"].append({"what": "the lake's black water", "center": [HL[0], HL[1], FL - 1.0], "size": [150, 140]})
for k in range(90):                             # ice plates frozen round its edges
    a, d = r2.uniform(0, math.tau), r2.uniform(50, 80)
    x, y, s = HL[0] + math.cos(a) * d, HL[1] + math.sin(a) * d, r2.uniform(3, 7)
    solid("an ice plate", x - s, y - s * 0.7, FL - 3, x + s, y + s * 0.7, FL - 0.6)
for k in range(16):                             # a path of floes across, west to east
    x = HL[0] - 52 + k * 7
    y = HL[1] + 6 * math.sin(k * 0.6)
    solid("an ice floe", x - 2.6, y - 2.2, FL - 3, x + 2.6, y + 2.2, FL - 0.6)
for k in range(10):
    glow(HL[0] + r2.uniform(-45, 45), HL[1] + r2.uniform(-45, 45), FL - 2.2, DEEP, 200, 24)       # light under the ice
for k in range(6):
    a = k / 6 * math.tau
    glow(HL[0] + math.cos(a) * 60, HL[1] + math.sin(a) * 60, FL + 22, ICE, 900, 60)
for k in range(30):
    a, d = r2.uniform(0, math.tau), r2.uniform(20, 88)
    icicle(HL[0] + math.cos(a) * d, HL[1] + math.sin(a) * d, FL + 34, r2.uniform(4, 12), r2.uniform(0.6, 1.4))
fire(HL[0] - 62, HL[1], FL)
fire(HL[0] + 62, HL[1], FL)

# ---------------- the Sleepers (north-east) ----------------
SL = (430.0, 560.0)
F.cave(SL[0], SL[1], FL, 80, "the Sleepers", "Sleepers", rough=0.2, height=40)


def sleeper(x, y, face, S=1.7):
    """A great woolly beast frozen standing: a humped body, four thick legs, a domed head, a trunk and two long
    curling tusks. S scales it: at 1.7 it stands about 30 ft at the hump."""
    fx, fy = math.cos(face), math.sin(face)
    sx, sy = -fy, fx
    for t, r, h in ((-0.6, 3.2, 5.6), (0.0, 3.8, 6.4), (0.6, 3.4, 6.2)):
        F.d["rocks"].append([x + fx * t * 6 * S, y + fy * t * 6 * S, FL + h * S, r * S, 0.08])
    for a in (-1, 1):
        for b in (-1, 1):
            lx, ly = x + fx * a * 3.4 * S + sx * b * 2.0 * S, y + fy * a * 3.4 * S + sy * b * 2.0 * S
            chain([(lx, ly, FL + 0.6 * S), (lx, ly, FL + 5.6 * S)], 1.25 * S, 1.45 * S, 0.06)
    hx, hy = x + fx * 7.4 * S, y + fy * 7.4 * S
    F.d["rocks"].append([hx, hy, FL + 7.0 * S, 2.4 * S, 0.08])
    chain([(hx + fx * 1.2 * S, hy + fy * 1.2 * S, FL + 5.0 * S), (hx + fx * 2.0 * S, hy + fy * 2.0 * S, FL + 2.4 * S),
           (hx + fx * 3.0 * S, hy + fy * 3.0 * S, FL + 0.8 * S)], 0.9 * S, 0.5 * S, 0.0)        # the trunk
    for b in (-1, 1):
        chain([(hx + sx * b * 1.3 * S + fx * S, hy + sy * b * 1.3 * S + fy * S, FL + 5.0 * S),
               (hx + sx * b * 2.2 * S + fx * 3.5 * S, hy + sy * b * 2.2 * S + fy * 3.5 * S, FL + 2.4 * S),
               (hx + sx * b * 2.6 * S + fx * 6.0 * S, hy + sy * b * 2.6 * S + fy * 6.0 * S, FL + 4.6 * S),
               (hx + sx * b * 1.2 * S + fx * 5.6 * S, hy + sy * b * 1.2 * S + fy * 5.6 * S, FL + 6.6 * S)], 0.6 * S, 0.3 * S, 0.0)
    for k in range(5):                          # the ice still round its feet
        ice(x + r2.uniform(-8, 8), y + r2.uniform(-8, 8), FL, r2.uniform(1.4, 2.6))


SLP = []
for k in range(7):
    a = k / 7 * math.tau + 0.4
    d = 46 + r2.uniform(-3, 4)
    SLP.append((SL[0] + math.cos(a) * d, SL[1] + math.sin(a) * d, a))
    sleeper(SL[0] + math.cos(a) * d, SL[1] + math.sin(a) * d, a + math.pi + r2.uniform(-0.5, 0.5))
for k in range(8):
    a = k / 8 * math.tau
    glow(SL[0] + math.cos(a) * 32, SL[1] + math.sin(a) * 32, FL + 22, ICE, 600, 45)
glow(SL[0], SL[1], FL + 26, DAY, 1200, 70)
fire(SL[0], SL[1], FL)

# ---------------- the Wind Tunnels (south-west) ----------------
WT = cave_maze(F, random.Random(8031), (-800, -780, -300, -260), FL, 18, 80, 9, 15, "a wind-scoured hollow", "Wind Tunnels", rough=0.2, zvar=3, tunnel=4.0, extra=0.3)
for x, y, z, r in WT:
    F.d["mist"].append({"what": "blowing snow", "center": [x, y, z + r * 0.5], "half": [r * 0.8, r * 0.8, r * 0.5], "density": 0.015, "color": [0.9, 0.95, 1.0]})
    a = r2.uniform(0, math.tau)
    F.d["rocks"].append([x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, z - 2.4, r * 0.4, 0.1])      # a drift
    glow(x, y, z + r * 0.8, ICE, 220, r * 1.8)
    for k in range(4):
        a = r2.uniform(0, math.tau)
        icicle(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, z + r * 1.1, r2.uniform(2, 5), 0.5)
    if r2.random() < 0.3:
        fire(x + r * 0.3, y, z)

# ---------------- the Hearth Hall (south) and the Glacier Stair ----------------
HH = (0.0, -480.0)
F.hall(HH[0], HH[1], FL, 80, 56, 18, "the Hearth Hall", "Hearth Hall")
F.add("rooms", {"what": "the great hearth's chimney", "at": [HH[0], HH[1], FL + 22], "radius": 9, "rough": 0.05})
solid("the great hearth's ring", HH[0] - 6, HH[1] - 6, FL - 1, HH[0] + 6, HH[1] + 6, FL + 0.8)
F.d["braziers"].append([HH[0], HH[1], FL + 0.8, 1.0, 0.6, 0.3])
glow(HH[0], HH[1], FL + 3, LAMP, 1800, 60)
for i in range(4):                              # long tables
    for side in (-1, 1):
        x = HH[0] - 28 + i * 18
        solid("a long table", x - 6, HH[1] + side * 15 - 1.2, FL - 1, x + 6, HH[1] + side * 15 + 1.2, FL + 1.0)
        solid("a bench", x - 6, HH[1] + side * 15 - 2.8, FL - 1, x + 6, HH[1] + side * 15 - 2.2, FL + 0.5)
        solid("a bench", x - 6, HH[1] + side * 15 + 2.2, FL - 1, x + 6, HH[1] + side * 15 + 2.8, FL + 0.5)
        fire(x, HH[1] + side * 15, FL + 1.0)
for i in range(5):
    for side in (-1, 1):
        F.d["pillars"].append({"at": [HH[0] - 32 + i * 16, HH[1] + side * 24, FL], "radius": 1.6, "height": 18})
for side in (-1, 1):
    for k in range(4):
        fire(HH[0] + side * 38, HH[1] - 18 + k * 12, FL)
F.places.append((HH[0], HH[1], FL, 40, "the Hearth Hall", "Hearth Hall"))
F.add("stairs", {"what": "the Glacier Stair, down to floor 2", "from": [HH[0], HH[1] - 30, FL], "to": [HH[0], HH[1] - 100, FL - 40], "width": 6, "height": 7})
F.places.append((HH[0], HH[1] - 100, FL - 40, 6, "the Glacier Stair: the way down to floor 2", "Hearth Hall"))
glow(HH[0], HH[1] - 34, FL + 5, ICE, 300, 25)

# ---------------- the Crystal Vaults (south-east) ----------------
CV = carved_grid(F, random.Random(8041), 330, -780, 9, 9, 30, FL, "a crystal vault", "Crystal Vaults", width=3.6, height=7.0, room=0.55)
CVR = None
for x, y, z in CV:
    if r2.random() < 0.55:
        if CVR is None and 380 < x < 520 and -720 < y < -600:
            CVR = (x, y)
        ice(x + r2.uniform(-2, 2), y + r2.uniform(-2, 2), z, r2.uniform(1.4, 3.2), r2.choice([ICE, DEEP, [0.75, 0.65, 1.0]]))
        ice(x + r2.uniform(-2, 2), y + r2.uniform(-2, 2), z + 7, r2.uniform(1.0, 2.0), ICE, down=True)
    glow(x, y, z + 5, ICE, 60, 14)
    if r2.random() < 0.2:
        fire(x + 2, y - 2, z)
F.places.append((450, -660, FL, 130, "the Crystal Vaults", "Crystal Vaults"))

# ---------------- the ways between ----------------
def link(a, b, radius=3.6):
    F.burrow(a, b, radius=radius, rough=0.2, wander=8)


link((RG[0], RG[1] - 30, FL), (FF[0] + 10, FF[1] + 118, FZ), 4.5)
link((FF[0] - 118, FF[1] + 10, FZ), (IF[0] + 88, IF[1] - 20, FL), 4.0)
link((FF[0] + 118, FF[1], FZ), (HL[0] - 92, HL[1], FL - 2), 4.0)
link((FF[0], FF[1] - 74, FZ), (HH[0], HH[1] + 28, FL), 4.5)          # behind the frozen fall and south
link((RG[0] + 30, RG[1], FL), (SL[0] - 66, SL[1] + 20, FL), 4.0)
link((SL[0] + 20, SL[1] - 66, FL), (HL[0] + 20, HL[1] + 92, FL - 2), 3.6)
link((RG[0] - 30, RG[1], FL), (IF[0] + 40, IF[1] + 80, FL), 3.6)
link((IF[0] - 10, IF[1] - 88, FL), nearest(WT, (-560, -260))[:3], 3.6)
link(nearest(WT, (-300, -500))[:3], (HH[0] - 40, HH[1], FL), 3.6)
F.corridor((HH[0] + 40, HH[1], FL), (330, HH[1], FL), 6.0, 10.0, "the Frost Road")
link((330, HH[1], FL), nearest(CV, (330, -540)), 3.2)
link(nearest(CV, (570, -540)), (HL[0] + 30, HL[1] - 92, FL - 2), 3.6)
for p in [(-240, 480), (240, 420), (-260, -180), (280, -200)]:   # side caves off the ways, each with its own light
    F.cave(p[0], p[1], FL, 15, "an ice cave", "Rime Gate", rough=0.2, height=14)
    glow(p[0], p[1], FL + 9, ICE, 220, 24)
    for k in range(6):
        a = r2.uniform(0, math.tau)
        icicle(p[0] + math.cos(a) * 7, p[1] + math.sin(a) * 7, FL + 14, r2.uniform(2, 6), 0.6)
    ice(p[0], p[1], FL, 1.8)
link((-240, 480 - 15, FL), (FF[0] - 60, FF[1] + 100, FZ), 3.0)
link((240, 420 - 15, FL), (FF[0] + 60, FF[1] + 100, FZ), 3.0)
link((-260, -180 + 15, FL), (FF[0] - 70, FF[1] - 95, FZ), 3.0)
link((280, -200 + 15, FL), (FF[0] + 70, FF[1] - 95, FZ), 3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "rime-gate": {"eye": [RG[0] + 6, RG[1] - 4, FL + 2], "look": [RG[0] + 10, RG[1] + 60, FL + 20], "float": True},
    "frozen-falls": {"eye": [FF[0] + 20, FF[1] + 60, FZ + 3], "look": [FF[0], FF[1] - 45, FZ + 26], "float": True},
    "icicle-forest": {"eye": [IF[0] + 70, IF[1] - 10, FL + 3], "look": [IF[0], IF[1], FL + 16], "float": True},
    "half-frozen-lake": {"eye": [HL[0] - 66, HL[1], FL + 2], "look": [HL[0] + 20, HL[1], FL + 4], "float": True},
    "sleepers": {"eye": [SL[0] + math.cos(SLP[0][2] + 0.45) * 22, SL[1] + math.sin(SLP[0][2] + 0.45) * 22, FL + 3], "look": [SLP[0][0], SLP[0][1], FL + 8], "float": True},
    "wind-tunnels": {"eye": [WT[4][0] - WT[4][3] * 0.75, WT[4][1] + WT[4][3] * 0.2, WT[4][2] + 3.5], "look": [WT[4][0] + WT[4][3], WT[4][1], WT[4][2] + 3], "float": True},
    "hearth-hall": {"eye": [HH[0] - 34, HH[1] + 20, FL + 2], "look": [HH[0], HH[1], FL + 3]},
    "crystal-vaults": {"eye": [CVR[0] - 4, CVR[1] - 4, FL + 2.5], "look": [CVR[0] + 2, CVR[1] + 2, FL + 2], "float": True},
})
out = f"{REPO}/data/labyrinths/frozen-halls-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
