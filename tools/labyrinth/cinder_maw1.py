"""Writes the Cinder Maw's floor 1, the Ash Throat (data/labyrinths/cinder-maw-floor-1.json): about a mile across, the
first floor of the labyrinth under the demon continent. Hot, red and loud; the rock itself breathes smoke.

python3 cinder_maw1.py [neverdeep repo dir]

  The Maw (north): the way in from the surface, a vast sloping throat of black rock, the daylight far behind.
  The Ash Dunes (west): a cavern floored with grey ash in drifts, the wind moving it, half-buried bones of things that
      walked here; paths change from visit to visit, so you steer by the red glow of the Ember River.
  The Ember River (middle): a river of molten rock running through the floor from west to east, crossed by three
      bridges: the Iron Bridge, the Bone Bridge (the spine of something huge) and the Chain Ford.
  The Glass Halls (south-east): a maze of narrow passages of black volcanic glass, every wall a dark mirror, so you
      cannot tell the way you came from the way you are going.
  The Furnace Gate (east): a great gate carved in the rock with two horned guardians either side, red light behind it.
  The Smoke Chimneys (south-west): tall shafts where smoke rises out of the deeper floors, ledges spiralling round.
  The Ember Shrine (south): a round hall where travellers leave offerings by a fire that has never gone out; behind
      it the Cinder Stair goes down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Cinder Maw, floor 1: the Ash Throat", 0.8, 6601)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.24, 0.13, 0.09]
F.d["bounce"] = 0.8
F.d["haze"] = [0.3, 0.14, 0.08, 0.0008]
F.d["rock_tint"] = [0.52, 0.42, 0.38]      # dark basalt
F.d["stone_tint"] = [0.6, 0.44, 0.38]
F.d["stone_scale"] = 1.4
rng = F.rng
r2 = random.Random(66011)
FL = -70.0                                   # deep enough that the great caverns keep a roof of rock over them
RED = [1.0, 0.36, 0.12]
EMBER = [1.0, 0.5, 0.2]
LAVA_GLOW = [1.0, 0.42, 0.12]


def fire(x, y, z, col=EMBER):
    F.d["braziers"].append([x, y, z, *col])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1, rough=None):
    b = {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]}
    if rough:
        b["rough"] = rough
    F.add("blocks", b)


# ---------------- the Maw (north): the way in ----------------
MW = (0.0, 640.0)
for k in range(12):                                         # the throat, sloping down from the surface
    t = k / 11
    x, y, z = MW[0], MW[1] + 160 - t * 240, 6 - t * (6 - FL)
    F.add("rooms", {"what": "the Maw", "at": [x, y, z + 18], "radius": 40 - t * 8, "rough": 0.3})
solid("the Maw's floor", MW[0] - 50, MW[1] - 90, -100, MW[0] + 50, MW[1] + 190, FL - 6)
F.add("stairs", {"what": "the way down into the Maw", "from": [MW[0], MW[1] + 170, 6], "to": [MW[0], MW[1] - 70, FL], "width": 10, "height": 10})
for k in range(8):
    y = MW[1] + 150 - k * 28
    z = 6 - (150 - (y - MW[1])) / 240 * (6 - FL)
    fire(MW[0] - 8, y, z)
    fire(MW[0] + 8, y + 14, z - 2)
for k in range(1, 4):
    F.d["glows"].append([MW[0], MW[1] + 110 - k * 55, 6 - (50 + 55 * k) / 240 * (6 - FL) + 16, *EMBER, 900, 70])
F.places.append((MW[0], MW[1] + 160, 0, 30, "the way in from the surface", "Maw"))
F.places.append((MW[0], MW[1], FL, 40, "the Maw", "Maw"))

# ---------------- the Ember River (middle) ----------------
RV = []                                                      # the river's course, west to east
for k in range(41):
    x = -620 + k * 31
    y = 40 * math.sin(k / 5.0) + 18 * math.sin(k / 2.1)
    RV.append((x, y))
for (x0, y0), (x1, y1) in zip(RV, RV[1:]):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    F.d["lava"].append({"what": "the Ember River", "center": [cx, cy, FL - 7.5], "size": [34, 22]})
    F.d["glows"].append([cx, cy, FL - 4, *LAVA_GLOW, 260, 40])
F.d["mist"].append({"what": "smoke over the Ember River", "center": [0, 0, FL + 20], "half": [640, 60, 14], "density": 0.006, "color": [0.5, 0.3, 0.25]})
# the cavern the river runs through
for x in range(-560, 581, 140):
    F.cave(x, 0, FL, 120, "the Ember River's cavern", "Ember River", rough=0.3, height=50)
    F.d["glows"].append([x, 50, FL + 38, *EMBER, 1600, 150])
    F.d["glows"].append([x + 70, -50, FL + 38, *EMBER, 1600, 150])
# the river's bed dug again (the caverns' floors filled it): a smooth winding channel, its banks sloping down to the
# molten rock, not a box
F.add("burrows", {"what": "the Ember River's bed", "points": [[round(x, 2), round(y, 2), FL - 1.5] for x, y in RV], "radius": 10.5, "rough": 0.12})
for x, y in scatter(r2, (-600, -100, 600, 100), 50, 40):
    if min(math.dist((x, y), p) for p in RV) > 26:
        fire(x, y, FL)
# the cavern dressed (its own random stream, so nothing else on the floor moves): the river's light thrown up on
# the banks and the roof, great teeth of rock hanging from the roof, a few thick stumps and fallen boulders on the floor,
# and cracks where molten rock shows through the floor away from the river
r3 = random.Random(66013)
for k, (x, y) in enumerate(RV[1:-1]):
    F.d["glows"].append([x, y, FL + 1, *LAVA_GLOW, 1500, 110])                   # light off the river onto the walls
off_river = lambda x, y, d: min(math.dist((x, y), p) for p in RV) > d
for x, y in scatter(r3, (-600, -75, 600, 75), 70, 26):
    if off_river(x, y, 16):
        h = r3.uniform(8, 22)
        F.d["spires"].append({"at": [x, y, FL + 50], "height": h, "radius": r3.uniform(1.8, 3.8), "down": True})
for x, y in scatter(r3, (-600, -95, 600, 95), 36, 40):
    if off_river(x, y, 22):
        F.d["spires"].append({"at": [x, y, FL - 0.5], "height": r3.uniform(2.2, 4.5), "radius": r3.uniform(2.2, 3.4)})   # squat stumps, not spikes
for x, y in scatter(r3, (-610, -100, 610, 100), 60, 22):
    if off_river(x, y, 16):
        r = r3.uniform(1.2, 4.5)
        F.d["rocks"].append([x, y, FL - r * 0.45, r, 0.12])
for x, y in scatter(r3, (-560, -90, 560, 90), 9, 120):
    if off_river(x, y, 40):
        w, l = r3.uniform(5, 9), r3.uniform(3, 5)
        dig("a crack of molten rock in the floor", x - w / 2, y - l / 2, FL - 3, x + w / 2, y + l / 2, FL + 0.5, rough=0.3)
        F.d["lava"].append({"what": "molten rock in a crack", "center": [x, y, FL - 1.6], "size": [w, l]})
        F.d["glows"].append([x, y, FL + 1, *LAVA_GLOW, 380, 28])
F.places.append((0, 0, FL, 600, "the Ember River", "Ember River"))
# the three bridges
ib = RV[10]
F.d["bridges"].append({"what": "the Iron Bridge", "from": [ib[0], ib[1] - 30, FL], "to": [ib[0], ib[1] + 30, FL], "width": 5})
for sy in (-1, 1):
    fire(ib[0] - 4, ib[1] + sy * 32, FL)
    fire(ib[0] + 4, ib[1] + sy * 32, FL)
bb = RV[20]
# the Bone Bridge: the spine of something huge lying across the river, its back worn flat to walk on, its ribs arching
# up either side and down into the molten rock, as if it sank there long ago
BONE = [0.86, 0.8, 0.66]
F.d.setdefault("trunks", [])
F.d["trunks"].append({"what": "the Bone Bridge's spine", "smooth": True, "bark": BONE,
                      "points": [[bb[0] + math.sin(t / 9) * 1.5, bb[1] + t, FL - 1.6 + 1.0 * math.cos(t / 30 * math.pi / 2), 2.3 - abs(t) / 60] for t in range(-34, 35, 4)]})
for t in range(-24, 25, 4):                                  # the vertebrae's spurs along its back
    x0 = bb[0] + math.sin(t / 9) * 1.5
    for sx in (-1, 1):
        F.d["trunks"].append({"what": "a spur of the spine", "smooth": True, "bark": BONE,
                              "points": [[x0 + sx * 1.6, bb[1] + t, FL - 0.4, 0.55], [x0 + sx * 2.6, bb[1] + t + 0.3, FL + 0.4, 0.3], [x0 + sx * 3.1, bb[1] + t + 0.5, FL + 0.6, 0.12]]})
for t in range(-21, 22, 6):                                  # its ribs: up and out, then down into the river
    x0 = bb[0] + math.sin(t / 9) * 1.5
    span = 1.0 - abs(t) / 34
    for sx in (-1, 1):
        F.d["trunks"].append({"what": "a rib of the Bone Bridge", "smooth": True, "bark": BONE,
                              "points": [[x0 + sx * 1.8, bb[1] + t, FL - 1.0, 0.75],
                                         [x0 + sx * (4.5 + 2 * span), bb[1] + t + 0.6, FL + 3.0 + 4.5 * span, 0.62],
                                         [x0 + sx * (8.0 + 3 * span), bb[1] + t + 1.4, FL + 1.0 + 3.0 * span, 0.48],
                                         [x0 + sx * (9.5 + 3 * span), bb[1] + t + 1.8, FL - 9.0, 0.32]]})
solid("the Bone Bridge's walkway", bb[0] - 2, bb[1] - 28, FL - 1.2, bb[0] + 2, bb[1] + 28, FL)
for sy in (-1, 1):
    fire(bb[0] + 4, bb[1] + sy * 30, FL)
cf = RV[31]
for t in range(-22, 23, 4):                                  # the Chain Ford: stepping stones, chains to hold
    solid("a stone of the Chain Ford", cf[0] - 1.8, cf[1] + t - 1.8, FL - 12, cf[0] + 1.8, cf[1] + t + 1.8, FL - 0.2)
F.d["ropes"] += [{"top": [cf[0] + 2.5, cf[1] + t, FL + 22], "length": 21} for t in range(-20, 21, 8)]
F.places.append((ib[0], ib[1], FL, 8, "the Iron Bridge", "Ember River"))
F.places.append((bb[0], bb[1], FL, 8, "the Bone Bridge", "Ember River"))
F.places.append((cf[0], cf[1], FL, 8, "the Chain Ford", "Ember River"))
connect(F, (MW[0], MW[1] - 80, FL), (MW[0] + 40, 110, FL), carved=False, radius=6.0, wander=10)

# ---------------- the Ash Dunes (west) ----------------
AD = (-700.0, 380.0)
F.cave(AD[0], AD[1], FL, 210, "the Ash Dunes", "Ash Dunes", rough=0.25, height=54)
for x, y in scatter(r2, (AD[0] - 190, AD[1] - 190, AD[0] + 190, AD[1] + 190), 60, 30):
    if math.dist((x, y), AD) < 185:
        r = r2.uniform(10, 26)
        F.d["rocks"].append([x, y, FL - r * 0.8, r, 0.08])            # a drift of ash
for x, y in scatter(r2, (AD[0] - 170, AD[1] - 170, AD[0] + 170, AD[1] + 170), 8, 90):
    if math.dist((x, y), AD) < 170:
        for j in range(8):                                     # half-buried ribs of something that walked here
            a = j * math.pi / 7
            F.d["spires"].append({"at": [x + j * 3.2, y + math.cos(a) * 2, FL], "height": 6 + 4 * math.sin(a), "radius": 0.7})
for x, y in scatter(r2, (AD[0] - 180, AD[1] - 180, AD[0] + 180, AD[1] + 180), 18, 70):
    if math.dist((x, y), AD) < 175:
        fire(x, y, FL + 2)
for k in range(9):
    a = k * 2 * math.pi / 8
    rr = 0 if k == 8 else 120
    F.d["glows"].append([AD[0] + math.cos(a) * rr, AD[1] + math.sin(a) * rr, FL + 40, *EMBER, 1500, 160])
F.d["mist"].append({"what": "ash blowing over the dunes", "center": [AD[0], AD[1], FL + 6], "half": [190, 190, 6], "density": 0.012, "color": [0.55, 0.5, 0.48]})
F.places.append((AD[0], AD[1], FL, 210, "the Ash Dunes", "Ash Dunes"))
connect(F, (AD[0] + 200, AD[1] - 40, FL), (-520, 90, FL), carved=False, radius=5.0, wander=10)
connect(F, (AD[0] + 150, AD[1] + 130, FL), (MW[0] - 40, MW[1] - 40, FL), carved=False, radius=5.0, wander=10)

# ---------------- the Smoke Chimneys (south-west) ----------------
SC = []
for x, y in scatter(r2, (-900, -700, -420, -260), 7, 110):
    SC.append((x, y))
    F.cave(x, y, FL, 36, "a smoke chimney's floor", "Smoke Chimneys", rough=0.25, height=40)
    dig("a smoke chimney", x - 10, y - 10, FL - 120, x + 10, y + 10, -14, rough=0.9)   # its top lost in the rock
    F.d["mist"].append({"what": "smoke rising in a chimney", "center": [x, y, FL + 30], "half": [9, 9, 80], "density": 0.01, "color": [0.6, 0.45, 0.4]})
    F.d["glows"].append([x, y, FL - 100, *LAVA_GLOW, 1200, 120])
    for k in range(10):                                        # a ledge spiralling round the shaft
        a = k * 0.8
        lx, ly = x + math.cos(a) * 11.5, y + math.sin(a) * 11.5
        solid("a chimney ledge", lx - 2.2, ly - 2.2, FL - 1.5 + k * 3.2 - 1, lx + 2.2, ly + 2.2, FL - 1.5 + k * 3.2)
        if k % 3 == 2:
            fire(lx, ly, FL - 1.5 + k * 3.2)
    fire(x + 22, y, FL)
    fire(x - 22, y, FL)
for i, j in maze(r2, [(x, y, FL) for x, y in SC], extra=0.25, max_len=260):
    F.burrow((SC[i][0], SC[i][1], FL), (SC[j][0], SC[j][1], FL), radius=3.6, rough=0.3, wander=8)
F.places.append((-660, -480, FL, 220, "the Smoke Chimneys", "Smoke Chimneys"))
connect(F, nearest([(x, y, FL) for x, y in SC], (-560, -100))[:3], (-560, -60, FL), carved=False, radius=4.0)

# ---------------- the Glass Halls (south-east) ----------------
GH = carved_grid(F, r2, 220, -820, 10, 12, 30, FL, "a hall of black glass", "Glass Halls", width=3.6, height=10.0, room=0.15)
for x, y, z in GH:
    if r2.random() < 0.3:
        F.d["crystals"].append({"at": [x + r2.uniform(-1, 1), y + r2.uniform(-1, 1), FL], "count": 3, "size": 1.0, "color": [0.9, 0.3, 0.12]})
    if r2.random() < 0.6:
        fire(x + 1.4, y + 1.4, FL, RED)
F.places.append((355, -655, FL, 180, "the Glass Halls", "Glass Halls"))
connect(F, nearest(GH, (300, -480)), (300, -70, FL), carved=False, radius=4.0)

# ---------------- the Furnace Gate (east) ----------------
FG = (820.0, 120.0)
F.hall(FG[0] - 40, FG[1], FL, 90, 70, 50, "the court of the Furnace Gate", "Furnace Gate")
solid("the Furnace Gate's wall", FG[0] + 4, FG[1] - 35, FL - 1, FG[0] + 10, FG[1] + 35, FL + 50)
dig("the Furnace Gate", FG[0] + 3, FG[1] - 8, FL, FG[0] + 11, FG[1] + 8, FL + 26)
F.d["arches"].append({"what": "the Furnace Gate", "at": [FG[0] + 4, FG[1], FL], "facing": [1, 0], "width": 16, "height": 26})
for sy in (-1, 1):                                            # its two horned guardians, standing
    gx, gy = FG[0] - 4, FG[1] + sy * 20
    solid("a guardian's plinth", gx - 5, gy - 5, FL - 1, gx + 5, gy + 5, FL + 4)
    solid("a guardian's body", gx - 3, gy - 3.4, FL + 4, gx + 3, gy + 3.4, FL + 22)
    solid("a guardian's shoulders", gx - 3.4, gy - 5.5, FL + 18, gx + 3.4, gy + 5.5, FL + 22)
    F.d["rocks"].append([gx, gy, FL + 25, 3.0, 0.06])
    for hs in (-1, 1):                                        # its horns, sweeping up
        for t in range(6):
            F.d["rocks"].append([gx, gy + hs * (2.4 + t * 0.9), FL + 26.5 + t * 1.3 - (t * t) * 0.05, 1.1 - t * 0.12, 0.05])
    for hs in (-1, 1):
        solid("a guardian's spear", gx + 3.8, gy + hs * 4.6 - 0.4, FL + 4, gx + 4.6, gy + hs * 4.6 + 0.4, FL + 30)
dig("the glow beyond the Furnace Gate", FG[0] + 11, FG[1] - 20, FL, FG[0] + 60, FG[1] + 20, FL + 30)
F.d["lava"].append({"what": "molten rock beyond the Furnace Gate", "center": [FG[0] + 36, FG[1], FL - 0.6], "size": [48, 38]})
F.d["glows"].append([FG[0] + 30, FG[1], FL + 6, *LAVA_GLOW, 2400, 80])
for dx in range(-80, 1, 20):
    for sy in (-1, 1):
        fire(FG[0] + dx, FG[1] + sy * 30, FL)
F.d["glows"].append([FG[0] - 40, FG[1], FL + 34, *RED, 1600, 100])
F.places.append((FG[0], FG[1], FL, 30, "the Furnace Gate", "Furnace Gate"))
connect(F, (RV[-1][0] - 20, RV[-1][1] + 40, FL), (FG[0] - 84, FG[1] - 20, FL), carved=False, radius=5.0)

# ---------------- the Ember Shrine (south), and the Cinder Stair down ----------------
ES = (-80.0, -560.0)
F.add("rooms", {"what": "the Ember Shrine", "at": [ES[0], ES[1], FL + 2], "radius": 28, "rough": 0.08})
solid("the Ember Shrine's floor", ES[0] - 34, ES[1] - 34, FL - 24, ES[0] + 34, ES[1] + 34, FL)
solid("the undying fire's hearth", ES[0] - 4, ES[1] - 4, FL - 1, ES[0] + 4, ES[1] + 4, FL + 1.2)
fire(ES[0], ES[1], FL + 1.2, [1.0, 0.6, 0.25])
F.d["glows"].append([ES[0], ES[1], FL + 4, 1.0, 0.55, 0.22, 900, 50])
for k in range(10):                                           # offerings left round the fire
    a = k * 2 * math.pi / 10
    F.d["rocks"].append([ES[0] + math.cos(a) * 7, ES[1] + math.sin(a) * 7, FL + 0.4, r2.uniform(0.4, 0.8), 0.1])
for k in range(8):
    a = k * math.pi / 4
    F.d["pillars"].append({"at": [ES[0] + math.cos(a) * 22, ES[1] + math.sin(a) * 22, FL], "radius": 1.2, "height": 14})
    fire(ES[0] + math.cos(a + 0.4) * 18, ES[1] + math.sin(a + 0.4) * 18, FL)
F.add("stairs", {"what": "the Cinder Stair, down to floor 2", "from": [ES[0], ES[1] - 28, FL], "to": [ES[0], ES[1] - 90, FL - 40], "width": 5, "height": 6})
fire(ES[0] + 3, ES[1] - 88, FL - 40)
F.places.append((ES[0], ES[1], FL, 30, "the Ember Shrine", "Ember Shrine"))
F.places.append((ES[0], ES[1] - 90, FL - 40, 6, "the Cinder Stair: the way down to floor 2", "Ember Shrine"))
connect(F, (RV[16][0], RV[16][1] - 40, FL), (ES[0], ES[1] + 30, FL), carved=False, radius=4.6, wander=10)
connect(F, nearest(GH, (220, -560)), (ES[0] + 30, ES[1], FL), carved=True, radius=3.0)
connect(F, nearest([(x, y, FL) for x, y in SC], (-420, -560))[:3], (ES[0] - 30, ES[1], FL), carved=False, radius=3.6)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "maw": {"eye": [MW[0] + 4, MW[1] + 150, 4], "look": [MW[0], MW[1] - 60, FL + 4], "float": True},
    "ember-river": {"eye": [RV[12][0], RV[12][1] - 30, FL + 16], "look": [RV[19][0], RV[19][1], FL - 6], "float": True},
    "bone-bridge": {"eye": [bb[0] - 16, bb[1] - 34, FL + 6], "look": [bb[0], bb[1], FL - 2], "float": True},
    "ash-dunes": {"eye": [AD[0] + 150, AD[1] - 60, FL + 4], "look": [AD[0], AD[1], FL + 6], "float": True},
    "glass-halls": {"eye": [GH[25][0], GH[25][1], FL + 1.7], "look": [GH[25][0], GH[25][1] + 30, FL + 3], "float": True},
    "furnace-gate": {"eye": [FG[0] - 70, FG[1] - 6, FL + 1.7], "look": [FG[0], FG[1], FL + 14]},
    "smoke-chimney": {"eye": [SC[0][0] - 24, SC[0][1] - 6, FL + 2], "look": [SC[0][0], SC[0][1], FL + 12], "float": True},
    "ember-shrine": {"eye": [ES[0] - 8, ES[1] + 16, FL + 1.7], "look": [ES[0], ES[1], FL + 2]},
})
out = f"{REPO}/data/labyrinths/cinder-maw-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
