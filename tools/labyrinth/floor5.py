"""Writes Neverdeep's floor 5, the Cinder Forge, at full size (data/labyrinths/neverdeep-floor-5.json): about half a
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
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-5-cinder-forge.json"))
F = Floor("The Neverdeep, floor 5: the Cinder Forge", 0.8, 505, base)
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
out = f"{REPO}/data/labyrinths/neverdeep-floor-5.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
