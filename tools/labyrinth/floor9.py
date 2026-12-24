"""Writes Neverdeep's floor 9, the Weeping Deep (data/labyrinths/neverdeep-floor-9.json): about a mile across, where the
water of the whole mountain comes down. Every wall weeps; it runs, drips and falls everywhere, and the way you came is
often under it now.

python3 floor9.py [neverdeep repo dir]

  The Weeping Gate (west): the Gear Stair from the Clockwork Deep comes down into a hall whose walls run with water.
  The Sluice Ways (west): a maze of narrow cut channels, some dry, some knee deep, all alike; the water's noise hides
      which way you came.
  The Terraces (middle): a vast cavern of stepped stone basins, each spilling over its lip into the next in a line of
      small falls, all the way down to a dark pool. Under its roof the glowworms make a sky of blue points.
  The Rain Hall (north): a carved hall of columns where water falls from the roof in curtains, all day, into channels
      cut in its floor; a fountain basin in its middle.
  The Drip Gardens (south): caves of stone teeth, up from the floor and down from the roof, pale crystals and pools.
  The Mirror Lake (east): a still lake in a cavern so wide its walls are lost; a causeway of stepping stones out to
      the Island Shrine, ringed with lamps. The floor's landmark: its lamps are seen from every shore.
  The Undertow (far east): where all the water goes: the Great Weeping falls into a shaft, and a stair winds down
      beside it to floor 10.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 9: the Weeping Deep", 0.7, 909)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.06, 0.08, 0.1]
F.d["bounce"] = 0.7
F.d["haze"] = [0.05, 0.08, 0.1, 0.002]
F.d["rock_tint"] = [0.52, 0.6, 0.64]     # wet stone, dark and blue-grey
F.d["stone_tint"] = [0.72, 0.8, 0.82]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(9099)
FL = -420.0
WARM = [1.0, 0.68, 0.38]
BLUE = [0.45, 0.75, 1.0]
GLOWWORM = [0.4, 0.8, 1.0]


def fire(x, y, z, col=WARM):
    F.d["braziers"].append([x, y, z, *col])


def falls(x, y, top, bottom, width):
    F.d["falls"].append({"top": [x, y, top], "bottom": bottom, "width": width})


def pool(what, x, y, z, sx, sy):
    F.d["pools"].append({"what": what, "center": [x, y, z], "size": [sx, sy]})


def glowworms(cx, cy, roof, r, n):
    """Glowworms on a cavern's roof: many small blue lights hanging from it."""
    for x, y in scatter(r2, (cx - r, cy - r, cx + r, cy + r), n, r * 0.09):
        if math.dist((x, y), (cx, cy)) < r:
            F.d["crystals"].append({"at": [x, y, roof], "count": 2, "size": 0.35, "color": GLOWWORM, "down": True})


# ---------------- the Weeping Gate (west) ----------------
F.add("stairs", {"what": "the Gear Stair, down from the Clockwork Deep", "from": [-1060, 0, FL + 26], "to": [-1000, 0, FL], "width": 4, "height": 5})
GG = (-960.0, 0.0)
F.hall(GG[0], GG[1], FL, 70, 30, 16, "the Weeping Gate, a hall whose walls run with water", "Weeping Gate")
F.add("blocks", {"what": "the Weeping Gate's channel", "min": [GG[0] - 35, -1.5, FL - 1.2], "max": [GG[0] + 35, 1.5, FL]})
pool("water running down the Gate's channel", GG[0], 0, FL - 0.4, 70, 3)
for dx in range(-28, 29, 14):
    for sy in (-1, 1):
        falls(GG[0] + dx, sy * 14.4, FL + 15, FL, 3)     # the weeping walls
        fire(GG[0] + dx + 7, sy * 11, FL)
F.places.append((GG[0], GG[1], FL, 35, "the Weeping Gate", "Weeping Gate"))

# ---------------- the Sluice Ways (west): a maze of cut channels ----------------
SX0, SY0, SS = -1000, -640, 32
SN = carved_grid(F, rng, SX0, SY0, 6, 14, SS, FL, "a sluice way", "Sluice Ways", width=4.0, height=7.0, room=0.15,
                 extra=0.16, skip=lambda x, y: abs(y) < 40 and x > SX0 + 2 * SS)
for x, y, z in SN:
    if rng.random() < 0.45:              # some crossings flooded knee deep
        F.add("blocks", {"what": "a flooded sluice crossing", "min": [x - 5, y - 5, FL - 0.9], "max": [x + 5, y + 5, FL]})
        pool("water in a sluice crossing", x, y, FL - 0.35, 10, 10)
    if rng.random() < 0.35:
        falls(x, y + 1.6, FL + 7, FL, 2.2)   # a spout from the roof
    elif rng.random() < 0.5:
        F.d["torches"].append([x + 1.9, y + 1.9, FL + 3.4])
F.places.append((SX0 + 2.5 * SS, SY0 + 6.5 * SS, FL, 220, "the Sluice Ways", "Sluice Ways"))
connect(F, (GG[0] - 20, -14, FL), nearest(SN, (GG[0] - 20, -60)), carved=True, radius=2.4, wander=0)

# ---------------- the Terraces (middle) ----------------
TC = (-460.0, 0.0)
TR, TH = 190.0, 82.0
F.cave(TC[0], TC[1], FL, TR, "the cavern of the Terraces", "Terraces", rough=0.18, height=TH)
NT, STEP = 8, 4.8                          # basins stepping down from north to south
TOP = FL + NT * STEP
for i in range(NT):
    y0 = TC[1] + TR - (i + 1) * (2 * TR / (NT + 1))
    y1 = y0 + 2 * TR / (NT + 1)
    z = TOP - i * STEP                    # this basin's lip
    yn = max(abs(y0 - TC[1]), abs(y1 - TC[1]))
    hw = math.sqrt(max(TR * TR - yn * yn, 0)) * 0.9 + 4     # as wide as the cavern is here
    F.add("blocks", {"what": "a terrace basin", "min": [TC[0] - TR * 1.2, y0 - 3, FL - 1], "max": [TC[0] + TR * 1.2, y1, z], "fill": True})
    F.add("blocks", {"what": "a terrace basin's water", "min": [TC[0] - hw, y0 + 1.2, z - 1.0], "max": [TC[0] + hw, y1 - 1.2, z]})
    pool("a terrace basin", TC[0], (y0 + y1) / 2, z - 0.3, hw * 2, y1 - y0 - 2.4)
    for x in range(int(TC[0] - TR + 20), int(TC[0] + TR - 20), 26):    # small falls over its lip into the next
        jx = x + r2.uniform(-8, 8)
        if math.dist((jx, y0), TC) < TR * 0.85:
            falls(jx, y0 - 1.2, z, z - STEP, r2.uniform(3, 8))
    for x in range(int(TC[0] - TR + 30), int(TC[0] + TR - 30), 40):       # glowing weed in the water, lighting it from below
        gx, gy = x + r2.uniform(-10, 10), (y0 + y1) / 2 + r2.uniform(-8, 8)
        if math.dist((gx, gy), TC) < TR * 0.85:
            F.d["glows"].append([gx, gy, z + 0.4, 0.3, 0.85, 0.95, 260, 34])
    for x in range(int(TC[0] - TR + 20 + 15 * (i % 2)), int(TC[0] + TR - 20), 30):   # lamps along every lip
        if math.dist((x, y0 + 4), TC) < TR * 0.85:
            fire(x, y0 + 2.2, z)
pool("the dark pool under the Terraces", TC[0], TC[1] - TR + 30, FL - 0.4, TR * 1.1, 20)
glowworms(TC[0], TC[1], FL + TH - 3, TR * 0.85, 420)
F.d["glows"].append([TC[0], TC[1], FL + TH - 8, *BLUE, 1400, 220])
for k in range(5):
    a = k * 2 * math.pi / 5 + 0.3
    F.d["glows"].append([TC[0] + math.cos(a) * TR * 0.5, TC[1] + math.sin(a) * TR * 0.5, FL + TH - 14, *GLOWWORM, 700, 150])
F.d["mist"].append({"what": "spray over the Terraces", "center": [TC[0], TC[1], FL + 12], "half": [TR * 0.9, TR * 0.9, 10], "density": 0.008, "color": [0.75, 0.88, 0.95]})
# a stair cut down the terraces' west side, so the basins can be climbed
F.add("stairs", {"what": "the Basin Stair, down the Terraces", "from": [TC[0] - TR * 0.55, TC[1] + TR * 0.7, TOP], "to": [TC[0] - TR * 0.55, TC[1] - TR * 0.75, FL], "width": 4, "height": 4})
F.places.append((TC[0], TC[1], FL, TR, "the Terraces", "Terraces"))
MZ = TOP - 4 * STEP - 1.0                  # the floor of the middle basin, where the ways come in
F.corridor((GG[0] + 35, 0, FL), (TC[0] - TR - 40, 0, FL), 6.0, 9.0, "the way from the Weeping Gate to the Terraces")
F.add("stairs", {"what": "the stair up into the Terraces", "from": [TC[0] - TR - 40, 0, FL], "to": [TC[0] - TR + 14, 0, MZ], "width": 5, "height": 6})
for x in range(int(GG[0] + 45), int(TC[0] - TR), 24):
    F.d["torches"] += [[x, 2.8, FL + 3.2], [x + 12, -2.8, FL + 3.2]]

# ---------------- the Rain Hall (north) ----------------
RH = (-60.0, 560.0)
F.hall(RH[0], RH[1], FL, 140, 90, 44, "the Rain Hall", "Rain Hall")
for i in range(-3, 4):
    for j in range(-2, 3):
        x, y = RH[0] + i * 20, RH[1] + j * 20
        if i == 0 and j == 0:
            continue
        F.d["pillars"].append({"at": [x, y, FL], "radius": 1.8, "height": 44})
        if (i + j) % 2 == 0:
            falls(x + 10, y, FL + 43, FL - 0.8, r2.uniform(4, 7))     # rain curtains between the columns
for j in range(-2, 3):                     # channels cut along the floor to carry the rain off
    F.add("blocks", {"what": "a rain channel", "min": [RH[0] - 70, RH[1] + j * 20 - 1.6, FL - 1.2], "max": [RH[0] + 70, RH[1] + j * 20 + 1.6, FL]})
    pool("a rain channel", RH[0], RH[1] + j * 20, FL - 0.5, 140, 3.2)
F.add("blocks", {"what": "the Rain Hall's fountain basin", "min": [RH[0] - 8, RH[1] - 8, FL - 1.5], "max": [RH[0] + 8, RH[1] + 8, FL]})
pool("the fountain basin", RH[0], RH[1], FL - 0.4, 16, 16)
F.d["rocks"].append([RH[0], RH[1], FL + 1.5, 2.6, 0.05])
falls(RH[0], RH[1], FL + 43, FL + 4, 3)
for dx in range(-60, 61, 20):
    for sy in (-1, 1):
        fire(RH[0] + dx, RH[1] + sy * 42, FL)
F.d["glows"].append([RH[0], RH[1], FL + 38, *BLUE, 900, 120])
F.d["mist"].append({"what": "the Rain Hall's spray", "center": [RH[0], RH[1], FL + 10], "half": [66, 42, 10], "density": 0.012, "color": [0.8, 0.88, 0.95]})
F.places.append((RH[0], RH[1], FL, 70, "the Rain Hall", "Rain Hall"))
connect(F, (TC[0] + 60, TC[1] + TR - 22, TOP - 1.0), (RH[0] - 70, RH[1] - 20, FL), carved=False, radius=3.4, wander=6)

# ---------------- the Drip Gardens (south) ----------------
DG = cave_maze(F, r2, (-640, -980, 160, -420), FL, 14, 120, 24, 42, "a drip garden cave", "Drip Gardens", rough=0.22,
               zvar=3.0, height=0.9)
for x, y, z, r in DG:
    for sx, sy in scatter(r2, (x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8), 16, 5):
        if math.dist((sx, sy), (x, y)) > r * 0.75:
            continue
        roof = z + r * 0.9 * 0.95
        h = r2.uniform(3, 9)
        if r2.random() < 0.5:
            F.d["spires"].append({"at": [sx, sy, roof + 2], "height": h + 2, "radius": r2.uniform(0.7, 1.4), "down": True})
        else:
            F.d["spires"].append({"at": [sx, sy, z], "height": h, "radius": r2.uniform(0.8, 1.6)})
    for k in range(3):
        a = r2.uniform(0, 6.3)
        F.d["crystals"].append({"at": [x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, z], "count": 6, "size": 0.8, "color": [0.75, 0.9, 1.0]})
    px, py = x + r * 0.25, y - r * 0.2
    F.add("blocks", {"what": "a drip pool's bed", "min": [px - r * 0.3, py - r * 0.22, z - 1.2], "max": [px + r * 0.3, py + r * 0.22, z + 0.2]})
    pool("a drip pool", px, py, z - 0.3, r * 0.6, r * 0.44)
    for k in range(3):
        a = k * 2.1 + 0.5
        fire(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, z)
    F.d["glows"].append([px, py, z + 1.0, 0.5, 0.8, 1.0, 120, 22])        # the pool lit pale blue from below
F.places.append((-240, -700, FL, 300, "the Drip Gardens", "Drip Gardens"))
connect(F, (TC[0] + 30, TC[1] - TR + 10, FL), nearest(DG, (TC[0] + 30, -500))[:3], carved=False, radius=3.4)
connect(F, nearest(DG, (-640, -600))[:3], nearest(SN, (SX0 + 5 * SS, -500)), carved=True, radius=2.6)

# ---------------- the Mirror Lake (east) ----------------
ML = (320.0, 40.0)
MR = 230.0
F.cave(ML[0], ML[1], FL, MR, "the cavern of the Mirror Lake", "Mirror Lake", rough=0.2, height=56)
for k in range(-4, 5):                    # the lake's bed, round, in slabs
    yy = ML[1] + k * MR * 0.18
    hw = math.sqrt(max((MR * 0.8) ** 2 - (k * MR * 0.18) ** 2, 0))
    F.add("blocks", {"what": "the Mirror Lake's bed", "min": [ML[0] - hw, yy - MR * 0.09, FL - 3], "max": [ML[0] + hw, yy + MR * 0.09, FL]})
    pool("the Mirror Lake", ML[0], yy, FL - 0.25, hw * 2, MR * 0.18)
ISL = (ML[0] + 40, ML[1] + 10)
F.d["rocks"].append([ISL[0], ISL[1], FL - 6, 16, 0.12])                       # the island
F.add("blocks", {"what": "the Island Shrine's floor", "min": [ISL[0] - 9, ISL[1] - 9, FL + 6], "max": [ISL[0] + 9, ISL[1] + 9, FL + 7], "fill": True})
for k in range(8):
    a = k * math.pi / 4
    F.d["pillars"].append({"at": [ISL[0] + math.cos(a) * 7, ISL[1] + math.sin(a) * 7, FL + 7], "radius": 0.8, "height": 6})
    fire(ISL[0] + math.cos(a + 0.4) * 10.5, ISL[1] + math.sin(a + 0.4) * 10.5, FL + 4.6)
F.add("blocks", {"what": "the Island Shrine's roof", "min": [ISL[0] - 8.5, ISL[1] - 8.5, FL + 13], "max": [ISL[0] + 8.5, ISL[1] + 8.5, FL + 14.4], "fill": True})
F.d["crystals"].append({"at": [ISL[0], ISL[1], FL + 7], "count": 9, "size": 1.4, "color": BLUE})
F.d["glows"].append([ISL[0], ISL[1], FL + 10, *WARM, 600, 60])
# the causeway of stepping stones from the west shore
sx, sy = ML[0] - MR * 0.76, ML[1] - 10
CS = (sx, sy)
d = math.dist((sx, sy), ISL)
for t in range(0, int(d - 14), 4):
    x = sx + (ISL[0] - sx) * t / d + r2.uniform(-0.6, 0.6)
    y = sy + (ISL[1] - sy) * t / d + math.sin(t / 30) * 6
    F.add("blocks", {"what": "a stepping stone", "min": [x - 1.4, y - 1.4, FL - 3], "max": [x + 1.4, y + 1.4, FL + 0.5], "fill": True})
    if t % 40 == 0:
        fire(x, y, FL + 0.5)
for a in range(0, 360, 20):              # lamps round the shore
    x, y = ML[0] + math.cos(math.radians(a)) * MR * 0.84, ML[1] + math.sin(math.radians(a)) * MR * 0.84
    fire(x, y, FL)
glowworms(ML[0], ML[1], FL + 54, MR * 0.8, 360)
F.d["glows"].append([ML[0], ML[1], FL + 48, *BLUE, 1200, 240])
F.places.append((ISL[0], ISL[1], FL, 12, "the Island Shrine", "Mirror Lake"))
F.places.append((ML[0], ML[1], FL, MR, "the Mirror Lake", "Mirror Lake"))
F.add("stairs", {"what": "the stair down out of the Terraces", "from": [TC[0] + TR - 14, 0, MZ], "to": [TC[0] + TR + 40, 0, FL], "width": 5, "height": 6})
F.corridor((TC[0] + TR + 40, 0, FL), (ML[0] - MR + 6, 0, FL), 6.0, 9.0, "the way from the Terraces to the Mirror Lake")
connect(F, (RH[0] + 70, RH[1] - 30, FL), (ML[0] + 20, ML[1] + MR - 20, FL), carved=False, radius=3.4)
connect(F, nearest(DG, (160, -500))[:3], (ML[0] - 40, ML[1] - MR + 20, FL), carved=False, radius=3.4)

# ---------------- the Undertow (far east), and the stair down to floor 10 ----------------
UT = (720.0, 40.0)
F.hall(UT[0] - 50, UT[1], FL, 60, 20, 22, "the way to the Undertow", "Undertow")
for dx in (-24, -8):
    for sy in (-1, 1):
        fire(UT[0] - 50 + dx, UT[1] + sy * 8, FL)
for sy in (-1, 1):
    fire(UT[0] - 24, UT[1] + sy * 12, FL)
F.add("blocks", {"what": "the Undertow's shaft", "min": [UT[0] - 22, UT[1] - 22, FL - 90], "max": [UT[0] + 22, UT[1] + 22, FL + 50], "rough": 0.8})
falls(UT[0], UT[1] + 14, FL + 48, FL - 88, 14)                                  # the Great Weeping
F.d["mist"].append({"what": "the Great Weeping's spray", "center": [UT[0], UT[1], FL - 20], "half": [20, 20, 60], "density": 0.02, "color": [0.8, 0.9, 0.98]})
F.add("stairs", {"what": "the Undertow Stair, down beside the Great Weeping", "from": [UT[0] - 18, UT[1] - 18, FL], "to": [UT[0] + 18, UT[1] - 18, FL - 30], "width": 3.5, "height": 4})
F.add("stairs", {"what": "the Undertow Stair", "from": [UT[0] + 18, UT[1] - 16, FL - 30], "to": [UT[0] + 18, UT[1] + 18, FL - 58], "width": 3.5, "height": 4})
for z in (FL, FL - 30, FL - 58):
    fire(UT[0] + 16, UT[1] - 14, z)
    fire(UT[0] - 16, UT[1] - 14, z) if z == FL else None
for z in (FL + 30, FL - 20, FL - 50):
    F.d["glows"].append([UT[0] + 12, UT[1] + 18, z, *BLUE, 250, 40])
F.d["glows"].append([UT[0], UT[1], FL - 80, *BLUE, 900, 90])
F.places.append((UT[0], UT[1], FL, 22, "the Undertow", "Undertow"))
F.places.append((UT[0] + 18, UT[1] + 18, FL - 58, 6, "the Undertow Stair: the way down to floor 10", "Undertow"))
F.corridor((ML[0] + MR - 6, UT[1], FL), (UT[0] - 80, UT[1], FL), 5.0, 8.0, "the way from the Mirror Lake to the Undertow")

# ---------------- views for pictures ----------------
F.d["views"].update({
    "weeping-gate": {"eye": [GG[0] - 30, 0, FL + 1.7], "look": [GG[0] + 20, 0, FL + 4]},
    "sluice-ways": {"eye": [SN[20][0], SN[20][1], FL + 1.7], "look": [SN[20][0], SN[20][1] + 30, FL + 2.5], "float": True},
    "terraces": {"eye": [TC[0] + 10, TC[1] + TR * 0.86, TOP + 14], "look": [TC[0] - 10, TC[1] - 40, FL + 4], "float": True},
    "rain-hall": {"eye": [RH[0] - 62, RH[1] - 36, FL + 1.7], "look": [RH[0], RH[1], FL + 10]},
    "drip-gardens": {"eye": [DG[0][0] - DG[0][3] * 0.6, DG[0][1] + DG[0][3] * 0.2, DG[0][2] + 2.5], "look": [DG[0][0] + 10, DG[0][1] - 4, DG[0][2] + 4], "float": True},
    "mirror-lake": {"eye": [CS[0] + 2, CS[1], FL + 2.2], "look": [ISL[0], ISL[1], FL + 8], "float": True},
    "undertow": {"eye": [UT[0] - 17, UT[1] - 12, FL + 3], "look": [UT[0] + 2, UT[1] + 12, FL - 36], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-9.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"sea": ["Swamp", "Shell", "Current", "Drift", "Song"], "elementals": ["Water", "Ice"], "reptiles": ["Serpent", "Tide"], "spirits": ["Noise", "Haunt"], "ooze": ["Jelly", "Shadow"], "plants": ["Bloom", "Spore"], "insects": ["Dust"], "undead": ["Rot"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-8"
G.campers = [("ferryman", "human"), ("apothecary", "elf"), ("fishmonger", "beastfolk")]
START = (-1057, 0, FL + 24.7)
go = G.bend([(SX0, SY0, SX0 + 5 * SS, SY0 + 13 * SS, 9, 150), (-1000, -40, -900, -16, 0, 100)])
# the Basin Stair, built lip by lip down the Terraces, and the Undertow Stair, built round its shaft's walls (stairs cut in open air were no stairs)
G.d["stairs"] = [q for q in G.d["stairs"] if not q["what"].startswith(("the Basin Stair", "the Undertow Stair"))]
for i in range(NT):
    y0, z = TC[1] + TR - (i + 1) * (2 * TR / (NT + 1)), TOP - i * STEP
    G.steps((TC[0] - 84, y0 - 2.5, z), (TC[0] - 84, y0 - 12.5, z - STEP), 4, z - STEP - 1, "the Basin Stair, down the Terraces", landing=2.5); fire(TC[0] - 81, y0 - 1, z)
B_ = FL - 90
G.fill(UT[0] - 23, UT[1] - 20, B_, UT[0] - 17.6, UT[1] + 12, FL, "the Undertow Stair's ledge", built=True)
G.steps((UT[0] - 17.6, UT[1] - 18, FL), (UT[0] + 16, UT[1] - 18, FL - 17), 4, B_, "the Undertow Stair, down beside the Great Weeping", landing=3)
G.fill(UT[0] + 15.5, UT[1] - 21, B_, UT[0] + 21, UT[1] - 14.5, FL - 17, "the Undertow Stair's turn", built=True)
G.steps((UT[0] + 18, UT[1] - 14.5, FL - 17), (UT[0] + 18, UT[1] + 15, FL - 34), 4, B_, "the Undertow Stair", landing=1)
G.fill(UT[0] + 13, UT[1] + 14.5, B_, UT[0] + 21.5, UT[1] + 21.5, FL - 34, "the Undertow Stair's last landing", built=True)
for j in range(-2, 3): G.fill(RH[0] - 70, RH[1] + j * 20 - 1.7, FL - 2, RH[0] + 70, RH[1] + j * 20 + 1.7, FL - 0.75, "a rain channel's bed")
FOAM, DEEP_ = [0.55, 0.85, 1.0], [0.08, 0.2, 0.28]

# ---- the Drowned Choir (north-west): the guardian's hall
G.district("the Drowned Choir", "a vaulted hall 640 ft long, knee-deep, two rows of stone singers with water running from their mouths", "blue, from the water", "the Organ of Pipes", (-560, 500, FL, 70, "the Drowned Choir"), ("sea", "spirits"))
CH = (-560, 500)
G.vaulted(CH[0], CH[1], FL, 196, 72, 44, "the Drowned Choir", along="x", bay=16, lamps=[0.5, 0.8, 1.0], every=2)
G.dig(CH[0] - 92, CH[1] - 13, FL - 0.8, CH[0] + 60, CH[1] + 13, FL + 1, "the Choir's flooded nave"); pool("the Choir's flooded nave", CH[0] - 16, CH[1], FL - 0.25, 152, 26)
for k in range(10):   # the singers: robed figures of stone, mouths open, along both sides of the nave
    x = CH[0] - 80 + k * 14
    for e in (-1, 1):
        y = CH[1] + e * 15.6
        G.put("spires", {"at": [x, y, FL - 0.3], "height": 7.5, "radius": 1.7}); G.put("rocks", [x, y, FL + 6.6, 0.95, 0.05]); falls(x, y - e * 1.3, FL + 6.4, FL - 0.4, 0.8)
zt = G.dais(CH[0] + 82, CH[1], FL, 22, 40, 5, "the Choir's high step")
for k in range(9):   # the organ: pipes the water falls down and sings in
    y = CH[1] - 14 + k * 3.5; t = 14 + 12 * (1 - abs(k - 4) / 4.5); G.put("pillars", {"at": [CH[0] + 90, y, zt], "radius": 1.2, "height": t})
    if k % 2: falls(CH[0] + 88, y, zt + t - 3, zt, 1.0)
G.roof_light(CH[0] + 70, CH[1], FL + 34, FOAM, 1500, 120); G.roof_light(CH[0] - 40, CH[1], FL + 36, FOAM, 900, 120)
G.guardian(CH[0] + 60, CH[1] - 20, FL, 30, "the Mother of the Choir, a Sea Queen who taught the statues every note they have", "sea", "the high step of the Drowned Choir")
G.way([(-520, 170, TOP - 1), (-540, 230, TOP - 14), (-566, 300, TOP - 30), (-580, 380, FL + 2), (-580, 440, FL), (-580, 466, FL)], "the way down from the highest Terrace to the Choir", r=2.8)
G.way([(RH[0] - 66, RH[1] + 10, FL), (-200, 590, FL), (-300, 560, FL), (-400, 530, FL), (-460, 514, FL)], "the singers' passage, from the Rain Hall to the Choir", cut=True, width=4.4, hgt=5.5, lamps=FOAM, gap=32)
G.nook([(-658, 520, FL), (-690, 540, FL), (-716, 530, FL - 3), (-740, 548, FL - 3)], "the Choir's missing singer, no bigger than your hand", FOAM)

# ---- the Black Cisterns (south-east): the floor's store of water, in halls without a lamp
G.district("the Black Cisterns", "three carved cisterns, the largest 330 ft long, their columns standing in black water, a causeway without a rail across each", "truly dark", "the Third Cistern", (430, -520, FL, 60, "the Black Cisterns"), ("sea", "ooze"))
CI = [(380, -420, 80, 64, 15), (520, -500, 96, 70, 18), (420, -640, 100, 84, 24)]
for n_, (x, y, w, l, hh) in enumerate(CI):
    what = ("the First Cistern", "the Second Cistern", "the Third Cistern")[n_]
    G.hall(x, y, FL, w, l, hh, what)
    G.dig(x - w / 2 + 6, y - l / 2 + 6, FL - 5, x + w / 2 - 6, y + l / 2 - 6, FL + 1, f"{what}'s basin"); G.put("pools", {"what": f"{what}'s black water", "center": [x, y, FL - 0.7], "size": [w - 11, l - 11], "color": DEEP_})
    G.stone_bridge((x - w / 2 + 5, y), (x + w / 2 - 5, y), FL, 3, f"{what}'s causeway", rail=False, thick=6)
    for i in range(int((w - 24) / 14) + 1):
        for e in (-0.27, 0.27): G.put("pillars", {"at": [x - (w - 24) / 2 + i * 14, y + e * l, FL - 5], "radius": 1.3, "height": hh + 5})
    for e in (-1, 1): G.steps((x - w / 2 + 8, y + e * (l / 2 - 6.5), FL), (x - w / 2 + 14, y + e * (l / 2 - 6.5), FL - 2.6), 2.4, FL - 5, f"{what}'s steps down into the water", landing=2.5)
G.way([(418, -426, FL), (440, -440, FL), (474, -482, FL)], "the overflow, first cistern to second", cut=True, width=3.4)
G.way([(500, -533, FL), (490, -560, FL), (462, -590, FL), (452, -600, FL)], "the overflow, second cistern to third", cut=True, width=3.4)
G.put("glows", [464, -640, FL + 3, 0.4, 0.9, 0.7, 90, 26, 0]); G.put("crystals", {"at": [464, -668, FL], "count": 6, "size": 0.8, "color": [0.4, 0.9, 0.7]})
G.lair(424, -620, FL, 40, "sea", "Giant Octopus", "one thing, in all three cisterns", 3)
G.d["lairs"][-1]["at"] = [464, -636, FL]
G.way([(ML[0] + 10, ML[1] - MR + 14, FL), (346, -230, FL), (372, -300, FL), (378, -360, FL), (380, -390, FL)], "the way from the Mirror Lake to the Cisterns", cut=True, width=4, hgt=5)
q = min(DG, key=lambda w: math.dist(w[:2], (200, -820))); G.way([(372, -650, FL), (320, -690, FL), (260, -760, FL), tuple(q[:3])], "the drain from the Third Cistern to the Drip Gardens", r=2.4)
G.reward(384, -676, FL, "the drowned keeper's ledger: every drop, for a thousand years", FOAM)

# ---- the Breathing Pools (north-east): hot springs, and somewhere dry
G.district("the Breathing Pools", "a cavern 750 ft long of white stone bowls that fill, sigh and empty", "pale, bright through steam", "the Sleeping Geyser", (520, 480, FL, 60, "the Breathing Pools"), ("elementals", "plants"))
G.cavern(FL, [(420, 420, 50, 30), (490, 470, 64, 38), (570, 480, 56, 34), (630, 420, 44, 28)], "the Breathing Pools", rough=0.14)
for k, (x, y, r) in enumerate(((412, 424, 13), (450, 452, 9), (478, 490, 16), (520, 456, 11), (536, 506, 12), (580, 470, 15), (628, 424, 13))):
    for j in range(12):
        a = j / 12 * 6.283
        if j != (k * 5) % 12: G.put("rocks", [x + r * math.cos(a), y + r * math.sin(a), FL, 1.5, 0.15])   # a bowl's rim, one gap in it
    G.dig(x - r * 0.68, y - r * 0.68, FL - 1.1, x + r * 0.68, y + r * 0.68, FL + 0.5, "a breathing pool", 0.4); pool("a breathing pool", x, y, FL - 0.35, r * 1.4, r * 1.4)
    G.put("glows", [x, y, FL + 1.5, 0.55, 0.95, 0.95, 260, 34, 0]); G.put("mist", {"what": "the pool's breath", "center": [x, y, FL + 5], "half": [r * 0.5, r * 0.5, 6], "density": 0.02, "color": [0.9, 0.95, 0.95]})
for x, y in ((440, 430), (510, 480), (600, 460)): G.roof_light(x, y, FL + 26, [0.8, 0.95, 1.0], 700, 100)
G.lair(500, 440, FL, 18, "elementals", "Undine", "bathers, and they were here first")
G.way([(ML[0] + 70, ML[1] + MR - 16, FL), (396, 300, FL), (404, 350, FL), (410, 384, FL)], "the way from the Mirror Lake to the Breathing Pools", r=2.8)
G.way([(RH[0] + 66, RH[1] + 14, FL), (80, 590, FL), (180, 570, FL), (290, 500, FL), (380, 440, FL)], "the warm draught from the Rain Hall", r=2.6)
G.dist = "the Breathing Pools"; G.cavern(FL + 2, [(690, 470, 18, 9)], "the Warm Shelf", label=False); G.way([(660, 440, FL), (672, 452, FL), (684, 464, FL + 2)], "the way up to the Warm Shelf", r=2.0)
G.camp(690, 470, FL + 2, "the Warm Shelf, a safe camp", seats=4)
G.shortcut([(UT[0] - 60, UT[1] + 9, FL), (664, 110, FL), (680, 220, FL), (690, 330, FL), (694, 456, FL + 2)], "the bathers' stair", "a bar on the Warm Shelf's side", r=2.0)

G.exit(UT[0] + 18, UT[1] + 18, FL - 34, "the Undertow Stair, behind the Great Weeping", "floor 10", ("the sluice-wheel behind the Choir's organ, that turns the Great Weeping aside", (CH[0] + 94.5, CH[1] - 17, FL)), facing=90)
G.d["unreached"] += [{"box": [UT[0] - 24, UT[1] - 24, UT[0] + 24, UT[1] + 24], "below": FL - 1, "why": "the Undertow's shaft beside its stair"}]

# ---- who lives where
G.district("the Weeping Gate", "a hall whose walls run with water", "firelit", "the channel", None, ())
G.district("the Sluice Ways", "a maze of cut channels, some flooded, water spouting from the roof", "mostly dark", "the spouts", None, ("sea", "ooze"))
G.lair(*go(SN[30]), 6, "ooze", "Mirror Gel", "a clear place in the water")
G.district("the Terraces", "eight basins stepping down a cavern under a sky of glowworms", "blue", "the Basin Stair", None, ("elementals", "insects"))
G.lair(TC[0] + 60, TC[1] - TR + 40, FL, 16, "insects", "Mothkin", "they farm the glowworms")
G.district("the Rain Hall", "a columned hall where it has never stopped raining", "firelit through rain", "the fountain", None, ("spirits", "elementals"))
G.lair(RH[0] + 40, RH[1] + 30, FL, 12, "spirits", "Haunt Lord", "whoever the rain is for")
G.district("the Drip Gardens", "caverns full of stalactites, a pool under each", "dim blue", "the first garden", None, ("plants", "sea"))
G.lair(*DG[4][:3], 22, "plants", "Lily Maiden", "she waters the stones")
G.lair(*DG[9][:3], 22, "sea", "Frogman", "a village of three, and a drum")
G.district("the Mirror Lake", "a lake 1,200 ft across, so still it holds the glowworms twice", "blue", "the Island Shrine", None, ("reptiles", "sea"))
G.lair(ML[0] - 60, ML[1] + MR * 0.85, FL, 14, "reptiles", "Tempest Wyrm", "the only ripple")
G.district("the Undertow", "a shaft with a river falling down it", "blue spray", "the Great Weeping", None, ("sea",))
G.rename({"Weeping Gate": "the Weeping Gate", "Sluice Ways": "the Sluice Ways", "Terraces": "the Terraces", "Rain Hall": "the Rain Hall", "Drip Gardens": "the Drip Gardens", "Mirror Lake": "the Mirror Lake", "Undertow": "the Undertow"})
G.view("drowned-choir", (CH[0] - 90, CH[1] - 4, FL + 1.7), (CH[0] + 40, CH[1] + 1, FL + 10))
G.view("black-cisterns", (372, -640, FL + 1.7), (420, -632, FL + 1), "torch")
G.view("breathing-pools", (400, 398, FL + 1.7), (490, 474, FL + 5))
for p in G.d["places"]:
    if "the way down to floor 10" in p["what"]: p["at"][2] = FL - 34
G.finish("neverdeep-floor-9", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
