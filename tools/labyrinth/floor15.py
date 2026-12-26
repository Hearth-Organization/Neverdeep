"""Writes the Neverdeep's floor 15, the Glass Desert (data/labyrinths/neverdeep-floor-15.json): about a mile across, a
desert under the earth, its dunes of dark glass sand lit by a burning crystal in the roof that never sets.

python3 floor15.py [neverdeep repo dir]

  The Stair Foot (south): the Weaver's Stair from the Silk Halls comes down here, onto sand.
  The Dune Sea (middle): a cavern half a mile across, dunes of black glass sand under the Ember Sun, a crystal in the
      roof that burns like a low sun. The floor's landmark: wherever you are on the floor you can see its light.
  The Buried Temple (in the Dune Sea): only its dome and the tops of its columns show above the sand; inside, its
      halls are still clear.
  The Wind Pillars (west): stone pillars carved by a wind that never stops, standing in rows like a forest.
  The Caravan Camp (east): the nomads of the deep make camp here round a fire, tents and beasts' stalls.
  The Sandfalls (north-west): sand pouring from cracks in the roof in long gold streams.
  The Glass Canyons (south-east): narrow canyons with walls of glass, a maze.
  The Sunken Well (north): a well in the sand, its shaft the way down to the last hall.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 15: the Glass Desert", 0.8, 1515)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.2, 0.15, 0.12]
F.d["bounce"] = 0.95
F.d["haze"] = [0.45, 0.3, 0.2, 0.0011]
F.d["rock_tint"] = [0.5, 0.42, 0.4]             # dark glassy sand and stone
F.d["stone_tint"] = [0.86, 0.74, 0.58]
F.d["stone_scale"] = 1.2
r2 = random.Random(151515)
FL = -850.0
EMBER = [1.0, 0.62, 0.3]
GOLD = [1.0, 0.8, 0.45]
LAMP = [1.0, 0.72, 0.45]
GLASS = [0.55, 0.75, 1.0]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def dune(x, y, length, height, a):
    """A dune: a long low ridge of sand, made of flattened rocks along a line."""
    n = max(3, int(length / (height * 1.6)))
    for k in range(n):
        t = k / (n - 1) - 0.5
        h = height * (1 - (2 * t) ** 2 * 0.7)
        F.d["rocks"].append([x + math.cos(a) * t * length, y + math.sin(a) * t * length, FL - h * 1.6, h * 2.2, 0.08])


# ---------------- the Stair Foot (south) ----------------
SF = (40.0, -720.0)
F.cave(SF[0], SF[1], FL, 30, "the Stair Foot", "Stair Foot", rough=0.25, height=22)
F.add("stairs", {"what": "the Weaver's Stair, down from the Silk Halls", "from": [40.0, -780.0, FL + 4], "to": [40.0, -754.0, FL], "width": 5, "height": 6})
F.places.append((40.0, -780.0, FL + 4, 6, "the Weaver's Stair: the way up to floor 14", "Stair Foot"))
fire(SF[0] - 10, SF[1] + 6, FL)
fire(SF[0] + 10, SF[1] + 6, FL)

# ---------------- the Dune Sea and the Ember Sun (middle) ----------------
DS = (0.0, -40.0)
DR, DH = 300.0, 110.0                           # half a mile across, 360 ft to the roof
F.cave(DS[0], DS[1], FL, DR, "the Dune Sea", "Dune Sea", rough=0.2, height=DH)
rd = random.Random(1531)
for k in range(46):                             # the dunes, all lying the same way, as the wind left them
    a, d = rd.uniform(0, math.tau), rd.uniform(30, DR - 40)
    x, y = DS[0] + math.cos(a) * d, DS[1] + math.sin(a) * d
    dune(x, y, rd.uniform(50, 110), rd.uniform(3, 9), 0.5 + rd.uniform(-0.2, 0.2))
SUN = (DS[0] + 40, DS[1] + 60, FL + DH - 12)    # the Ember Sun, hanging from the roof
F.d["rocks"].append([SUN[0], SUN[1], SUN[2] + 6, 9.0, 0.2])
F.d["crystals"].append({"at": [SUN[0], SUN[1], SUN[2] + 2], "count": 14, "size": 7.0, "color": EMBER, "down": True})
glow(SUN[0], SUN[1], SUN[2] - 6, EMBER, 30000, 520)
glow(SUN[0], SUN[1], SUN[2] - 4, GOLD, 9000, 300)
for k in range(10):                             # its light thrown back from the far walls
    a = k / 10 * math.tau
    glow(DS[0] + math.cos(a) * (DR - 30), DS[1] + math.sin(a) * (DR - 30), FL + 40, EMBER, 1800, 120)
F.d["mist"].append({"what": "heat shimmer over the dunes", "center": [DS[0], DS[1], FL + 6], "half": [DR * 0.8, DR * 0.8, 6], "density": 0.004, "color": GOLD})
F.places.append((DS[0], DS[1], FL, DR - 20, "the Dune Sea", "Dune Sea"))

# ---------------- the Buried Temple (in the Dune Sea) ----------------
BT = (-90.0, 110.0)
TZ = FL - 22                                    # the temple's floor, under the sand
F.hall(BT[0], BT[1] + 6, TZ, 30, 36, 16, "the Buried Temple's hall", "Buried Temple")
F.d.setdefault("dress", []).append({"what": "the Buried Temple's hall: marble floor, pilasters and niches, two rows of columns, the altar and its statue", "min": [BT[0] - 15, BT[1] - 12, TZ], "max": [BT[0] + 15, BT[1] + 24, TZ + 16], "toward": [0, 1], "style": "temple", "seed": 15})
F.d["rocks"].append([BT[0], BT[1] + 6, FL + 3.6, 9.5, 0.02])    # its dome, just showing above the sand
F.add("stairs", {"what": "steps down into the temple", "from": [BT[0], BT[1] - 54, FL], "to": [BT[0], BT[1] - 12, TZ], "width": 5, "height": 6})
for k in range(8):                              # columns standing up out of the sand round it
    a = k / 8 * math.tau
    F.d["pillars"].append({"at": [BT[0] + math.cos(a) * 26, BT[1] + 6 + math.sin(a) * 26, FL - 2], "radius": 1.8, "height": 6 + (k % 3) * 4})
glow(BT[0], BT[1] + 6, TZ + 12, GOLD, 40, 22)
glow(BT[0] + 30, BT[1] - 30, FL + 40, EMBER, 3000, 110)        # the Ember Sun's light falling on the temple
glow(BT[0] - 30, BT[1] + 30, FL + 30, EMBER, 1500, 80)
for k in range(2):
    fire(BT[0] - 5 + k * 10, BT[1] - 54, FL)
F.places.append((BT[0], BT[1], FL, 30, "the Buried Temple", "Buried Temple"))

# ---------------- the Wind Pillars (west) ----------------
WP = (-600.0, 60.0)
F.cave(WP[0], WP[1], FL, 150, "the Wind Pillars", "Wind Pillars", rough=0.22, height=46)
rw = random.Random(1541)
for x, y in scatter(rw, (WP[0] - 130, WP[1] - 130, WP[0] + 130, WP[1] + 130), 90, 20):
    if math.hypot(x - WP[0], y - WP[1]) > 125:
        continue
    h = rw.uniform(10, 30)                      # wind-cut: narrow in the middle, wide at the top
    F.d["spires"].append({"at": [x, y, FL], "height": h * 0.6, "radius": rw.uniform(1.6, 2.6)})
    F.d["rocks"].append([x, y, FL + h * 0.75, rw.uniform(2.8, 4.6), 0.35])
F.d["mist"].append({"what": "blowing sand", "center": [WP[0], WP[1], FL + 4], "half": [120, 120, 4], "density": 0.01, "color": GOLD})
for k in range(12):
    a = k / 12 * math.tau
    glow(WP[0] + math.cos(a) * 80, WP[1] + math.sin(a) * 80, FL + 30, EMBER, 700, 60)
F.places.append((WP[0], WP[1], FL, 140, "the Wind Pillars", "Wind Pillars"))

# ---------------- the Caravan Camp (east) ----------------
CC = (520.0, 80.0)
F.cave(CC[0], CC[1], FL, 95, "the Caravan Camp", "Caravan Camp", rough=0.22, height=36)
fire(CC[0], CC[1], FL, [1.0, 0.55, 0.25])
glow(CC[0], CC[1], FL + 5, LAMP, 2000, 70)
for k in range(6):
    a = k / 6 * math.tau + 0.5
    glow(CC[0] + math.cos(a) * 60, CC[1] + math.sin(a) * 60, FL + 24, EMBER, 1100, 60)
TENT = [[0.75, 0.3, 0.25], [0.85, 0.6, 0.3], [0.35, 0.45, 0.7], [0.6, 0.35, 0.55]]
for k in range(11):
    a = k / 11 * math.tau
    x, y = CC[0] + math.cos(a) * 34, CC[1] + math.sin(a) * 34
    F.d["stalls"].append({"at": [x, y, FL], "facing": [-math.cos(a), -math.sin(a)], "width": 7, "color": TENT[k % 4]})
    glow(x, y, FL + 3, LAMP, 100, 10)
for k in range(6):                              # the beasts' stalls: rails and troughs
    x, y = CC[0] - 50 + k * 20, CC[1] + 62
    F.d["pillars"].append({"at": [x, y, FL], "radius": 0.4, "height": 3})
    solid("a trough", x + 2, y - 1, FL - 1, x + 8, y + 1, FL + 0.8)
F.d["garlands"].append({"from": [CC[0] - 50, CC[1] + 62, FL + 3], "to": [CC[0] + 50, CC[1] + 62, FL + 3], "count": 10, "color": GOLD})
F.places.append((CC[0], CC[1], FL, 90, "the Caravan Camp", "Caravan Camp"))

# ---------------- the Sandfalls (north-west) ----------------
SFa = cave_maze(F, random.Random(1551), (-780, 360, -300, 780), FL, 12, 90, 14, 24, "a sandfall cave", "Sandfalls", rough=0.25, zvar=3, tunnel=3.2, height=1.3)
for x, y, z, r in SFa:                          # sand pouring from cracks in the roof
    for k in range(2):
        sx, sy = x + r2.uniform(-r * 0.4, r * 0.4), y + r2.uniform(-r * 0.4, r * 0.4)
        F.d["mist"].append({"what": "sand falling from a crack", "center": [sx, sy, z + r * 0.65], "half": [1.6, 1.6, r * 0.65], "density": 0.16, "color": [0.95, 0.75, 0.45]})
        F.d["rocks"].append([sx, sy, z - 2.0, 3.6, 0.15])
        glow(sx, sy, z + r * 1.2, GOLD, 300, r)
    fire(x + r * 0.5, y, z)
F.places.append((-540, 570, FL, 160, "the Sandfalls", "Sandfalls"))

# ---------------- the Glass Canyons (south-east) ----------------
GC = carved_grid(F, random.Random(1561), 260, -780, 10, 9, 32, FL, "the Glass Canyons", "Glass Canyons", width=3.6, height=14.0, room=0.2)
for i, (x, y, z) in enumerate(GC):
    if i % 2 == 0:
        F.d["crystals"].append({"at": [x + 1.6, y + 1.6, z], "count": 5, "size": 1.2, "color": GLASS, "down": False})
    if i % 3 == 0:
        glow(x, y, z + 10, GLASS, 140, 20)
    if i % 4 == 1:
        fire(x - 1.4, y - 1.4, z)
F.places.append((404, -652, FL, 150, "the Glass Canyons", "Glass Canyons"))

# ---------------- the Sunken Well (north) ----------------
SW = (120.0, 560.0)
F.cave(SW[0], SW[1], FL, 50, "the Sunken Well's hollow", "Sunken Well", rough=0.22, height=30, level=False)
for z in range(5):
    F.add("rooms", {"what": "the Sunken Well's shaft", "at": [SW[0], SW[1], FL - 8 - z * 9], "radius": 9, "rough": 0.1})
for k in range(16):                             # its ring of carved stones
    a = k / 16 * math.tau
    solid("the well's ring", SW[0] + math.cos(a) * 11 - 1.2, SW[1] + math.sin(a) * 11 - 1.2, FL - 2, SW[0] + math.cos(a) * 11 + 1.2, SW[1] + math.sin(a) * 11 + 1.2, FL + 1.2)
F.d["ladders"].append({"top": [SW[0] + 8, SW[1], FL + 1], "depth": 42, "toward": [-1, 0]})
glow(SW[0], SW[1], FL - 30, GLASS, 500, 30)
glow(SW[0], SW[1], FL + 22, GOLD, 1600, 60)
glow(SW[0], SW[1], FL - 4, GLASS, 600, 20)
for k in range(6):
    a = k / 6 * math.tau
    fire(SW[0] + math.cos(a) * 20, SW[1] + math.sin(a) * 20, FL)
F.places.append((SW[0], SW[1], FL - 44, 6, "the Sunken Well: the way down to the last hall", "Sunken Well"))
F.places.append((SW[0], SW[1], FL, 45, "the Sunken Well", "Sunken Well"))

# ---------------- the ways between ----------------
def link(a, b, radius=3.8):
    F.burrow(a, b, radius=radius, rough=0.22, wander=8)


link((SF[0], SF[1] + 28, FL), (DS[0] + 20, DS[1] - DR + 10, FL), 4.4)
link((DS[0] - DR + 10, DS[1] + 40, FL), (WP[0] + 145, WP[1], FL), 4.0)
link((DS[0] + DR - 10, DS[1] + 60, FL), (CC[0] - 92, CC[1], FL), 4.0)
link((DS[0] + 40, DS[1] + DR - 10, FL), (SW[0] - 10, SW[1] - 48, FL), 4.0)
link((DS[0] - 160, DS[1] + DR - 60, FL), nearest(SFa, (-300, 400))[:3], 3.6)
link((WP[0], WP[1] + 145, FL), nearest(SFa, (-600, 360))[:3], 3.6)
link(nearest(GC, (260, -620))[:3], (SF[0] + 28, SF[1], FL), 3.4)
link(nearest(GC, (480, -530))[:3], (CC[0], CC[1] - 92, FL), 3.4)
link((CC[0], CC[1] + 92, FL), (SW[0] + 48, SW[1], FL), 3.6)
SC = cave_maze(F, random.Random(1571), (-780, -780, -250, -330), FL, 12, 90, 10, 16, "a scorpion den", "Scorpion Dens", rough=0.28, zvar=2, tunnel=3.0)
for x, y, z, r in SC:                           # low hot dens, their floors scattered with old shells and bones
    for k in range(4):
        F.d["rocks"].append([x + r2.uniform(-r * 0.6, r * 0.6), y + r2.uniform(-r * 0.6, r * 0.6), z, r2.uniform(0.4, 0.9), 0.5])
    glow(x, y, z + r * 0.7, EMBER, 220, r * 1.8)
F.places.append((-515, -555, FL, 150, "the Scorpion Dens", "Scorpion Dens"))
link(nearest(SC, (-250, -600))[:3], (SF[0] - 28, SF[1], FL), 3.2)
link(nearest(SC, (-520, -330))[:3], (WP[0], WP[1] - 145, FL), 3.2)
NE = cave_maze(F, random.Random(1581), (330, 300, 790, 780), FL, 11, 95, 10, 18, "a mirage cave", "Mirage Caves", rough=0.25, zvar=2, tunnel=3.0)
for x, y, z, r in NE:                           # pools that look like water and are glass
    F.d["pools"].append({"what": "a glass pool that looks like water", "center": [x, y, z + 0.2], "size": [r * 1.1, r * 1.1]})
    glow(x, y, z + r * 0.8, GLASS, 220, r * 1.8)
F.places.append((560, 540, FL, 150, "the Mirage Caves", "Mirage Caves"))
link(nearest(NE, (330, 560))[:3], (SW[0] + 48, SW[1] + 10, FL), 3.2)
link(nearest(NE, (560, 300))[:3], (CC[0] + 40, CC[1] + 85, FL), 3.2)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] - 4, SF[1] - 18, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 6]},
    "dune-sea": {"eye": [DS[0] + 20, DS[1] - DR + 40, FL + 6], "look": [SUN[0], SUN[1], FL + 30], "float": True},
    "buried-temple": {"eye": [BT[0] + 10, BT[1] - 60, FL + 4], "look": [BT[0], BT[1], FL + 6], "float": True},
    "temple-hall": {"eye": [BT[0] + 2, BT[1] - 9, TZ + 2.2], "look": [BT[0], BT[1] + 24, TZ + 5.5], "float": True},
    "wind-pillars": {"eye": [WP[0] + 100, WP[1] - 20, FL + 2.5], "look": [WP[0], WP[1], FL + 10], "float": True},
    "caravan-camp": {"eye": [CC[0] - 52, CC[1] - 18, FL + 6], "look": [CC[0], CC[1], FL + 2], "float": True},
    "sandfalls": {"eye": [SFa[3][0] - SFa[3][3] * 0.6, SFa[3][1], SFa[3][2] + 2.5], "look": [SFa[3][0] + SFa[3][3] * 0.4, SFa[3][1], SFa[3][2] + SFa[3][3] * 0.5], "float": True},
    "glass-canyons": {"eye": [GC[44][0], GC[44][1], FL + 1.7], "look": [GC[44][0] + 30, GC[44][1], FL + 6]},
    "sunken-well": {"eye": [SW[0] - 30, SW[1] - 20, FL + 4], "look": [SW[0], SW[1], FL - 10], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-15.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"reptiles": ["Wyrm", "Dragonblood", "Coil", "Serpent"], "crawlers": ["Stinger", "Coil"], "undead": ["Gravemage", "Bone", "Hunger"], "elementals": ["Fire", "Air", "Earth"], "constructs": ["Golem", "Blade", "Gears"], "spirits": ["Haunt", "Light", "Pact"], "oddities": ["Glass", "Dream"], "ooze": ["Jelly", "Acid"], "beasts": ["Horn"]}
G.facing_in, G.came_from = 90, "neverdeep-floor-14"
G.campers = [("trader", "beastfolk"), ("brewer", "demon"), ("cooper", "human")]
START = (40, -776, FL + 3.4)
go = G.bend([(260, -780, 548, -524, 12, 170)])
SAND = [1.0, 0.82, 0.5]
HZ = FL - 44

# ---- the Vault of the Sun (under the well, north): the Neverdeep's last hall, its last guardian and its last door
G.district("the Vault of the Sun", "a vaulted hall 620 ft long under the desert, floored with sand, its far wall a door as tall as a house", "gold, from the thing asleep in it", "the Last Door", (110, 730, HZ, 80, "the Vault of the Sun"), ("reptiles", "elementals"))
VS = (110, 715)
G.vaulted(VS[0], VS[1], HZ, 96, 190, 40, "the Vault of the Sun", along="y", bay=19, lamps=GOLD, every=1)
for k in range(16):   # sand drifted against the columns, and gold things showing in it
    e = (-1) ** k; y = VS[1] - 80 + k * 10.5; s = 3 + (k * 3) % 4; G.put("rocks", [VS[0] + e * (27 + (k * 7) % 9), y, HZ - s * 0.62, s, 0.1])
    if k % 2: G.put("crystals", {"at": [VS[0] + e * 30, y, HZ + 0.6], "count": 4, "size": 0.6, "color": GOLD})
zt = G.dais(VS[0], VS[1] + 78, HZ, 50, 30, 5, "the Last Door's steps")
for e in (-1, 1): G.put("pillars", {"at": [VS[0] + e * 12, VS[1] + 90, zt], "radius": 2.6, "height": 26}); G.put("glows", [VS[0] + e * 16, VS[1] + 84, zt + 8, *GLASS, 700, 60, 0])
for k in range(4): G.roof_light(VS[0], VS[1] - 70 + k * 46, HZ + 30, EMBER if k % 2 else GOLD, 1300, 110)
G.dig(BT[0] - 3, BT[1] - 74, FL, BT[0] + 3, BT[1] - 40, FL + 8, "the sand dug back from the temple steps", 0.4)
G.d["rocks"] = [q for q in G.d["rocks"] if not (abs(q[0] - BT[0]) < q[3] + 2 and BT[1] - 76 < q[1] < BT[1] - 40)]
G.guardian(VS[0], VS[1] + 30, HZ, 46, "the Sun Under the Sand, a Primal Dragon: the Ember Sun is one scale it shed", "reptiles", "the Vault of the Sun, before the Last Door")
G.gate(VS[0], VS[1] + 86, zt, "the Sandglass Way", "neverdeep-floor-15", facing=90, opened_by=("the Hourglass's turning-wheel, in its upper bulb: set the sand running and the Last Door remembers which way is out", (-112, 520, FL + 44)), what="the Last Door, the Neverdeep's way under the sea")
G.fill(SW[0] - 10, SW[1] - 10, HZ - 12, SW[0] + 10, SW[1] + 10, HZ, "the Sunken Well's floor")
G.way([(SW[0], SW[1] + 6, HZ), (118, 590, HZ), (112, 624, HZ)], "the well-bottom's low door", cut=True, width=4, hgt=5, lamps=GOLD, gap=14)
G.way([(BT[0], BT[1] + 20, TZ), (-90, 160, TZ), (-86, 240, TZ - 8), (-60, 340, TZ - 16), (-10, 460, TZ - 22), (40, 580, TZ - 22), (66, 640, TZ - 22)], "the priests' way, from the Buried Temple down to the Vault", cut=True, width=4.4, hgt=5.5, lamps=GOLD, gap=34)

# ---- the Hourglass (north-west of the dunes): two caverns, one over the other, and the sand between them
G.district("the Hourglass", "a cavern 370 ft across with another on top of it, a neck of rock between them and a thread of sand falling through", "gold, from above", "the Neck", (-110, 510, FL, 50, "the Hourglass"), ("spirits", "constructs"))
HG = (-110, 510)
G.cavern(FL, [(HG[0], HG[1], 57, 34)], "the Hourglass's lower bulb", rough=0.09, label=False)
G.cavern(FL + 44, [(HG[0], HG[1], 48, 30)], "the Hourglass's upper bulb", rough=0.09, label=False)
G.dig(HG[0] - 4, HG[1] - 4, FL + 26, HG[0] + 4, HG[1] + 4, FL + 46, "the Neck", 0.6)
for k in range(5): G.put("rocks", [HG[0] + (k - 2) * 1.3, HG[1] + (k % 2) * 2 - 1, FL - 5 + abs(k - 2) * -1.2, 9.5, 0.05])   # the heap under it
G.put("mist", {"what": "sand falling through the Neck", "center": [HG[0], HG[1], FL + 24], "half": [1.4, 1.4, 21], "density": 0.2, "color": SAND})
for z, p in ((FL + 26, 1200), (FL + 66, 1500)): G.roof_light(HG[0] + 14, HG[1], z, GOLD, p, 90)
for k in range(8): a = k * 0.785; fire(HG[0] + 40 * math.cos(a), HG[1] + 40 * math.sin(a), FL + 44 * (k % 2))
sp = [(HG[0] + 66 * math.cos(a), HG[1] + 66 * math.sin(a), FL + 44 * t) for t, a in ((k / 7, 0.2 + 1.9 * k / 7) for k in range(8))]
G.way([(HG[0] + 50, HG[1] + 6, FL)] + sp + [(HG[0] - 34, HG[1] + 34, FL + 44)], "the sand-turners' stair, round the outside of the Hourglass", cut=True, width=3.2, lamps=GOLD, gap=20)
G.lair(HG[0] - 10, HG[1] - 26, FL + 44, 18, "constructs", "Titan Engine", "it used to turn the glass, once a day", 2)
G.d["unreached"].append({"box": [HG[0] - 6, HG[1] - 6, HG[0] + 6, HG[1] + 6], "above": FL + 22, "why": "the Neck"})
q = G.on(-160, 330); G.way([(HG[0] - 20, HG[1] - 50, FL), (-140, 420, FL), (q[0], q[1], q[2])], "the way from the dunes to the Hourglass", r=2.8)
G.way([(HG[0] + 54, HG[1] - 10, FL), (0, 516, FL), (76, 548, FL)], "the way from the Hourglass to the Sunken Well", r=2.6)

# ---- the Glass Crowd (east of the dunes): where the Ember Sun never reached
G.district("the Glass Crowd", "a cavern 750 ft long with four hundred people standing in it, all of glass, all looking at the same dark wall", "truly dark", "the Wall They Watch", (400, -280, FL, 50, "the Glass Crowd"), ("oddities", "spirits", "undead"))
G.cavern(FL, [(350, -330, 44, 20), (410, -290, 60, 28), (440, -220, 50, 24)], "the Glass Crowd", rough=0.13)
rg = random.Random(1599)
for x, y in scatter(rg, (320, -370, 480, -180), 150, 6.5):
    if any(math.dist((x, y), c) < r - 7 for *c, r in ((350, -330, 44), (410, -290, 60), (440, -220, 50))) and abs((x - 350) * 0.77 - (y + 330) * 0.64) > 4.5:
        G.put("spires", {"at": [x, y, FL - 0.3], "height": 1.9 + 0.3 * math.sin(x), "radius": 0.42}); G.put("rocks", [x, y, FL + 1.72 + 0.1 * math.sin(x), 0.26, 0.02])
for k in range(5): G.put("crystals", {"at": [470 - k * 4, -190 + k * 3, FL], "count": 3, "size": 1.4, "color": GLASS})
G.put("glows", [464, -196, FL + 5, *GLASS, 60, 20, 0])
G.lair(436, -214, FL, 26, "oddities", "Dream Sovereign", "what they came to see", 0)
G.vista((330, -346, FL + 1.7), (464, -196, FL + 4), "a faint blue shine past four hundred still heads")
q = go(nearest(GC, (356, -524))); G.way([(346, -370, FL), (350, -430, FL), (360, -480, FL), q], "the way from the Glass Canyons to the Glass Crowd", r=2.6)
G.way([(CC[0] - 40, CC[1] - 80, FL), (470, -60, FL), (456, -130, FL), (446, -178, FL)], "the way from the Caravan Camp to the Glass Crowd", r=2.6)
G.nook([(466, -280, FL), (490, -300, FL), (500, -340, FL - 3), (484, -372, FL - 4)], "a glass mask, warm on the inside", GLASS)

G.dist = "the Caravan Camp"
G.district("the Caravan Camp", "the deep nomads' camp: tents round a fire, beasts at the rail", "firelit", "the fire", None, ())
G.note_camp(CC[0] + 6, CC[1] - 6, FL, "the Caravan Camp, a safe camp"); G.folk(CC[0] - 14, CC[1] + 10, FL, [("minstrel", "human"), ("stable hand", "beastfolk"), ("innkeeper", "elf"), ("elder", "beastfolk")])
G.shortcut([(SF[0] + 24, SF[1] + 14, FL), (120, -640, FL), (200, -520, FL), (280, -400, FL), (322, -346, FL)], "the mourners' cut", "a slab of glass that only breaks from the Crowd's side", r=2.0)

# ---- who lives where
G.district("the Stair Foot", "a cave with sand blown in over its floor", "firelit", "the two fires", None, ())
G.district("the Dune Sea", "a desert half a mile across under a crystal that burns like a low sun", "bright ember", "the Ember Sun", None, ("reptiles", "crawlers", "elementals"))
G.lair(DS[0] - 120, DS[1] - 140, FL, 30, "crawlers", "Scorpion Emperor", "the biggest dune moves")
G.lair(DS[0] + 180, DS[1] + 40, FL, 30, "elementals", "Storm Emperor", "the wind that made the dunes")
G.district("the Buried Temple", "a temple under the sand, its halls still clear", "gold", "the altar", None, ("undead",))
G.lair(BT[0], BT[1] + 4, TZ, 10, "undead", "Lich Sovereign", "the last priest, still holding the service", 3)
G.district("the Wind Pillars", "a forest of wind-cut stone", "ember", "the pillars", None, ("elementals", "reptiles"))
G.lair(WP[0] - 40, WP[1] + 50, FL, 26, "reptiles", "Ancient Dragon", "young, next to the other one")
G.district("the Sandfalls", "caves with sand pouring gold through their roofs", "gold", "the longest fall", None, ("crawlers", "ooze"))
G.lair(*SFa[6][:3], 16, "ooze", "Prism Maiden", "where the lightning went into the sand")
G.district("the Glass Canyons", "narrow canyons with walls of glass", "blue-green", "the walls", None, ("oddities", "constructs"))
G.lair(*go(GC[50]), 6, "constructs", "The Endless Arsenal", "every blade the canyons ever broke")
G.district("the Scorpion Dens", "low hot dens, their floors scattered with shells", "dim ember", "the shells", None, ("crawlers",))
G.lair(*SC[6][:3], 12, "crawlers", "Dune Sovereign", "the owner of the shells")
G.district("the Sunken Well", "a ring of carved stones round a shaft", "firelit", "the well", None, ())
G.district("the Mirage Caves", "caves with pools that look like water and are glass", "blue-green", "the driest pool", None, ("spirits", "oddities"))
G.lair(*NE[5][:3], 13, "spirits", "Lord of Contracts", "it sells water")
G.rename({"Stair Foot": "the Stair Foot", "Dune Sea": "the Dune Sea", "Buried Temple": "the Buried Temple", "Wind Pillars": "the Wind Pillars", "Caravan Camp": "the Caravan Camp", "Sandfalls": "the Sandfalls", "Glass Canyons": "the Glass Canyons", "Scorpion Dens": "the Scorpion Dens", "Sunken Well": "the Sunken Well", "Mirage Caves": "the Mirage Caves"})
G.view("vault-of-the-sun", (VS[0] + 4, VS[1] - 86, HZ + 1.7), (VS[0], VS[1] + 70, HZ + 14))
G.view("hourglass", (HG[0] + 44, HG[1] - 16, FL + 1.7), (HG[0], HG[1], FL + 18))
G.view("glass-crowd", (340, -342, FL + 1.7), (400, -290, FL + 1.6), "torch")
G.finish("neverdeep-floor-15", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
