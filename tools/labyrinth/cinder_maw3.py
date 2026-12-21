"""Writes the Cinder Maw's floor 3, the Forge of Horns (data/labyrinths/cinder-maw-floor-3.json): about a mile across,
where the demons' smiths worked molten rock the way others work iron, and the fires were never let go out.

python3 cinder_maw3.py [neverdeep repo dir]

  The Stair Foot (north-east): the Scorch Stair from the Brimstone Keep comes down here.
  The Great Anvil (middle): a cavern a quarter mile across round an anvil of black stone as big as a house, molten
      rock pouring down a channel from the roof into moulds cut in the floor. The floor's landmark.
  The River of Fire (west): a river of molten rock running the length of a long cavern, three stone bridges over it.
  The Glass Lake (south-west): a lake of molten rock that cooled to black glass, smooth as a mirror, cracks still
      glowing in it.
  The Hanging Gaol (south-east): iron cages hung on chains over a pit of fire, walkways between them.
  The Bellows Halls (north): carved halls where great bellows of stone once fed the fires, a maze.
  The Ember Groves (east): caverns where stone trees grow, their leaves glowing embers.
  The Horned Stair (south): a stair down between two great stone horns, the way down to floor 4.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Cinder Maw, floor 3: the Forge of Horns", 0.8, 4003)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.24, 0.13, 0.09]
F.d["bounce"] = 0.8
F.d["haze"] = [0.3, 0.14, 0.08, 0.0009]
F.d["rock_tint"] = [0.5, 0.4, 0.37]
F.d["stone_tint"] = [0.42, 0.36, 0.36]
F.d["stone_scale"] = 1.2
r2 = random.Random(40033)
FL = -124.0
LAVA_GLOW = [1.0, 0.42, 0.12]
EMBER = [1.0, 0.5, 0.2]
LAMP = [1.0, 0.62, 0.3]


def fire(x, y, z, col=EMBER):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def lava(what, x, y, z, sx, sy):
    F.d["lava"].append({"what": what, "center": [x, y, z], "size": [sx, sy]})


def lavafall(what, x, y, top, bottom, width):
    F.add("falls", {"what": what, "top": [x, y, top], "bottom": bottom, "width": width, "glow": LAVA_GLOW})


def arc(pts, r0, r1, rough=0.2):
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


# ---------------- the Stair Foot (north-east) ----------------
SF = (600.0, 600.0)
F.cave(SF[0], SF[1], FL, 24, "the Stair Foot", "Stair Foot", rough=0.25, height=20)
F.add("stairs", {"what": "the Scorch Stair, down from the Brimstone Keep", "from": [600.0, 560.0, FL + 4], "to": [600.0, 584.0, FL], "width": 5, "height": 7})
F.places.append((600.0, 560.0, FL + 4, 6, "the Scorch Stair: the way up to floor 2", "Stair Foot"))
fire(SF[0] - 8, SF[1] + 6, FL)
fire(SF[0] + 8, SF[1] + 6, FL)

# ---------------- the Great Anvil (middle) ----------------
GA = (0.0, 60.0)
F.cave(GA[0], GA[1], FL, 160, "the Great Anvil's cavern", "Great Anvil", rough=0.22, height=70)
solid("the anvil's foot", GA[0] - 10, GA[1] - 16, FL - 1, GA[0] + 10, GA[1] + 16, FL + 8)
solid("the anvil's waist", GA[0] - 6, GA[1] - 12, FL + 8, GA[0] + 6, GA[1] + 12, FL + 13)
solid("the anvil's face", GA[0] - 12, GA[1] - 24, FL + 13, GA[0] + 12, GA[1] + 18, FL + 19)
for k in range(10):                             # its horn, tapering south
    t = k / 9
    r = 6 - 5 * t
    F.d["rocks"].append([GA[0], GA[1] - 24 - t * 14, FL + 16 - t * 1, r, 0.05])
for side in (-1, 1):                            # the channel the molten rock comes down, and the moulds it fills
    mx = GA[0] + side * 60
    lavafall("molten rock from the roof", mx, GA[1] + 60, FL + 66, FL + 0.5, 4)
    dig("a pouring channel", mx - 2.5, GA[1] - 60, FL - 1.5, mx + 2.5, GA[1] + 62, FL + 0.5)
    lava("molten rock in the channel", mx, GA[1], FL - 0.8, 4, 120)
    for k in range(4):                          # moulds either side of the channel: swords and axe heads cooling
        my = GA[1] - 45 + k * 28
        dig("a mould", mx + side * 4, my - 1.6, FL - 1.0, mx + side * 18, my + 1.6, FL + 0.5)
        lava("molten rock in a mould", mx + side * 11, my, FL - 0.5, 14, 2.6)
    glow(mx, GA[1], FL + 6, LAVA_GLOW, 1600, 60)
    glow(mx, GA[1] + 60, FL + 40, LAVA_GLOW, 1400, 60)
for k in range(12):                             # forge fires all round
    a = k / 12 * math.tau
    x, y = GA[0] + math.cos(a) * 110, GA[1] + math.sin(a) * 110
    fire(x, y, FL)
    solid("a forge hearth", x - 3, y - 3, FL - 1, x + 3, y + 3, FL + 1.2)
    glow(x, y, FL + 3, EMBER, 400, 25)
glow(GA[0], GA[1], FL + 50, EMBER, 4000, 160)
glow(GA[0], GA[1] - 30, FL + 22, LAMP, 1200, 50)
for k in range(4):                              # great chains hanging from the roof
    a = k / 4 * math.tau + 0.4
    x, y = GA[0] + math.cos(a) * 40, GA[1] + math.sin(a) * 40
    for j in range(20):
        F.d["rocks"].append([x, y, FL + 66 - j * 1.8, 0.7, 0.0])
F.places.append((GA[0], GA[1], FL, 150, "the Great Anvil", "Great Anvil"))

# ---------------- the River of Fire (west) ----------------
RF = (-560.0, 0.0)
RL = 700.0
for k in range(16):
    F.cave(RF[0] + r2.uniform(-10, 10), RF[1] - RL / 2 + 20 + k * 44, FL, 46, "the River of Fire's cavern", "River of Fire", rough=0.25, height=40)
dig("the river's bed", RF[0] - 14, RF[1] - RL / 2, FL - 6, RF[0] + 14, RF[1] + RL / 2, FL + 0.5)
lava("the River of Fire", RF[0], RF[1], FL - 3, 28, RL)
for k in range(3):                              # three stone bridges
    by = RF[1] - RL / 3 + k * RL / 3
    arc([(RF[0] - 22, by, FL - 1), (RF[0], by, FL + 4), (RF[0] + 22, by, FL - 1)], 3.4, 3.4, 0.1)
    for side in (-1, 1):
        fire(RF[0] + side * 22, by + 5, FL)
for k in range(14):
    glow(RF[0], RF[1] - RL / 2 + 25 + k * 50, FL + 2, LAVA_GLOW, 1200, 55)
F.places.append((RF[0], RF[1], FL, 340, "the River of Fire", "River of Fire"))

# ---------------- the Glass Lake (south-west) ----------------
GL = (-260.0, -560.0)
F.cave(GL[0], GL[1], FL, 130, "the Glass Lake", "Glass Lake", rough=0.22, height=48)
F.d["pools"].append({"what": "the Glass Lake: black glass, smooth as a mirror", "center": [GL[0], GL[1], FL + 0.2], "size": [200, 180]})
for k in range(30):                             # cracks in the glass still glowing
    a, d = r2.uniform(0, math.tau), r2.uniform(10, 85)
    x, y = GL[0] + math.cos(a) * d, GL[1] + math.sin(a) * d
    lava("a glowing crack", x, y, FL + 0.25, r2.uniform(6, 16), 0.6)
    glow(x, y, FL + 0.6, LAVA_GLOW, 50, 6)
for k in range(8):
    a = k / 8 * math.tau
    glow(GL[0] + math.cos(a) * 60, GL[1] + math.sin(a) * 60, FL + 30, EMBER, 800, 70)
F.places.append((GL[0], GL[1], FL, 120, "the Glass Lake", "Glass Lake"))

# ---------------- the Hanging Gaol (south-east) ----------------
HG = (420.0, -440.0)
F.cave(HG[0], HG[1], FL, 90, "the Hanging Gaol", "Hanging Gaol", rough=0.22, height=56, level=False)
dig("the fire pit", HG[0] - 60, HG[1] - 60, FL - 40, HG[0] + 60, HG[1] + 60, FL + 1)
solid("the pit's floor", HG[0] - 80, HG[1] - 80, FL - 70, HG[0] + 80, HG[1] + 80, FL - 40)
lava("the fire pit", HG[0], HG[1], FL - 39, 120, 120)
CAGES = []
for i in range(4):
    for j in range(4):
        x, y = HG[0] - 36 + i * 24, HG[1] - 36 + j * 24
        CAGES.append((x, y))
        for cx in (-2, 2):                      # a cage: bars on four sides, a floor, hung on a chain
            for cy in (-2, 2):
                F.d["pillars"].append({"at": [x + cx, y + cy, FL - 5], "radius": 0.18, "height": 5})
        solid("a cage's floor", x - 2.3, y - 2.3, FL - 5.6, x + 2.3, y + 2.3, FL - 5)
        solid("a cage's roof", x - 2.3, y - 2.3, FL, x + 2.3, y + 2.3, FL + 0.5)
        for k in range(14):
            F.d["rocks"].append([x, y, FL + 1 + k * 2.0, 0.35, 0.0])
for i in range(4):                              # walkways between the rows of cages
    y = HG[1] - 24 + i * 24 - 12
    F.add("bridges", {"what": "a walkway over the fire pit", "from": [HG[0] - 62, y, FL], "to": [HG[0] + 62, y, FL], "width": 2.2})
glow(HG[0], HG[1], FL - 30, LAVA_GLOW, 3000, 90)
for k in range(8):
    a = k / 8 * math.tau
    fire(HG[0] + math.cos(a) * 70, HG[1] + math.sin(a) * 70, FL)
solid("the gaol's ledge", HG[0] - 90, HG[1] - 90, FL - 40, HG[0] + 90, HG[1] - 62, FL)
solid("the gaol's ledge", HG[0] - 90, HG[1] + 62, FL - 40, HG[0] + 90, HG[1] + 90, FL)
solid("the gaol's ledge", HG[0] - 90, HG[1] - 62, FL - 40, HG[0] - 62, HG[1] + 62, FL)
solid("the gaol's ledge", HG[0] + 62, HG[1] - 62, FL - 40, HG[0] + 90, HG[1] + 62, FL)
F.places.append((HG[0], HG[1], FL, 85, "the Hanging Gaol", "Hanging Gaol"))

# ---------------- the Bellows Halls (north) ----------------
BH = carved_grid(F, random.Random(4041), -420, 380, 12, 7, 34, FL, "the Bellows Halls", "Bellows Halls", width=4.4, height=8.0, room=0.3)
for i, (x, y, z) in enumerate(BH):
    if i % 3 == 0:
        solid("a stone bellows", x - 2.2, y + 3, z - 1, x + 2.2, y + 4.6, z + 3)
        fire(x, y + 1.6, z)
    if i % 2 == 1:
        glow(x, y, z + 7, EMBER, 110, 18)
F.places.append((-233, 482, FL, 190, "the Bellows Halls", "Bellows Halls"))

# ---------------- the Ember Groves (east) ----------------
EG = cave_maze(F, random.Random(4051), (320, -160, 800, 400), FL, 12, 100, 16, 26, "an ember grove", "Ember Groves", rough=0.25, zvar=3, tunnel=3.4, height=1.2)
for x, y, z, r in EG:
    rr = random.Random(int(x * 7 + y))
    for k in range(int(r * 0.25)):              # stone trees with leaves of glowing embers
        a, d = rr.uniform(0, math.tau), rr.uniform(0, r * 0.6)
        tx, ty, h = x + math.cos(a) * d, y + math.sin(a) * d, rr.uniform(5, 10)
        F.d["spires"].append({"at": [tx, ty, z], "height": h, "radius": 0.8})
        F.d["mushrooms"].append([tx, ty, z + h * 0.6, h * 0.5, rr.uniform(2.5, 4), *rr.choice([[1.0, 0.4, 0.1], [1.0, 0.6, 0.2], [0.9, 0.3, 0.1]])])
    glow(x, y, z + r * 0.8, EMBER, 260, r * 1.8)
F.places.append((560, 120, FL, 200, "the Ember Groves", "Ember Groves"))

# ---------------- the Horned Stair (south) ----------------
HS = (40.0, -720.0)
F.cave(HS[0], HS[1], FL, 34, "the Horned Stair's cave", "Horned Stair", rough=0.25, height=30)
for side in (-1, 1):                            # two great curved horns of stone either side of the stair
    arc([(HS[0] + side * 10, HS[1] + 8, FL - 1), (HS[0] + side * 18, HS[1] + 10, FL + 14), (HS[0] + side * 12, HS[1] + 4, FL + 24), (HS[0] + side * 4, HS[1] - 2, FL + 26)], 3.6, 0.8, 0.1)
    fire(HS[0] + side * 7, HS[1] + 12, FL)
F.add("stairs", {"what": "the Horned Stair, down to floor 4", "from": [HS[0], HS[1] + 4, FL], "to": [HS[0], HS[1] - 56, FL - 40], "width": 5, "height": 7})
F.places.append((HS[0], HS[1] - 56, FL - 40, 6, "the Horned Stair: the way down to floor 4", "Horned Stair"))
glow(HS[0], HS[1] + 8, FL + 18, LAVA_GLOW, 900, 40)

# ---------------- the ways between ----------------
def link(a, b, radius=3.8):
    F.burrow(a, b, radius=radius, rough=0.22, wander=8)


link((SF[0] - 22, SF[1], FL), (GA[0] + 110, GA[1] + 110, FL), 4.2)
link((GA[0] - 158, GA[1], FL), (RF[0] + 40, RF[1] + 60, FL), 4.0)
link((GA[0], GA[1] - 158, FL), (HS[0], HS[1] + 32, FL), 4.0)
link((GA[0] + 158, GA[1] - 20, FL), nearest(EG, (320, 60))[:3], 3.8)
link((GA[0] - 60, GA[1] + 150, FL), nearest(BH, (-60, 380))[:3], 3.6)
link(nearest(BH, (-420, 500))[:3], (RF[0] + 30, RF[1] + RL / 2 - 30, FL), 3.6)
link((RF[0] + 30, RF[1] - RL / 2 + 30, FL), (GL[0] - 120, GL[1] + 20, FL), 3.6)
link((GL[0] + 125, GL[1], FL), (HS[0] - 32, HS[1], FL), 3.6)
link((HS[0] + 32, HS[1], FL), (HG[0] - 88, HG[1] - 70, FL), 3.6)
link((HG[0], HG[1] + 88, FL), nearest(EG, (500, -160))[:3], 3.6)
link(nearest(EG, (700, 400))[:3], (SF[0] + 10, SF[1] - 22, FL), 3.4)
link(nearest(BH, (-60, 580))[:3], (SF[0] - 20, SF[1] + 10, FL), 3.4)
SL = cave_maze(F, random.Random(4061), (-800, -800, -440, -420), FL, 9, 90, 10, 16, "a slag cave", "Slag Caves", rough=0.3, zvar=2, tunnel=3.0)
for x, y, z, r in SL:                           # heaps of slag from the forges, still warm
    for k in range(3):
        F.d["rocks"].append([x + r2.uniform(-r * 0.5, r * 0.5), y + r2.uniform(-r * 0.5, r * 0.5), z - 1, r2.uniform(2, 4), 0.5])
    glow(x, y, z + 1, LAVA_GLOW, 200, r * 1.5)
F.places.append((-620, -610, FL, 130, "the Slag Caves", "Slag Caves"))
link(nearest(SL, (-440, -600))[:3], (GL[0] - 125, GL[1], FL), 3.2)
link(nearest(SL, (-620, -420))[:3], (RF[0] - 20, RF[1] - RL / 2 + 40, FL), 3.2)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] + 4, SF[1] + 14, FL + 1.7], "look": [SF[0] - 30, SF[1] - 20, FL + 6]},
    "great-anvil": {"eye": [GA[0] + 20, GA[1] - 100, FL + 8], "look": [GA[0], GA[1], FL + 14], "float": True},
    "moulds": {"eye": [GA[0] + 60 + 24, GA[1] - 60, FL + 5], "look": [GA[0] + 60, GA[1] + 20, FL + 1], "float": True},
    "river-of-fire": {"eye": [RF[0] + 24, RF[1] - RL / 3 - 40, FL + 5], "look": [RF[0], RF[1] - RL / 3 + 40, FL + 2], "float": True},
    "glass-lake": {"eye": [GL[0] + 80, GL[1] + 50, FL + 4], "look": [GL[0] - 20, GL[1] - 20, FL], "float": True},
    "hanging-gaol": {"eye": [HG[0] - 66, HG[1] - 40, FL + 5], "look": [HG[0] + 10, HG[1] + 10, FL - 10], "float": True},
    "bellows-halls": {"eye": [BH[40][0], BH[40][1], FL + 1.7], "look": [BH[40][0] + 30, BH[40][1], FL + 3]},
    "ember-groves": {"eye": [EG[4][0] - EG[4][3] * 0.6, EG[4][1], EG[4][2] + 2.5], "look": [EG[4][0] + EG[4][3] * 0.4, EG[4][1], EG[4][2] + 4], "float": True},
    "horned-stair": {"eye": [HS[0] + 4, HS[1] + 30, FL + 3], "look": [HS[0], HS[1], FL + 8], "float": True},
})
out = f"{REPO}/data/labyrinths/cinder-maw-floor-3.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
