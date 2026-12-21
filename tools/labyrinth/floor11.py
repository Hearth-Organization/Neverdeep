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
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
