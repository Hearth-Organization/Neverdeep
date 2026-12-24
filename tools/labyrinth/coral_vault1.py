"""Writes the Coral Vault's floor 1, the Tidegate (data/labyrinths/coral-vault-floor-1.json): about a mile across, the
top floor of drowned halls under the island continent. The sea came in long ago; coral grew over everything it found.

python3 coral_vault1.py [neverdeep repo dir]

  The Tidegate (north): the way in from a sea cave on the shore, under a stone arch, the tide washing in round your feet.
  The Flooded Nave (middle): a hall a quarter mile long under water to the knee, one dry causeway down its middle,
      coral climbing its columns and glowing jellyfish drifting under its roof. The floor's landmark.
  The Coral Garden (west): a sea cavern grown full of coral, pink and orange and violet, taller than a house.
  The Blowholes (east): caves where the sea bursts up through holes in the floor and pours back down from the roof.
  The Pearl Chambers (south-east): a maze of small domed rooms, a giant pearl glowing in some of them.
  The Wreck Hall (south-west): a cavern where a ship of stone lies stranded in black water, a hole stove in its
      side, its mast still standing.
  The Kelp Halls (east): flooded caves hung with curtains of long glowing sea-threads, a path of stones through them.
  The Tide Pools (south): a tangle of low caves, each holding its own pool.
  The Drowned Stair (south): a stair down into the dark, the way down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Coral Vault, floor 1: the Tidegate", 0.8, 7001)
F.solid = True   # full size: no hollows left in the rock under the caves
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.11, 0.16, 0.19]
F.d["bounce"] = 0.85
F.d["haze"] = [0.1, 0.2, 0.24, 0.0012]
F.d["rock_tint"] = [0.66, 0.72, 0.74]      # sea-worn grey stone
F.d["stone_tint"] = [0.82, 0.86, 0.84]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(70011)
FL = -60.0
SEA = [0.35, 0.8, 1.0]
JELLY = [0.6, 0.85, 1.0]
LAMP = [1.0, 0.8, 0.55]
DAY = [0.9, 0.97, 1.0]
CORALS = [[1.0, 0.45, 0.55], [1.0, 0.62, 0.32], [0.72, 0.45, 1.0], [0.4, 1.0, 0.8]]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def jelly(x, y, z):
    """A glowing jellyfish drifting under a roof: a soft light with trailing threads."""
    glow(x, y, z, JELLY, 70, 12)
    F.d["roots"].append([x, y, z, 0.5, 4, *JELLY, 3.5])


def coral(x, y, z, size):
    c = r2.choice(CORALS)
    F.d["crystals"].append({"at": [x, y, z], "count": r2.randint(5, 9), "size": size, "color": c})


def anemone(x, y, z):
    c = r2.choice(CORALS)
    F.d["mushrooms"].append([x, y, z, r2.uniform(0.4, 1.4), r2.uniform(0.6, 1.6), *c])


# ---------------- the Tidegate (north) ----------------
TG = (0.0, 660.0)
F.cave(TG[0], TG[1], FL, 36, "the Tidegate", "Tidegate", rough=0.3, height=28)
F.burrow((TG[0] - 20, TG[1] + 170, 2), (TG[0], TG[1] + 30, FL + 1), radius=7, rough=0.3, what="the sea cave down from the shore", wander=10)
glow(TG[0] - 18, TG[1] + 160, -4, DAY, 2600, 120)
glow(TG[0] - 6, TG[1] + 70, FL + 26, DAY, 1200, 70)
F.d["pools"].append({"what": "the tide washing in", "center": [TG[0], TG[1] + 4, FL + 0.5], "size": [40, 36]})
F.add("arches", {"what": "the Tidegate's arch", "at": [TG[0], TG[1] - 22, FL], "facing": [0, 1], "width": 14, "height": 16})
for dx in (-8, 8):
    fire(TG[0] + dx, TG[1] - 28, FL + 0.6)
for k in range(10):
    a, d = r2.uniform(0, math.tau), r2.uniform(14, 30)
    anemone(TG[0] + math.cos(a) * d, TG[1] + math.sin(a) * d, FL)
glow(TG[0], TG[1], FL + 18, SEA, 600, 45)

# ---------------- the Flooded Nave (middle) ----------------
NV = (0.0, 170.0)
NW, NL, NH = 64.0, 300.0, 32.0
F.add("blocks", {"what": "the Flooded Nave", "min": [NV[0] - NW / 2, NV[1] - NL / 2, FL - 3], "max": [NV[0] + NW / 2, NV[1] + NL / 2, FL + NH]})
F.places.append((NV[0], NV[1], FL, NL / 2, "the Flooded Nave", "Flooded Nave"))
solid("the Nave's causeway", NV[0] - 3.5, NV[1] - NL / 2, FL - 3, NV[0] + 3.5, NV[1] + NL / 2, FL)
F.d["pools"].append({"what": "the Nave's flood", "center": [NV[0], NV[1], FL - 0.8], "size": [NW - 1, NL - 1]})
for k in range(14):                                 # its columns, coral climbing them
    y = NV[1] - NL / 2 + 12 + k * (NL - 24) / 13
    for sx in (-1, 1):
        x = NV[0] + sx * 20
        F.d["pillars"].append({"at": [x, y, FL - 3], "radius": 2.2, "height": NH + 3})
        for h in (0.5, 2.5, 6):
            if r2.random() < 0.7:
                coral(x + r2.uniform(-2.4, 2.4), y + r2.uniform(-2.4, 2.4), FL + h - 1, r2.uniform(0.8, 1.8))
        jelly(x - sx * 8 + r2.uniform(-3, 3), y + r2.uniform(-6, 6), FL + NH - r2.uniform(4, 12))
    if k % 2 == 0:
        fire(NV[0], y, FL)
    glow(NV[0], y, FL + NH - 3, SEA, 500, 45)
    glow(NV[0] + r2.choice((-12, 12)), y + 8, FL - 2.2, SEA, 120, 16)       # light under the water
for k in range(30):
    anemone(NV[0] + r2.choice((-1, 1)) * r2.uniform(6, 30), NV[1] + r2.uniform(-NL / 2 + 4, NL / 2 - 4), FL - 3)
# the apse at the south end: a round shrine with a dome of shell
F.add("rooms", {"what": "the Nave's apse", "at": [NV[0], NV[1] - NL / 2 - 10, FL + 6], "radius": 28, "rough": 0.03})
solid("the apse's floor", NV[0] - 30, NV[1] - NL / 2 - 40, FL - 30, NV[0] + 30, NV[1] - NL / 2 + 4, FL)
coral(NV[0], NV[1] - NL / 2 - 14, FL, 4.0)
glow(NV[0], NV[1] - NL / 2 - 14, FL + 8, [1.0, 0.6, 0.7], 900, 40)
F.corridor((TG[0], TG[1] - 30, FL), (TG[0], NV[1] + NL / 2, FL), 7.0, 12.0, "the Tide Walk")

# ---------------- the Coral Garden (west) ----------------
CG = (-520.0, 250.0)
F.cave(CG[0], CG[1], FL, 95, "the Coral Garden", "Coral Garden", rough=0.3, height=44)
for k in range(40):
    a, d = r2.uniform(0, math.tau), r2.uniform(8, 85)
    coral(CG[0] + math.cos(a) * d, CG[1] + math.sin(a) * d, FL - 0.5, r2.uniform(0.8, 2.0))
for k in range(45):                                 # coral trees: tall stalks with broad fans, taller than a house
    a, d = r2.uniform(0, math.tau), r2.uniform(5, 85)
    c = r2.choice(CORALS)
    F.d["mushrooms"].append([CG[0] + math.cos(a) * d, CG[1] + math.sin(a) * d, FL, r2.uniform(3, 9), r2.uniform(2.5, 6), *c])
for k in range(50):
    a, d = r2.uniform(0, math.tau), r2.uniform(5, 88)
    anemone(CG[0] + math.cos(a) * d, CG[1] + math.sin(a) * d, FL)
for k in range(20):                                 # brain coral: round boulders
    a, d = r2.uniform(0, math.tau), r2.uniform(10, 85)
    F.d["rocks"].append([CG[0] + math.cos(a) * d, CG[1] + math.sin(a) * d, FL, r2.uniform(1.5, 3.5), 0.35])
for k in range(8):
    a, d = r2.uniform(0, math.tau), r2.uniform(15, 70)
    F.d["pools"].append({"what": "a coral pool", "center": [CG[0] + math.cos(a) * d, CG[1] + math.sin(a) * d, FL + 0.3], "size": [r2.uniform(8, 16), r2.uniform(8, 16)]})
for k in range(25):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 75)
    jelly(CG[0] + math.cos(a) * d, CG[1] + math.sin(a) * d, FL + r2.uniform(20, 38))
for k in range(8):
    a = k / 8 * math.tau
    glow(CG[0] + math.cos(a) * 55, CG[1] + math.sin(a) * 55, FL + 30, r2.choice(CORALS), 1000, 70)
glow(CG[0], CG[1], FL + 36, SEA, 2000, 100)

# ---------------- the Blowholes (east) ----------------
BH = cave_maze(F, random.Random(7031), (330, 80, 800, 560), FL, 12, 100, 16, 26, "a blowhole cave", "Blowholes", rough=0.3, zvar=3, tunnel=3.6)
for x, y, z, r in BH:
    F.d["pools"].append({"what": "a blowhole's basin", "center": [x, y, z + 0.4], "size": [r * 0.9, r * 0.9]})
    F.d["mist"].append({"what": "spray bursting up", "center": [x, y, z + r * 0.5], "half": [2.2, 2.2, r * 0.5], "density": 0.25, "color": [0.8, 0.95, 1.0]})
    F.add("falls", {"what": "the sea pouring back from the roof", "top": [x + r * 0.4, y, z + r * 1.1], "bottom": z + 0.4, "width": 2.5})
    glow(x, y, z + 1.5, SEA, 400, r * 1.6)
    glow(x, y, z + r * 0.9, SEA, 300, r * 1.8)
    for k in range(5):
        a, d = r2.uniform(0, math.tau), r2.uniform(r * 0.5, r * 0.8)
        anemone(x + math.cos(a) * d, y + math.sin(a) * d, z)
    fire(x - r * 0.6, y + r * 0.3, z)

# ---------------- the Pearl Chambers (south-east) ----------------
PC = carved_grid(F, random.Random(7041), 300, -760, 9, 9, 30, FL, "a pearl chamber", "Pearl Chambers", width=3.4, height=6.0, room=0.0)
for i, (x, y, z) in enumerate(PC):
    F.add("rooms", {"what": "a pearl chamber's dome", "at": [x, y, z + 2], "radius": 7.5, "rough": 0.02})
    solid("a pearl chamber's floor", x - 8, y - 8, z - 8, x + 8, y + 8, z)
    if r2.random() < 0.3:
        solid("a pearl's stand", x - 1.4, y - 1.4, z - 1, x + 1.4, y + 1.4, z + 0.8)
        glow(x, y, z + 1.6, [1.0, 0.95, 0.9], 70, 12)                  # the pearl itself, glowing
        PEARL = (x, y)
    else:
        glow(x, y, z + 6, SEA, 45, 10)
        if r2.random() < 0.4:
            fire(x + 3, y + 3, z)
F.places.append((420, -640, FL, 130, "the Pearl Chambers", "Pearl Chambers"))

# ---------------- the Wreck Hall (south-west) ----------------
WH = (-470.0, -400.0)
F.cave(WH[0], WH[1], FL - 2, 70, "the Wreck Hall", "Wreck Hall", rough=0.3, height=40)
F.d["pools"].append({"what": "the Wreck Hall's black water", "center": [WH[0] + 20, WH[1] - 10, FL - 1.3], "size": [70, 60]})
# the ship: a stone barge, its keel along x, its hull narrowing to the bow, its mast standing
SL = 50.0
for k in range(26):
    t = k / 25
    x = WH[0] - SL / 2 + t * SL
    half = 7.0 * math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6 + 1.0
    for j in range(5):                          # the hull's rounded sides, row by row, thick enough to stand
        h = j * 1.5
        w = half * (0.5 + 0.5 * math.sin(math.pi * (j + 1) / 6))
        solid("the wreck's hull", x - 1.1, WH[1] - w, FL - 2.5 + h, x + 1.1, WH[1] + w, FL - 2.5 + h + 1.5)
    inner = half * 0.8 - 1.8
    if inner > 0.8:                             # hollow it out, leaving the planking
        F.add("blocks", {"what": "inside the wreck", "min": [x - 1.12, WH[1] - inner, FL - 1.0], "max": [x + 1.12, WH[1] + inner, FL + 6]})
    if 9 <= k <= 12:                            # a hole stove in its side
        F.add("blocks", {"what": "the hole in the wreck's side", "min": [x - 1.12, WH[1] - half - 1, FL - 0.5], "max": [x + 1.12, WH[1] - inner + 0.1, FL + 2.5]})
solid("the wreck's deck", WH[0] - SL / 2 + 6, WH[1] - 3, FL + 4.6, WH[0] - 4, WH[1] + 3, FL + 5.2)
F.d["pillars"].append({"at": [WH[0] - 8, WH[1], FL - 1], "radius": 0.9, "height": 18})
F.d["rocks"].append([WH[0] + 18, WH[1] + 22, FL - 1, 1.0, 0.0])
for k in range(6):                                  # the fallen top of the mast, lying across the rocks
    F.d["rocks"].append([WH[0] + 4 + k * 2.4, WH[1] + 16 + k * 1.2, FL + 0.2, 0.8, 0.0])
for k in range(14):
    a, d = r2.uniform(0, math.tau), r2.uniform(20, 60)
    coral(WH[0] + math.cos(a) * d, WH[1] + math.sin(a) * d, FL - 1, r2.uniform(1.2, 3.0))
for k in range(6):
    fire(WH[0] + r2.uniform(-50, 50), WH[1] + r2.choice((-38, 38)), FL - 1)
glow(WH[0], WH[1], FL + 30, SEA, 2400, 90)
for k in range(6):
    glow(WH[0] - 22 + k * 9, WH[1] - 16, FL - 2.0, SEA, 160, 18)
glow(WH[0] + 20, WH[1] - 26, FL + 10, LAMP, 500, 35)
glow(WH[0] - 10, WH[1] + 2, FL + 7, LAMP, 220, 20)                 # a lantern still lit on the deck
for k in range(12):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 55)
    jelly(WH[0] + math.cos(a) * d, WH[1] + math.sin(a) * d, FL + r2.uniform(18, 32))

# ---------------- the Kelp Halls (east) ----------------
KH = cave_maze(F, random.Random(7061), (380, -470, 790, 20), FL, 11, 90, 18, 28, "a kelp hall", "Kelp Halls", rough=0.3, zvar=2, tunnel=3.6)
KELP = [0.45, 0.85, 0.4]
for x, y, z, r in KH:
    F.d["pools"].append({"what": "a kelp hall's flood", "center": [x, y, z + 0.6], "size": [r * 1.4, r * 1.4]})
    for k in range(r2.randint(8, 14)):          # kelp curtains: long strands from the roof down into the water
        a, d = r2.uniform(0, math.tau), r2.uniform(r * 0.2, r * 0.8)
        F.d["roots"].append([x + math.cos(a) * d, y + math.sin(a) * d, z + r * 1.05, 2.0, 6, *KELP, r * 1.05])
    for k in range(7):                          # stepping stones across
        t = k / 6
        F.d["rocks"].append([x - r * 0.7 + t * r * 1.4, y + math.sin(t * 3) * 3, z - 0.4, 1.4, 0.1])
    glow(x, y, z - 0.2, KELP, 160, r * 1.2)
    glow(x, y, z + r * 0.9, SEA, 260, r * 1.8)
    for k in range(4):
        jelly(x + r2.uniform(-r, r) * 0.6, y + r2.uniform(-r, r) * 0.6, z + r * r2.uniform(0.5, 0.9))
    fire(x + r * 0.75, y, z + 0.6)
F.places.append((585, -225, FL, 200, "the Kelp Halls", "Kelp Halls"))

# ---------------- the Tide Pools (south) and the Drowned Stair ----------------
TP = cave_maze(F, random.Random(7051), (-240, -720, 200, -300), FL, 16, 60, 8, 14, "a tide pool cave", "Tide Pools", rough=0.3, zvar=2, tunnel=3.0)
for x, y, z, r in TP:
    F.d["pools"].append({"what": "a tide pool", "center": [x, y, z + 0.35], "size": [r * 1.1, r * 1.0]})
    glow(x, y, z - 0.5, SEA, 90, r * 1.2)
    glow(x, y, z + r * 0.9, SEA, 110, r * 1.6)
    for k in range(4):
        a = r2.uniform(0, math.tau)
        anemone(x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7, z)
    if r2.random() < 0.4:
        coral(x + r * 0.4, y - r * 0.3, z, 1.4)
DS = (0.0, -760.0)
F.cave(DS[0], DS[1], FL, 22, "the Drowned Stair's cave", "Drowned Stair", rough=0.25, height=20)
F.add("stairs", {"what": "the Drowned Stair, down to floor 2", "from": [DS[0], DS[1] - 4, FL], "to": [DS[0], DS[1] - 64, FL - 36], "width": 5, "height": 7})
F.places.append((DS[0], DS[1] - 64, FL - 36, 6, "the Drowned Stair: the way down to floor 2", "Drowned Stair"))
F.d["pools"].append({"what": "water spilling down the stair", "center": [DS[0] + 12, DS[1] + 6, FL + 0.3], "size": [10, 12]})
fire(DS[0] - 4, DS[1] + 4, FL)
fire(DS[0] + 4, DS[1] + 4, FL)
glow(DS[0], DS[1], FL + 14, SEA, 500, 35)

# ---------------- the ways between ----------------
def link(a, b, radius=3.4):
    F.burrow(a, b, radius=radius, rough=0.3, wander=8)


link((TG[0] - 30, TG[1], FL), (CG[0] + 60, CG[1] + 70, FL), 4.0)
link((TG[0] + 30, TG[1], FL), nearest(BH, (330, 560))[:3], 4.0)
F.corridor((NV[0] - NW / 2, NV[1] + 60, FL), (CG[0] + 90, NV[1] + 60, FL), 6.0, 10.0, "the West Cloister")
F.corridor((NV[0] + NW / 2, NV[1] + 40, FL), (330, NV[1] + 40, FL), 6.0, 10.0, "the East Cloister")
link((330, NV[1] + 40, FL), nearest(BH, (330, 210))[:3])
link((CG[0], CG[1] - 92, FL), (WH[0], WH[1] + 68, FL - 2), 4.0)
F.corridor((NV[0], NV[1] - NL / 2 - 36, FL), (NV[0], -300, FL), 6.0, 10.0, "the Apse Stair")
link((NV[0], -300, FL), nearest(TP, (0, -300))[:3])
link(nearest(TP, (-240, -500))[:3], (WH[0] + 66, WH[1], FL - 2))
link(nearest(TP, (200, -500))[:3], nearest(PC, (300, -520)), 3.0)
link(nearest(TP, (0, -720))[:3], (DS[0], DS[1] + 20, FL))
link(nearest(BH, (600, 80))[:3], nearest(PC, (540, -520)), 3.0)
link(nearest(PC, (300, -760)), (DS[0] + 20, DS[1], FL), 3.0)
link(nearest(KH, (380, 20))[:3], (260, -150, FL), 3.2)
link(nearest(KH, (790, 20))[:3], nearest(BH, (790, 80))[:3], 3.2)
link(nearest(KH, (500, -470))[:3], nearest(PC, (420, -520)), 3.2)
for p in [(-230, 470), (250, 450), (-260, -120), (260, -150)]:   # sea caves off the ways, each with its own light
    F.cave(p[0], p[1], FL, 16, "a sea cave", "Tidegate", rough=0.3, height=14)
    F.d["pools"].append({"what": "a sea cave's pool", "center": [p[0], p[1], FL + 0.3], "size": [14, 12]})
    glow(p[0], p[1], FL + 9, SEA, 200, 24)
    for k in range(5):
        a = r2.uniform(0, math.tau)
        anemone(p[0] + math.cos(a) * 9, p[1] + math.sin(a) * 9, FL)
link((-230, 470 - 16, FL), (NV[0] - NW / 2, NV[1] + 120, FL), 3.0)
link((250, 450 - 16, FL), (NV[0] + NW / 2, NV[1] + 120, FL), 3.0)
link((-260, -120 + 16, FL), (NV[0] - NW / 2, NV[1] - 120, FL), 3.0)
link((260, -150 + 16, FL), (NV[0] + NW / 2, NV[1] - 120, FL), 3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "tidegate": {"eye": [TG[0] + 6, TG[1] - 6, FL + 2], "look": [TG[0] - 6, TG[1] + 60, FL + 10], "float": True},
    "flooded-nave": {"eye": [NV[0], NV[1] + NL / 2 - 6, FL + 1.7], "look": [NV[0], NV[1], FL + 8]},
    "nave-side": {"eye": [NV[0] - 26, NV[1] + 40, FL + 4], "look": [NV[0] + 20, NV[1] - 20, FL + 10], "float": True},
    "coral-garden": {"eye": [CG[0] + 80, CG[1] - 15, FL + 6], "look": [CG[0], CG[1], FL + 8], "float": True},
    "blowholes": {"eye": [BH[2][0] - BH[2][3] * 0.6, BH[2][1], BH[2][2] + 2.5], "look": [BH[2][0], BH[2][1], BH[2][2] + 6], "float": True},
    "pearl-chambers": {"eye": [PEARL[0] + 5, PEARL[1] + 2, FL + 3], "look": [PEARL[0], PEARL[1], FL + 1.6], "float": True},
    "wreck-hall": {"eye": [WH[0] + 4, WH[1] - 30, FL + 3], "look": [WH[0] - 2, WH[1], FL + 3], "float": True},
    "kelp-halls": {"eye": [KH[2][0] - KH[2][3] * 0.4, KH[2][1] - 4, KH[2][2] + 3], "look": [KH[2][0], KH[2][1], KH[2][2] + 4], "float": True},
    "tide-pools": {"eye": [TP[3][0] - TP[3][3] * 0.6, TP[3][1], TP[3][2] + 2], "look": [TP[3][0], TP[3][1], TP[3][2] + 1], "float": True},
    "drowned-stair": {"eye": [DS[0] + 3, DS[1] + 14, FL + 3], "look": [DS[0], DS[1] - 10, FL - 2], "float": True},
})
out = f"{REPO}/data/labyrinths/coral-vault-floor-1.json"

# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"elementals": ["Water"], "sea": ["Shell", "Current", "Drift", "Song", "Reef"], "plants": ["Maw"], "undead": ["Bone", "Rot"], "spirits": ["Noise", "Haunt"]}
G.campers = [("fishmonger", "human"), ("rope maker", "beastfolk"), ("ferryman", "human")]
START = (4, 672, FL)
G.d["open_sky"] += [[-20, 820, 45]]
G.fill(-32, 23, FL - 34, 32, 44, FL - 3, "rock under the Nave's apse: its floor")   # a hollow nobody could reach
go = G.bend([(290, -770, 550, -508, 9, 120), (-625, 130, -412, 352, 19, 210)])
PINK, VIOLET, SEAG = [1.0, 0.5, 0.6], [0.7, 0.5, 1.0], [0.08, 0.42, 0.5]

# ---- the Abyssal Shelf (south-west): where the floor ends and the deep sea begins
G.district("the Abyssal Shelf", "a cavern whose floor breaks off into black water, coral lights going down and down", "dim blue", "the Edge", (-540, -650, -62, 30, "the Abyssal Shelf"), ("sea",))
AS = -62.0
G.cavern(AS, [(-556, -628, 56, 32), (-476, -668, 66, 38), (-352, -668, 62, 36), (-282, -630, 46, 28)], "the Abyssal Shelf", rough=0.14)
G.chasm(-428, -764, -394, -580, AS, 70, "the Edge", glow=[0.25, 0.6, 0.9], water=[0.04, 0.2, 0.3], roof=16, mist=[0.35, 0.6, 0.7])
G.stone_bridge((-438, -628), (-384, -628), AS, 3.4, "the Coral Span", rail=False, thick=3)
G.stone_bridge((-438, -700), (-417, -700), AS, 6, "the broken sea-road"); G.stone_bridge((-405, -700), (-384, -700), AS, 6, "the broken sea-road")
for k in range(16):   # coral down both walls of the Edge, smaller and bluer the deeper it goes
    y, d, e = -752 + k * 11, (k * 7) % 44, 1 if k % 2 else -1
    G.put("crystals", {"at": [-411 + e * 15.5, y, AS - 4 - d], "count": 6, "size": 2.2 - d * 0.03, "color": [PINK, VIOLET, [0.4, 1.0, 0.8]][k % 3]})
for x, y, r in ((-556, -628, 40), (-476, -668, 48), (-352, -668, 46), (-282, -630, 32)):
    G.roof_light(x, y, AS + 30, SEA, 900, 110); G.caps(x, y, AS, r, 9, [PINK, VIOLET, [1.0, 0.62, 0.32]][int(-x) % 3], 7, int(-y) % 9)
G.ground(-556, -628, 56, AS, 3, 9, 0); G.ground(-282, -630, 46, AS, 4, 7, 0)
G.way([(WH[0] - 10, WH[1] - 62, FL - 2), (-500, -510, -62), (-530, -556, AS), (-540, -588, AS)], "the wreckers' path down to the Shelf", r=2.6)
q = nearest(TP, (-240, -560)); G.way([(-250, -612, AS), ((q[0] - 250) / 2, (q[1] - 612) / 2, -61), q[:3]], "a tide-worn crawl to the Tide Pools", r=2.2)
G.vista((-440, -700, AS + 1.7), (-330, -668, AS + 10), "the far shelf, its coral taller, and the sea-road that used to go there")
G.lair(-352, -668, AS, 44, "sea", "Siphon Drifter", "drifters that rise out of the Edge at slack water")
G.nook([(-584, -668, AS), (-606, -690, -63), (-600, -716, -64), (-622, -730, -64)], "a diver's pearl lamp, still lit", PINK)

# ---- the Bell of the Deep (west of the Nave)
G.district("the Bell of the Deep", "a round cavern, and hung in it a bronze bell as big as a house, half in the water", "dim gold", "the Bell", (-318, 118, -60, 30, "the Bell of the Deep"), ("sea", "spirits"))
BD = FL
G.cavern(BD, [(-300, 104, 62, 38), (-226, 92, 40, 26)], "the Bell of the Deep", rough=0.12, label=False)
G.lake(-324, 80, -276, 128, BD, "the Bell's pool", SEAG, deep=1.5)
for k in range(11):   # the bell: rings of stone, wide at the lip, narrowing, hollow under
    r_ = [9.5, 9.0, 8.4, 8.0, 7.7, 7.4, 7.1, 6.7, 6.0, 4.6, 2.6][k]; z0 = BD + 2.4 + k * 1.5
    G.fill(-300 - r_, 104 - r_ * 0.42, z0, -300 + r_, 104 + r_ * 0.42, z0 + 1.5, "the Bell of the Deep", built=True)
    G.fill(-300 - r_ * 0.42, 104 - r_, z0, -300 + r_ * 0.42, 104 + r_, z0 + 1.5, "the Bell of the Deep", built=True)
    G.fill(-300 - r_ * 0.76, 104 - r_ * 0.76, z0, -300 + r_ * 0.76, 104 + r_ * 0.76, z0 + 1.5, "the Bell of the Deep", built=True)
G.dig(-305, 99, BD + 1, -295, 109, BD + 13, "inside the Bell")
for a in (0.4, 1.7, 2.9, 4.2, 5.5): G.put("ropes", {"top": [-300 + math.cos(a) * 3, 104 + math.sin(a) * 3, BD + 33], "length": 14})
G.put("glows", [-300, 104, BD + 4, 1.0, 0.8, 0.45, 520, 34, 0]); G.roof_light(-300, 104, BD + 35, [1.0, 0.85, 0.55], 1000, 90)
for a in range(0, 360, 45): fire(-300 + math.cos(math.radians(a)) * 34, 104 + math.sin(math.radians(a)) * 34, BD)
G.way([(-330, 226, FL), (-326, 196, FL), (-316, 160, BD)], "the ringers' door off the West Cloister", cut=True, width=4, hgt=6, lamps=LAMP, gap=16)
G.way([(-352, 96, BD), (-420, 70, -61), G.on(-505, 40, FL)], "the ringers' path to the Wreck road", r=2.4)
G.way([(-196, 78, BD), (-160, 40, FL), G.on(-140, 0, FL)], "the ringers' back way to the Apse", r=2.4)
G.lair(-226, 92, BD, 26, "spirits", "Shrieker", "ringers whose hands went through the rope")

# ---- the Tide Court (south, by the Drowned Stair): the guardian's hall
G.district("the Tide Court", "a carved hall 430 ft long, its floor a hand deep in moving water", "blue, lamp-lit", "the coral throne", None, ("sea",))
TCt = (-150, -778, FL)
G.vaulted(TCt[0], TCt[1], FL, 130, 46, 26, "the Tide Court", along="x", bay=11, lamps=LAMP, label=True)
G.dig(TCt[0] - 56, TCt[1] - 9, FL - 0.6, TCt[0] + 56, TCt[1] + 9, FL + 1, "the Tide Court's channel")
G.put("pools", {"what": "the tide in the Tide Court", "center": [TCt[0], TCt[1], FL - 0.2], "size": [112, 18], "color": SEAG, "flow": [0.4, 0.0]})
z_ = G.dais(TCt[0] - 54, TCt[1], FL, 16, 24, 3, "the coral throne's dais")
G.fill(TCt[0] - 60, TCt[1] - 3, z_, TCt[0] - 56, TCt[1] + 3, z_ + 4, "the coral throne", built=True)
for e in (-1, 1):
    for k in range(3): G.put("crystals", {"at": [TCt[0] - 57 + k * 3, TCt[1] + e * (5 + k * 2), z_], "count": 9, "size": 3.4 - k * 0.7, "color": [PINK, VIOLET, [1.0, 0.62, 0.32]][k]})
G.guardian(TCt[0] - 36, TCt[1], FL, 24, "the Reef Regent, a Sea Witch who holds the stair for a queen long gone", "sea", "the Tide Court")
G.way([(TCt[0] + 62, TCt[1] + 4, FL), (-64, -772, FL), (-28, -766, FL), (-14, -762, FL)], "the way from the Tide Court to the Drowned Stair", cut=True, width=5, hgt=6, lamps=LAMP, gap=18)
G.way([(-296, -668, AS), (-270, -716, AS), (-240, -752, -61), (-222, -768, FL), (-210, -772, FL)], "the sea-road from the Shelf to the Tide Court", cut=True, width=5, hgt=6, lamps=LAMP, gap=30)
G.exit(0, -822, FL - 36, "the Drowned Stair, the way to floor 2", "floor 2, the Drowned Court", ("the bell-rope behind the coral throne: until it's pulled the stair is under water", (TCt[0] - 44, TCt[1] + 16, FL)), facing=270)

# ---- a dry camp, and a loop east
G.district("the Drying Loft", "a dry cave where fishers hung their nets", "firelit", "the camp fire", None)
G.cavern(-59, [(150, 40, 24, 12), (170, 26, 18, 10)], "the Drying Loft", label=False); G.camp(150, 40, -59, "the Drying Loft, a safe camp")
G.way([(NV[0] + NW / 2 - 1, 52, FL), (70, 48, FL), (128, 42, -59)], "the fishers' door off the Nave", cut=True, width=3.4, hgt=4.6)
q = G.on(230, -100, FL); G.way([(178, 14, -59), (200, -30, -59), q], "the net-menders' way to the Kelp Halls", r=2.2)
G.shortcut([(168, 58, -59), (220, 130, -59), (300, 196, FL), (318, 206, FL)], "the net-hoist back to the East Cloister", "its hatch opens from the Loft", r=2.0)

# ---- who lives where
G.district("the Tidegate", "a sea cave, the tide washing in", "daylight, failing", "the Tidegate's arch", (0, 650, FL, 20, "the Tidegate"), ("sea",))
G.lair(-20, 650, FL, 10, "sea", "Rock Crab", "crabs in the tide-line")
G.district("the Flooded Nave", "a hall 980 ft long, knee deep but for one causeway", "blue, jellyfish-lit", "the Nave itself", (0, 170, FL, 40, "the Flooded Nave"), ("sea",))
G.lair(2.4, 120, FL, 30, "sea", "Spark Eel", "a light in the water that is not a lamp", 2)
G.district("the Coral Garden", "coral taller than houses", "bright, every colour", "the coral trees", (CG[0], CG[1], FL, 50, "the Coral Garden"), ("sea", "plants"))
G.lair(CG[0] + 30, CG[1] - 20, FL, 40, "sea", "Reef Swarm", "a cloud of small bright teeth")
G.district("the Blowholes", "caves where the sea bursts up through the floor", "dim", "the biggest blowhole", None, ("elementals",))
G.lair(*BH[3][:3], 14, "elementals", "Stream Sprite", "spray with a will of its own")
G.district("the Pearl Chambers", "small domed rooms, a pearl in some", "pearl-lit", "the great pearls", None, ("sea",))
G.lair(*go(PC[40]), 6, "sea", "Pearl Spirit", "a pearl that hums")
G.district("the Wreck Hall", "a ship of stone stranded in black water", "dim, a lantern on deck", "the wreck", (WH[0], WH[1] + 34, FL, 30, "the Wreck Hall"), ("undead", "sea"))
G.lair(WH[0], WH[1] + 30, FL - 2, 24, "undead", "Skeleton Soldier", "her crew, still standing watches", 8)
G.district("the Kelp Halls", "flooded caves hung with glowing kelp", "green", "the kelp curtains", None, ("plants", "sea"))
G.lair(*KH[4][:3], 16, "sea", "Mermaid Singer", "a voice behind the curtain")
G.district("the Tide Pools", "low caves, each with its own pool", "dim", "the pools", None, ("sea",))
G.lair(*TP[2][:3], 8, "sea", "Giant Frog", "it is not a boulder")
G.reward(*[(p[0], p[1], p[2] + 0.4) for p in ((-230, 470, FL), (250, 450, FL))][0], "a mermaid's comb by a still pool, off the garden road")
G.reward(250, 458, FL + 0.2, "a net full of old silver", WHITE)
G.rename({"Tidegate": "the Tidegate", "Flooded Nave": "the Flooded Nave", "Coral Garden": "the Coral Garden", "Blowholes": "the Blowholes", "Pearl Chambers": "the Pearl Chambers", "Wreck Hall": "the Wreck Hall", "Kelp Halls": "the Kelp Halls", "Tide Pools": "the Tide Pools", "Drowned Stair": "the Drowned Stair"})
G.view("abyssal-shelf", (-452, -650, AS + 1.7), (-350, -680, AS + 4))
G.view("bell-of-the-deep", (-268, 146, BD + 1.7), (-300, 104, BD + 11))
G.view("tide-court", (TCt[0] + 56, TCt[1] + 12, FL + 1.7), (TCt[0] - 58, TCt[1], FL + 6))
G.finish("coral-vault-floor-1", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
