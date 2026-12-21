"""Writes the Sunken Archive's floor 3, the Hall of Names (data/labyrinths/sunken-archive-floor-3.json): about a mile
across, where the archivists kept the names of everyone who ever lived in the buried city, carved in stone.

python3 sunken_archive3.py [neverdeep repo dir]

  The Stair Foot (north-west): the Deep Stair from the Lamp Halls comes down here.
  The Hall of Names (middle): a round hall a quarter mile across, its walls carved floor to roof with names, a
      spiral ramp climbing the wall to the top, and the great Index, a pillar of carved stone, at its middle. The
      floor's landmark.
  The Drowned Stacks (west): shelf-halls where groundwater came in; you wade between the shelves.
  The Gallery of Maps (east): a long gallery with great maps of the old world laid into its floor in coloured stone.
  The Clockwork Catalogue (south-east): a maze of passages where great stone wheels once turned to find a name.
  The Ash Room (south-west): where the archivists burned what they could not keep; a cavern of grey ash, one fire
      still burning.
  The Sand Gardens (north-east): courts of raked sand round standing stones, lamps along their edges.
  The Sealed Door (south): a great round stone door, rolled aside; the stair beyond goes down to floor 4.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Sunken Archive, floor 3: the Hall of Names", 0.8, 5003)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.2, 0.17, 0.13]
F.d["bounce"] = 0.9
F.d["haze"] = [0.35, 0.3, 0.22, 0.0011]
F.d["rock_tint"] = [0.72, 0.62, 0.48]
F.d["stone_tint"] = [0.86, 0.78, 0.62]
F.d["stone_scale"] = 1.2
r2 = random.Random(50033)
FL = -110.0
LAMP = [1.0, 0.72, 0.4]
SAND = [0.9, 0.75, 0.5]
STAR = [0.85, 0.9, 1.0]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


# ---------------- the Stair Foot (north-west) ----------------
SF = (-380.0, 700.0)
F.hall(SF[0], SF[1], FL, 30, 30, 12, "the Stair Foot", "Stair Foot")
F.add("stairs", {"what": "the Deep Stair, down from the Lamp Halls", "from": [-380.0, 754.0, FL + 4], "to": [-380.0, 716.0, FL], "width": 5, "height": 7})
F.places.append((-380.0, 754.0, FL + 4, 6, "the Deep Stair: the way up to floor 2", "Stair Foot"))
for k in range(4):
    fire(SF[0] - 10 + (k % 2) * 20, SF[1] - 10 + (k // 2) * 20, FL)

# ---------------- the Hall of Names (middle) ----------------
HN = (0.0, 120.0)
HR, HH = 120.0, 64.0
for k in range(36):                             # a round hall: carved as a ring of tall cut blocks
    a = k / 36 * math.tau
    for rr in (0.25, 0.5, 0.75, 0.95):
        x, y = HN[0] + math.cos(a) * HR * rr, HN[1] + math.sin(a) * HR * rr
        s = HR * 0.2
        dig("the Hall of Names", x - s, y - s, FL, x + s, y + s, FL + HH)
for k in range(48):                             # ribs up the wall between the panels of names
    a = k / 48 * math.tau
    x, y = HN[0] + math.cos(a) * (HR + 1), HN[1] + math.sin(a) * (HR + 1)
    F.d["pillars"].append({"at": [x, y, FL], "radius": 1.4, "height": HH})
    if k % 2 == 0:
        glow(HN[0] + math.cos(a) * (HR - 4), HN[1] + math.sin(a) * (HR - 4), FL + 6 + (k % 6) * 9, LAMP, 120, 14)
n = 160                                         # the spiral ramp, twice round the wall up to a gallery near the roof
for i in range(n):
    t = i / n
    a = t * 2 * math.tau
    x, y, z = HN[0] + math.cos(a) * (HR - 4), HN[1] + math.sin(a) * (HR - 4), FL + t * (HH - 10)
    solid("the spiral ramp", x - 3.4, y - 3.4, z - 0.8, x + 3.4, y + 3.4, z)
F.d["pillars"].append({"at": [HN[0], HN[1], FL], "radius": 7.0, "height": HH - 4})       # the Index
for k in range(6):
    F.d["rocks"].append([HN[0], HN[1], FL + 6 + k * 9, 8.0, 0.05])                     # carved bands round it
glow(HN[0], HN[1], FL + HH - 6, STAR, 3000, 140)
for k in range(8):
    a = k / 8 * math.tau
    fire(HN[0] + math.cos(a) * 16, HN[1] + math.sin(a) * 16, FL)
    glow(HN[0] + math.cos(a) * 60, HN[1] + math.sin(a) * 60, FL + 40, LAMP, 1200, 80)
F.places.append((HN[0], HN[1], FL, HR, "the Hall of Names", "Hall of Names"))

# ---------------- the Drowned Stacks (west) ----------------
DSn = carved_grid(F, random.Random(5071), -800, -320, 10, 12, 30, FL, "the Drowned Stacks", "Drowned Stacks", width=5.0, height=10.0, room=0.15)
for i, (x, y, z) in enumerate(DSn):
    F.d["pools"].append({"what": "groundwater", "center": [x, y, z + 0.6], "size": [32, 32]})
    if i % 2 == 0:
        solid("a shelf", x - 2.4, y + 4, z - 1, x + 2.4, y + 5, z + 8)
    glow(x, y, z + 8, LAMP, 120, 20)
    if i % 3 == 0:
        fire(x + 2, y - 2, z + 0.6)
F.places.append((-665, -155, FL, 190, "the Drowned Stacks", "Drowned Stacks"))

# ---------------- the Gallery of Maps (east) ----------------
GM = (560.0, 80.0)
GW, GL2 = 46.0, 420.0
F.hall(GM[0], GM[1], FL, GW, GL2, 14, "the Gallery of Maps", "Gallery of Maps")
STONES = [[0.55, 0.65, 0.85], [0.75, 0.68, 0.45], [0.5, 0.7, 0.45], [0.8, 0.5, 0.4]]
for k in range(6):                              # great maps laid into the floor in coloured stone
    my = GM[1] - GL2 / 2 + 40 + k * 66
    rm = random.Random(k + 70)
    F.d["pools"].append({"what": "a map's sea, blue stone", "center": [GM[0], my, FL + 0.1], "size": [34, 52]})
    for j in range(6):                          # the lands: low inlaid stones a hand above the blue
        cx, cy = GM[0] + rm.uniform(-11, 11), my + rm.uniform(-18, 18)
        w, l = rm.uniform(2, 6), rm.uniform(2, 7)
        solid("a land on the map", cx - w, cy - l, FL - 1, cx + w, cy + l, FL + 0.25)
    fire(GM[0] - GW / 2 + 3, my, FL)
    fire(GM[0] + GW / 2 - 3, my, FL)
    glow(GM[0], my, FL + 12, LAMP, 600, 40)
F.places.append((GM[0], GM[1], FL, 200, "the Gallery of Maps", "Gallery of Maps"))

# ---------------- the Clockwork Catalogue (south-east) ----------------
CC = carved_grid(F, random.Random(5081), 200, -790, 11, 9, 32, FL, "the Clockwork Catalogue", "Clockwork Catalogue", width=3.6, height=8.0, room=0.3)
for i, (x, y, z) in enumerate(CC):
    if i % 4 == 0:                              # a great stone wheel standing in a niche
        for k in range(20):
            a = k / 20 * math.tau
            F.d["rocks"].append([x + 2.6, y + math.cos(a) * 3.0, z + 3.6 + math.sin(a) * 3.0, 0.6, 0.0])
        F.d["rocks"].append([x + 2.6, y, z + 3.6, 0.9, 0.0])
    if i % 3 == 1:
        glow(x, y, z + 7, LAMP, 120, 16)
F.places.append((360, -662, FL, 180, "the Clockwork Catalogue", "Clockwork Catalogue"))

# ---------------- the Ash Room (south-west) ----------------
AR = (-440.0, -620.0)
F.cave(AR[0], AR[1], FL, 100, "the Ash Room", "Ash Room", rough=0.22, height=40)
for k in range(30):                             # heaps of grey ash
    a, d = r2.uniform(0, math.tau), r2.uniform(10, 85)
    F.d["rocks"].append([AR[0] + math.cos(a) * d, AR[1] + math.sin(a) * d, FL - 2, r2.uniform(3, 7), 0.25])
fire(AR[0], AR[1], FL, [1.0, 0.55, 0.25])
glow(AR[0], AR[1], FL + 4, LAMP, 1800, 70)
F.d["mist"].append({"what": "ash in the air", "center": [AR[0], AR[1], FL + 14], "half": [80, 80, 14], "density": 0.006, "color": [0.75, 0.72, 0.7]})
F.places.append((AR[0], AR[1], FL, 95, "the Ash Room", "Ash Room"))

# ---------------- the Sand Gardens (north-east) ----------------
SG = carved_grid(F, random.Random(5091), 260, 420, 5, 4, 90, FL, "the Sand Gardens", "Sand Gardens", width=4.0, height=10.0, room=0.0)
for i, (x, y, z) in enumerate(SG):
    s = 24
    F.hall(x, y, z, s * 2, s * 2, 16, "a sand garden", "Sand Gardens")
    for k in range(3):                          # standing stones in the raked sand
        a = k / 3 * math.tau + i
        F.d["pillars"].append({"at": [x + math.cos(a) * 9, y + math.sin(a) * 9, z], "radius": 1.6, "height": 3 + k * 1.5})
    for k in range(4):
        fire(x + (k % 2 * 2 - 1) * (s - 3), y + (k // 2 * 2 - 1) * (s - 3), z)
    glow(x, y, z + 12, SAND, 400, 34)
F.places.append((440, 555, FL, 200, "the Sand Gardens", "Sand Gardens"))

# ---------------- the Sealed Door (south) ----------------
SD = (0.0, -620.0)
F.hall(SD[0], SD[1], FL, 40, 40, 16, "the Sealed Door's hall", "Sealed Door")
F.d["door_stones"].append({"at": [SD[0] + 9, SD[1] - 20, FL + 5.5], "facing": [0, 1], "radius": 6.0})
dig("the doorway", SD[0] - 5, SD[1] - 30, FL, SD[0] + 5, SD[1] - 19, FL + 10)
F.add("stairs", {"what": "the stair beyond the Sealed Door, down to floor 4", "from": [SD[0], SD[1] - 30, FL], "to": [SD[0], SD[1] - 90, FL - 40], "width": 5, "height": 7})
F.places.append((SD[0], SD[1] - 90, FL - 40, 6, "the Sealed Door: the way down to floor 4", "Sealed Door"))
for k in range(4):
    fire(SD[0] - 14 + (k % 2) * 28, SD[1] - 14 + (k // 2) * 28, FL)
glow(SD[0], SD[1], FL + 12, LAMP, 900, 40)

# ---------------- the ways between ----------------
def way(a, b, what, w=6.0, h=10.0):
    """An L-shaped carved way: along x, then along y."""
    F.corridor((a[0], a[1], FL), (b[0], a[1], FL), w, h, what)
    F.corridor((b[0], a[1], FL), (b[0], b[1], FL), w, h, what)


way((SF[0] + 15, SF[1]), (HN[0] - 30, HN[1] + HR - 10), "the Names Way")
way((HN[0] + HR - 10, HN[1]), (GM[0] - GW / 2, HN[1]), "the Gallery Way")
way((HN[0], HN[1] - HR + 10), (SD[0], SD[1] + 20), "the Door Way")
way((HN[0] - HR + 10, HN[1] - 20), (-530, HN[1] - 20), "the Stacks Way")
way((SD[0] - 20, SD[1]), (AR[0] + 60, AR[1] + 60), "the Ash Way", 5.0, 9.0)
way((SD[0] + 20, SD[1]), (200, -630), "the Catalogue Way", 5.0, 9.0)
way((GM[0], GM[1] - GL2 / 2), (520, -534), "a side way", 5.0, 9.0)
way((GM[0], GM[1] + GL2 / 2), (620, 420), "a side way", 5.0, 9.0)
way((260, 600), (HN[0] + 40, HN[1] + HR - 10), "a side way", 5.0, 9.0)
way((-530, -320), (AR[0], AR[1] + 90), "a side way", 5.0, 9.0)
way((-800, 10), (SF[0] - 15, SF[1]), "a side way", 5.0, 9.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "stair-foot": {"eye": [SF[0], SF[1] + 10, FL + 1.7], "look": [SF[0] + 30, SF[1] - 10, FL + 4]},
    "hall-of-names": {"eye": [HN[0] + 20, HN[1] - HR + 18, FL + 4], "look": [HN[0], HN[1], FL + 26], "float": True},
    "the-index": {"eye": [HN[0] + 30, HN[1] - 30, FL + 2], "look": [HN[0], HN[1], FL + 30], "float": True},
    "drowned-stacks": {"eye": [DSn[51][0], DSn[51][1], FL + 2.2], "look": [DSn[51][0], DSn[51][1] + 30, FL + 3]},
    "gallery-of-maps": {"eye": [GM[0], GM[1] - GL2 / 2 + 8, FL + 9], "look": [GM[0], GM[1], FL], "float": True},
    "clockwork-catalogue": {"eye": [CC[40][0] - 6, CC[40][1], FL + 1.7], "look": [CC[40][0] + 30, CC[40][1], FL + 3]},
    "ash-room": {"eye": [AR[0] + 45, AR[1] + 20, FL + 4], "look": [AR[0], AR[1], FL + 4], "float": True},
    "sand-gardens": {"eye": [SG[5][0] - 18, SG[5][1] - 18, FL + 3], "look": [SG[5][0], SG[5][1], FL + 2], "float": True},
    "sealed-door": {"eye": [SD[0] - 8, SD[1] + 16, FL + 2], "look": [SD[0], SD[1] - 20, FL + 5], "float": True},
})
out = f"{REPO}/data/labyrinths/sunken-archive-floor-3.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
