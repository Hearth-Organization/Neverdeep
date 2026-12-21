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
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
