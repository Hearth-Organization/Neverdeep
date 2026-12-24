"""Writes Neverdeep's floor 14, the Silk Halls (data/labyrinths/neverdeep-floor-14.json): about a mile across, halls a
colony of giant weavers has strung with silk for longer than anyone remembers. Strands cross every chasm, cocoons hang
from every roof, and the silk itself gives off a faint violet light.

python3 floor14.py [neverdeep repo dir]

  The Silk Landing (north-east): the Moonwell Stair from the Silver Wood comes down into a cave half closed with silk.
  The Web Chasm (middle): a chasm a third of a mile long and 400 ft deep, crossed by silk strands at every height, so
      the way over is a different strand each time; one stone arch still stands across it. The floor's landmark.
  The Hanging Larder (west): a cavern whose roof is hung with hundreds of cocoons on long threads.
  The Egg Chamber (south-west): a round cave full of great pale eggs, light glowing inside some of them.
  The Spinning Galleries (south-east): carved halls the weavers took over, their doorways curtained with silk.
  The Weaver's Throne (south): a vast cavern with a web as wide as the cavern spun across its middle, and the way down
      to floor 15 at its far side.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 14: the Silk Halls", 0.8, 1414)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.14, 0.12, 0.17]
F.d["bounce"] = 0.85
F.d["haze"] = [0.3, 0.24, 0.4, 0.0014]
F.d["rock_tint"] = [0.66, 0.62, 0.7]
F.d["stone_tint"] = [0.8, 0.76, 0.84]
F.d["stone_scale"] = 1.0
rng = F.rng
r2 = random.Random(141414)
FL = -800.0
SILK = [0.85, 0.75, 1.0]
VIOLET = [0.7, 0.5, 1.0]
LAMP = [1.0, 0.72, 0.45]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def strand(a, b, width=1.4, what="a silk strand"):
    """A strand of silk strung between two points: it sags like a rope bridge, and you can walk it."""
    F.add("bridges", {"what": what, "from": list(a), "to": list(b), "width": width, "silk": True})


def cocoon(x, y, z, size):
    """A cocoon: a pale bundle wrapped round and round, hanging from a thread."""
    for k in range(3):
        F.d["rocks"].append([x, y, z + (k - 1) * size * 0.7, size * (1.0 - abs(k - 1) * 0.25), 0.15])


def hang(x, y, top, z, size):
    F.d["ropes"].append({"top": [x, y, top], "length": top - (z + size * 1.4)})
    cocoon(x, y, z, size)


# ---------------- the Silk Landing (north-east) ----------------
SL = (546.0, 560.0)
F.cave(SL[0], SL[1], FL, 26, "the Silk Landing", "Silk Landing", rough=0.22, height=20)
F.add("stairs", {"what": "the Moonwell Stair, down from the Silver Wood", "from": [546.0, 624.0, FL + 20], "to": [546.0, 584.0, FL], "width": 4, "height": 5})
F.places.append((546.0, 624.0, FL + 20, 6, "the Moonwell Stair: the way up to floor 13", "Silk Landing"))
for k in range(5):
    a = k / 5 * math.tau
    strand((SL[0] + math.cos(a) * 18, SL[1] + math.sin(a) * 18, FL + 12), (SL[0] + math.cos(a + 2.2) * 18, SL[1] + math.sin(a + 2.2) * 18, FL + 14), 0.5)
glow(SL[0], SL[1], FL + 12, SILK, 350, 30)
fire(SL[0] - 6, SL[1] + 10, FL)
fire(SL[0] + 6, SL[1] + 10, FL)

# ---------------- the Web Chasm (middle) ----------------
CX, CY0, CY1, CWD = 0.0, -300.0, 300.0, 70.0
CD = 120.0                                       # its depth
y = CY0
while y <= CY1:
    for z in (FL - 90, FL - 50, FL - 12):
        F.add("rooms", {"what": "the Web Chasm", "at": [CX + r2.uniform(-4, 4), y, z], "radius": CWD / 2 + r2.uniform(-3, 4), "rough": 0.25})
    y += 24
F.places.append((CX, 0, FL, 300, "the Web Chasm", "Web Chasm"))
CH = []
for k in range(26):                             # strands across, at every height
    y = CY0 + 20 + k * 22 + r2.uniform(-6, 6)
    z = FL - r2.choice([0, 0, 0, 14, 30, 48, 70])
    a = (CX - CWD / 2 + 8, y + r2.uniform(-12, 12), z)
    b = (CX + CWD / 2 - 8, y + r2.uniform(-12, 12), z + r2.uniform(-6, 6))
    strand(a, b, 1.2 if z < FL else 1.6)
    CH.append((a, b))
    glow((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 1.5, SILK, 60, 12)
for k in range(30):                             # strands along it, down it, every which way
    y0, y1 = r2.uniform(CY0, CY1), r2.uniform(CY0, CY1)
    strand((CX + r2.uniform(-28, 28), y0, FL - r2.uniform(0, 90)), (CX + r2.uniform(-28, 28), y1, FL - r2.uniform(0, 90)), 0.4)
F.add("arches", {"what": "the Old Arch, the one stone way across", "at": [CX, 40, FL], "facing": [1, 0], "width": 8, "height": 6})
solid("the Old Arch's span", CX - CWD / 2 - 4, 36, FL - 6, CX + CWD / 2 + 4, 44, FL)
for k in range(12):
    glow(CX, CY0 + 30 + k * 50, FL - 100, VIOLET, 500, 55)          # the deep glows violet
    glow(CX + r2.choice((-30, 30)), CY0 + 40 + k * 50, FL + 14, SILK, 300, 40)
for side in (-1, 1):                            # paths along both rims, lamps on posts
    F.corridor((CX + side * (CWD / 2 + 4), CY0, FL), (CX + side * (CWD / 2 + 4), CY1, FL), 8.0, 10.0, "the rim path")
    for k in range(10):
        fire(CX + side * (CWD / 2 + 6), CY0 + 20 + k * 62, FL)

# ---------------- the Hanging Larder (west) ----------------
HL = (-520.0, 180.0)
F.cave(HL[0], HL[1], FL, 95, "the Hanging Larder", "Hanging Larder", rough=0.22, height=46)
for k in range(140):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 85)
    x, y = HL[0] + math.cos(a) * d, HL[1] + math.sin(a) * d
    top = FL + 48 - d * 0.22
    hang(x, y, top, r2.uniform(FL + 5, top - 8), r2.uniform(0.8, 1.6))
for k in range(10):
    a = k / 10 * math.tau
    glow(HL[0] + math.cos(a) * 55, HL[1] + math.sin(a) * 55, FL + 30, SILK, 800, 60)
glow(HL[0], HL[1], FL + 36, VIOLET, 1600, 90)
for k in range(5):
    fire(HL[0] + r2.uniform(-60, 60), HL[1] + r2.uniform(-60, 60), FL)

# ---------------- the Egg Chamber (south-west) ----------------
EC = (-480.0, -460.0)
F.cave(EC[0], EC[1], FL, 60, "the Egg Chamber", "Egg Chamber", rough=0.2, height=30)
for x, y in scatter(random.Random(1402), (EC[0] - 50, EC[1] - 50, EC[0] + 50, EC[1] + 50), 60, 8):
    if math.hypot(x - EC[0], y - EC[1]) > 50:
        continue
    s = r2.uniform(1.6, 2.6)
    F.d["rocks"].append([x, y, FL + s * 0.8, s, 0.02])
    F.d["rocks"].append([x, y, FL + s * 1.7, s * 0.8, 0.02])
    if r2.random() < 0.3:
        glow(x, y, FL + s * 3.0, VIOLET, 60, 9)
for k in range(8):
    a = k / 8 * math.tau
    strand((EC[0] + math.cos(a) * 54, EC[1] + math.sin(a) * 54, FL + 20), (EC[0], EC[1], FL + 28), 0.5)
glow(EC[0], EC[1], FL + 24, VIOLET, 1000, 60)

# ---------------- the Spinning Galleries (south-east) ----------------
SG = carved_grid(F, random.Random(1403), 320, -780, 9, 9, 32, FL, "a spinning gallery", "Spinning Galleries", width=4.0, height=7.0, room=0.45)
for x, y, z in SG:
    if r2.random() < 0.5:
        F.d["mist"].append({"what": "a curtain of silk", "center": [x + 3, y, z + 3.5], "half": [0.4, 2.2, 3.5], "density": 0.18, "color": [0.92, 0.88, 1.0]})
    glow(x, y, z + 5, SILK, 60, 13)
    if r2.random() < 0.3:
        fire(x - 2, y + 2, z)
    if r2.random() < 0.25:
        hang(x + 2, y - 2, z + 7, z + 3, 0.7)
F.places.append((450, -650, FL, 130, "the Spinning Galleries", "Spinning Galleries"))

# ---------------- the Weaver's Throne (south) ----------------
WT = (40.0, -620.0)
WZ = FL - 10
F.cave(WT[0], WT[1], WZ, 110, "the Weaver's Throne", "Weaver's Throne", rough=0.22, height=60)
for k in range(24):                             # the great web: spokes from the middle to the walls ...
    a = k / 24 * math.tau
    strand((WT[0], WT[1], WZ + 30), (WT[0] + math.cos(a) * 100, WT[1] + math.sin(a) * 100, WZ + 22 + 10 * math.sin(a * 3)), 0.5)
for ring in range(1, 9):                        # ... and rings round them
    rr = ring * 11
    for k in range(24):
        a, b = k / 24 * math.tau, (k + 1) / 24 * math.tau
        za = WZ + 30 - (30 - 22) * rr / 100
        strand((WT[0] + math.cos(a) * rr, WT[1] + math.sin(a) * rr, za), (WT[0] + math.cos(b) * rr, WT[1] + math.sin(b) * rr, za), 0.35)
F.d["rocks"].append([WT[0], WT[1], WZ + 31, 3.0, 0.1])     # the knot at its middle, where the weaver waits
glow(WT[0], WT[1], WZ + 34, VIOLET, 1800, 90)
for k in range(10):
    a = k / 10 * math.tau
    glow(WT[0] + math.cos(a) * 80, WT[1] + math.sin(a) * 80, WZ + 40, SILK, 900, 70)
    fire(WT[0] + math.cos(a + 0.3) * 70, WT[1] + math.sin(a + 0.3) * 70, WZ)
for k in range(40):
    a, d = r2.uniform(0, math.tau), r2.uniform(20, 100)
    cocoon(WT[0] + math.cos(a) * d, WT[1] + math.sin(a) * d, WZ + 1.2, r2.uniform(0.7, 1.3))
F.add("stairs", {"what": "the Weaver's Stair, down to floor 15", "from": [WT[0], WT[1] - 100, WZ], "to": [WT[0], WT[1] - 160, WZ - 36], "width": 5, "height": 6})
F.places.append((WT[0], WT[1] - 160, WZ - 36, 6, "the Weaver's Stair: the way down to floor 15", "Weaver's Throne"))

# ---------------- the ways between ----------------
def link(a, b, radius=3.4):
    F.burrow(a, b, radius=radius, rough=0.22, wander=8)


link((SL[0] - 24, SL[1], FL), (CX + CWD / 2 + 4, CY1, FL), 3.6)
link((CX - CWD / 2 - 4, 200, FL), (HL[0] + 92, HL[1], FL), 3.6)
link((CX - CWD / 2 - 4, -250, FL), (EC[0] + 58, EC[1] + 20, FL), 3.6)
link((CX + CWD / 2 + 4, -260, FL), nearest(SG, (320, -520)), 3.4)
link((CX, CY0 - 8, FL), (WT[0], WT[1] + 108, WZ), 4.0)
link((EC[0] + 30, EC[1] - 52, FL), (WT[0] - 105, WT[1], WZ), 3.6)
link(nearest(SG, (320, -780)), (WT[0] + 105, WT[1] - 20, WZ), 3.4)
link((HL[0], HL[1] - 92, FL), (EC[0], EC[1] + 58, FL), 3.6)
link((SL[0], SL[1] - 24, FL), nearest(SG, (580, -520)), 3.6)
for p in [(-230, 520), (250, 350), (-240, -140), (260, -40), (620, 120), (-700, -100)]:   # small webbed caves off the ways
    F.cave(p[0], p[1], FL, 16, "a webbed cave", "Silk Halls", rough=0.22, height=15)
    for k in range(4):
        a = r2.uniform(0, math.tau)
        strand((p[0] + math.cos(a) * 12, p[1] + math.sin(a) * 12, FL + 8), (p[0] - math.cos(a) * 12, p[1] - math.sin(a) * 12, FL + 10), 0.4)
    hang(p[0] + 3, p[1], FL + 15, FL + 5, 1.0)
    glow(p[0], p[1], FL + 9, SILK, 220, 24)
link((-230, 520 - 16, FL), (HL[0] + 40, HL[1] + 88, FL), 3.0)
link((-230 + 16, 520, FL), (CX - CWD / 2 - 4, 290, FL), 3.0)
link((250 - 16, 350, FL), (CX + CWD / 2 + 4, 330, FL), 3.0)
link((250, 350 + 16, FL), (SL[0] - 20, SL[1] - 10, FL), 3.0)
link((-240 + 16, -140, FL), (CX - CWD / 2 - 4, -140, FL), 3.0)
link((260 - 16, -40, FL), (CX + CWD / 2 + 4, -40, FL), 3.0)
link((620, 120 + 16, FL), (SL[0] + 10, SL[1] - 24, FL), 3.0)
link((620, 120 - 16, FL), nearest(SG, (600, -520)), 3.0)
link((-700, -100 + 16, FL), (HL[0] - 60, HL[1] - 70, FL), 3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "silk-landing": {"eye": [SL[0] + 4, SL[1] + 16, FL + 1.7], "look": [SL[0], SL[1] - 20, FL + 6]},
    "web-chasm": {"eye": [CX + 4, 40, FL + 2.5], "look": [CX, -160, FL - 45], "float": True},
    "old-arch": {"eye": [CX + CWD / 2 + 3, 40, FL + 1.7], "look": [CX - CWD / 2, 40, FL]},
    "hanging-larder": {"eye": [HL[0] + 52, HL[1] - 12, FL + 3], "look": [HL[0], HL[1], FL + 20], "float": True},
    "egg-chamber": {"eye": [EC[0] + 40, EC[1] + 20, FL + 2.5], "look": [EC[0], EC[1], FL + 3], "float": True},
    "spinning-galleries": {"eye": [SG[40][0], SG[40][1], FL + 3], "look": [SG[49][0], SG[49][1], FL + 3], "float": True},
    "weavers-throne": {"eye": [WT[0], WT[1] + 95, WZ + 3], "look": [WT[0], WT[1], WZ + 28], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-14.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"crawlers": ["Weaver", "Hunter", "Colony"], "insects": ["Dust", "Silk", "Blade", "Swarm"], "spirits": ["Haunt", "Noise"], "undead": ["Hunger", "Bone"], "constructs": ["Strings"], "ooze": ["Sticky"], "goblin-kin": ["Knife"]}
G.facing_in, G.came_from = 270, "neverdeep-floor-13"
G.campers = [("dyer", "elf"), ("weaver", "human"), ("rope maker", "beastfolk")]
START = (546, 620.5, FL + 18.2)
go = G.bend([(320, -780, 576, -524, 12, 170)])
# the chasm's walls opened on to its rim paths, the strands you can walk tied to the rims, the deep ones only to look at
for y0, y1 in ((CY0 + 8, 35.5), (44.5, CY1 - 8)):
    for e in (-1, 1): G.dig(CX + e * 27, y0, FL, CX + e * 38, y1, FL + 9, "the Web Chasm's open lip", 0.7)
for b in G.d["bridges"]:
    if b.get("silk") and b["width"] >= 1:
        if b["from"][2] > FL - 1:
            b["from"][0], b["to"][0], b["to"][2] = CX - 37, CX + 37, FL
        else: b["width"] = 0.8
G.fill(CX - 39, 36, FL - 6, CX + 39, 44, FL, "the Old Arch's span", built=True)
for e in (-1, 1): G.fill(CX + e * 35.6, CY0 + 4, FL - 3, CX + e * 43, CY1 - 4, FL, "the Web Chasm's rim path", built=True)
G.d["unreached"] += [{"box": [CX - 46, CY0 - 46, CX + 46, CY1 + 46], "below": FL - 1.5, "why": "the Web Chasm: a deadly drop"},
                     {"box": [EC[0] - 62, EC[1] - 62, EC[0] + 62, EC[1] + 62], "above": FL + 1.2, "why": "the tops of the eggs"}]

# ---- the Great Loom (east): what the silk was for
G.district("the Great Loom", "a vaulted hall 600 ft long with one loom in it, and one cloth on the loom, 200 ft wide and not finished", "violet, through the cloth", "the Cloth", (372, 60, FL, 70, "the Great Loom"), ("crawlers", "constructs", "insects"))
LM = (372, 60)
G.vaulted(LM[0], LM[1], FL, 90, 184, 46, "the Great Loom", along="y", bay=16, lamps=[0.8, 0.6, 1.0], every=2)
for y in (LM[1] - 60, LM[1] + 60):   # the loom: four posts, two beams, heddles between
    for e in (-1, 1): G.put("pillars", {"at": [LM[0] + e * 20, y, FL], "radius": 1.8, "height": 30})
    G.fill(LM[0] - 22, y - 1.5, FL + 27, LM[0] + 22, y + 1.5, FL + 30, "the Great Loom's beam", built=True)
for k in range(17): G.put("bridges", {"what": "a warp thread of the Great Loom", "from": [LM[0] - 18 + k * 2.25, LM[1] - 60, FL + 26], "to": [LM[0] - 18 + k * 2.25, LM[1] + 60, FL + 26], "width": 0.5, "silk": True})
for k in range(9): G.put("mist", {"what": "the Cloth, hanging unfinished", "center": [LM[0], LM[1] - 52 + k * 6.5, FL + 14 + 0.6 * k], "half": [17, 0.35, 10 - 0.6 * k], "density": 0.12, "color": [0.8 - 0.03 * k, 0.6 + 0.03 * k, 1.0]})
for k in range(5): G.put("glows", [LM[0], LM[1] - 56 + k * 28, FL + 20, *VIOLET, 700, 60, 0])
for k in range(6): cocoon(LM[0] + (-1) ** k * 34, LM[1] - 70 + k * 26, FL + 1.4, 1.6)
G.dais(LM[0], LM[1] + 80, FL, 26, 14, 3, "the shuttle's step")
G.lair(LM[0], LM[1] - 20, FL, 30, "crawlers", "Fate Spinner", "she works the pedals; she doesn't choose the pattern", 4)
G.way([(CX + 42, 120, FL), (110, 130, FL), (200, 110, FL), (280, 80, FL), (330, 70, FL)], "the weft road, from the chasm to the Great Loom", r=3)
G.way([(372, 150, FL), (380, 220, FL), (430, 330, FL), (490, 450, FL), (528, 540, FL)], "the thread road, from the Landing to the Great Loom", r=2.8)
q = go(nearest(SG, (400, -524))); G.way([(372, -30, FL), (380, -120, FL), (400, -260, FL), (404, -400, FL), q], "the way from the Great Loom to the Spinning Galleries", r=2.6)
G.nook([(416, 100, FL), (460, 110, FL), (500, 90, FL - 4), (520, 60, FL - 5)], "a shuttle carved from a tooth, threaded, still warm", SILK)

# ---- the Moth Graves (north-west): dark, soft underfoot
G.district("the Moth Graves", "a black cavern 900 ft long, its floor a yard deep in shed wings, the wall between it and the web full of holes", "truly dark", "the Last Lamp Moth", (-430, 520, FL, 60, "the Moth Graves"), ("insects", "undead"))
G.cavern(FL, [(-330, 470, 46, 22), (-410, 520, 62, 30), (-500, 560, 60, 28), (-580, 520, 44, 20)], "the Moth Graves", rough=0.17)
for k in range(44):   # drifts of wings: low pale mounds
    c = ((-330, 470, 46), (-410, 520, 62), (-500, 560, 60), (-580, 520, 44))[k % 4]; a = k * 2.4; r = c[2] * (0.2 + 0.6 * ((k * 5) % 9) / 9); s = 2.2 + (k % 4) * 0.7
    G.put("rocks", [c[0] + r * math.cos(a), c[1] + r * math.sin(a), FL - s * 0.66, s, 0.12])
for k in range(7): G.put("ropes", {"top": [-540 + k * 32, 540 + 14 * math.sin(k * 2), FL + 24], "length": 9 + k % 3}); cocoon(-540 + k * 32, 540 + 14 * math.sin(k * 2), FL + 12 - k % 3, 1.3)
G.put("glows", [-500, 566, FL + 16, 1.0, 0.85, 0.5, 110, 26, 0]); G.put("crystals", {"what": "the Last Lamp Moth", "at": [-500, 566, FL + 25], "count": 3, "size": 0.9, "color": [1.0, 0.85, 0.5], "down": True})
G.lair(-506, 548, FL, 30, "insects", "Moth of the Silver Moon", "the one that got through the web, and the wings of everyone who didn't", 0)
G.vista((-318, 462, FL + 1.7), (-500, 566, FL + 16), "one small warm light high up in the dark, turning")
G.way([(-246, 520, FL), (-270, 500, FL), (-292, 486, FL)], "a hole in the web, into the Moth Graves", r=2.4)
G.way([(HL[0] - 10, HL[1] + 90, FL), (-560, 340, FL), (-580, 420, FL), (-582, 484, FL)], "the way from the Hanging Larder to the Moth Graves", r=2.8)
G.nook([(-616, 530, FL), (-650, 550, FL), (-676, 536, FL + 4), (-684, 510, FL + 5)], "a jar of the dust that lets you walk past a web unfelt", [1.0, 0.85, 0.5])

# ---- the Cutters' Rest: the only room on the floor without a strand in it
G.district("the Cutters' Rest", "a dry cave swept clean, knives hung by the door", "firelit", "the knives", None, ())
G.cavern(FL + 1, [(650, 470, 20, 10)], "the Cutters' Rest", label=False); G.way([(SL[0] + 18, SL[1] - 10, FL), (590, 520, FL), (630, 488, FL + 1)], "the way to the Cutters' Rest", r=2.1)
G.camp(652, 470, FL + 1, "the Cutters' Rest, a safe camp", seats=4)
G.shortcut([(LM[0] + 40, LM[1] + 40, FL), (470, 190, FL), (560, 320, FL), (620, 420, FL), (640, 456, FL + 1)], "the cutters' line", "a rope gate, knotted on the Rest's side", r=2.0)

# ---- the Weaver's Throne: the guardian's hall, and the stair behind her
G.district("the Weaver's Throne", "a cavern 720 ft across with a web as wide as it is", "violet", "the Great Web", (WT[0], WT[1], WZ, 60, "the Weaver's Throne"), ("crawlers",))
G.guardian(WT[0], WT[1], WZ, 60, "the First Weaver, a Silk Queen who was here before the labyrinth and wove the first of it", "crawlers", "under the knot of the Great Web")
G.exit(WT[0], WT[1] - 158, WZ - 35, "the Weaver's Stair, behind the Great Web", "floor 15", ("the Great Loom's locked treadle: free it, and the web over the stair unravels", (LM[0] + 8, LM[1] + 80, FL + 0.9)), facing=270)

G.d["unreached"].append({"box": [CX - 46, CY0 - 46, CX + 46, CY1 + 46], "above": FL + 9, "why": "cracks high in the Web Chasm's walls"})
# ---- who lives where
G.district("the Silk Landing", "a cave half closed with silk", "firelit through silk", "the stair", None, ())
G.district("the Web Chasm", "a chasm a third of a mile long, crossed by strands at every height and one stone arch", "violet from below", "the Old Arch", None, ("crawlers", "insects"))
G.lair(CX + 39, -170, FL, 5, "crawlers", "Thread Witch", "a toll taken on every strand")
G.district("the Hanging Larder", "a cavern hung with hundreds of cocoons", "pale and violet", "the lowest cocoon", None, ("crawlers", "undead"))
G.lair(HL[0] + 20, HL[1] - 40, FL, 28, "undead", "Great Wendigo", "something got into the larder and has been eating from the bottom up")
G.district("the Egg Chamber", "a round cave full of pale eggs, some of them lit", "violet", "the lit eggs", None, ("crawlers",))
G.lair(EC[0] + 4, EC[1] + 2, FL, 24, "crawlers", "Nest Queen", "don't")
G.district("the Spinning Galleries", "carved halls curtained with silk", "dim, violet", "the curtains", None, ("constructs", "crawlers", "goblin-kin"))
G.lair(*go(SG[30]), 6, "constructs", "Master of Strings", "the galleries' foreman, on strings of his own")
G.lair(*go(SG[66]), 6, "goblin-kin", "Thousand-Cut Oni", "thread-cutters who stopped asking")
G.rename({"Silk Landing": "the Silk Landing", "Web Chasm": "the Web Chasm", "Hanging Larder": "the Hanging Larder", "Egg Chamber": "the Egg Chamber", "Spinning Galleries": "the Spinning Galleries", "Weaver's Throne": "the Weaver's Throne", "Silk Halls": "the Silk Landing"})
G.view("great-loom", (LM[0] - 6, LM[1] - 84, FL + 1.7), (LM[0], LM[1], FL + 14))
G.view("moth-graves", (-440, 520, FL + 1.7), (-500, 562, FL + 12), "torch")
G.view("throne-from-the-floor", (WT[0] + 30, WT[1] + 70, WZ + 1.7), (WT[0], WT[1], WZ + 24))
G.finish("neverdeep-floor-14", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
