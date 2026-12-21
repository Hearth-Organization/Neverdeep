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
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
