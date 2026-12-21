"""Writes the Cinder Maw's floor 2, the Brimstone Keep (data/labyrinths/cinder-maw-floor-2.json): about a mile across,
the floor under the Ash Throat, where a lake of molten rock fills the middle cavern and a black keep stands on an island
in it, reached only by two chain bridges.

python3 cinder_maw2.py [neverdeep repo dir]

  The Stair Foot (south-west): the Cinder Stair from the Ash Throat comes down here.
  The Brimstone Lake (middle): a cavern a third of a mile across, a lake of molten rock filling its floor, and on an
      island in the lake the Brimstone Keep: black walls, four towers, a hall inside. Two chain bridges reach it.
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
F.add("stairs", {"what": "the Cinder Stair, down from the Ash Throat", "from": [SF[0], SF[1] + 40, FL + 30], "to": [SF[0], SF[1] + 14, FL], "width": 5, "height": 6})
F.places.append((SF[0], SF[1] + 40, FL + 30, 6, "the Cinder Stair: the way up to floor 1", "Stair Foot"))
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
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
