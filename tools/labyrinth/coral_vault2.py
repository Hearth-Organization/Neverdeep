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
  The Abyss Stair (north): a stair down beside a sheer drop into black water, the way down to the Dry Court.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Coral Vault, floor 2: the Drowned Court", 0.8, 7002)
F.solid = True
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
        t += max(0.004, (r0 + (r1 - r0) * t) * 0.75 / max(L, 1))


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
F.add("stairs", {"what": "the Abyss Stair, down to the Dry Court", "from": [AB[0] + 20, AB[1] - 20, FL], "to": [AB[0] + 20, AB[1] + 60, FL - 40], "width": 5, "height": 7})
F.places.append((AB[0] + 20, AB[1] + 60, FL - 40, 6, "the Abyss Stair: the way down to the Dry Court", "Abyss Stair"))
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
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"sea": ["Shell", "Current", "Drift", "Song", "Reef"], "elementals": ["Water"], "undead": ["Bone", "Rot", "Hunger"], "spirits": ["Haunt", "Noise"], "reptiles": ["Tide", "Serpent"], "ooze": ["Jelly", "Shadow"], "plants": ["Maw", "Bloom"], "constructs": ["Hoard", "Steel"]}
G.facing_in, G.came_from = 90, "coral-vault-floor-1"
G.campers = [("ferryman", "beastfolk"), ("fishmonger", "human"), ("rope maker", "elf")]
START = G.entry("the Drowned Stair, down from the Tidegate", (0, -848, FL + 24), (0, -801, FL), 5, 7)
G.dig(-3, -801.6, FL, 3, -784, FL + 5, "the Drowned Stair's foot", 0.4)
go = G.bend([(-800, -780, -530, -540, 11, 165)])
FOAM, INK = [0.6, 0.9, 1.0], [0.04, 0.12, 0.2]
# banks and steps out of the Court's flood, so its edges can be left as well as entered
for e in (-1, 1):
    y = SC[1] + e * (CL / 2 - 1); G.fill(-6, y - 3, FL - 5, 6, y + 3, FL + 0.1, "the Court's threshold", built=True)
    G.steps((e * (CW / 2 - 1), SC[1] - 50, FL), (e * (CW / 2 - 9), SC[1] - 50, FL - 4), 7, FL - 5, "steps down into the Court", landing=4)

G.fill(-1.9, SC[1] - CL / 2 - 2, FL - 5, 1.9, IZ - 14, FL - 0.35, "the sill under the stepping stones", built=False)
G.dig(62, 628, FL, 104, 660.3, FL + 8, "the Abyss's lip", 0.7); G.fill(60, 626, FL - 6, 104, 660.5, FL, "the Abyss's lip: its floor"); G.dig(84, 660, FL, 112, 700, FL + 8, "the Abyss's lip", 0.7); G.fill(84.5, 660, FL - 44, 112, 702, FL, "the Abyss's lip: its floor")
for k in range(44):   # the ledge round the Whirlpool, all the way
    a = k / 44 * math.tau; x, y = WP[0] + math.cos(a) * 67, WP[1] + math.sin(a) * 67
    G.dig(x - 6, y - 6, FL, x + 6, y + 6, FL + 7, "the ledge round the Whirlpool", 0.6)
for k in range(44): a = k / 44 * math.tau; x, y = WP[0] + math.cos(a) * 67, WP[1] + math.sin(a) * 67; G.fill(x - 7, y - 7, FL - 5, x + 7, y + 7, FL, "the ledge round the Whirlpool: its floor")

# ---- the Dry Court (under the Abyss Stair): the last room the sea hasn't found
G.district("the Dry Court", "a vaulted hall 560 ft long at the bottom of the sea with not a drop of water in it, dust on every seat", "pearl light", "the Empty Tide", (80, 850, FL - 40, 70, "the Dry Court"), ("sea", "undead"))
DC = (80, 852); DZ = FL - 40
G.vaulted(DC[0], DC[1], DZ, 80, 170, 42, "the Dry Court", along="y", bay=17, lamps=[0.75, 0.9, 1.0], every=1)
for k in range(5):
    for e in (-1, 1):
        for j in range(3): G.fill(DC[0] + e * (13 + j * 3.2) - 1.3, DC[1] - 58 + k * 22 - 7, DZ - 0.5, DC[0] + e * (13 + j * 3.2) + 1.3, DC[1] - 58 + k * 22 + 7, DZ + 0.5 + 0.4 * j, "the Dry Court's benches", built=True)
zt = G.dais(DC[0], DC[1] + 66, DZ, 44, 26, 5, "the high seat's steps")
arc([(DC[0] - 14, DC[1] + 74, zt), (DC[0] - 13, DC[1] + 74, zt + 16), (DC[0], DC[1] + 74, zt + 24), (DC[0] + 13, DC[1] + 74, zt + 16), (DC[0] + 14, DC[1] + 74, zt)], 2.0, 2.0, 0.1)
for k in range(4): G.roof_light(DC[0], DC[1] - 62 + k * 42, DZ + 32, PEARL, 900, 90)
for k in range(9): coral(DC[0] + (-1) ** k * (31 + k % 3), DC[1] - 70 + k * 16, DZ, 6 + k % 3, r2)
G.guardian(DC[0], DC[1] + 30, DZ, 34, "the Last Tide, a Deep Lord: it swore to keep the court dry till the kings came home, and has had to eat the sea to do it", "sea", "before the high seat of the Dry Court")
G.gate(DC[0], DC[1] + 76, zt, "the Drowned Colonnade", "coral-vault-floor-2", facing=90, opened_by=("the sea-kings' conch on its hook in the Sunken Court: blow it, and the colonnade drains", (6, IZ - 10, FL + 0.6)))
G.dig(AB[0] + 17, AB[1] + 58, DZ, AB[0] + 23, DC[1] - 83, DZ + 7, "the Abyss Stair's last door")

# ---- the Three Ships (south-west of the Court)
G.district("the Three Ships", "a cavern 650 ft long with three great ships aground in it, side by side, one on its beam ends, stone where they were wood", "lantern green", "the middle ship", (-280, -420, FL, 60, "the Three Ships"), ("undead", "constructs"))
G.cavern(FL, [(-330, -440, 56, 34), (-270, -410, 66, 42), (-210, -440, 50, 32)], "the Three Ships", rough=0.13, label=False)
def ship(cx, cy, L, W, H, tilt=0.0):   # a hull of stone ribs and planking, open at her broken side, a deck, a mast
    for k in range(int(L / 3.2)):
        t = (k + 0.5) / int(L / 3.2) * 2 - 1; w = W * math.sqrt(max(1 - abs(t) ** 2.6, 0.03)); y = cy + t * L / 2; up = 1.6 * t * t * H * 0.5
        for e in (-1, 1):
            if e == 1 and abs(t) < 0.22: continue
            for j in range(4): G.fill(cx + e * w * (0.55 + 0.15 * j) - 0.9 + tilt * j, y - 1.7, FL - 1 if j == 0 else FL + H * (j - 0.6) / 4, cx + e * w * (0.55 + 0.15 * j) + 0.9 + tilt * j, y + 1.7, FL + H * (j + 1) / 4 + up, "a stone ship's hull", built=True)
    G.put("pillars", {"at": [cx + tilt * 2, cy - L * 0.1, FL], "radius": 0.9, "height": H * 2.6}); G.fill(cx - W * 1.1, cy - L * 0.1 - 0.5, FL + H * 1.9, cx + W * 1.1, cy - L * 0.1 + 0.5, FL + H * 1.9 + 0.9, "a stone yard", built=True)
    G.put("glows", [cx, cy + L * 0.3, FL + 3, 0.5, 1.0, 0.7, 260, 30, 0]); fire(cx + 1, cy + L * 0.32, FL)
ship(-326, -438, 58, 9, 8); ship(-270, -410, 76, 12, 11); ship(-212, -438, 52, 8, 7, 0.9)
for x, y in ((-326, -430), (-270, -400), (-212, -430)): G.roof_light(x, y, FL + 28, [0.5, 0.95, 0.75], 600, 80)
G.lair(-270, -392, FL, 14, "undead", "Bone Knight", "the crew, still at stations", 7)
G.way([(LR[0] + 26, LR[1] - 150, FL), (-460, -270, FL), (-410, -340, FL), (-372, -400, FL)], "the way from the Ribs to the Three Ships", r=2.8)
G.way([(-250, -474, FL), (-190, -560, FL), (-100, -680, FL), (SF[0] - 14, SF[1] + 12, FL)], "the wreckers' way, from the Stair Foot to the Three Ships", r=2.6)
G.way([(-168, -420, FL), (-120, -360, FL), (-90, -280, FL), (-72, -190, FL), (-57, -171, FL)], "the way from the Three Ships to the Sunken Court", r=2.4)
G.nook([(-326, -492, FL), (-340, -520, FL), (-380, -530, FL - 3), (-404, -512, FL - 3)], "the fleet's pay-chest, and the oyster that grew round it", PEARL)

# ---- the Lightless Reef (north-east of the Court): where the glow stopped
G.district("the Lightless Reef", "a dead black reef in a cavern 520 ft long; the coral here went out all at once, and the pools are still", "truly dark", "the Pearl That Isn't", (380, 110, FL, 50, "the Lightless Reef"), ("sea", "ooze"))
G.cavern(FL, [(330, 90, 46, 22), (390, 120, 54, 26), (440, 80, 38, 18)], "the Lightless Reef", rough=0.18)
for k in range(24): a = k * 2.4; q = 10 + 36 * ((k * 7) % 11) / 11; x, y = 380 + 1.3 * q * math.cos(a), 104 + 0.8 * q * math.sin(a); G.put("spires", {"at": [x, y, FL - 0.3], "height": 3 + (k % 5) * 1.6, "radius": 0.9})
G.lake(360, 96, 386, 122, FL, "the still pool", INK, deep=1.6)
G.put("glows", [440, 72, FL + 2.4, 0.95, 0.9, 1.0, 70, 20, 0]); G.put("rocks", [440, 72, FL + 1, 1.3, 0.0])
G.lair(428, 86, FL, 22, "sea", "Kraken Spawn", "the pearl is a lure", 6)
G.vista((300, 78, FL + 1.7), (440, 72, FL + 2), "a pearl the size of a head, shining all by itself")
G.way([(CW / 2 - 3, -40, FL), (110, -20, FL), (180, 20, FL), (250, 60, FL), (294, 82, FL)], "the way from the Sunken Court to the Lightless Reef", r=2.6)
G.way([(424, 158, FL), (450, 220, FL), (470, 290, FL), (478, 346, FL)], "the way from the Whirlpool to the Lightless Reef", r=2.6)
G.dist = "the Whirlpool"; G.cavern(FL + 1, [(640, 470, 20, 10)], "the Divers' Shelf", label=False); G.way([(570, 436, FL), (600, 452, FL), (624, 464, FL + 1)], "the way up to the Divers' Shelf", r=2.1)
G.camp(640, 470, FL + 1, "the Divers' Shelf, a safe camp", seats=4)
G.shortcut([(AF[0] + 60, AF[1] + 96, FL), (640, -60, FL), (680, 120, FL), (680, 320, FL), (650, 456, FL + 1)], "the divers' rope-walk", "a net gate, tied on the Divers' Shelf's side", r=2.0)

G.d["unreached"] += [{"box": [LR[0] - 50, LR[1] - 250, LR[0] + 50, LR[1] + 280], "above": FL + 8, "why": "the tops of the Leviathan's ribs and skull"}, {"box": [WP[0] - 100, WP[1] - 100, WP[0] + 100, WP[1] + 100], "above": FL + 6, "why": "shelves over the Whirlpool's ledge"},
{"box": [WP[0] - 60, WP[1] - 60, WP[0] + 60, WP[1] + 60], "below": FL - 1.2, "why": "the Whirlpool: it doesn't give anyone back"},
                     {"box": [AB[0] - 62, AB[1] - 44, AB[0] + 12, AB[1] + 44], "below": FL - 1.5, "why": "the Abyss: a deadly drop"},
                     {"box": [-CW / 2, SC[1] - CL / 2, CW / 2, SC[1] + CL / 2], "above": FL + 1.2, "why": "the kings and their columns"},
                     {"box": [-350, -480, -190, -365], "above": FL + 1, "why": "the ships' sides and yards"}]
# ---- who lives where
G.district("the Stair Foot", "a cave with a pool at the stair's foot", "firelit, blue", "the pool", None, ())
G.district("the Sunken Court", "the sea-kings' hall, flooded to the waist, a line of stones to the throne", "sea-lit", "the throne", None, ("sea", "spirits"))
G.lair(0, IZ - 4, FL + 0.6, 12, "sea", "Siren", "she's been practising being queen")
G.district("the Leviathan's Ribs", "a cavern 1,380 ft long under a sea beast's ribs", "sea-lit", "the Skull", None, ("undead", "sea"))
G.lair(SK[0], SK[1] + 8, FL, 14, "undead", "Bone Raptor", "picking at what's left")
G.district("the Anemone Fields", "a low wide cavern carpeted in glowing anemones", "every colour", "the tallest coral", None, ("plants", "sea"))
G.lair(AF[0] + 30, AF[1] - 30, FL, 28, "sea", "Box Jelly", "most of it is anemones")
G.district("the Whirlpool", "a round cavern where the sea pours in from the rim", "blue, loud", "the Whirlpool", None, ("elementals", "sea"))
G.lair(WP[0] - 60, WP[1] + 34, FL, 8, "elementals", "Steam Spirit", "spray that has made up its mind")
G.district("the Tide Market", "a market on stilts, rope bridges between the decks", "lantern-lit", "the middle deck", None, ("sea",))
G.folk(TM[0] + 88, TM[1] - 76, FL, [("fishmonger", "beastfolk"), ("trader", "elf")])
G.district("the Shell Maze", "passages that wind like the inside of a shell, a pearl lamp at each turn", "pearl", "the pearls", None, ("sea", "ooze"))
G.lair(*go(SM[44]), 5, "sea", "Iron Crab", "it doesn't fit its shell, so it took yours")
G.district("the Tide Caves", "small caves, a pool and a glow in each", "dim, coloured", "the pools", None, ("sea",))
G.lair(*SIDE[5][:3], 9, "sea", "Thunder Eel", "every pool here is one pool")
G.district("the Grottoes", "coral grottoes", "dim, coloured", "the coral", None, ("sea", "plants"))
G.lair(*GR[4][:3], 10, "sea", "Reef Shark", "in knee-deep water, and doesn't care")
G.district("the Abyss Stair", "a stair beside a sheer drop into black water", "deep blue", "the Abyss", None, ("sea",))
G.rename({"Stair Foot": "the Stair Foot", "Sunken Court": "the Sunken Court", "Leviathan's Ribs": "the Leviathan's Ribs", "Anemone Fields": "the Anemone Fields", "Whirlpool": "the Whirlpool", "Tide Market": "the Tide Market", "Shell Maze": "the Shell Maze", "Tide Caves": "the Tide Caves", "Grottoes": "the Grottoes", "Abyss Stair": "the Abyss Stair"})
G.view("dry-court", (DC[0] + 3, DC[1] - 78, DZ + 1.7), (DC[0], DC[1] + 66, DZ + 12))
G.view("three-ships", (-236, -470, FL + 1.7), (-276, -412, FL + 9))
G.view("lightless-reef", (312, 84, FL + 1.7), (440, 74, FL + 2), "torch")
G.finish("coral-vault-floor-2", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
