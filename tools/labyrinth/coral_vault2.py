"""Writes the Coral Vault's floor 2, the Drowned Court (data/labyrinths/coral-vault-floor-2.json): about a mile across,
the halls of the sea-kings who ruled the island before the water came, under the sea and lit by what lives in it.

python3 coral_vault2.py [neverdeep repo dir]

  The Stair Foot (south): the Drowned Stair from the Tidegate comes down here.
  The Sunken Court (middle): the sea-kings' great hall, flooded to the waist, a causeway of stepping stones to the
      throne on its island; coral-grown columns, statues of the kings to either side. The floor's landmark.
  The Leviathan's Ribs (west): a long cavern under the arching ribs of a sea beast that died here, its skull at the end.
  The Anemone Fields (east): a low wide cavern carpeted with glowing anemones, every colour of the reef.
  The Whirlpool (north-east): a round cavern where the sea pours in from all round the rim into a churning pool.
  The Tide Market (north-west): a market on stilts over the water, stalls under shell lanterns, rope bridges between.
  The Shell Maze (south-west): carved passages that wind like the inside of a shell, a lamp of pearl at each turn.
  The Abyss Stair (north): a stair down beside a sheer drop into black water, the way down to floor 3.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Coral Vault, floor 2: the Drowned Court", 0.8, 7002)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.12, 0.17, 0.21]
F.d["bounce"] = 0.85
F.d["haze"] = [0.1, 0.2, 0.26, 0.0012]
F.d["rock_tint"] = [0.62, 0.7, 0.74]
F.d["stone_tint"] = [0.84, 0.88, 0.86]
F.d["stone_scale"] = 1.2
r2 = random.Random(70022)
FL = -100.0
SEA = [0.35, 0.8, 1.0]
JELLY = [0.6, 0.85, 1.0]
LAMP = [1.0, 0.8, 0.55]
PEARL = [0.95, 0.92, 1.0]
REEF = [[1.0, 0.45, 0.55], [1.0, 0.65, 0.3], [0.7, 0.45, 1.0], [0.4, 1.0, 0.8], [1.0, 0.9, 0.4], [0.45, 0.7, 1.0]]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def water(what, x, y, z, sx, sy):
    F.d["pools"].append({"what": what, "center": [x, y, z], "size": [sx, sy]})


def arc(pts, r0, r1, rough=0.2):
    """A curved line of rocks (a rib, a root, a tentacle of coral) through a few points."""
    def bez(t):
        p = [list(q) for q in pts]
        for k in range(len(p) - 1):
            for i in range(len(p) - 1 - k):
                p[i] = [a + (b - a) * t for a, b in zip(p[i], p[i + 1])]
        return p[0]
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    t = 0.0
    while t <= 1.0:
        F.d["rocks"].append([*bez(t), r0 + (r1 - r0) * t, rough])
        t += max(0.004, (r0 + (r1 - r0) * t) * 0.45 / max(L, 1))


def coral(x, y, z, h, rr):
    """A branching coral tree: a trunk and a few curling arms, glowing at the tips."""
    arc([(x, y, z), (x + rr.uniform(-1, 1), y + rr.uniform(-1, 1), z + h * 0.6), (x, y, z + h)], 0.9, 0.5, 0.35)
    for k in range(3):
        a = rr.uniform(0, math.tau)
        sx, sy = math.cos(a) * h * 0.4, math.sin(a) * h * 0.4
        arc([(x, y, z + h * 0.4), (x + sx * 0.6, y + sy * 0.6, z + h * 0.55), (x + sx, y + sy, z + h * 0.85)], 0.55, 0.35, 0.35)
    glow(x, y, z + h + 0.5, rr.choice(REEF), 70, 9)


# ---------------- the Stair Foot (south) ----------------
SF = (0.0, -780.0)
F.cave(SF[0], SF[1], FL, 22, "the Stair Foot", "Stair Foot", rough=0.25, height=18)
F.add("stairs", {"what": "the Drowned Stair, down from the Tidegate", "from": [0.0, -824.0, FL + 4], "to": [0.0, -800.0, FL], "width": 5, "height": 7})
F.places.append((0.0, -824.0, FL + 4, 6, "the Drowned Stair: the way up to floor 1", "Stair Foot"))
water("a pool at the foot", SF[0] + 10, SF[1] + 6, FL + 0.3, 12, 10)
fire(SF[0] - 6, SF[1] + 6, FL)
fire(SF[0] + 6, SF[1] - 6, FL)
glow(SF[0], SF[1], FL + 14, JELLY, 500, 40)

# ---------------- the Sunken Court (middle) ----------------
SC = (0.0, -120.0)
CW, CL, CH = 120.0, 300.0, 44.0
F.hall(SC[0], SC[1], FL - 4, CW, CL, CH, "the Sunken Court", "Sunken Court")
water("the Court's flood", SC[0], SC[1], FL - 0.6, CW + 20, CL + 20)
F.places.append((SC[0], SC[1], FL, 150, "the Sunken Court", "Sunken Court"))
y = SC[1] - CL / 2 + 8
while y < SC[1] + CL / 2 - 40:                  # the stepping-stone causeway up the middle
    solid("a stepping stone", SC[0] - 2.2, y - 1.8, FL - 5, SC[0] + 2.2, y + 1.8, FL + 0.2)
    y += 5.0
IZ = SC[1] + CL / 2 - 30                        # the throne island
solid("the throne island", SC[0] - 20, IZ - 16, FL - 5, SC[0] + 20, IZ + 16, FL + 0.6)
solid("the throne's dais", SC[0] - 8, IZ + 2, FL + 0.6, SC[0] + 8, IZ + 12, FL + 2.0)
solid("the throne", SC[0] - 3, IZ + 8, FL + 2.0, SC[0] + 3, IZ + 11, FL + 4.0)
solid("the throne's back", SC[0] - 3, IZ + 10, FL + 4.0, SC[0] + 3, IZ + 11.4, FL + 11.0)
arc([(SC[0] - 3, IZ + 10.7, FL + 11), (SC[0], IZ + 10.7, FL + 14.5), (SC[0] + 3, IZ + 10.7, FL + 11)], 0.8, 0.8, 0.1)
glow(SC[0], IZ - 6, FL + 26, PEARL, 900, 60)
glow(SC[0], IZ - 10, FL + 4, SEA, 300, 25)
for side in (-1, 1):
    for k in range(7):                          # coral-grown columns down both sides
        x, y = SC[0] + side * (CW / 2 - 12), SC[1] - CL / 2 + 24 + k * 40
        F.d["pillars"].append({"at": [x, y, FL - 4], "radius": 2.6, "height": CH - 2})
        rr = random.Random(k * 10 + side)
        for j in range(4):
            a = rr.uniform(0, math.tau)
            coral(x + math.cos(a) * 3.4, y + math.sin(a) * 3.4, FL + rr.uniform(-1, 10), rr.uniform(3, 6), rr)
        glow(x - side * 2, y, FL + CH - 8, JELLY, 700, 40)
    for k in range(4):                          # the kings' statues, each a tall robed figure on a plinth
        x, y = SC[0] + side * 22, SC[1] - CL / 2 + 60 + k * 50
        solid("a king's plinth", x - 3, y - 3, FL - 5, x + 3, y + 3, FL + 1.6)
        solid("a king's robe", x - 1.8, y - 1.4, FL + 1.6, x + 1.8, y + 1.4, FL + 8.5)
        F.d["rocks"].append([x, y, FL + 9.6, 1.25, 0.05])
        solid("a king's crown", x - 0.9, y - 0.9, FL + 10.6, x + 0.9, y + 0.9, FL + 11.4)
        glow(x - side * 4, y, FL + 3, SEA, 220, 16)
for k in range(30):                             # jellyfish drifting under the roof
    glow(SC[0] + r2.uniform(-CW / 2 + 8, CW / 2 - 8), SC[1] + r2.uniform(-CL / 2, CL / 2), FL + r2.uniform(18, 36), r2.choice([JELLY, [0.85, 0.6, 1.0]]), 120, 18)
for k in range(5):                              # light from far above, through shafts in the roof
    y = SC[1] - CL / 2 + 30 + k * 60
    F.d["mist"].append({"what": "light falling through the water", "center": [SC[0] + r2.uniform(-30, 30), y, FL + CH / 2 - 4], "half": [3, 3, CH / 2 - 2], "density": 0.04, "color": [0.6, 0.85, 1.0]})

# ---------------- the Leviathan's Ribs (west) ----------------
LR = (-540.0, -80.0)
LRL = 420.0
for k in range(12):                             # the long cavern under the ribs
    F.cave(LR[0], LR[1] - LRL / 2 + 20 + k * 34, FL, 34, "the Leviathan's Ribs", "Leviathan's Ribs", rough=0.25, height=38)
water("black water along the spine", LR[0], LR[1], FL + 0.3, 30, LRL)
for k in range(13):                             # the ribs: great bone arches over the cavern
    y = LR[1] - LRL / 2 + 26 + k * 30
    arc([(LR[0] - 26, y, FL - 1), (LR[0] - 24, y + 2, FL + 30), (LR[0], y + 4, FL + 38), (LR[0] + 24, y + 2, FL + 30), (LR[0] + 26, y, FL - 1)], 1.8, 1.8, 0.15)
arc([(LR[0], LR[1] - LRL / 2 + 10, FL + 33), (LR[0], LR[1], FL + 36), (LR[0], LR[1] + LRL / 2 - 20, FL + 33)], 2.4, 2.4, 0.15)   # the spine
SK = (LR[0], LR[1] + LRL / 2 + 20)              # the skull at the north end
F.cave(SK[0], SK[1], FL, 30, "the skull's cave", "Leviathan's Ribs", rough=0.25, height=34)
UJ = FL + 16                                    # the upper jaw, an arch you walk under, teeth hanging from it
arc([(SK[0] - 16, SK[1], FL - 1), (SK[0] - 15, SK[1] - 4, UJ), (SK[0], SK[1] - 10, UJ + 4), (SK[0] + 15, SK[1] - 4, UJ), (SK[0] + 16, SK[1], FL - 1)], 2.6, 2.6, 0.1)
for k in range(9):
    t = (k + 1) / 10
    tx = SK[0] - 14 + 28 * t
    F.d["spires"].append({"at": [tx, SK[1] - 6 - 4 * math.sin(math.pi * t), UJ + 1 - 1.5 * abs(t - 0.5)], "height": 5, "radius": 1.0, "down": True})
for side in (-1, 1):                            # the eye sockets above it: rings of bone with a light in each
    ex, ez = SK[0] + side * 9, UJ + 9
    for k in range(16):
        a = k / 16 * math.tau
        F.d["rocks"].append([ex + math.cos(a) * 4.2, SK[1] - 6, ez + math.sin(a) * 4.2, 1.3, 0.1])
arc([(SK[0] - 15, SK[1] - 6, UJ + 4), (SK[0], SK[1] - 8, UJ + 20), (SK[0] + 15, SK[1] - 6, UJ + 4)], 2.2, 2.2, 0.1)   # the brow
glow(SK[0] - 9, SK[1] - 6, UJ + 9, SEA, 400, 14)    # the eye sockets glow
glow(SK[0] + 9, SK[1] - 6, UJ + 9, SEA, 400, 14)
glow(SK[0], SK[1] - 30, FL + 12, JELLY, 900, 50)
for k in range(8):
    glow(LR[0] + r2.choice((-14, 14)), LR[1] - LRL / 2 + 30 + k * 52, FL + 6, SEA, 600, 40)
    glow(LR[0], LR[1] - LRL / 2 + 50 + k * 52, FL + 30, JELLY, 500, 45)
    fire(LR[0] + r2.choice((-20, 20)), LR[1] - LRL / 2 + 20 + k * 52, FL)
F.places.append((LR[0], LR[1], FL, 210, "the Leviathan's Ribs", "Leviathan's Ribs"))

# ---------------- the Anemone Fields (east) ----------------
AF = (520.0, -260.0)
F.cave(AF[0], AF[1], FL, 120, "the Anemone Fields", "Anemone Fields", rough=0.22, height=30)
for k in range(220):                            # anemones carpeting the floor: low glowing caps of every colour
    a, d = r2.uniform(0, math.tau), r2.uniform(4, 100) ** 0.9 * 1.4
    if d > 105:
        continue
    F.d["mushrooms"].append([AF[0] + math.cos(a) * d, AF[1] + math.sin(a) * d, FL, r2.uniform(0.5, 1.6), r2.uniform(0.8, 2.2), *r2.choice(REEF)])
rr = random.Random(7051)
for k in range(24):                             # coral trees standing among them
    a, d = rr.uniform(0, math.tau), rr.uniform(10, 95)
    coral(AF[0] + math.cos(a) * d, AF[1] + math.sin(a) * d, FL, rr.uniform(4, 9), rr)
for k in range(8):
    a = k / 8 * math.tau
    glow(AF[0] + math.cos(a) * 55, AF[1] + math.sin(a) * 55, FL + 22, REEF[k % 6], 700, 55)
F.places.append((AF[0], AF[1], FL, 110, "the Anemone Fields", "Anemone Fields"))

# ---------------- the Whirlpool (north-east) ----------------
WP = (500.0, 420.0)
F.cave(WP[0], WP[1], FL, 80, "the Whirlpool", "Whirlpool", rough=0.2, height=50, level=False)   # no level floor: it would fill the bowl
F.add("rooms", {"what": "the Whirlpool's bowl", "at": [WP[0], WP[1], FL - 26], "radius": 46, "rough": 0.15})
water("the Whirlpool", WP[0], WP[1], FL - 6, 110, 110)
for k in range(8):                              # the sea pouring in from all round the rim
    a = k / 8 * math.tau
    F.add("falls", {"what": "the sea pouring in", "top": [WP[0] + math.cos(a) * 50, WP[1] + math.sin(a) * 50, FL + 40], "bottom": FL - 6, "width": 7})
F.d["mist"].append({"what": "spray over the Whirlpool", "center": [WP[0], WP[1], FL - 2], "half": [40, 40, 4], "density": 0.008, "color": [0.75, 0.9, 1.0]})
for k in range(6):
    a = k / 6 * math.tau + 0.3
    glow(WP[0] + math.cos(a) * 30, WP[1] + math.sin(a) * 30, FL - 4, SEA, 900, 50)
glow(WP[0], WP[1], FL + 40, JELLY, 1500, 90)
for k in range(10):                             # a ledge path round the rim
    a = k / 10 * math.tau
    fire(WP[0] + math.cos(a) * 66, WP[1] + math.sin(a) * 66, FL)
F.places.append((WP[0], WP[1], FL, 75, "the Whirlpool", "Whirlpool"))

# ---------------- the Tide Market (north-west) ----------------
TM = (-420.0, 520.0)
F.cave(TM[0], TM[1], FL - 6, 115, "the Tide Market", "Tide Market", rough=0.22, height=44)
water("the market's water", TM[0], TM[1], FL - 2, 240, 240)
DECKS = []
rm = random.Random(7061)
for x, y in scatter(rm, (TM[0] - 80, TM[1] - 80, TM[0] + 80, TM[1] + 80), 14, 38):
    if math.hypot(x - TM[0], y - TM[1]) > 82:
        continue
    s = rm.uniform(7, 10)
    solid("a market deck on stilts", x - s, y - s, FL - 0.6, x + s, y + s, FL)
    for cx in (-s + 1, s - 1):                  # its stilts
        for cy in (-s + 1, s - 1):
            F.d["pillars"].append({"at": [x + cx, y + cy, FL - 8], "radius": 0.5, "height": 8})
    f = rm.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    F.d["stalls"].append({"at": [x, y, FL], "facing": list(f), "width": 7, "color": rm.choice(REEF)})
    F.d["garlands"].append({"from": [x - s, y - s, FL + 6], "to": [x + s, y + s, FL + 6], "count": 6, "color": rm.choice(REEF)})
    glow(x, y, FL + 4, LAMP, 160, 16)
    DECKS.append((x, y))
for i, j in maze(rm, [(x, y, FL) for x, y in DECKS], extra=0.3, max_len=70):   # rope bridges between the decks
    F.add("bridges", {"what": "a rope bridge", "from": [DECKS[i][0], DECKS[i][1], FL], "to": [DECKS[j][0], DECKS[j][1], FL], "width": 2.0})
solid("the market's landing", TM[0] + 70, TM[1] - 90, FL - 6, TM[0] + 110, TM[1] - 60, FL)
F.add("bridges", {"what": "the landing bridge", "from": [TM[0] + 85, TM[1] - 70, FL], "to": list(min(DECKS, key=lambda d: math.dist(d, (TM[0] + 85, TM[1] - 70)))) + [FL], "width": 2.4})
for k in range(12):
    glow(TM[0] + r2.uniform(-80, 80), TM[1] + r2.uniform(-80, 80), FL + r2.uniform(22, 36), JELLY, 600, 45)
for k in range(6):
    a = k / 6 * math.tau
    glow(TM[0] + math.cos(a) * 50, TM[1] + math.sin(a) * 50, FL + 14, LAMP, 900, 55)
F.places.append((TM[0], TM[1], FL, 110, "the Tide Market", "Tide Market"))

# ---------------- the Shell Maze (south-west) ----------------
SM = carved_grid(F, random.Random(7071), -800, -780, 10, 9, 30, FL, "the Shell Maze", "Shell Maze", width=3.2, height=5.5, room=0.2)
for i, (x, y, z) in enumerate(SM):
    glow(x, y, z + 4.6, PEARL, 45, 12)
    if i % 3 == 0:
        fire(x - 1.2, y - 1.2, z, [0.7, 0.85, 1.0])
        F.d["rocks"].append([x + 1.2, y + 1.2, z + 0.5, 0.5, 0.0])     # a pearl in a niche
    if i % 7 == 2:
        water("a puddle", x, y, z + 0.15, 3, 3)
F.places.append((-665, -660, FL, 140, "the Shell Maze", "Shell Maze"))

# ---------------- the Abyss Stair (north) ----------------
AB = (60.0, 680.0)
F.cave(AB[0], AB[1], FL, 50, "the Abyss's edge", "Abyss Stair", rough=0.25, height=40, level=False)   # no level floor: it would fill the drop
for z in range(6):
    F.add("rooms", {"what": "the Abyss", "at": [AB[0] - 24, AB[1], FL - 14 - z * 14], "radius": 30, "rough": 0.2})
water("black water far below", AB[0] - 24, AB[1], FL - 70, 70, 70)
solid("the Abyss's bottom", AB[0] - 80, AB[1] - 60, FL - 140, AB[0] + 30, AB[1] + 60, FL - 71)
glow(AB[0] - 24, AB[1], FL - 60, [0.2, 0.4, 0.9], 1800, 70)
for k in range(5):                              # things that glow, clinging to the walls all the way down
    a = k * 1.3
    glow(AB[0] - 24 + math.cos(a) * 24, AB[1] + math.sin(a) * 24, FL - 10 - k * 11, [0.3, 0.75, 1.0], 500, 30)
glow(AB[0], AB[1], FL + 30, JELLY, 1400, 70)
F.add("stairs", {"what": "the Abyss Stair, down to floor 3", "from": [AB[0] + 20, AB[1] - 20, FL], "to": [AB[0] + 20, AB[1] + 60, FL - 40], "width": 5, "height": 7})
F.places.append((AB[0] + 20, AB[1] + 60, FL - 40, 6, "the Abyss Stair: the way down to floor 3", "Abyss Stair"))
for k in range(6):
    fire(AB[0] + 26, AB[1] - 20 + k * 14, FL - k * 7)
F.places.append((AB[0], AB[1], FL, 45, "the Abyss Stair", "Abyss Stair"))

# ---------------- the ways between ----------------
def link(a, b, radius=3.4):
    F.burrow(a, b, radius=radius, rough=0.22, wander=8)


link((SF[0], SF[1] + 20, FL), (SC[0], SC[1] - CL / 2 - 2, FL), 4.0)
link((SC[0], SC[1] + CL / 2 + 2, FL), (AB[0] - 10, AB[1] - 48, FL), 4.0)
link((SC[0] - CW / 2 - 2, SC[1] - 40, FL), (LR[0] + 32, LR[1] - 40, FL), 3.6)
link((SC[0] + CW / 2 + 2, SC[1] - 60, FL), (AF[0] - 118, AF[1], FL), 3.6)
link((AF[0], AF[1] + 118, FL), (WP[0], WP[1] - 78, FL), 3.6)
link((WP[0] - 78, WP[1], FL), (AB[0] + 48, AB[1], FL), 3.6)
link((SK[0] + 28, SK[1], FL), (TM[0] + 90, TM[1] - 75, FL), 3.6)
link((TM[0] + 112, TM[1] + 10, FL), (AB[0] - 48, AB[1] + 10, FL), 3.6)
link(nearest(SM, (-500, -540))[:3], (LR[0], LR[1] - LRL / 2 - 10, FL), 3.2)
link(nearest(SM, (-530, -780))[:3], (SF[0] - 20, SF[1], FL), 3.2)
link((AF[0], AF[1] - 118, FL), (SF[0] + 20, SF[1] + 4, FL), 3.4)
SIDE = cave_maze(F, random.Random(7081), (180, -720, 800, -420), FL, 12, 80, 8, 14, "a tide cave", "Tide Caves", rough=0.28, zvar=2, tunnel=3.0)
for x, y, z, r in SIDE:                         # small caves, each with its pool and its glow
    water("a tide pool", x, y, z + 0.3, r * 1.2, r)
    glow(x, y, z + r * 0.7, r2.choice(REEF), 160, r * 1.6)
F.places.append((490, -570, FL, 150, "the Tide Caves", "Tide Caves"))
link(nearest(SIDE, (180, -700))[:3], (SF[0] + 20, SF[1], FL), 3.2)
link(nearest(SIDE, (520, -420))[:3], (AF[0], AF[1] - 118, FL), 3.2)
GR = cave_maze(F, random.Random(7091), (-300, 160, 260, 420), FL, 10, 90, 9, 16, "a grotto", "Grottoes", rough=0.28, zvar=2, tunnel=3.0)
for x, y, z, r in GR:
    rr = random.Random(int(x * 3 + y))
    for k in range(3):
        coral(x + rr.uniform(-r * 0.5, r * 0.5), y + rr.uniform(-r * 0.5, r * 0.5), z, rr.uniform(3, 6), rr)
    glow(x, y, z + r * 0.8, JELLY, 200, r * 1.6)
F.places.append((-20, 290, FL, 140, "the Grottoes", "Grottoes"))
link(nearest(GR, (260, 300))[:3], (SC[0] + 10, SC[1] + CL / 2 + 10, FL), 3.2)
link(nearest(GR, (-300, 300))[:3], (TM[0] + 100, TM[1] - 40, FL), 3.2)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] - 4, SF[1] - 12, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 6]},
    "sunken-court": {"eye": [SC[0] + 10, SC[1] - CL / 2 + 6, FL + 6], "look": [SC[0], IZ, FL + 8], "float": True},
    "throne": {"eye": [SC[0] + 6, IZ - 30, FL + 3], "look": [SC[0], IZ + 10, FL + 7], "float": True},
    "leviathans-ribs": {"eye": [LR[0] + 6, LR[1] - LRL / 2 + 30, FL + 5], "look": [LR[0], LR[1] + 60, FL + 16], "float": True},
    "skull": {"eye": [SK[0] + 4, SK[1] - 40, FL + 3], "look": [SK[0], SK[1], FL + 14], "float": True},
    "anemone-fields": {"eye": [AF[0] - 60, AF[1] - 20, FL + 3], "look": [AF[0] + 20, AF[1] + 10, FL + 1], "float": True},
    "whirlpool": {"eye": [WP[0] - 64, WP[1] - 10, FL + 8], "look": [WP[0], WP[1], FL - 6], "float": True},
    "tide-market": {"eye": [TM[0] + 70, TM[1] - 60, FL + 9], "look": [TM[0], TM[1], FL + 3], "float": True},
    "shell-maze": {"eye": [SM[44][0], SM[44][1], FL + 1.7], "look": [SM[44][0], SM[44][1] - 30, FL + 2]},
    "abyss-stair": {"eye": [AB[0] + 12, AB[1] - 10, FL + 12], "look": [AB[0] - 26, AB[1] + 6, FL - 60], "float": True},
})
out = f"{REPO}/data/labyrinths/coral-vault-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
