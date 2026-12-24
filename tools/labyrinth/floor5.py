"""Writes Neverdeep's floor 5, the Cinder Forge, at full size (data/labyrinths/neverdeep-floor-5.json): about a
mile across, the fire-works of an older people, dug below the Drowned Colonnade.

python3 floor5.py [neverdeep repo dir]

  The Forge (east, hand-made: data/labyrinths/parts/floor-5-cinder-forge.json): the tunnel from floor 4 comes out high
      over a lake of molten rock; rope bridges cross to the forge's island and on to the tunnel east, the way to floor
      6. A side way off the tunnel stairs down into the rest of the floor.
  The Ash Halls (middle): carved workrooms joined by passages, fire still burning in their furnaces. Landmark: the
      Hammer Hall, a great hall of columns with a channel of molten rock down its length, the Great Anvil at one end
      and the Furnace Mouth at the other.
  The Steam Grotto (south): floor 4's Whirlpool pours down a shaft on to hot rock; the cave fills with steam.
  The Lava Tubes (south-west): a maze of natural tubes, molten rock still pooling in some of their caves.
  The Ember Chasm (west): a long cavern split by a chasm, molten rock far below, three stone bridges across it.
  The Obsidian Caves (north): caves of black glass, red crystals in them. Landmark: the Glass Cathedral.
  The Glassworks (far west): carved lanes of glass workshops. Landmark: the Glass Furnace.
  The Giant's Steps (north-west): columns of black rock standing up out of a lake of molten rock.
  The Ash Wastes (far south): vast caverns drifted deep in grey ash, smoking vents. Landmark: the Ember Tree.
  The Bellows (north-east): smooth wind-worn tubes and caves. Landmark: the Great Bellows, a machine as big as a house
      that blew the whole forge.
  The Quench Halls (south-east): steaming pools where blades were quenched. Landmark: the Great Quench and its racks.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-5-cinder-forge.json"))
F = Floor("The Neverdeep, floor 5: the Cinder Forge", 0.8, 505, base)
F.solid = True   # full size: no hollows left in the rock under the caves
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
rng = F.rng
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "remains", "mist", "arches", "pillars", "braziers", "stairs",
          "halls", "blocks", "rooms", "lava", "falls"):
    F.d.setdefault(k, [])
FL = -200.0
FIRE = [1.0, 0.55, 0.2]
LAVA_GLOW = [1.0, 0.42, 0.1]


def fire(x, y, z):
    F.d["braziers"].append([x, y, z, *FIRE])


def lava_pool(x, y, z, w, l, what):
    """Molten rock in a basin cut into the floor (its surface a little below the floor)."""
    F.add("blocks", {"what": what, "min": [x - w / 2, y - l / 2, z - 2.0], "max": [x + w / 2, y + l / 2, z]})
    F.d["lava"].append({"what": what, "center": [x, y, z - 0.7], "size": [w, l]})


F.places.append((280, 35, -140, 60, "the Forge", "Forge"))

# ---------------- the way down from the tunnel ----------------
F.corridor((210, 35, -134.5), (210, -40, -134.5), 4.0, 5.0, "a side way south off the tunnel")
F.add("stairs", {"what": "the long stair down, first flight", "from": [210, -40, -134.5], "to": [210, -110, -167], "width": 4, "height": 5})
F.add("blocks", {"what": "the long stair's landing", "min": [206, -116, -167], "max": [216, -104, -162]})
F.add("stairs", {"what": "the long stair down, second flight", "from": [210, -110, -167], "to": [150, -110, FL], "width": 4, "height": 5})
fire(212.2, 30, -134.5)
fire(212.2, -108, -167)

# ---------------- the Ash Halls (middle) ----------------
AX0, AY0, S = -30, -178, 34
nodes = [(AX0 + i * S, AY0 + j * S, FL) for i in range(6) for j in range(6)]
HX0, HY0, HX1, HY1 = 14, -122, 96, -64      # the Hammer Hall
furnaces = []
inside = lambda x, y, m=0: HX0 - m <= x <= HX1 + m and HY0 - m <= y <= HY1 + m
for x, y, z in nodes:
    if inside(x, y):
        continue
    w, l, h = rng.uniform(12, 20), rng.uniform(12, 20), rng.uniform(7, 11)
    F.add("blocks", {"what": "an ash-hall workroom", "min": [x - w / 2, y - l / 2, z], "max": [x + w / 2, y + l / 2, z + h]})
    if rng.random() < 0.6:   # a furnace: fire on the floor against a wall
        side = rng.choice((-1, 1))
        fire(x + side * (w / 2 - 1.2), y, z)
        furnaces.append((x + side * (w / 2 - 1.2), y, x))
    F.places.append((x, y, z, 8, "the Ash Halls", "Ash Halls"))
links = maze(rng, nodes, extra=0.18, max_len=S * 1.05)
for a, b in links:
    F.corridor(nodes[a], nodes[b], 4.0, 5.0, "an ash-hall passage")
# the Hammer Hall
F.add("blocks", {"what": "the Hammer Hall", "min": [HX0, HY0, FL], "max": [HX1, HY1, FL + 28]})
for x in range(22, 92, 12):
    for y in (HY0 + 10, HY1 - 10):
        F.d["pillars"].append({"at": [x, y, FL + 1], "radius": 1.7, "height": 0})
cy = (HY0 + HY1) / 2
lava_pool(63, cy, FL, 52, 4, "the molten channel down the Hammer Hall")
F.add("blocks", {"what": "the Great Anvil's dais", "min": [18, cy - 9, FL], "max": [32, cy + 9, FL + 1.2], "fill": True})
F.add("blocks", {"what": "the Great Anvil", "min": [21, cy - 3, FL + 1.2], "max": [29, cy + 3, FL + 4.5], "fill": True})
F.add("blocks", {"what": "the Great Anvil's face", "min": [19, cy - 4, FL + 4.5], "max": [31, cy + 4, FL + 6.2], "fill": True})
F.add("blocks", {"what": "the Furnace Mouth", "min": [HX1, cy - 7, FL], "max": [HX1 + 8, cy + 7, FL + 12]})
lava_pool(HX1 + 4, cy, FL, 7, 13, "the Furnace Mouth's fire bed")
F.d["glows"].append([HX1 + 4, cy, FL + 6, 1.0, 0.5, 0.15, 1500, 100])
for x in range(22, 92, 12):
    fire(x, HY0 + 3, FL); fire(x, HY1 - 3, FL)
F.d["mist"].append({"what": "smoke under the Hammer Hall's roof", "center": [55, cy, FL + 22], "half": [40, 28, 6], "density": 0.01, "color": [1.0, 0.6, 0.4]})
F.places.append((55, cy, FL, 30, "the Hammer Hall", "Ash Halls"))
F.places.append((25, cy, FL + 1.2, 5, "the Great Anvil", "Ash Halls"))

# ---------------- the Steam Grotto (south) ----------------
sg = (-90, -200, FL)
F.cave(sg[0], sg[1], FL, 26, "the Steam Grotto", "Steam Grotto", rough=0.25, height=34)
F.add("blocks", {"what": "the Whirlpool's shaft from floor 4", "min": [sg[0] - 6, sg[1] - 6, FL + 28], "max": [sg[0] + 6, sg[1] + 6, -139], "rough": 1.4})
F.d["falls"].append({"top": [sg[0], sg[1], FL + 58], "bottom": FL - 0.6, "width": 8})
F.add("blocks", {"what": "the Steam Grotto's pool", "min": [sg[0] - 11, sg[1] - 11, FL - 1.5], "max": [sg[0] + 11, sg[1] + 11, FL]})
F.d["pools"].append({"what": "the Steam Grotto's pool", "center": [sg[0], sg[1], FL - 0.6], "size": [22, 22]})
F.d["mist"].append({"what": "steam off the hot rock", "center": [sg[0], sg[1], FL + 8], "half": [24, 24, 9], "density": 0.03, "color": [0.95, 0.85, 0.8]})
for a in range(0, 360, 60):   # cracks of molten rock round the pool, where the water hisses
    x, y = sg[0] + math.cos(math.radians(a)) * 17, sg[1] + math.sin(math.radians(a)) * 17
    lava_pool(x, y, FL, 2.4, 2.4, "a hot crack by the Steam Grotto's pool")
F.places.append((sg[0], sg[1], FL, 26, "the Steam Grotto, under floor 4's Whirlpool", "Steam Grotto"))
F.tunnel((sg[0] + 24, sg[1] + 8, FL), (AX0, AY0, FL), radius=3.0, carved=True, wander=4)

# ---------------- the Lava Tubes (south-west) ----------------
T = []
for x, y in scatter(rng, (-430, -340, -140, -120), 18, 38):
    if math.dist((x, y), sg[:2]) < 50:
        continue
    z = FL + rng.uniform(-3, 3)
    r = rng.uniform(6, 10)
    F.cave(x, y, z, r, "a lava-tube cave", "Lava Tubes", rough=0.3, height=r * 1.1)
    T.append((x, y, z))
    if rng.random() < 0.3:
        lava_pool(x, y, z, r, r * 0.8, "molten rock pooled in a tube")
    else:
        F.d["crystals"].append({"at": [x + r * 0.5, y, z], "count": 4, "size": 0.9, "color": [1.0, 0.35, 0.1]})
for i, j in maze(rng, T, extra=0.25, max_len=90):
    F.burrow(T[i], T[j], radius=2.8, rough=0.3, wander=5)
F.burrow((sg[0] - 24, sg[1], FL), min(T, key=lambda p: math.dist(p[:2], sg[:2])), radius=3.0, wander=4)

# ---------------- the Ember Chasm (west) ----------------
EX, EY0, EY1 = -330, -100, 160
F.add("blocks", {"what": "the Ember Chasm's cavern", "min": [EX - 50, EY0, FL], "max": [EX + 50, EY1, FL + 30], "rough": 1.0})
F.add("blocks", {"what": "the Ember Chasm", "min": [EX - 8, EY0 + 6, FL - 70], "max": [EX + 8, EY1 - 6, FL + 1], "rough": 1.6})
F.d["lava"].append({"what": "molten rock at the chasm's bottom", "center": [EX, (EY0 + EY1) / 2, FL - 66], "size": [16, EY1 - EY0 - 12]})
for y in (-40, 40, 110):
    F.add("blocks", {"what": "a stone bridge over the Ember Chasm", "min": [EX - 11, y - 2, FL - 3], "max": [EX + 11, y + 2, FL], "fill": True})
    fire(EX - 10, y + 2.6, FL); fire(EX + 10, y - 2.6, FL)
F.d["falls"].append({"what": "molten rock pouring into the chasm", "top": [EX + 9, 0, FL + 24], "bottom": FL - 66, "width": 5, "glow": LAVA_GLOW})
F.d["mist"].append({"what": "lit smoke rising from the chasm", "center": [EX, (EY0 + EY1) / 2, FL - 20], "half": [10, 120, 40], "density": 0.008, "color": [1.0, 0.55, 0.3]})
for y in range(EY0 + 20, EY1 - 10, 45):   # the molten rock's light, thrown up the chasm's walls and the roof
    F.d["glows"].append([EX, y, FL - 14, 1.0, 0.42, 0.12, 700, 70])
    F.d["glows"].append([EX, y + 22, FL + 31, 1.0, 0.45, 0.15, 450, 75])
F.places.append((EX, 30, FL, 60, "the Ember Chasm", "Ember Chasm"))
F.burrow(max(T, key=lambda p: -p[0] + p[1]), (EX - 20, EY0 + 4, FL), radius=3.0, wander=5)
F.tunnel((EX + 50, -60, FL), (AX0, AY0 + 5 * S, FL), radius=3.0, carved=True, wander=8)

# ---------------- the Obsidian Caves (north) ----------------
RED = [1.0, 0.22, 0.12]
DEEP_RED = [0.42, 0.07, 0.035]   # the Cathedral's big crystals, dimmer so they keep their colour
O = []
for x, y in scatter(rng, (-280, 150, 120, 420), 16, 50):
    z = FL + rng.uniform(-2, 4)
    r = rng.uniform(9, 15)
    F.cave(x, y, z, r, "an obsidian cave", "Obsidian Caves", rough=0.18, height=r * 1.3)
    O.append((x, y, z))
    for _ in range(rng.randint(1, 3)):
        a = rng.uniform(0, 6.283)
        F.d["crystals"].append({"at": [x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, z], "count": 6, "size": rng.uniform(1.2, 2.2), "color": RED})
gc = (-60, 300, FL)
F.cave(gc[0], gc[1], FL, 32, "the Glass Cathedral", "Obsidian Caves", rough=0.15, height=46)
for a in range(0, 360, 40):
    x, y = gc[0] + math.cos(math.radians(a)) * 17, gc[1] + math.sin(math.radians(a)) * 17
    F.d["crystals"].append({"at": [x, y, FL], "count": 10, "size": 4.5, "color": DEEP_RED})
    F.d["crystals"].append({"at": [x * 0.6 + gc[0] * 0.4, y * 0.6 + gc[1] * 0.4, FL + 40], "count": 7, "size": 3.0, "color": DEEP_RED, "down": True})
F.d["crystals"].append({"at": [gc[0], gc[1], FL], "count": 14, "size": 6.5, "color": DEEP_RED})   # the great cluster in the middle
F.d["glows"].append([gc[0], gc[1], FL + 41, 1.0, 0.3, 0.15, 1600, 90])
F.places.append((gc[0], gc[1], FL, 32, "the Glass Cathedral", "Obsidian Caves"))
O.append(gc)
for i, j in maze(rng, O, extra=0.25, max_len=110):
    F.burrow(O[i], O[j], radius=3.0, rough=0.2, wander=6)
F.tunnel((AX0 + 2 * S, AY0 + 5 * S, FL), min(O, key=lambda p: math.dist(p[:2], (AX0 + 2 * S, AY0 + 5 * S))), radius=3.0, carved=True, wander=6)
F.burrow((EX, EY1 - 6, FL), min(O, key=lambda p: math.dist(p[:2], (EX, EY1))), radius=3.0, wander=6)

# ================= the outer floor (a mile across): drawn from a second stream, so the middle stays as it was ======
import random  # noqa: E402
r2 = random.Random(5055)
for k in ("torches", "bridges", "spires"):
    F.d.setdefault(k, [])

# ---------------- the Glassworks (far west): where the old people blew and poured glass ----------------
GLASS = [[0.25, 0.85, 0.8], [1.0, 0.55, 0.2], [0.55, 0.4, 1.0]]
GWN = carved_grid(F, r2, -1080, -320, 9, 11, 56, FL, "a glassworks passage", "Glassworks", width=4.0, height=5.0, room=0.0)
for x, y, z in GWN:
    if r2.random() < 0.6:
        w, l = r2.uniform(16, 26), r2.uniform(14, 22)
        F.add("blocks", {"what": "a glassmaker's workshop", "min": [x - w / 2, y - l / 2, z], "max": [x + w / 2, y + l / 2, z + 9]})
        lava_pool(x - w / 2 + 3, y, z, 3.5, 3.5, "a glassmaker's furnace")
        for _ in range(r2.randint(2, 4)):   # glass left cooling on the benches
            F.d["crystals"].append({"at": [x + r2.uniform(-w / 3, w / 3), y + r2.uniform(-l / 3, l / 3), z], "count": 5, "size": r2.uniform(0.8, 1.6), "color": r2.choice(GLASS)})
gf = (-800, 0)
F.cave(gf[0], gf[1], FL, 30, "the Glass Furnace, a great kiln", "Glassworks", rough=0.08, height=34)
lava_pool(gf[0], gf[1], FL, 14, 14, "the Glass Furnace's fire bed")
F.d["glows"].append([gf[0], gf[1], FL + 30, 1.0, 0.55, 0.2, 1500, 80])
for a in range(0, 360, 40):
    F.d["crystals"].append({"at": [gf[0] + math.cos(math.radians(a)) * 20, gf[1] + math.sin(math.radians(a)) * 20, FL], "count": 7, "size": 2.6, "color": GLASS[(a // 40) % 3]})
F.places.append((gf[0], gf[1], FL, 20, "the Glass Furnace", "Glassworks"))
F.places.append((-830, -40, FL, 260, "the Glassworks", "Glassworks"))
connect(F, (gf[0] + 30, gf[1], FL), nearest(GWN, (gf[0] + 60, gf[1])), carved=True)
connect(F, (gf[0] - 30, gf[1], FL), nearest(GWN, (gf[0] - 60, gf[1])), carved=True)
connect(F, (EX - 50, 0, FL), nearest(GWN, (EX - 120, 0)), carved=True)
connect(F, min(T, key=lambda p: p[0]), nearest(GWN, (-600, -300)), carved=False)

# ---------------- the Giant's Steps (north): basalt columns standing out of a lake of molten rock ----------------
gsx, gsy = -250, 760
F.cave(gsx, gsy, FL - 10, 150, "the Giant's Steps, a cavern of basalt columns", "Giant's Steps", rough=0.2, height=50)
F.d["lava"].append({"what": "the lake round the Giant's Steps", "center": [gsx, gsy, FL - 9.5], "size": [300, 300]})
STEP = []
hx = 0
for i in range(-22, 23):
    for j in range(-22, 23):
        x, y = gsx + i * 6.2 + (j % 2) * 3.1, gsy + j * 5.4
        if math.dist((x, y), (gsx, gsy)) > 125 or r2.random() < 0.42:
            continue
        top = FL + r2.uniform(-3.0, 0.6)
        F.add("blocks", {"what": "a basalt column", "min": [x - 2.6, y - 2.4, FL - 12], "max": [x + 2.6, y + 2.4, top], "fill": True})
        STEP.append((x, y, top))
for x, y, z in r2.sample(STEP, 40):
    F.d["braziers"].append([x, y, z, *FIRE]) if r2.random() < 0.25 else None
F.d["glows"].append([gsx, gsy, FL + 36, 1.0, 0.45, 0.15, 1600, 220])
F.d["mist"].append({"what": "heat haze over the lake", "center": [gsx, gsy, FL - 4], "half": [120, 120, 6], "density": 0.004, "color": [1.0, 0.55, 0.3]})
F.places.append((gsx, gsy, FL, 120, "the Giant's Steps", "Giant's Steps"))
for (ax, ay) in ((gsx, gsy - 150), (gsx + 150, gsy), (gsx - 150, gsy)):   # landings at the lake's edge
    F.add("blocks", {"what": "a landing by the lake", "min": [ax - 12, ay - 12, FL - 12], "max": [ax + 12, ay + 12, FL], "fill": True})
connect(F, (gsx, gsy - 150, FL), nearest(O, (gsx, gsy - 300)), carved=False, radius=3.2)
connect(F, (gsx + 150, gsy, FL), (gc[0] + 10, gc[1] + 30, FL), carved=False, radius=3.2)

# ---------------- the Ash Wastes (far south): a vast cavern drifted deep in grey ash ----------------
AW = []
for x, y in scatter(r2, (-900, -1020, 250, -420), 11, 230):
    rr, h = r2.uniform(80, 120), r2.uniform(26, 40)
    F.cave(x, y, FL, rr, "the Ash Wastes", "Ash Wastes", rough=0.3, height=h)
    AW.append((x, y, FL))
    for px, py in scatter(r2, (x - rr * 0.7, y - rr * 0.7, x + rr * 0.7, y + rr * 0.7), 30, 8):   # drifts of ash
        F.d["rocks"].append([px, py, FL, r2.uniform(1.0, 2.6)])
    for _ in range(3):   # vents breathing hot smoke
        vx, vy = x + r2.uniform(-rr, rr) * 0.5, y + r2.uniform(-rr, rr) * 0.5
        lava_pool(vx, vy, FL, 2.0, 2.0, "a smoking vent")
        F.d["mist"].append({"what": "smoke rising from a vent", "center": [vx, vy, FL + h / 2], "half": [2.5, 2.5, h / 2], "density": 0.05, "color": [0.6, 0.55, 0.5]})
    F.d["glows"].append([x, y, FL + h + 1, 1.0, 0.6, 0.35, 1000, 150])
for i, j in maze(r2, AW, extra=0.3, max_len=330):
    F.burrow(AW[i], AW[j], radius=3.6, wander=10)
et = max(AW, key=lambda c: -c[1] + c[0] * 0.2)
for k in range(7):   # the Ember Tree: a dead tree of black rock, embers glowing on its branches
    a = k * 2 * math.pi / 7
    F.d["spires"].append({"at": [et[0] + math.cos(a) * 1.5, et[1] + math.sin(a) * 1.5, FL], "height": 14 + (k % 3) * 3, "radius": 1.0})
F.d["spires"].append({"at": [et[0], et[1], FL], "height": 12, "radius": 2.4})
for k in range(9):
    a = k * 2 * math.pi / 9
    F.d["crystals"].append({"at": [et[0] + math.cos(a) * 4, et[1] + math.sin(a) * 4, FL + 12 + (k % 3) * 2], "count": 4, "size": 0.9, "color": [1.0, 0.4, 0.1]})
F.d["glows"].append([et[0], et[1], FL + 15, 1.0, 0.45, 0.12, 500, 40])
F.places.append((et[0], et[1], FL, 8, "the Ember Tree", "Ash Wastes"))
F.places.append((-320, -720, FL, 400, "the Ash Wastes", "Ash Wastes"))
connect(F, min(T, key=lambda p: p[1]), nearest(AW, (-300, -420)), carved=False, radius=3.2)
connect(F, nearest(GWN, (-700, -330)), nearest(AW, (-700, -450)), carved=True)

# ---------------- the Bellows (north-east): wind tubes that feed the forge's fires, and the Great Bellows ----------------
# a maze of wide, smooth tubes the wind has worn, small caves where they meet; all of them lead in the end to the
# Great Bellows, a machine as big as a house that the old smiths built to blow the whole forge
BW = []
for x, y in scatter(r2, (450, 160, 960, 820), 20, 72):
    z = FL + r2.uniform(-3, 3)
    r = r2.uniform(6, 10)
    F.cave(x, y, z, r, "a wind cave", "Bellows", rough=0.12, height=r * 1.2)
    BW.append((x, y, z))
    if r2.random() < 0.45:
        fire(x, y, z)
    if r2.random() < 0.4:
        F.d["mist"].append({"what": "dust blowing through", "center": [x, y, z + 3], "half": [r, r, 3], "density": 0.025, "color": [0.75, 0.6, 0.5]})
for i, j in maze(r2, BW, extra=0.3, max_len=120):
    F.burrow(BW[i], BW[j], radius=4.2, rough=0.06, wander=4)   # smooth, wind-worn
gb = (720, 500, FL)
F.hall(gb[0], gb[1], FL, 64, 44, 30, "the hall of the Great Bellows", "Bellows")
F.add("blocks", {"what": "the hall of the Great Bellows: its floor", "min": [gb[0] - 32, gb[1] - 22, FL - 2], "max": [gb[0] + 32, gb[1] + 22, FL], "fill": True})
for k, (z0, tilt) in enumerate(((FL + 4, 0), (FL + 12, 3))):   # the two great boards, the upper one lifted at its far end
    F.add("blocks", {"what": "a board of the Great Bellows", "min": [gb[0] - 20, gb[1] - 10, z0], "max": [gb[0] + 8, gb[1] + 10, z0 + 1.4], "fill": True})
    F.add("blocks", {"what": "a board of the Great Bellows, its raised end", "min": [gb[0] + 8, gb[1] - 10, z0 + tilt * 0.5], "max": [gb[0] + 18, gb[1] + 10, z0 + 1.4 + tilt], "fill": True})
for k in range(5):   # the leather sides between the boards, in folds
    z0, inset = FL + 5.4 + k * 1.32, (0.0 if k % 2 else 1.3)
    F.add("blocks", {"what": "a fold of the Great Bellows' leather", "min": [gb[0] - 20 + inset, gb[1] - 10 + inset, z0], "max": [gb[0] + 16 - inset, gb[1] + 10 - inset, z0 + 1.32], "fill": True})
F.add("blocks", {"what": "the Great Bellows' nozzle", "min": [gb[0] - 30, gb[1] - 2.5, FL + 6], "max": [gb[0] - 20, gb[1] + 2.5, FL + 10], "fill": True})
for dx in (-16, -4, 8):   # the frame it hangs in, and chains to the roof
    for dy in (-12, 12):
        F.d["pillars"].append({"at": [gb[0] + dx, gb[1] + dy, FL], "radius": 1.1, "height": 30})
for dx in range(-28, 29, 14):
    for dy in (-19, 19):
        fire(gb[0] + dx, gb[1] + dy, FL)
F.d["glows"].append([gb[0], gb[1], FL + 26, 1.0, 0.55, 0.25, 1400, 70])
F.places.append((gb[0], gb[1], FL, 20, "the Great Bellows", "Bellows"))
F.places.append((700, 480, FL, 260, "the Bellows", "Bellows"))
F.tunnel((gb[0] - 32, gb[1], FL), (gb[0] - 120, gb[1] - 40, FL), radius=4.0, carved=True, wander=3)   # the Wind Road, west
connect(F, (gb[0] - 120, gb[1] - 40, FL), nearest(BW, (gb[0] - 140, gb[1] - 60)), carved=False, radius=4.0)
for side in ((gb[0] + 32, gb[1]), (gb[0], gb[1] + 22), (gb[0], gb[1] - 22)):
    connect(F, (*side, FL), nearest(BW, (side[0] + (side[0] - gb[0]) * 2, side[1] + (side[1] - gb[1]) * 2)), carved=False, radius=4.2)
connect(F, nearest(BW, (450, 300)), nearest(O, (130, 330)), carved=False, radius=3.4)   # to the Obsidian Caves

# ---------------- the Quench Halls (south-east): hot pools where the blades were quenched, under steam ----------------
QH = carved_grid(F, r2, 470, -680, 10, 8, 48, FL, "a quench hall passage", "Quench Halls", width=6.0, height=7.0, room=0.0)
for x, y, z in QH:
    if r2.random() < 0.4:
        F.add("blocks", {"what": "a quenching room", "min": [x - 9, y - 9, FL], "max": [x + 9, y + 9, FL + 8]})
        F.add("blocks", {"what": "a quenching pool", "min": [x - 4, y - 4, FL - 1.4], "max": [x + 4, y + 4, FL]})
        F.d["pools"].append({"what": "a quenching pool", "center": [x, y, FL - 0.5], "size": [8, 8]})
        F.d["mist"].append({"what": "steam off a quenching pool", "center": [x, y, FL + 3], "half": [8, 8, 3], "density": 0.04, "color": [0.95, 0.9, 0.85]})
        fire(x - 7, y + 7, FL); fire(x + 7, y - 7, FL)
    elif r2.random() < 0.3:
        fire(x, y, FL)
gq = (QH[len(QH) // 2][0] + 24, QH[len(QH) // 2][1] + 24, FL)
F.hall(gq[0], gq[1], FL, 56, 34, 16, "the Great Quench", "Quench Halls")
F.add("blocks", {"what": "the Great Quench's pool", "min": [gq[0] - 22, gq[1] - 5, FL - 2], "max": [gq[0] + 22, gq[1] + 5, FL]})
F.d["pools"].append({"what": "the Great Quench's pool", "center": [gq[0], gq[1], FL - 0.6], "size": [44, 10]})
F.d["mist"].append({"what": "steam over the Great Quench", "center": [gq[0], gq[1], FL + 5], "half": [26, 14, 4], "density": 0.018, "color": [0.95, 0.88, 0.82]})
for dx in range(-24, 25, 8):   # racks of stone where the blades cooled, a fire by each
    for dy in (-12, 12):
        x, y = gq[0] + dx, gq[1] + dy
        for ex in (-1.6, 1.6):   # two stone uprights and a bar across, the blades hung from it
            F.add("blocks", {"what": "a stone rack", "min": [x + ex - 0.6, y - 0.7, FL], "max": [x + ex + 0.6, y + 0.7, FL + 3.2], "fill": True})
        F.add("blocks", {"what": "a stone rack's bar", "min": [x - 2.2, y - 0.7, FL + 1.8], "max": [x + 2.2, y + 0.7, FL + 3.2], "fill": True})
        if dx % 16 == 0:
            fire(gq[0] + dx + 4, gq[1] + dy * 1.3, FL)
for dx in (-30, 30):   # molten rock in channels at each end, to heat the water
    lava_pool(gq[0] + dx * 0.88, gq[1], FL, 3.0, 12, "a channel of molten rock heating the Great Quench")
F.d["glows"].append([gq[0], gq[1], FL + 12, 1.0, 0.6, 0.35, 280, 50])
F.places.append((gq[0], gq[1], FL, 20, "the Great Quench", "Quench Halls"))
F.places.append((690, -510, FL, 230, "the Quench Halls", "Quench Halls"))
connect(F, nearest(QH, (470, -500)), nearest(AW, (300, -480)), carved=True)   # west to the Ash Wastes
connect(F, nearest(QH, (620, -340)), nearest(BW, (620, 160)), carved=True, wander=10)   # north past the forge to the Bellows

# ---------------- views ----------------
fr = next(f for f in furnaces if f[0] > nodes[0][0] + 1)
lt = next(t for t in T if any(l.get("what") == "molten rock pooled in a tube" and math.dist(l["center"][:2], t[:2]) < 1 for l in F.d["lava"]))
F.d["views"].update({
    "hammer": {"eye": [88, cy + 6, FL + 2], "look": [20, cy, FL + 5]},
    "anvil": {"eye": [40, cy - 8, FL + 2], "look": [25, cy, FL + 4]},
    "ash-halls": {"eye": [fr[2] + (fr[2] - fr[0]) * 0.7, fr[1] - 3, FL + 1.7], "look": [fr[0], fr[1], FL + 1.5]},
    "steam": {"eye": [sg[0] + 22, sg[1] + 10, FL + 1.7], "look": [sg[0], sg[1], FL + 9]},
    "tubes": {"eye": [lt[0] + 7, lt[1] + 3, lt[2] + 1.7], "look": [lt[0], lt[1], lt[2]]},
    "chasm": {"eye": [EX + 10, 66, FL + 5], "look": [EX - 1, -30, FL - 12], "float": True},
    "cathedral": {"eye": [gc[0] + 13.2, gc[1] - 4.8, FL + 1.7], "look": [gc[0] - 10, gc[1] + 3, FL + 9]},
})
F.d["views"].update({
    "glassworks": {"eye": [gf[0] + 18, gf[1] - 6, FL + 1.7], "look": [gf[0], gf[1], FL + 6]},
    "giants-steps": {"eye": [gsx, gsy - 112, FL + 3.4], "look": [gsx, gsy - 20, FL - 4], "float": True},
    "ash-wastes": {"eye": [et[0] - 30, et[1] - 16, FL + 1.7], "look": [et[0], et[1], FL + 8]},
    "great-bellows": {"eye": [gb[0] + 28, gb[1] - 16, FL + 1.7], "look": [gb[0] - 6, gb[1], FL + 8]},
    "great-quench": {"eye": [gq[0] - 21, gq[1] - 8.5, FL + 1.7], "look": [gq[0] + 10, gq[1] - 3, FL + 1.5]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-5.json"

# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"elementals": ["Fire", "Earth"], "reptiles": ["Flame", "Scale", "Dragonblood"], "beasts": ["Night", "Wing"], "crawlers": ["Stinger"], "sea": ["Shell"], "constructs": ["Golem", "Gears"], "oddities": ["Glass"], "undead": ["Rot", "Bone"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-4"
G.campers = [("smith's hand", "dwarf"), ("trader", "human"), ("brewer", "dwarf")]
START = (224, 35, -134.0)
G.d["unreached"] += [{"box": [215, -30, 345, 100], "below": -142, "why": "the lake of molten rock under the forge"},
                     {"box": [EX - 14, EY0, EX + 14, EY1], "below": FL - 4, "why": "the Ember Chasm: molten rock"},
                     {"box": [gsx - 165, gsy - 165, gsx + 165, gsy + 165], "below": FL - 4, "why": "the shore under the Giant's Steps, below the columns"}]
G.d["unreached"].append({"box": [205, -40, 355, 110], "above": -133, "why": "shelves of rock high on the forge cavern's walls"})
G.fill(203, 19, -178, 217.5, 50, -146, "rock under the forge's ledge: its floor")
next(u for u in G.d["unreached"] if "Giant's Steps" in u["why"]).update(below=FL + 14, why="columns of the Giant's Steps too high or too far apart to step to, and the shore below")
# one path that does cross the Giant's Steps: columns close enough to stride between, from the south landing to the
# middle, and on from there to the landings east and west
for path_ in ([(0, -140), (-30, -92), (12, -44), (-10, 8)], [(-10, 8), (48, 26), (88, 6), (140, 0)], [(-10, 8), (-62, 30), (-96, 14), (-140, 0)]):
    for a, b in zip(path_, path_[1:]):
        n = max(1, round(math.dist(a, b) / 4.6))
        for k in range(n + 1):
            x, y = gsx + a[0] + (b[0] - a[0]) * k / n, gsy + a[1] + (b[1] - a[1]) * k / n
            G.dig(x - 3.2, y - 3.2, FL - 0.6, x + 3.2, y + 3.2, FL + 5, "the path over the Giant's Steps")
            G.fill(x - 2.7, y - 2.5, FL - 12, x + 2.7, y + 2.5, FL - 0.5 + 0.35 * math.sin(k * 1.3), "a basalt column of the path", built=False)
            if k % 4 == 2: fire(x + 1.8, y + 1.6, FL - 0.2)
for ax, ay in ((gsx, gsy - 144), (gsx + 144, gsy), (gsx - 144, gsy)):
    G.dig(ax - 11, ay - 11, FL, ax + 11, ay + 11, FL + 6, "a landing by the lake, cleared", 0.5)
    G.fill(ax - 12, ay - 12, FL - 12, ax + 12, ay + 12, FL, "a landing by the lake: its floor")
go = G.bend([(-1090, -330, -625, 250, 14, 205), (465, -690, 920, -335, 13, 190), (-1015, -1110, 340, -395, 25, 290)],
            hold=[(gf[0], gf[1], 46), (gq[0], gq[1], 44), (et[0], et[1], 30)])
HOT, DULL = [1.0, 0.45, 0.14], [0.9, 0.35, 0.18]

# ---- the Slag Canyon (north, between the Obsidian Caves and the Bellows): where the forge's waste was poured
G.district("the Slag Canyon", "a cavern of black slag 1,300 ft long, split by a river of fire far down, slag frozen in curtains down its walls", "red from below", "the Pour",
           (190, 620, -200, 40, "the Slag Canyon"), ("elementals", "reptiles"))
SC = FL
G.cavern(SC, [(150, 590, 56, 34), (232, 640, 72, 44), (372, 640, 70, 46), (462, 690, 58, 36), (520, 650, 40, 26)], "the Slag Canyon", rough=0.17)
G.chasm(284, 540, 324, 752, SC, 62, "the Slag Canyon's deep", fire=True, roof=20, rough=2.0, mist=[1.0, 0.5, 0.28])
G.stone_bridge((274, 616), (334, 616), SC, 3.0, "the Slag-Carriers' Bridge", rail=False, thick=4)
G.stone_bridge((272, 690), (293, 690), SC, 7, "the Pour, a broken pouring-bridge")
G.put("falls", {"what": "molten slag still running off the Pour", "top": [294.5, 690, SC - 0.5], "bottom": SC - 59, "width": 5, "glow": LAVA_GLOW})
for x, y in ((150, 590), (232, 640), (372, 640), (462, 690)): G.roof_light(x, y, SC + 36, HOT, 700, 110)
G.ground(150, 590, 56, SC, 3, 10, 7, 9); G.ground(232, 640, 72, SC, 4, 12, 6, 12); G.ground(372, 640, 70, SC, 5, 12, 7, 12); G.ground(462, 690, 58, SC, 6, 9, 6, 9)
for k in range(6): fire(262 - (k % 2) * 6, 590 + k * 22, SC)
G.lair(390, 660, SC, 40, "reptiles", "Fire Drake", "drakes that lie along the lip to keep warm")
G.vista((276, 640, SC + 1.7), (372, 660, SC + 8), "the drakes' shelf across the fire, a glint of plate among them")
q = nearest(O, (120, 420)); G.way([q, (118, 470, -199), (126, 520, SC), (138, 556, SC)], "the way from the Obsidian Caves to the Slag Canyon", r=2.5)
q = nearest(BW, (600, 620)); G.way([(544, 646, SC), ((q[0] + 544) / 2, (q[1] + 646) / 2 + 8, SC), q], "the wind-road from the Canyon to the Bellows", r=2.6)
G.nook([(420, 742, SC), (424, 776, -201), (450, 796, -202), (440, 818, -202)], "a slag-dragon's egg, cold, and heavier than it should be", HOT)

# ---- the Crucible (north-west): the guardian's hall, a ring of fire round an anvil
G.district("the Crucible", "a round cavern 650 ft across, a moat of molten rock round an island, four bridges to it", "bright red", "the First Anvil", (-690, 560, -200, 60, "the Crucible"), ("constructs", "elementals"))
CR = (-690, 580)
G.cavern(SC, [(CR[0], CR[1], 98, 52), (CR[0] + 96, CR[1] + 24, 40, 28), (CR[0] - 90, CR[1] - 40, 42, 28)], "the Crucible", rough=0.1, label=False)
M0, M1 = 40, 56   # the moat, in eight straight cuts
for x0, y0, x1, y1 in ((-M1, -M1, M1, -M0), (-M1, M0, M1, M1), (-M1, -M0, -M0, M0), (M0, -M0, M1, M0)):
    G.dig(CR[0] + x0, CR[1] + y0, SC - 7, CR[0] + x1, CR[1] + y1, SC + 1, "the Crucible's moat", 0.9)
    G.put("lava", {"what": "the Crucible's moat", "center": [CR[0] + (x0 + x1) / 2, CR[1] + (y0 + y1) / 2, SC - 2.2], "size": [abs(x1 - x0) + 2, abs(y1 - y0) + 2]})
for a, b in (((0, -60), (0, -36)), ((0, 36), (0, 60)), ((-60, 0), (-36, 0)), ((36, 0), (60, 0))):
    G.stone_bridge((CR[0] + a[0], CR[1] + a[1]), (CR[0] + b[0], CR[1] + b[1]), SC, 5, "a bridge over the Crucible's moat", rail=False, thick=1.6)
z_ = G.dais(CR[0], CR[1], SC, 22, 22, 4, "the First Anvil's dais")
G.fill(CR[0] - 5, CR[1] - 2, z_, CR[0] + 5, CR[1] + 2, z_ + 3.4, "the First Anvil", built=True); G.fill(CR[0] - 7, CR[1] - 3, z_ + 3.4, CR[0] + 7, CR[1] + 3, z_ + 5, "the First Anvil's face", built=True)
for k in range(12):
    a = k / 12 * 6.283 + 0.26
    G.put("pillars", {"at": [CR[0] + math.cos(a) * 74, CR[1] + math.sin(a) * 74, SC + 1], "radius": 2.6, "height": 26})
    if k % 2: fire(CR[0] + math.cos(a) * 32, CR[1] + math.sin(a) * 32, SC)
for a in (0.8, 2.4, 3.9, 5.5): G.put("glows", [CR[0] + math.cos(a) * 66, CR[1] + math.sin(a) * 66, SC + 5, *HOT, 520, 80, 0])
G.roof_light(CR[0], CR[1], SC + 48, HOT, 1500, 150)
G.guardian(CR[0], CR[1] - 22, SC, 34, "the Forgemaster, a Forge Lord whose fire was lit by the first smiths and never let go out", "constructs", "the Crucible, on the anvil's island")
q = go((-800, 240, FL)); G.way([q, (-796, 300, FL), (-790, 380, FL), (-776, 460, FL), (-764, 500, FL)], "the way from the Glassworks to the Crucible", cut=True, width=4.5, hgt=5.5, lamps=FIRE, gap=40)
G.way([(gsx - 150, gsy, FL), (gsx - 200, gsy - 30, FL), (-520, 660, FL), (-566, 616, FL), (-580, 610, FL)], "the way from the Giant's Steps to the Crucible", r=2.7)
# behind the far pillars, a flue nobody would call a stair
G.way([(-810, 536, SC), (-822, 530, SC), (-838, 536, SC)], "a cold flue behind the Crucible", r=1.6)
G.way([(-838, 536, SC), (-844, 540, SC), (-890, 570, SC - 28), (-896, 574, SC - 28)], "the hidden stair down to floor 6", cut=True, width=3.4)
G.hall(-904, 578, SC - 28, 16, 14, 7, "the landing under the hidden stair")
G.exit(-904, 578, SC - 28, "the hidden stair down a cold flue, the way to floor 6", "floor 6, Lanternhold", facing=180)
G.exit(328, 35, -137, "the forge's east tunnel, straight on to Lanternhold's door", "floor 6, Lanternhold", ("the chain beside the First Anvil that rolls its stone back", (CR[0] + 14, CR[1] + 14, SC)))

# ---- the Ingot Vault (far south-east) and a cool place to rest
G.district("the Ingot Vault", "a carved hall 560 ft long, ingots stacked in black walls down its aisles", "firelit", "the Ingot Vault", None, ("constructs",))
IV = (652, -880, FL)
G.vaulted(IV[0], IV[1], FL, 172, 50, 26, "the Ingot Vault", along="x", bay=12, label=True)
for k in range(12):   # stacks of ingots between the columns, some fallen
    x = IV[0] - 74 + k * 13.4
    for e in (-1, 1):
        n = 1 + int(3.9 * abs(math.sin(k * 1.9 + e)))
        for j in range(n): G.fill(x - 3 + j * 0.5, IV[1] + e * 19 - 1.6, FL + j * 0.8 - 0.3, x + 3 - j * 0.5, IV[1] + e * 19 + 1.6, FL + (j + 1) * 0.8, "a stack of ingots", built=True)
q = go(nearest(AW, (143, -987))); G.way([(q[0] + 70, q[1] + 30, FL), (300, -930, FL), (420, -900, FL), (540, -884, FL), (570, -882, FL)], "the ingot road from the Ash Wastes", r=2.8)
q = go((620, -680, FL)); G.way([(650, -858, FL), (650, -830, FL), (640, -760, FL), q], "the ingot road up to the Quench Halls", cut=True, width=5, hgt=6, lamps=FIRE, gap=36)
G.lair(IV[0] + 50, IV[1], FL, 26, "constructs", "Steel Golem", "the Vault's porters, stacked with the ingots until something moves")
G.dist = "the Cooling Cellar"; G.cavern(FL, [(790, -940, 24, 12), (812, -920, 18, 10)], "the Cooling Cellar", label=False)
G.way([(734, -888, FL), (752, -900, FL), (772, -926, FL)], "a cool draught off the Ingot Vault", r=2.0)
G.camp(792, -938, FL, "the Cooling Cellar, a safe camp")
G.shortcut([(818, -906, FL), (880, -840, FL), (900, -760, FL), go((470 + 9 * 48, -680, FL))], "the quenchers' back stair", "its trap opens from the Cooling Cellar", r=2.0)

# ---- who lives where
G.district("the Forge", "a forge on an island in a lake of molten rock", "bright", "the forge's island", (280, 60, -140, 20, "the Forge"), ("elementals",))
G.district("the Ash Halls", "carved workrooms, their furnaces still lit", "firelit", "the Hammer Hall", (55, -150, FL, 30, "the Ash Halls"), ("goblin-kin", "constructs"))
G.lair(55, cy + 14, FL, 24, "goblin-kin", "Hob Captain", "hobs who have found the hammers and don't mean to give them back")
G.district("the Steam Grotto", "floor 4's drain falling on hot rock", "red through steam", "the falls", (sg[0], sg[1], FL, 26, "the Steam Grotto"), ("elementals",))
G.lair(sg[0] + 16, sg[1] - 14, FL, 8, "elementals", "Steam Spirit", "shapes that hiss")
G.district("the Lava Tubes", "a maze of natural tubes, fire pooled in some", "dark, then red", "the pools", None, ("reptiles", "crawlers"))
G.lair(*T[2], 7, "reptiles", "Lava Newt", "newts by the pool")
G.district("the Ember Chasm", "a cavern split by fire, three bridges", "red", "the three bridges", (EX, 60, FL, 40, "the Ember Chasm"), ("beasts",))
G.lair(EX + 32, 90, FL, 14, "beasts", "Bat Familiar", "bats that ride the hot air")
G.district("the Obsidian Caves", "caves of black glass", "dark, red crystals", "the Glass Cathedral", (gc[0], gc[1], FL, 32, "the Glass Cathedral"), ("oddities",))
G.lair(*O[3], 9, "oddities", "Mirror Twin", "you, in the glass, a step late")
G.district("the Glassworks", "lanes of glass workshops", "firelit", "the Glass Furnace", None, ("constructs", "oddities"))
G.lair(*go((-1080 + 6 * 56, -320 + 2 * 56, FL)), 8, "oddities", "Glass Witch", "what the last glassblower breathed into the last vase")
G.district("the Giant's Steps", "columns of black rock standing in fire", "bright red", "the tallest step", None, ("elementals",))
G.lair(gsx + 150, gsy, FL, 12, "elementals", "Lava Elemental", "a step that gets up")
G.district("the Ash Wastes", "caverns drifted deep in ash, smoking vents", "dim red", "the Ember Tree", None, ("undead", "crawlers"))
G.lair(*go(AW[3]), 50, "crawlers", "Armored Scorpion", "it waits under the ash with only its sting out")
G.lair(*go(AW[7]), 50, "undead", "Plague Zombie", "smiths who breathed too much of it", 8)
G.district("the Bellows", "smooth tubes the wind has worn", "firelit, loud", "the Great Bellows", None, ("elementals", "beasts"))
G.lair(*BW[5], 7, "elementals", "Wind Elemental", "the draught itself")
G.district("the Quench Halls", "steaming pools where blades were cooled", "fire through steam", "the Great Quench", None, ("sea", "elementals"))
G.lair(gq[0] + 20, gq[1] + 14, FL, 8, "elementals", "Inferno", "the fire that heats the water", 2)
G.rename({"Forge": "the Forge", "Ash Halls": "the Ash Halls", "Steam Grotto": "the Steam Grotto", "Lava Tubes": "the Lava Tubes", "Ember Chasm": "the Ember Chasm", "Obsidian Caves": "the Obsidian Caves",
          "Glassworks": "the Glassworks", "Giant's Steps": "the Giant's Steps", "Ash Wastes": "the Ash Wastes", "Bellows": "the Bellows", "Quench Halls": "the Quench Halls"})
G.view("slag-canyon", (262, 600, SC + 1.7), (340, 690, SC + 2))
G.view("crucible", (CR[0], CR[1] - 86, SC + 1.7), (CR[0], CR[1], SC + 9))
G.view("ingot-vault", (IV[0] - 80, IV[1], FL + 1.7), (IV[0] + 40, IV[1], FL + 7))
G.finish("neverdeep-floor-5", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
