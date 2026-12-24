"""Writes the Cinder Maw's floor 2, the Brimstone Keep (data/labyrinths/cinder-maw-floor-2.json): about a mile across,
the floor under the Ash Throat, where a lake of molten rock fills the middle cavern and a black keep stands on an island
in it, reached by two chain bridges and a slag causeway the lake has nearly eaten.

python3 cinder_maw2.py [neverdeep repo dir]

  The Stair Foot (south-west): the Cinder Stair from the Ash Throat comes down here.
  The Brimstone Lake (middle): a cavern a third of a mile across, a lake of molten rock filling its floor, and on an
      island in the lake the Brimstone Keep: black walls, four towers, a hall inside. Two chain bridges and a causeway reach it.
      The floor's landmark: its glow lights the ways around it.
  The Obsidian Spires (west): a cavern of black glass spires standing in pools of fire.
  The Ash Market (east): a long carved hall of stalls where the demon traders still come, braziers at every stall.
  The Horn Gate (north-west): a gate guarded by two great horned figures cut from the rock.
  The Smelters' Run (north): channels of molten rock running through cut tunnels, crossed on stone slabs.
  The Cage Hall (south-east): a hall hung with empty iron cages on chains.
  The Scorch Stair (north-east): the way down to floor 3.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Cinder Maw, floor 2: the Brimstone Keep", 0.8, 4002)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.24, 0.13, 0.09]
F.d["bounce"] = 0.8
F.d["haze"] = [0.3, 0.14, 0.08, 0.0009]
F.d["rock_tint"] = [0.5, 0.4, 0.37]
F.d["stone_tint"] = [0.42, 0.36, 0.36]       # the keep's black stone
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(40022)
FL = -80.0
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


def lava(x, y, z, sx, sy, what):
    F.d["lava"].append({"what": what, "center": [x, y, z], "size": [sx, sy]})


# ---------------- the Stair Foot (south-west) ----------------
SF = (-80.0, -660.0)
F.cave(SF[0], SF[1], FL, 24, "the Stair Foot", "Stair Foot", rough=0.25, height=18)
F.add("stairs", {"what": "the Cinder Stair, down from the Ash Throat", "from": [SF[0], SF[1] + 66, FL + 30], "to": [SF[0], SF[1] + 14, FL], "width": 5, "height": 6})
F.places.append((SF[0], SF[1] + 66, FL + 30, 6, "the Cinder Stair: the way up to floor 1", "Stair Foot"))
fire(SF[0] - 8, SF[1], FL)
fire(SF[0] + 8, SF[1], FL)

# ---------------- the Brimstone Lake and Keep (middle) ----------------
BL = (0.0, 0.0)
BZ = FL - 8
F.cave(BL[0], BL[1], BZ, 165, "the Brimstone Lake", "Brimstone Lake", rough=0.25, height=60)
dig("the lake's bed", BL[0] - 120, BL[1] - 110, BZ - 4, BL[0] + 120, BL[1] + 110, BZ + 0.1)
lava(BL[0], BL[1], BZ - 1.5, 236, 216, "the Brimstone Lake")
# the island and its keep
K = BL
solid("the keep's island", K[0] - 34, K[1] - 34, BZ - 8, K[0] + 34, K[1] + 34, BZ + 2)
solid("the keep's walls", K[0] - 26, K[1] - 26, BZ + 2, K[0] + 26, K[1] + 26, BZ + 22)
dig("the keep's hall", K[0] - 22, K[1] - 22, BZ + 2, K[0] + 22, K[1] + 22, BZ + 18)
for gx, gy in ((0, -26), (0, 26)):              # its two gates, on the bridges' line
    dig("the keep's gate", K[0] + gx - 3, K[1] + gy - 3, BZ + 2, K[0] + gx + 3, K[1] + gy + 3, BZ + 9)
for sx in (-1, 1):
    for sy in (-1, 1):
        F.d["pillars"].append({"at": [K[0] + sx * 26, K[1] + sy * 26, BZ + 2], "radius": 5, "height": 30})
        solid("a tower's cap", K[0] + sx * 26 - 5.5, K[1] + sy * 26 - 5.5, BZ + 32, K[0] + sx * 26 + 5.5, K[1] + sy * 26 + 5.5, BZ + 34)
        fire(K[0] + sx * 26, K[1] + sy * 26, BZ + 34)
for k in range(13):                             # battlements
    t = -24 + k * 4
    for (x, y) in ((K[0] + t, K[1] - 26), (K[0] + t, K[1] + 26), (K[0] - 26, K[1] + t), (K[0] + 26, K[1] + t)):
        solid("a merlon", x - 1, y - 1, BZ + 22, x + 1, y + 1, BZ + 24.5)
for i in range(4):                              # inside: a throne hall
    for sx in (-1, 1):
        F.d["pillars"].append({"at": [K[0] + sx * 12, K[1] - 15 + i * 10, BZ + 2], "radius": 1.4, "height": 16})
        if i % 2 == 0:
            fire(K[0] + sx * 18, K[1] - 15 + i * 10, BZ + 2)
solid("the dais", K[0] - 6, K[1] + 12, BZ + 1, K[0] + 6, K[1] + 20, BZ + 3)
solid("the iron throne", K[0] - 1.6, K[1] + 17, BZ + 3, K[0] + 1.6, K[1] + 19, BZ + 7)
glow(K[0], K[1], BZ + 14, LAMP, 250, 30)
for gy in (-1, 1):                              # the chain bridges, shore to gate
    F.add("bridges", {"what": "a chain bridge to the keep", "from": [K[0], K[1] + gy * 30, BZ + 2], "to": [K[0], K[1] + gy * 112, BZ], "width": 3.2})
    solid("a bridge's landing", K[0] - 6, K[1] + gy * 112 - 4, BZ - 6, K[0] + 6, K[1] + gy * 112 + 4, BZ)
    fire(K[0] - 4, K[1] + gy * 114, BZ)
    fire(K[0] + 4, K[1] + gy * 114, BZ)
for k in range(14):                             # the lake's light on the roof
    a = k / 14 * math.tau
    glow(BL[0] + math.cos(a) * 80, BL[1] + math.sin(a) * 74, BZ + 2, LAVA_GLOW, 700, 70)
for k in range(10):
    a = k / 10 * math.tau
    glow(BL[0] + math.cos(a) * 120, BL[1] + math.sin(a) * 110, BZ + 44, EMBER, 900, 80)
for k in range(20):                             # rocks round the shore
    a = r2.uniform(0, math.tau)
    F.d["rocks"].append([BL[0] + math.cos(a) * 128, BL[1] + math.sin(a) * 118, BZ, r2.uniform(3, 7), 0.25])
for side in (-1, 1):                            # the shore path round the lake, east and west
    for k in range(9):
        a = (k / 8 - 0.5) * math.pi * 0.9 + (0 if side > 0 else math.pi)
        fire(BL[0] + math.cos(a) * 138, BL[1] + math.sin(a) * 126, BZ)

# ---------------- the Obsidian Spires (west) ----------------
OS = (-540.0, 80.0)
F.cave(OS[0], OS[1], FL, 90, "the Obsidian Spires", "Obsidian Spires", rough=0.22, height=44)
for k in range(60):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 82)
    F.d["spires"].append({"at": [OS[0] + math.cos(a) * d, OS[1] + math.sin(a) * d, FL], "height": r2.uniform(6, 26), "radius": r2.uniform(1.2, 3.2)})
for k in range(8):
    a, d = r2.uniform(0, math.tau), r2.uniform(15, 65)
    x, y, s = OS[0] + math.cos(a) * d, OS[1] + math.sin(a) * d, r2.uniform(8, 16)
    dig("a fire pool's hollow", x - s / 2, y - s / 2, FL - 2, x + s / 2, y + s / 2, FL + 0.1)
    lava(x, y, FL - 1.0, s, s, "a pool of fire among the spires")
    glow(x, y, FL + 1, LAVA_GLOW, 300, 30)
for k in range(6):
    a = k / 6 * math.tau
    glow(OS[0] + math.cos(a) * 50, OS[1] + math.sin(a) * 50, FL + 32, EMBER, 800, 60)
F.d["crystals"].append({"at": [OS[0], OS[1], FL], "count": 10, "size": 3.5, "color": [0.6, 0.2, 0.9]})

# ---------------- the Ash Market (east) ----------------
AM = (520.0, 60.0)
F.hall(AM[0], AM[1], FL, 62, 300, 16, "the Ash Market", "Ash Market")
AWN = [[0.55, 0.1, 0.12], [0.35, 0.12, 0.4], [0.6, 0.3, 0.08], [0.2, 0.08, 0.08], [0.45, 0.2, 0.05]]
for i in range(16):                             # four rows of stalls, two aisles between them
    y = AM[1] - 140 + i * 18.5
    for x, f in ((-26, 1), (-7, -1), (7, 1), (26, -1)):
        if (i == 7 or i == 8) and abs(x) < 10:  # a crossing in the middle
            continue
        F.d["stalls"].append({"at": [AM[0] + x, y, FL], "facing": [f, 0], "width": 8, "color": r2.choice(AWN)})
    if i % 2 == 0:
        fire(AM[0] - 12.5, y + 9, FL, LAMP)
        fire(AM[0] + 12.5, y, FL, EMBER)
for i in range(7):                              # strings of red lanterns over the aisles
    y = AM[1] - 135 + i * 45
    for xa in (-16.5, 16.5):
        F.d["garlands"].append({"from": [AM[0] + xa - 9, y, FL + 9], "to": [AM[0] + xa + 9, y + 12, FL + 9], "count": 7, "color": [1.0, 0.35, 0.15]})
for k in range(6):
    glow(AM[0], AM[1] - 125 + k * 50, FL + 13, LAMP, 600, 50)
F.places.append((AM[0], AM[1], FL, 150, "the Ash Market", "Ash Market"))

# ---------------- the Horn Gate (north-west) ----------------
HG = (-380.0, 520.0)
F.cave(HG[0], HG[1], FL, 50, "the Horn Gate", "Horn Gate", rough=0.22, height=40)
for sx in (-1, 1):                              # the two guardians, seated, horned, facing the way in
    x = HG[0] + sx * 18
    y = HG[1] + 10
    F.d["rocks"].append([x, y, FL + 4, 6, 0.15])                 # knees and seat
    F.d["rocks"].append([x, y + 4, FL + 12, 5.5, 0.12])          # body
    F.d["rocks"].append([x, y + 3, FL + 20, 3.6, 0.1])           # head
    for hs in (-1, 1):                          # horns curling up and out
        pts = [(x + hs * 2.4, y + 3, FL + 22), (x + hs * 5, y + 3, FL + 24), (x + hs * 6.5, y + 2, FL + 28), (x + hs * 5.5, y + 1, FL + 31)]
        for i in range(len(pts) - 1):
            for t in range(6):
                u = t / 6
                p = [a + (b - a) * u for a, b in zip(pts[i], pts[i + 1])]
                F.d["rocks"].append([*p, 1.3 - (i * 6 + t) * 0.05, 0.0])
    fire(x - sx * 6, y - 8, FL)
glow(HG[0], HG[1], FL + 30, EMBER, 900, 60)

# ---------------- the Smelters' Run (north) ----------------
SR = carved_grid(F, random.Random(4031), -180, 380, 10, 7, 36, FL, "a smelters' tunnel", "Smelters' Run", width=7.0, height=9.0, room=0.2)
for x, y, z in SR:
    if r2.random() < 0.55:                       # a channel of molten rock along the tunnel's floor
        dig("a channel", x - 1.2, y - 18, z - 2, x + 1.2, y + 18, z + 0.1)
        lava(x, y, z - 1.0, 2.4, 36, "a molten channel")
        solid("a slab across the channel", x - 2.2, y - 1.6, z - 1.2, x + 2.2, y + 1.6, z)
        glow(x, y, z + 1, LAVA_GLOW, 120, 16)
    elif r2.random() < 0.4:
        fire(x + 2.5, y, z)
F.places.append((-18, 488, FL, 170, "the Smelters' Run", "Smelters' Run"))

# ---------------- the Cage Hall (south-east) ----------------
CH = (480.0, -480.0)
F.cave(CH[0], CH[1], FL, 70, "the Cage Hall", "Cage Hall", rough=0.22, height=40)
for k in range(26):
    a, d = r2.uniform(0, math.tau), r2.uniform(0, 60)
    x, y = CH[0] + math.cos(a) * d, CH[1] + math.sin(a) * d
    top = FL + 40 - d * 0.2
    z = r2.uniform(FL + 6, top - 10)
    F.d["ropes"].append({"top": [x, y, top], "length": top - (z + 4.4)})
    for (bx, by) in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6), (0, -1.6), (0, 1.6), (-1.6, 0), (1.6, 0)):   # bars round it, a floor, a lid
        solid("a cage's bar", x + bx - 0.22, y + by - 0.22, z, x + bx + 0.22, y + by + 0.22, z + 4.2)
    solid("a cage's floor", x - 1.9, y - 1.9, z - 0.4, x + 1.9, y + 1.9, z)
    solid("a cage's lid", x - 1.9, y - 1.9, z + 4.0, x + 1.9, y + 1.9, z + 4.4)
for k in range(6):
    a = k / 6 * math.tau
    glow(CH[0] + math.cos(a) * 40, CH[1] + math.sin(a) * 40, FL + 26, EMBER, 700, 55)
    fire(CH[0] + math.cos(a + 0.4) * 55, CH[1] + math.sin(a + 0.4) * 55, FL)

# ---------------- the Scorch Stair (north-east) ----------------
SS = (520.0, 560.0)
F.cave(SS[0], SS[1], FL, 28, "the Scorch Stair's cave", "Scorch Stair", rough=0.22, height=22)
F.add("stairs", {"what": "the Scorch Stair, down to floor 3", "from": [SS[0] + 20, SS[1], FL], "to": [SS[0] + 80, SS[1], FL - 40], "width": 5, "height": 6})
F.places.append((SS[0] + 80, SS[1], FL - 40, 6, "the Scorch Stair: the way down to floor 3", "Scorch Stair"))
lava(SS[0] - 8, SS[1] - 8, FL - 0.8, 8, 8, "a fire pit by the stair")
dig("the fire pit", SS[0] - 12, SS[1] - 12, FL - 2, SS[0] - 4, SS[1] - 4, FL + 0.1)
glow(SS[0], SS[1], FL + 14, EMBER, 500, 40)

# ---------------- the ways between ----------------
def link(a, b, radius=3.6):
    F.burrow(a, b, radius=radius, rough=0.25, wander=8)


link((SF[0], SF[1] + 22, FL), (BL[0] - 40, BL[1] - 150, BZ), 4.0)
link((BL[0] - 160, BL[1], BZ), (OS[0] + 88, OS[1], FL), 4.0)
link((BL[0] + 160, BL[1], BZ), (AM[0] - 35, AM[1], FL), 4.0)
link((BL[0], BL[1] + 150, BZ), nearest(SR, (0, 380)), 4.0)
link(nearest(SR, (-180, 500)), (HG[0] + 48, HG[1], FL), 3.6)
link((HG[0], HG[1] - 48, FL), (OS[0] + 20, OS[1] + 88, FL), 3.6)
link(nearest(SR, (144, 600)), (SS[0] - 28, SS[1], FL), 3.6)
link((AM[0], AM[1] + 150, FL), (SS[0], SS[1] - 28, FL), 3.6)
link((AM[0], AM[1] - 150, FL), (CH[0], CH[1] + 68, FL), 3.6)
link((BL[0] + 120, BL[1] - 110, BZ), (CH[0] - 68, CH[1], FL), 3.6)
link((OS[0], OS[1] - 88, FL), (SF[0] - 22, SF[1], FL), 3.6)
for p in [(-300, -300), (260, -280), (-700, -380), (700, -160), (-720, 420), (260, 300)]:   # hot side caves, a fire in each
    F.cave(p[0], p[1], FL, 15, "a hot cave", "Brimstone Keep", rough=0.25, height=13)
    lava(p[0] + 3, p[1], FL - 0.8, 5, 5, "a fire crack")
    dig("a fire crack", p[0] + 0.5, p[1] - 2.5, FL - 2, p[0] + 5.5, p[1] + 2.5, FL + 0.1)
    glow(p[0], p[1], FL + 8, EMBER, 250, 25)
link((-300, -300 + 15, FL), (BL[0] - 110, BL[1] - 110, BZ), 3.0)
link((-300 - 15, -300, FL), (SF[0] + 10, SF[1] + 20, FL), 3.0)
link((260, -280 + 15, FL), (BL[0] + 110, BL[1] - 110, BZ), 3.0)
link((-700, -380 + 15, FL), (OS[0] - 30, OS[1] - 85, FL), 3.0)
link((700, -160 - 15, FL), (CH[0] + 60, CH[1] + 35, FL), 3.0)
link((700 - 15, -160, FL), (AM[0] + 35, AM[1] - 100, FL), 3.0)
link((-720, 420 - 15, FL), (OS[0] - 40, OS[1] + 80, FL), 3.0)
link((260, 300 - 15, FL), (BL[0] + 100, BL[1] + 120, BZ), 3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0] + 4, SF[1] - 10, FL + 1.7], "look": [SF[0], SF[1] + 30, FL + 6]},
    "brimstone-keep": {"eye": [K[0] + 40, K[1] - 100, BZ + 12], "look": [K[0], K[1] - 10, BZ + 10], "float": True},
    "keep-hall": {"eye": [K[0], K[1] - 20, BZ + 3.7], "look": [K[0], K[1] + 18, BZ + 5]},
    "obsidian-spires": {"eye": [OS[0] + 75, OS[1] - 10, FL + 2], "look": [OS[0], OS[1], FL + 10], "float": True},
    "ash-market": {"eye": [AM[0] + 16.5, AM[1] - 145, FL + 2], "look": [AM[0] + 16.5, AM[1] - 60, FL + 3]},
    "horn-gate": {"eye": [HG[0], HG[1] - 30, FL + 2], "look": [HG[0], HG[1] + 10, FL + 16], "float": True},
    "smelters-run": {"eye": [SR[23][0] + 2, SR[23][1], FL + 2.5], "look": [SR[24][0], SR[24][1], FL + 1], "float": True},
    "cage-hall": {"eye": [CH[0] + 35, CH[1] - 15, FL + 3], "look": [CH[0], CH[1], FL + 14], "float": True},
})
out = f"{REPO}/data/labyrinths/cinder-maw-floor-2.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"goblin-kin": ["Infernal", "Hob"], "elementals": ["Fire", "Earth"], "reptiles": ["Flame", "Wyrm", "Dragonblood"], "spirits": ["Pact", "Haunt"], "constructs": ["Steel", "Gears", "Hoard"], "beasts": ["Night", "Wing"], "undead": ["Bone", "Rot"], "crawlers": ["Stinger"]}
G.facing_in, G.came_from = 90, "cinder-maw-floor-1"
G.campers = [("trader", "demon"), ("brewer", "dwarf"), ("washer", "beastfolk")]
START = G.entry("the Cinder Stair, down from the Ash Throat", (SF[0], SF[1] - 76, FL + 24), (SF[0], SF[1] - 21, FL))
G.dig(SF[0] - 2.5, SF[1] - 21.6, FL, SF[0] + 2.5, SF[1] - 6, FL + 6, "the Cinder Stair's foot", 0.4)
go = G.bend([(-180, 380, 144, 596, 13, 170)])
for sx in (-1, 1):   # the shore made whole: the lake's corners cut back so its four banks join
    for sy in (-1, 1):
        G.dig(sx * 119, sy * 86, BZ, sx * 146, sy * 134, BZ + 8, "the lake's shore, cut back", 0.6); G.dig(sx * 92, sy * 112, BZ, sx * 146, sy * 134, BZ + 8, "the lake's shore, cut back", 0.6)
        G.fill(sx * 119.5, sy * 86, BZ - 5, sx * 146, sy * 134, BZ, "the lake's shore, cut back: its floor"); G.fill(sx * 92, sy * 111, BZ - 5, sx * 146, sy * 134, BZ, "the lake's shore, cut back: its floor")
G.d["rocks"] = [q for q in G.d["rocks"] if not (100 < abs(q[0]) < 150 and 90 < abs(q[1]) < 140)]
SMOKE = [0.9, 0.55, 0.35]
# the third way to the keep: a causeway of slag, and the postern it leads to
for k in range(9):
    x = -119 + k * 10; G.fill(x, 0 - 1.8 + math.sin(k * 1.4), BZ - 5, x + 11, 0 + 1.8 + math.sin(k * 1.4), BZ + 0.05 * (k % 3), "the slag causeway to the keep", built=False)
G.steps((-33, 0, BZ + 2), (-36.5, 0, BZ), 4, BZ - 5, "the postern step", landing=1.5)
G.dig(-29, -1.5, BZ + 2, -20, 1.5, BZ + 5.5, "the keep's postern")
G.fill(-160, -5, BZ - 3, -117, 5, BZ, "the causeway's landing: its floor")
G.d["unreached"] += [{"box": [K[0] - 36, K[1] - 36, K[0] + 36, K[1] + 36], "above": BZ + 5, "why": "the keep's walls and towers, their stairs long fallen"},
                     {"box": [HG[0] - 30, HG[1] - 10, HG[0] + 30, HG[1] + 26], "above": FL + 1.5, "why": "the horned guardians' laps"},
                     {"box": [CH[0] - 70, CH[1] - 70, CH[0] + 70, CH[1] + 70], "above": FL + 2, "why": "the hung cages"}]
G.district("the Brimstone Keep", "a black keep on an island in a lake of molten rock", "red from the lake", "the Iron Throne", (0, 60, BZ, 40, "the Brimstone Keep"), ("goblin-kin", "elementals"))
G.guardian(K[0], K[1] + 2, BZ + 2, 20, "the Castellan of Brimstone, an Infernal Duke who has held the keep for a king who never came", "goblin-kin", "the throne hall of the Brimstone Keep")

# ---- the Debtors' Vaults (south-west): where the contracts are kept
G.district("the Debtors' Vaults", "three black vaults, slabs of names standing in rows like shelves, every one signed and not one of them read", "truly dark", "the Long Ledger", (-390, -400, FL, 60, "the Debtors' Vaults"), ("spirits", "constructs"))
DV = [(-330, -420, 66, 60, 14), (-430, -400, 80, 70, 18), (-430, -500, 60, 60, 14)]
for n_, (x, y, w, l, hh) in enumerate(DV):
    what = ("the First Vault", "the Long Ledger's Vault", "the Paid Vault")[n_]; G.hall(x, y, FL, w, l, hh, what)
    for i in range(int((w - 14) / 7)):
        for e in (-1, 1):
            xx = x - w / 2 + 9 + i * 7
            if (i * 3 + e + n_) % 7: G.fill(xx - 0.5, y + e * 5, FL - 0.5, xx + 0.5, y + e * (l / 2 - 5), FL + 4 + (i % 3), "a slab of names", built=True)
G.way([(-362, -418, FL), (-392, -412, FL)], "the first vault's door", cut=True, width=3.2); G.way([(-430, -434, FL), (-430, -472, FL)], "the paid door", cut=True, width=3.2)
G.put("crystals", {"at": [-466, -400, FL], "count": 5, "size": 0.9, "color": [0.7, 0.2, 0.9]}); G.put("glows", [-462, -400, FL + 3, 0.7, 0.25, 0.9, 90, 26, 0])
G.lair(-450, -398, FL, 18, "spirits", "Demon", "the clerk: it knows what you owe", 0)
G.way([(SF[0] - 20, SF[1] - 2, FL), (-160, -650, FL), (-250, -580, FL), (-320, -500, FL), (-326, -448, FL)], "the debtors' road, from the Stair Foot", cut=True, width=3.4)
G.way([(-464, -386, FL), (-520, -340, FL), (-560, -220, FL), (-556, -90, FL), (OS[0], OS[1] - 86, FL)], "the way from the Vaults to the Obsidian Spires", r=2.6)
G.nook([(-456, -520, FL), (-490, -530, FL), (-520, -520, FL - 4), (-530, -496, FL - 4)], "the one contract with the devil's name in the wrong place", [0.7, 0.2, 0.9])

# ---- the Brass Baths (north-east): demons like a wash too
G.district("the Brass Baths", "a colonnaded bath hall 370 ft long over a hot spring, three sunk baths, steam to the ceiling", "warm, through steam", "the Middle Bath", (350, 302, FL, 60, "the Brass Baths"), ("elementals", "reptiles"))
BB = (350, 302)
G.vaulted(BB[0], BB[1], FL, 112, 70, 22, "the Brass Baths", along="x", bay=12, lamps=EMBER, every=2)
for k in range(3):
    x = BB[0] - 36 + k * 36; G.dig(x - 13, BB[1] - 11, FL - 1.3, x + 13, BB[1] + 11, FL + 0.5, "a sunk bath"); G.put("pools", {"what": "a sunk bath", "center": [x, BB[1], FL - 0.35], "size": [26, 22], "color": [0.5, 0.34, 0.2]})
    for e in (-1, 1): G.steps((x, BB[1] + e * 11, FL), (x, BB[1] + e * 9, FL - 0.8), 8, FL - 1.4, "a bath's steps", landing=0.5)
    G.put("mist", {"what": "steam off a bath", "center": [x, BB[1], FL + 4], "half": [12, 10, 4.5], "density": 0.03, "color": [1.0, 0.85, 0.7]}); G.put("glows", [x, BB[1], FL + 2, *SMOKE, 260, 34, 0])
G.lair(BB[0] - 36, BB[1] + 20, FL, 10, "elementals", "Steam Spirit", "the attendant")
G.way([(264, 301, FL), (280, 302, FL), (297, 302, FL)], "the bathers' door, out of the hot cave", cut=True, width=4, hgt=5, lamps=EMBER, gap=12)
G.way([(403, 302, FL), (440, 298, FL), (470, 262, FL), (500, 204, FL)], "Towel Street, from the Ash Market to the Baths", cut=True, width=4.4, hgt=5.5, lamps=EMBER, gap=24)
G.dist = "the Brass Baths"; G.hall(350, 368, FL, 28, 20, 7, "the Cooling Room"); G.way([(350, 334, FL), (350, 360, FL)], "the Cooling Room's door", cut=True, width=2.8)
G.camp(350, 369, FL, "the Cooling Room, a safe camp", seats=4)
G.shortcut([(SS[0] - 22, SS[1] - 14, FL), (440, 500, FL), (390, 440, FL), (358, 374, FL)], "the stokers' passage", "bolted from the Cooling Room", r=2.0)

G.d["unreached"].append({"box": [-200, 350, 170, 610], "below": FL - 1.2, "why": "the smelters' channels"})
# ---- the ways on
G.exit(SS[0] + 78, SS[1], FL - 39, "the Scorch Stair", "floor 3", ("the chain behind the Iron Throne, that lifts the Scorch Stair's grate", (K[0] + 10, K[1] + 19, BZ + 2)), facing=0)
G.district("the Cage Hall", "a hall hung with empty iron cages", "firelit", "the lowest cage", None, ("beasts", "constructs"))
G.hall(566, -560, FL, 22, 22, 10, "the Climbers' Gatehouse"); G.way([(CH[0] + 42, CH[1] - 42, FL), (546, -544, FL), (560, -552, FL)], "the way to the Climbers' Gatehouse", cut=True, width=4)
G.gate(566, -564, FL, "the Brimstone Climb", "cinder-maw-floor-2", facing=270)
G.lair(CH[0] - 20, CH[1] + 20, FL, 24, "beasts", "Blood Swarm", "the cages aren't for them; they just like it")

G.district("the Stair Foot", "a warm cave, two fires", "firelit", "the fires", None, ())
G.district("the Obsidian Spires", "black glass spires standing in pools of fire", "red, broken up by glass", "the violet heart", None, ("reptiles", "elementals"))
G.lair(OS[0] - 20, OS[1] - 30, FL, 26, "reptiles", "Great Drake", "it keeps its scales sharp on the spires")
G.district("the Ash Market", "a hall of stalls 980 ft long where the demon traders still come", "lantern-lit", "the crossing", None, ("goblin-kin", "constructs"))
G.lair(AM[0], AM[1] - 120, FL, 12, "constructs", "Door Mimic", "the last stall sells doors")
G.folk(AM[0], AM[1] + 4, FL, [("trader", "demon"), ("glassblower", "demon"), ("porter", "demon"), ("innkeeper", "demon")])
G.district("the Horn Gate", "two horned giants of rock, seated either side of a door that isn't there any more", "firelit", "the guardians", None, ("goblin-kin",))
G.lair(HG[0], HG[1] - 20, FL, 16, "goblin-kin", "Hellhound Rider", "they ask for the password; there isn't one")
G.district("the Smelters' Run", "tunnels with molten rock running down their middles", "red", "the channels", None, ("elementals", "crawlers"))
G.lair(*go(SR[35]), 8, "elementals", "Inferno", "a spill that never cooled")
G.district("the Scorch Stair", "a cave round a fire pit and a grated stair", "red", "the grate", None, ())
G.rename({"Stair Foot": "the Stair Foot", "Brimstone Lake": "the Brimstone Keep", "Obsidian Spires": "the Obsidian Spires", "Ash Market": "the Ash Market", "Horn Gate": "the Horn Gate", "Smelters' Run": "the Smelters' Run", "Cage Hall": "the Cage Hall", "Scorch Stair": "the Scorch Stair"})
G.view("slag-causeway", (-140, 3, BZ + 1.7), (-26, 0, BZ + 14))
G.view("debtors-vaults", (-396, -400, FL + 1.7), (-460, -399, FL + 3), "torch")
G.view("brass-baths", (BB[0] - 52, BB[1] - 14, FL + 1.7), (BB[0] + 20, BB[1] + 2, FL + 5))
G.finish("cinder-maw-floor-2", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
