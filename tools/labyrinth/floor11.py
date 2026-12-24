"""Writes Neverdeep's floor 11, the Fossil Sea (data/labyrinths/neverdeep-floor-11.json): about a mile across, the bed
of a sea that dried up before the mountain was a mountain. Its creatures are still here, turned to stone.

python3 floor11.py [neverdeep repo dir]

  The Shell Gate (west): the Crown Stair from the Giants' Rest comes down into a round hall ribbed like a shell.
  The Salt Flats (west): a white cavern floor flat as a table, pillars of salt standing in it, the far side lost in a
      shimmering haze, so it is easy to walk in circles.
  The Rib Hall (middle): the skeleton of a sea beast longer than a street, its spine a ridge of stone, its ribs arching
      over the way like the roof of a hall.
  The Coiled Shell (north): a shell the size of a town, lying on its side, its spiral wall a maze you walk round and
      round to its heart.
  The Coral Ghosts (south): a forest of white stone coral, branching higher than houses, glowing pale at the tips.
  The Tide Caves (south-west): little caves of old tide pools, some still holding water that glows.
  The Leviathan's Skull (east): a skull as big as a hill. You go in by its jaws; inside, the Jaw Stair goes down to
      floor 12. The floor's landmark: the lamps in its eyes are seen from the Salt Flats.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 11: the Fossil Sea", 0.8, 1111)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.14, 0.13, 0.12]
F.d["bounce"] = 0.8
F.d["haze"] = [0.12, 0.11, 0.1, 0.0016]
F.d["rock_tint"] = [0.82, 0.78, 0.7]     # pale sea-bed stone
F.d["stone_tint"] = [0.9, 0.86, 0.78]
F.d["stone_scale"] = 1.6
rng = F.rng
r2 = random.Random(11111)
FL = -540.0
WARM = [1.0, 0.68, 0.4]
PALE = [0.85, 0.95, 1.0]
BONE = 0.03                              # how rough the fossils' stone is


def fire(x, y, z, col=WARM):
    F.d["braziers"].append([x, y, z, *col])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


# ---------------- the Shell Gate (west) ----------------
F.add("stairs", {"what": "the Crown Stair, down from the Giants' Rest", "from": [-1080, 0, FL + 40], "to": [-1010, 0, FL], "width": 5, "height": 6})
SG = (-980.0, 0.0)
F.add("rooms", {"what": "the Shell Gate", "at": [SG[0], SG[1], FL + 10], "radius": 26, "rough": 0.05})
solid("the Shell Gate's floor", SG[0] - 30, SG[1] - 30, FL - 20, SG[0] + 30, SG[1] + 30, FL)
for k in range(14):                      # its ribs, like the ridges of a shell
    a = k * 2 * math.pi / 14
    for t in range(22):
        b = t * math.pi / 40
        F.d["rocks"].append([SG[0] + math.cos(a) * 25 * math.cos(b), SG[1] + math.sin(a) * 25 * math.cos(b), FL + 2 + 25 * math.sin(b) * 0.9, 1.5, BONE])
    fire(SG[0] + math.cos(a + 0.2) * 19, SG[1] + math.sin(a + 0.2) * 19, FL)
F.places.append((SG[0], SG[1], FL, 26, "the Shell Gate", "Shell Gate"))

# ---------------- the Salt Flats (west) ----------------
SF = (-680.0, 0.0)
F.cave(SF[0], SF[1], FL, 240, "the Salt Flats", "Salt Flats", rough=0.15, height=55)
for x, y in scatter(r2, (SF[0] - 210, SF[1] - 210, SF[0] + 210, SF[1] + 210), 70, 22):
    if math.dist((x, y), SF) < 205 and abs(y) > 8:
        F.d["spires"].append({"at": [x, y, FL], "height": r2.uniform(5, 18), "radius": r2.uniform(1.2, 2.6)})
for x, y in scatter(r2, (SF[0] - 200, SF[1] - 200, SF[0] + 200, SF[1] + 200), 26, 60):
    if math.dist((x, y), SF) < 200:
        fire(x, y, FL)
for k in range(9):
    a = k * 2 * math.pi / 8
    rr = 0 if k == 8 else 130
    F.d["glows"].append([SF[0] + math.cos(a) * rr, SF[1] + math.sin(a) * rr, FL + 38, *WARM, 1300, 170])
F.places.append((SF[0], SF[1], FL, 240, "the Salt Flats", "Salt Flats"))
F.corridor((SG[0] + 24, 0, FL), (SF[0] - 236, 0, FL), 8.0, 12.0, "the way out of the Shell Gate")

# ---------------- the Rib Hall (middle) ----------------
RB = (-260.0, 0.0)
F.hall(RB[0], RB[1], FL, 320, 110, 60, "the Rib Hall", "Rib Hall")
NR = 22
for k in range(NR):
    x = RB[0] - 140 + k * 13
    t = k / (NR - 1)
    R = 24 * math.sin(math.pi * (0.15 + 0.8 * t)) + 8      # the ribs largest over the chest
    F.d["rocks"].append([x, RB[1] + 0.0, FL + R * 0.9 + 4, 2.6, BONE])                 # a bone of its spine
    nj = int(R * 1.6)
    for j in range(nj + 1):                                # a rib arching down to the floor on each side
        a = j * math.pi / nj
        F.d["rocks"].append([x + math.sin(a) * 2.5, RB[1] + math.cos(a) * R * 1.1, FL + math.sin(a) * R * 0.9 + 2, 1.5, BONE])
    if k % 3 == 0:
        fire(x + 6, RB[1] + R * 0.7, FL)
        fire(x + 6, RB[1] - R * 0.7, FL)
for k in range(12):                                         # its tail, tapering away to the east
    x = RB[0] - 140 + NR * 13 + k * 6
    F.d["rocks"].append([x, RB[1] + math.sin(k / 3) * 4, FL + 6 - k * 0.4, 2.6 - k * 0.15, BONE])
F.d["rocks"] += [[RB[0] - 160, RB[1], FL + 9, 9, BONE]]   # the back of its broken skull, toward the west
for k in range(4):
    F.d["glows"].append([RB[0] - 120 + k * 80, RB[1], FL + 54, *WARM, 1300, 130])
F.places.append((RB[0], RB[1], FL, 160, "the Rib Hall", "Rib Hall"))
F.corridor((SF[0] + 236, 0, FL), (RB[0] - 160, 0, FL), 8.0, 12.0, "the way from the Salt Flats to the Rib Hall")

# ---------------- the Coiled Shell (north) ----------------
CS = (-300.0, 520.0)
F.cave(CS[0], CS[1], FL, 170, "the cavern of the Coiled Shell", "Coiled Shell", rough=0.15, height=50)
turns, r0, r1 = 3.6, 14.0, 120.0
th = 0.0
end = turns * 2 * math.pi
while th < end:                                            # the spiral wall: a stone ridge round and round
    r = r0 + (r1 - r0) * th / end
    x, y = CS[0] + math.cos(th) * r, CS[1] + math.sin(th) * r
    solid("the Coiled Shell's wall", x - 1.6, y - 1.6, FL - 1, x + 1.6, y + 1.6, FL + 6 + th * 0.5)
    th += 2.2 / r
for k in range(int(turns * 2)):                            # breaks in the wall, here and there, to cut through
    th = (k + 0.5) * math.pi + r2.uniform(-0.4, 0.4)
    r = r0 + (r1 - r0) * th / end
    x, y = CS[0] + math.cos(th) * r, CS[1] + math.sin(th) * r
    if k % 2 == 1:
        F.add("blocks", {"what": "a break in the Coiled Shell's wall", "min": [x - 3, y - 3, FL], "max": [x + 3, y + 3, FL + 16]})
th = 1.0
while th < end - 1.0:                                      # lamps along the way between the walls
    r = r0 + (r1 - r0) * th / end + (r1 - r0) / turns * 0.5
    fire(CS[0] + math.cos(th) * r, CS[1] + math.sin(th) * r, FL)
    th += 26.0 / r
F.d["crystals"].append({"at": [CS[0], CS[1], FL], "count": 14, "size": 2.2, "color": [1.0, 0.82, 0.55]})   # at its heart
F.d["glows"].append([CS[0], CS[1], FL + 6, *WARM, 500, 60])
for a in range(0, 360, 24):
    fire(CS[0] + math.cos(math.radians(a)) * 140, CS[1] + math.sin(math.radians(a)) * 140, FL)
for k in range(3):
    F.d["glows"].append([CS[0] - 60 + k * 60, CS[1], FL + 44, *WARM, 1000, 140])
F.places.append((CS[0], CS[1], FL, 120, "the Coiled Shell", "Coiled Shell"))
connect(F, (RB[0] - 40, RB[1] + 55, FL), (CS[0] + 40, CS[1] - 160, FL), carved=False, radius=4.0)

# ---------------- the Coral Ghosts (south) ----------------
CG = (-260.0, -560.0)
F.cave(CG[0], CG[1], FL, 190, "the Coral Ghosts", "Coral Ghosts", rough=0.2, height=60)
for x, y in scatter(r2, (CG[0] - 170, CG[1] - 170, CG[0] + 170, CG[1] + 170), 40, 26):
    if math.dist((x, y), CG) > 165:
        continue
    h = r2.uniform(10, 26)
    F.d["spires"].append({"at": [x, y, FL], "height": h, "radius": r2.uniform(1.2, 2.2)})
    for b in range(r2.randint(3, 5)):                      # its branches, going up from part way
        a = r2.uniform(0, 6.3)
        bx, by = x + math.cos(a) * r2.uniform(2.5, 5), y + math.sin(a) * r2.uniform(2.5, 5)
        z0 = FL + h * r2.uniform(0.3, 0.6)
        bh = h * r2.uniform(0.35, 0.6)
        F.d["spires"].append({"at": [bx, by, z0], "height": bh, "radius": 0.6})
        F.d["crystals"].append({"at": [bx, by, z0 + bh], "count": 3, "size": 0.6, "color": PALE})
    F.d["crystals"].append({"at": [x, y, FL + h], "count": 4, "size": 0.8, "color": PALE})
for x, y in scatter(r2, (CG[0] - 160, CG[1] - 160, CG[0] + 160, CG[1] + 160), 14, 70):
    if math.dist((x, y), CG) < 160:
        fire(x, y, FL)
for k in range(9):
    a = k * 2 * math.pi / 8 + 0.5
    rr = 0 if k == 8 else 100
    F.d["glows"].append([CG[0] + math.cos(a) * rr, CG[1] + math.sin(a) * rr, FL + 40, 0.75, 0.88, 1.0, 1200, 140])
F.places.append((CG[0], CG[1], FL, 190, "the Coral Ghosts", "Coral Ghosts"))
connect(F, (RB[0] + 20, RB[1] - 55, FL), (CG[0] + 20, CG[1] + 180, FL), carved=False, radius=4.0)

# ---------------- the Tide Caves (south-west) ----------------
TD = cave_maze(F, r2, (-1040, -900, -560, -300), FL, 14, 90, 14, 26, "a tide cave", "Tide Caves", rough=0.2, zvar=2.0)
for x, y, z, r in TD:
    F.add("blocks", {"what": "a tide pool", "min": [x - r * 0.4, y - r * 0.3, z - 1.2], "max": [x + r * 0.4, y + r * 0.3, z]})
    F.d["pools"].append({"what": "a tide pool", "center": [x, y, z - 0.4], "size": [r * 0.8, r * 0.6]})
    F.d["glows"].append([x, y, z - 0.9, 0.3, 0.9, 0.8, 120, 22])
    fire(x - r * 0.6, y + r * 0.5, z)
F.places.append((-800, -600, FL, 260, "the Tide Caves", "Tide Caves"))
connect(F, nearest(TD, (-680, -300))[:3], (SF[0], SF[1] - 230, FL), carved=False, radius=3.4)
connect(F, nearest(TD, (-560, -600))[:3], (CG[0] - 180, CG[1], FL), carved=False, radius=3.4)

# ---------------- the Leviathan's Skull (east), and the Jaw Stair down ----------------
LS = (420.0, 0.0)
F.cave(LS[0], LS[1], FL, 160, "the cavern of the Leviathan's Skull", "Leviathan's Skull", rough=0.2, height=80)
# the skull, facing west: a hollow dome of bone with two eye holes, a long upper jaw over the open mouth
SR = 30.0
SC = (LS[0] + 20, LS[1], FL)
EYES = [(SC[0] - 14, SC[1] + side * 18, FL + 22) for side in (-1, 1)]
n = 0
for i in range(1, 14):                                      # rings of bone from the top of the dome down
    pol = i * (math.pi / 2) / 13
    ring = max(1, int(2 * math.pi * SR * math.sin(pol) / 3.6))
    for j in range(ring):
        az = j * 2 * math.pi / ring
        x = SC[0] + math.cos(az) * SR * math.sin(pol)
        y = SC[1] + math.sin(az) * SR * math.sin(pol) * 0.9
        z = FL + SR * math.cos(pol) * 0.85
        if math.cos(az) < -0.75 and z < FL + 12:            # the mouth, open to the west
            continue
        if any(math.dist((x, y, z), e) < 7 for e in EYES):    # its eye holes
            continue
        F.d["rocks"].append([x, y, z, 2.6, BONE])
        n += 1
F.d["rocks"].append([SC[0], SC[1], FL + SR * 0.85, 3.0, BONE])
for k in range(12):                                         # its upper jaw: an arch of bone reaching west over the mouth
    x = SC[0] - SR * 0.75 - k * 7
    w = 9 - k * 0.35
    hgt = 12 - k * 0.45
    for j in range(9):
        a2 = j * math.pi / 8
        F.d["rocks"].append([x, SC[1] + math.cos(a2) * w, FL + math.sin(a2) * hgt + 0.5, 1.8, BONE])
    F.d["spires"].append({"at": [x, SC[1] + w * 0.85, FL + hgt * 0.6], "height": 3.5, "radius": 0.8, "down": True})   # its teeth
    F.d["spires"].append({"at": [x, SC[1] - w * 0.85, FL + hgt * 0.6], "height": 3.5, "radius": 0.8, "down": True})
    if k % 3 == 1:
        fire(x, SC[1], FL)
for k in range(16):                                         # fires round the skull's foot
    a = k * 2 * math.pi / 16
    if math.cos(a) > -0.8:
        fire(SC[0] + math.cos(a) * (SR + 6), SC[1] + math.sin(a) * (SR + 6) * 0.9, FL)
for e in EYES:                                              # lamps burning in its eyes
    fire(e[0] + 4, e[1] * 0.85, FL)
    F.d["glows"].append([e[0] + 2, e[1], e[2] - 2, 1.0, 0.75, 0.4, 700, 60])
F.add("stairs", {"what": "the Jaw Stair, down to floor 12", "from": [LS[0] + 10, LS[1], FL], "to": [LS[0] + 50, LS[1], FL - 30], "width": 5, "height": 6})
for z, x in ((FL, LS[0] + 14), (FL - 30, LS[0] + 48)):
    fire(x, LS[1] + 3.5, z)
for a in range(0, 360, 30):
    fire(LS[0] + math.cos(math.radians(a)) * 130, LS[1] + math.sin(math.radians(a)) * 130, FL)
for k in range(4):
    a = k * math.pi / 2 + 0.7
    F.d["glows"].append([LS[0] + math.cos(a) * 90, LS[1] + math.sin(a) * 90, FL + 70, *WARM, 1100, 160])
F.places.append((LS[0], LS[1], FL, 40, "the Leviathan's Skull", "Leviathan's Skull"))
F.places.append((LS[0] + 50, LS[1], FL - 30, 6, "the Jaw Stair: the way down to floor 12", "Leviathan's Skull"))
F.corridor((RB[0] + 160, 0, FL), (LS[0] - 156, 0, FL), 8.0, 12.0, "the way from the Rib Hall to the Skull")
connect(F, (CS[0] + 160, CS[1], FL), (LS[0] - 40, LS[1] + 150, FL), carved=False, radius=3.6)
connect(F, (CG[0] + 180, CG[1], FL), (LS[0] - 40, LS[1] - 150, FL), carved=False, radius=3.6)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "shell-gate": {"eye": [SG[0] - 18, 0, FL + 1.7], "look": [SG[0] + 20, 0, FL + 8]},
    "salt-flats": {"eye": [SF[0] - 160, 3, FL + 2.5], "look": [SF[0] + 40, 20, FL + 8], "float": True},
    "rib-hall": {"eye": [RB[0] - 150, 0, FL + 1.7], "look": [RB[0] - 40, 0, FL + 12]},
    "coiled-shell": {"eye": [CS[0] - 110, CS[1] - 90, FL + 36], "look": [CS[0], CS[1], FL], "float": True},
    "coral-ghosts": {"eye": [CG[0] - 50, CG[1] - 20, FL + 2.5], "look": [CG[0] + 10, CG[1], FL + 14], "float": True},
    "tide-caves": {"eye": [TD[0][0] - TD[0][3] * 0.6, TD[0][1], TD[0][2] + 2], "look": [TD[0][0], TD[0][1], TD[0][2]], "float": True},
    "skull": {"eye": [LS[0] - 105, LS[1] + 18, FL + 7], "look": [LS[0] + 10, LS[1], FL + 14], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-11.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"sea": ["Current", "Drift", "Shell", "Reef"], "undead": ["Vermin", "Bone", "Hunger"], "crawlers": ["Coil", "Stinger", "Hunter"], "reptiles": ["Serpent", "Tide", "Scale"], "elementals": ["Earth", "Water"], "spirits": ["Pack", "Noise"], "constructs": ["Hoard"], "ooze": ["Sticky"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-10"
G.campers = [("scribe", "elf"), ("carter", "beastfolk"), ("apothecary", "human")]
START = (-1077, 0, FL + 38.3)
AMB, SEA = [1.0, 0.66, 0.22], [0.3, 0.85, 0.8]

# ---- the Whale's Fall (south-east): a thing that died, and everything that came to live in it; the guardian's hall
G.district("the Whale's Fall", "a cavern 900 ft long with a whale's bones down the middle of it, the ribs making a street", "sea-green", "the Whale", (420, -500, FL, 80, "the Whale's Fall"), ("sea", "undead"))
WF = (420, -500)
G.cavern(FL, [(WF[0] - 90, WF[1] + 10, 62, 34), (WF[0], WF[1], 84, 48), (WF[0] + 90, WF[1] - 24, 66, 38)], "the Whale's Fall", rough=0.13, label=False)
for k in range(17):   # the backbone, bowed, and a pair of ribs from every joint, big enough to walk between
    t = k / 16; x = WF[0] - 104 + 200 * t; y = WF[1] + 10 - 30 * t; R = 8 + 11 * math.sin(math.pi * min(1, t * 1.25 + 0.08)) if t < 0.74 else 0
    G.put("rocks", [x, y, FL + (R + 5 if R else 7 - 18 * (t - 0.74)), 2.7 - 1.2 * t, BONE])
    if R and k % 1 == 0:
        for j in range(12):
            a = (j + 0.5) / 12 * 1.45
            for e in (-1, 1): G.put("rocks", [x + 1.5 * math.sin(a), y + e * R * math.sin(a * 1.08) * 1.12, FL + 2 + (R + 2.5) * math.cos(a), 1.25, BONE])
for k in range(9):   # its skull, long and low, west
    G.put("rocks", [WF[0] - 112 - k * 3.4, WF[1] + 11 + (k % 2) * 0.6, FL + 5.5 - 0.3 * k, 5.4 - 0.36 * k, BONE])
for k in range(12):
    x = WF[0] - 90 + k * 15; G.put("glows", [x, WF[1] + 6 - 2 * k, FL + 3, *SEA, 190, 34, 0]); G.put("crystals", {"at": [x, WF[1] + (22 if k % 2 else -24), FL], "count": 5, "size": 1.0, "color": SEA})
for x in (WF[0] - 80, WF[0], WF[0] + 84): G.roof_light(x, WF[1], FL + 32, SEA, 900, 120)
G.caps(WF[0], WF[1], FL, 78, 26, SEA, tall=4.5, seed=11)
G.guardian(WF[0] + 34, WF[1] - 26, FL, 40, "the Heir of the Fall, a Ship Breaker that hatched in the whale and has never seen the sea", "sea", "among the ribs of the Whale's Fall")
G.way([(CG[0] + 182, CG[1] - 16, FL), (60, -580, FL), (160, -540, FL), (240, -506, FL), (276, -494, FL)], "the way from the Coral Ghosts to the Whale's Fall", r=3.2)
G.way([(LS[0] + 40, LS[1] - 146, FL), (470, -210, FL), (456, -300, FL), (436, -380, FL), (430, -424, FL)], "the way from the Skull's cavern to the Whale's Fall", r=3.0)
G.nook([(548, -560, FL), (580, -600, FL + 3), (560, -640, FL + 5), (530, -650, FL + 5)], "a harpoon head, and the hand still on it", SEA)

# ---- the Amber Drip (north-west): resin caves with the sea's old lodgers in the walls
G.district("the Amber Drip", "caves hung with amber, a shape in every drop and some of them the size of carts", "gold, from inside the walls", "the Great Drop", (-800, 520, FL, 60, "the Amber Drip"), ("ooze", "crawlers"))
AD = [(-700, 440, 34, 20), (-770, 500, 46, 28), (-850, 470, 36, 22), (-880, 560, 40, 24), (-800, 600, 34, 20)]
G.cavern(FL, AD[:3], "the Amber Drip", rough=0.18); G.cavern(FL + 3, AD[3:], "the Upper Drip", rough=0.18)
G.way([(-860, 500, FL), (-866, 516, FL + 1), (-872, 530, FL + 3)], "the slope up to the Upper Drip", r=3)
for k in range(30):
    c = AD[k % 5]; a = k * 2.4; q = c[2] * (0.35 + 0.5 * ((k * 7) % 10) / 10); x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a); z = FL + (3 if k % 5 > 2 else 0)
    if k % 3: G.put("spires", {"at": [x, y, z + c[3] * 0.92], "height": 3 + (k % 4) * 1.6, "radius": 0.9, "down": True}); G.put("crystals", {"at": [x, y, z + c[3] * 0.8 - 2], "count": 3, "size": 0.9, "color": AMB, "down": True})
    else: G.put("rocks", [x, y, z + 0.8, 1.6 + (k % 5) * 0.3, 0.04]); G.put("glows", [x, y, z + 2.8, *AMB, 90, 20, 0])
G.put("rocks", [-770, 506, FL + 5, 6.5, 0.03]); G.put("crystals", {"what": "the Great Drop", "at": [-770, 500, FL + 9], "count": 10, "size": 2.4, "color": AMB}); G.put("glows", [-770, 498, FL + 14, *AMB, 1100, 90, 0])
G.lair(-880, 566, FL + 3, 24, "ooze", "Snare Ooze", "the drip that is still dripping", 6)
G.way([(SF[0] + 10, SF[1] + 226, FL), (-680, 300, FL), (-694, 360, FL), (-698, 414, FL)], "the way from the Salt Flats to the Amber Drip", r=3)
G.way([(-672, 456, FL), (-600, 500, FL), (-540, 520, FL), (CS[0] - 164, CS[1] + 6, FL)], "the way from the Coiled Shell to the Amber Drip", r=2.8)
G.dist = "the Amber Drip"; G.cavern(FL + 3, [(-700, 640, 18, 9)], "the Collectors' Cave", label=False); G.way([(-770, 612, FL + 3), (-740, 626, FL + 3), (-714, 638, FL + 3)], "the way to the Collectors' Cave", r=1.9)
G.camp(-700, 640, FL + 3, "the Collectors' Cave, a safe camp", seats=4)

# ---- the Black Trench (north-east): the old sea's deepest place, and still dark as it
G.district("the Black Trench", "a rift 700 ft long through black mud-rock, a ledge road down one side and up the other", "truly dark", "the Trench Bridge", (300, 480, FL, 60, "the Black Trench"), ("sea", "reptiles", "undead"))
G.cavern(FL, [(200, 420, 50, 24), (270, 480, 60, 30), (350, 520, 62, 30), (430, 580, 48, 24)], "the Black Trench", rough=0.16)
G.chasm(296, 412, 320, 600, FL, 80, "the Black Trench's deep", glow=[0.15, 0.4, 0.42], roof=14, rough=2.4)
G.stone_bridge((291, 500), (325, 500), FL, 3, "the Trench Bridge", rail=False, thick=3)
G.rope_bridge((294, 452, FL), (322, 462, FL), 2.0, "the salvagers' rope bridge")
for k in range(8):   # black chimneys along its lips, two of them warm
    x, y = (286 - 5 * (k % 2), 420 + k * 20) if k % 2 else (330 + 4 * (k % 3), 430 + k * 19)
    if abs(y - 500) > 8 and abs(y - 457) > 9: G.put("spires", {"at": [x, y, FL - 0.4], "height": 7 + 3 * (k % 3), "radius": 1.6})
G.put("glows", [402, 560, FL + 2.5, 0.35, 0.95, 0.85, 70, 20, 0])
G.lair(410, 566, FL, 26, "reptiles", "Three-Headed Serpent", "one light, dangling, and three mouths behind it", 7)
G.vista((276, 484, FL + 1.7), (402, 560, FL + 2.5), "one small green light on the far side, swaying")
G.way([(LS[0] - 60, LS[1] + 146, FL), (330, 220, FL), (270, 300, FL), (220, 372, FL), (212, 388, FL)], "the way from the Skull to the Black Trench", r=2.8)
G.way([(CS[0] + 166, CS[1] + 30, FL), (-60, 520, FL), (40, 480, FL), (120, 440, FL), (160, 426, FL)], "the way from the Coiled Shell to the Black Trench", r=2.8)
G.nook([(460, 600, FL), (500, 620, FL - 4), (530, 600, FL - 8), (560, 610, FL - 8)], "a pearl that was a whole village's pay", SEA)

G.exit(LS[0] + 46, LS[1], FL - 27, "the Jaw Stair, down the Leviathan's throat", "floor 12", ("the tooth-lever in the whale's skull, that opens the Leviathan's jaw", (WF[0] - 118, WF[1] + 2, FL)), facing=0)
G.shortcut([(RB[0] + 166, 6, FL), (-70, 70, FL), (20, 200, FL), (110, 330, FL), (170, 400, FL)], "the salvagers' road", "a gate of driftwood, tied shut on the Trench's side", r=2.2)

G.d["unreached"] += [{"box": [RB[0] - 172, RB[1] - 46, RB[0] + 160, RB[1] + 46], "above": FL + 2, "why": "the sea-dragon's ribs"},
                     {"box": [WF[0] - 150, WF[1] - 40, WF[0] + 110, WF[1] + 40], "above": FL + 2, "why": "the whale's bones"},
                     {"box": [LS[0] - 120, LS[1] - 40, LS[0] + 60, LS[1] + 40], "above": FL + 2, "why": "the Leviathan's skull"},
                     {"box": [CS[0] - 125, CS[1] - 125, CS[0] + 125, CS[1] + 125], "above": FL + 3, "why": "the top of the Coiled Shell's wall"}]
# ---- who lives where
G.district("the Shell Gate", "a round chamber ridged like the inside of a shell", "firelit", "the ribs", None, ())
G.district("the Salt Flats", "a white cavern 1,570 ft across, pillars of salt standing in it", "pale, firelit", "the salt pillars", None, ("crawlers", "elementals"))
G.lair(SF[0] - 60, SF[1] - 120, FL, 28, "crawlers", "Scorpion Knight", "tracks that start in the middle")
G.district("the Rib Hall", "a hall with a sea-dragon's bones in its floor", "firelit", "the ribs", None, ("undead",))
G.lair(RB[0] + 20, RB[1] - 6, FL, 18, "undead", "Grave Dragon", "it's only partly in the floor", 4)
G.district("the Coiled Shell", "a cavern with a spiral wall you follow to its heart", "firelit", "the shell's heart", None, ("sea", "ooze"))
G.lair(CS[0] + 6, CS[1] - 4, FL, 7, "sea", "Shell Paladin", "the shell's second owner", 3)
G.district("the Coral Ghosts", "a dead coral forest, white, points of light at its tips", "pale blue", "the tallest ghost", None, ("spirits", "sea"))
G.lair(CG[0] - 60, CG[1] - 60, FL, 28, "sea", "Coral Guardian", "the one tree that's still growing")
G.district("the Tide Caves", "caves with a tide in them and no sea", "teal from the pools", "the pools", None, ("sea",))
G.lair(*TD[7][:3], 14, "sea", "Tide Serpent", "it comes in with the tide")
G.district("the Leviathan's Skull", "a cavern round a skull with a stair in its throat", "firelit, two lamps for eyes", "the Skull", None, ("undead", "reptiles"))
G.lair(LS[0] - 20, LS[1] + 100, FL, 20, "undead", "Bone Dragon", "it wants a bigger head")
G.rename({"Shell Gate": "the Shell Gate", "Salt Flats": "the Salt Flats", "Rib Hall": "the Rib Hall", "Coiled Shell": "the Coiled Shell", "Coral Ghosts": "the Coral Ghosts", "Tide Caves": "the Tide Caves", "Leviathan's Skull": "the Leviathan's Skull"})
G.view("whales-fall", (WF[0] - 84, WF[1] - 8, FL + 1.7), (WF[0] + 20, WF[1] - 8, FL + 9))
G.view("amber-drip", (-735, 510, FL + 1.7), (-770, 503, FL + 8))
G.view("black-trench", (270, 478, FL + 1.7), (350, 510, FL + 1), "torch")
G.finish("neverdeep-floor-11", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
