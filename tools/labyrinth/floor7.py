"""Writes Neverdeep's floor 7, the Hollow Sky (data/labyrinths/neverdeep-floor-7.json): about a mile across, the first
floor below Lanternhold, and dangerous again: a world under its own false sky.

python3 floor7.py [neverdeep repo dir]

  The Gate Ledge (west): the stair down from Lanternhold's Deep Gate comes out high on the wall of the Hollow Sky.
  The Hollow Sky (middle): a cavern more than a third of a mile across and 550 ft tall, pale crystal stars in its roof,
      a sea of mist and shallow water on its floor. Stone stacks stand up out of the mist at every height, and the
      Chain Roads, rope bridges, hop from stack to stack. Landmark: the Fallen Star, a great glowing crystal that came
      down from the roof into the middle of the Mist Sea; its light shows from everywhere in the cavern.
  The Roosts (north): caves on three levels in the north cliff, where winged things nest. Landmark: the Great Nest.
  The Sunless Woods (south): caverns of pale stone trees under hanging roots, dark and easy to get lost in. Landmark:
      the White Tree, its roots glowing.
  The Windways (far west): slot canyons cut by the wind, narrow and tall, in a grid that never seems to end. Landmark:
      the Wind Harp, a hall of thin stone strings.
  The Star Orrery (east): the old people's observatory, a domed hall of rings where they watched the false stars. Past
      it the Abyss Stair, the way down to floor 8.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 7: the Hollow Sky", 0.8, 707)
F.solid = True
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.08, 0.09, 0.14]
F.d["haze"] = [0.07, 0.08, 0.13, 0.0012]   # thin blue haze: the far side of the Hollow Sky shows, like distance under a sky
F.d["bounce"] = 0.6
F.d["rock_tint"] = [0.62, 0.64, 0.78]
F.d["stone_tint"] = [0.82, 0.84, 0.94]
rng = F.rng
FL = -300.0                 # the floor of the Gate Ledge, the Roosts' top level, the woods, the windways and the orrery
SZ = FL - 70.0              # the Mist Sea's floor
WARM = [1.0, 0.6, 0.3]
PALE = [0.7, 0.8, 1.0]


def fire(x, y, z):
    F.d["braziers"].append([x, y, z, *WARM])


# ---------------- the way in: the stair down from Lanternhold's Deep Gate, and the Gate Ledge ----------------
F.add("stairs", {"what": "the stair down from the Deep Gate", "from": [-560, 0, FL + 24], "to": [-500, 0, FL], "width": 5, "height": 6})
F.add("halls", {"from": [-500, 0, FL], "to": [-336, 0, FL], "radius": 3.6, "floor": 3.6, "carved": True})
for x in range(-490, -340, 24):
    F.d["torches"] += [[x, 3.2, FL + 2.6], [x + 12, -3.2, FL + 2.6]]
HS = (0.0, 0.0)
HR, HH = 330.0, 170.0
F.cave(HS[0], HS[1], SZ, HR, "the Hollow Sky", "Hollow Sky", rough=0.3, height=HH)
gl = (-312.0, 0.0)          # the Gate Ledge: a shelf of rock standing up out of the mist against the west wall
F.add("blocks", {"what": "the Gate Ledge", "min": [gl[0] - 30, gl[1] - 26, SZ - 2], "max": [gl[0] + 22, gl[1] + 26, FL], "fill": True})
for k in range(8):
    a = k * math.pi / 4
    F.d["rocks"].append([gl[0] + 4 + math.cos(a) * 22, gl[1] + math.sin(a) * 24, FL - 12 - (k % 3) * 14, 9, 0.3])
for dy in (-20, -8, 8, 20):   # fires along the ledge's edge, the last warm light before the Hollow Sky
    fire(gl[0] + 18, gl[1] + dy, FL)
for dy in (-4.5, 4.5):
    fire(-338, dy, FL)
F.d["arches"].append({"what": "the Deep Gate's way out on to the ledge", "at": [-336, 0, FL], "facing": [1, 0], "width": 6, "height": 7})
F.places.append((gl[0], gl[1], FL, 26, "the Gate Ledge", "Hollow Sky"))

# ---------------- the Hollow Sky: the stacks, the Chain Roads, the Mist Sea, the stars ----------------
STACKS = [(gl[0] + 16, gl[1], FL, 22)]   # (x, y, top z, half size); the ledge is the first
for x, y in scatter(rng, (-260, -260, 260, 260), 26, 62):
    if math.dist((x, y), HS) > HR - 70 or math.dist((x, y), HS) < 55:
        continue
    high = rng.random() < 0.65   # most carry the Chain Roads near the ledge's height; the rest stand low in the mist
    top = FL - rng.uniform(0, 6) if high else SZ + rng.uniform(14, 34)
    hs = rng.uniform(8, 16)
    STACKS.append((x, y, top, hs))
el = (262.0, 0.0, FL, 18)   # the East Landing, the stack below the way to the orrery
STACKS.append(el)
for x, y, top, hs in STACKS[1:]:
    F.add("blocks", {"what": "a stone stack", "min": [x - hs, y - hs, SZ - 2], "max": [x + hs, y + hs, top], "fill": True})
    for k in range(6):   # rock heaped round its sides, so it isn't a box
        a = k * math.pi / 3 + rng.uniform(-0.3, 0.3)
        z = SZ + (top - SZ) * rng.uniform(0.15, 0.8)
        F.d["rocks"].append([x + math.cos(a) * hs, y + math.sin(a) * hs, z, hs * rng.uniform(0.55, 0.85), 0.3])
    if rng.random() < 0.35:   # a lantern left by delvers on its top
        fire(x, y, top)
    if rng.random() < 0.3:
        F.d["crystals"].append({"at": [x + rng.uniform(-hs, hs) * 0.5, y + rng.uniform(-hs, hs) * 0.5, top], "count": 4, "size": 1.0, "color": PALE})
# the Chain Roads: rope bridges from stack to stack, a maze of them; the gaps between the near ones
HIGH = [st for st in STACKS if st[2] > FL - 8]
for i, j in maze(rng, [(x, y, top) for x, y, top, hs in HIGH], extra=0.3, max_len=130):
    a, b = HIGH[i], HIGH[j]
    d = math.dist(a[:2], b[:2])
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    F.d["bridges"].append({"from": [a[0] + ux * (a[3] - 1), a[1] + uy * (a[3] - 1), a[2]], "to": [b[0] - ux * (b[3] - 1), b[1] - uy * (b[3] - 1), b[2]], "width": 2.4})
for x, y, top, hs in STACKS[1:-1]:   # a rope down from some stacks to the Mist Sea
    if rng.random() < 0.3:
        F.d["ropes"].append({"top": [x + hs - 0.5, y, top], "length": top - SZ})
F.places.append((HS[0], HS[1], SZ, HR, "the Hollow Sky", "Hollow Sky"))
F.places.append((60, 120, SZ, 60, "the Chain Roads", "Hollow Sky"))
# the Mist Sea: shallow water over the cavern's floor, mist lying on it
F.add("blocks", {"what": "the Mist Sea", "min": [-HR, -HR, SZ - 1.6], "max": [HR, HR, SZ]})
F.d["pools"].append({"what": "the Mist Sea", "center": [0, 0, SZ - 0.5], "size": [2 * HR, 2 * HR]})
F.d["mist"].append({"what": "the mist lying on the Mist Sea", "center": [0, 0, SZ + 7], "half": [HR, HR, 8], "density": 0.035, "color": [0.72, 0.78, 0.92]})
# the stars: pale lights in the roof, thick in the middle
for _ in range(140):
    a, d = rng.uniform(0, 2 * math.pi), 230 * math.sqrt(rng.random())
    F.d["glows"].append([math.cos(a) * d, math.sin(a) * d, SZ + HH - 22 - d * 0.06, 0.8, 0.86, 1.0, rng.uniform(6, 16), 5])
for _ in range(30):   # some of them clusters of crystal
    a, d = rng.uniform(0, 2 * math.pi), 200 * math.sqrt(rng.random())
    F.d["crystals"].append({"at": [math.cos(a) * d, math.sin(a) * d, SZ + HH - 14 - d * 0.05], "count": 5, "size": 1.4, "color": PALE, "down": True})
for k in range(13):   # starlight over everything: the brightest star clusters light the stacks and the sea below
    a, d = k * 2 * math.pi / 12, (0 if k == 12 else 170)
    F.d["glows"].append([math.cos(a) * d, math.sin(a) * d, SZ + HH - 34, 0.62, 0.7, 0.98, 1600, 300])
# the Fallen Star: a great crystal come down into the middle of the sea, on the rubble it made
fs = (20.0, -10.0)
for k in range(10):
    a = k * math.pi / 5
    F.d["rocks"].append([fs[0] + math.cos(a) * 16, fs[1] + math.sin(a) * 16, SZ - 2, 9, 0.35])
F.add("blocks", {"what": "the Fallen Star's mound", "min": [fs[0] - 14, fs[1] - 14, SZ - 2], "max": [fs[0] + 14, fs[1] + 14, SZ + 6], "fill": True})
F.d["crystals"].append({"at": [fs[0], fs[1], SZ + 6], "count": 14, "size": 9.0, "color": [0.55, 0.75, 1.0]})
F.d["crystals"].append({"at": [fs[0] + 9, fs[1] + 6, SZ + 4], "count": 6, "size": 4.0, "color": [0.55, 0.75, 1.0]})
F.d["glows"].append([fs[0], fs[1], SZ + 24, 0.55, 0.75, 1.0, 6000, 360])
F.d["mist"].append({"what": "light in the mist round the Fallen Star", "center": [fs[0], fs[1], SZ + 16], "half": [24, 24, 16], "density": 0.03, "color": [0.6, 0.78, 1.0]})
F.places.append((fs[0], fs[1], SZ + 6, 20, "the Fallen Star", "Hollow Sky"))
for x, y, top, hs in STACKS[1:-1]:   # every low stack has a way up its side from the sea: a ladder
    if top < FL - 8:
        F.d["ladders"].append({"top": [x - hs + 0.4, y, top], "depth": top - SZ, "toward": [-1, 0]})
        if rng.random() < 0.5:
            fire(x, y, top)

# ---------------- the Roosts (north): caves on three levels in the north cliff ----------------
r2 = random.Random(7077)
RO = []
for lvl, z in enumerate((SZ + 40, SZ + 56, FL)):
    for x, y in scatter(r2, (-260, 340, 260, 640), 10, 60):
        r = r2.uniform(6, 10)
        F.cave(x, y, z, r, "a roost", "Roosts", rough=0.2, height=r * 1.2)
        RO.append((x, y, z))
        if r2.random() < 0.4:
            F.d["roots"].append([x, y, z + r * 1.1, r * 0.5, 4, 0.5, 0.45, 0.4, r])   # nest twigs hanging
for i, j in maze(r2, RO, extra=0.25, max_len=90):
    F.burrow(RO[i], RO[j], radius=2.8, wander=5)
gn = (0.0, 690.0, FL)
F.cave(gn[0], gn[1], FL, 40, "the Great Nest", "Roosts", rough=0.25, height=34)
for k in range(24):   # its rim: a ring of heaped sticks and bone-white rock
    a = k * 2 * math.pi / 24
    F.d["rocks"].append([gn[0] + math.cos(a) * 18, gn[1] + math.sin(a) * 18, FL - 1, r2.uniform(2.5, 4.0), 0.15])
    F.d["spires"].append({"at": [gn[0] + math.cos(a) * 20, gn[1] + math.sin(a) * 20, FL], "height": r2.uniform(3, 7), "radius": 0.5})
F.d["glows"].append([gn[0], gn[1], FL + 26, 0.85, 0.8, 0.7, 900, 60])
F.d["mist"].append({"what": "a shaft of grey light into the Great Nest", "center": [gn[0], gn[1], FL + 16], "half": [6, 6, 16], "density": 0.03, "color": [0.85, 0.85, 0.9]})
F.d["crystals"].append({"at": [gn[0], gn[1], FL], "count": 3, "size": 1.6, "color": [1.0, 0.85, 0.5]})   # what it keeps in the nest
F.places.append((gn[0], gn[1], FL, 30, "the Great Nest", "Roosts"))
F.places.append((0, 500, FL, 260, "the Roosts", "Roosts"))
connect(F, gn, nearest([p for p in RO if p[2] == FL], gn), carved=False, radius=3.4)
for x in (-160, 0, 160):   # the low roosts open on the cliff over the Hollow Sky
    p = nearest([q for q in RO if q[2] == SZ + 40], (x, 360))
    F.burrow(p, (x, math.sqrt(max(HR * HR - x * x, 0)) - 40, SZ + 40), radius=3.0, wander=3)

# ---------------- the Sunless Woods (south): caverns of pale stone trees ----------------
WD = []
for x, y in scatter(r2, (-320, -920, 320, -420), 9, 150):
    rr = r2.uniform(55, 85)
    F.cave(x, y, FL, rr, "a cavern of the Sunless Woods", "Sunless Woods", rough=0.25, height=30)
    WD.append((x, y, FL, rr))
    for px, py in scatter(r2, (x - rr * 0.7, y - rr * 0.7, x + rr * 0.7, y + rr * 0.7), 40, 9):
        if math.dist((px, py), (x, y)) < rr * 0.72:
            F.d["spires"].append({"at": [px, py, FL], "height": r2.uniform(12, 22), "radius": r2.uniform(0.9, 1.8)})   # a trunk
    for _ in range(6):
        a, d = r2.uniform(0, 2 * math.pi), r2.uniform(0, rr * 0.6)
        F.d["roots"].append([x + math.cos(a) * d, y + math.sin(a) * d, FL + 28, 8, 10, 0.45, 0.42, 0.38, 16])   # the canopy hanging
    F.d["glows"].append([x, y, FL + 24, 0.5, 0.55, 0.7, 160, rr * 1.2])
for i, j in maze(r2, [w[:3] for w in WD], extra=0.3, max_len=280):
    F.burrow(WD[i][:3], WD[j][:3], radius=3.2, wander=10)
wt = min(WD, key=lambda w: w[1])
F.d["spires"].append({"what": "the White Tree", "at": [wt[0], wt[1], FL], "height": 27, "radius": 4.5})
for k in range(12):   # its roots, standing out round its foot like buttresses
    a = k * math.pi / 6
    F.d["spires"].append({"at": [wt[0] + math.cos(a) * 6.5, wt[1] + math.sin(a) * 6.5, FL], "height": 5 + (k % 3) * 2, "radius": 1.6})
for k in range(6):   # its branches, reaching up into the roof
    a = k * math.pi / 3 + 0.4
    F.d["spires"].append({"at": [wt[0] + math.cos(a) * 9, wt[1] + math.sin(a) * 9, FL + 29], "height": 12, "radius": 1.4, "down": True})
F.d["roots"].append([wt[0], wt[1], FL + 29, 14, 18, 0.85, 0.95, 1.0, 22])
F.d["glows"].append([wt[0], wt[1], FL + 18, 0.85, 0.95, 1.0, 600, 60])
for k in range(7):   # small pale crystals grown round its foot, where the light falls
    a = k * 2 * math.pi / 7
    F.d["crystals"].append({"at": [wt[0] + math.cos(a) * 9, wt[1] + math.sin(a) * 9, FL], "count": 3, "size": 0.7, "color": [0.7, 0.8, 0.95]})
F.places.append((wt[0], wt[1], FL, 12, "the White Tree", "Sunless Woods"))
F.places.append((0, -660, FL, 320, "the Sunless Woods", "Sunless Woods"))
connect(F, (-420, -4, FL), nearest(WD, (-300, -420))[:3], carved=False, radius=3.0)
connect(F, (140, -HR + 60, SZ), nearest(WD, (150, -440))[:3], carved=False, radius=3.4)

# ---------------- the Windways (far west): slot canyons cut by the wind ----------------
WW = [(-1040 + i * 50, -480 + j * 50, FL) for i in range(9) for j in range(20)]
for a, b in maze(r2, WW, extra=0.2, max_len=52):   # each a slot the wind cut: narrow, tall, its walls rough
    p, q = WW[a], WW[b]
    F.add("blocks", {"what": "a windway", "min": [min(p[0], q[0]) - 1.6, min(p[1], q[1]) - 1.6, FL], "max": [max(p[0], q[0]) + 1.6, max(p[1], q[1]) + 1.6, FL + 16], "rough": 0.9})
    F.add("blocks", {"what": "a windway's floor", "min": [min(p[0], q[0]) - 2, min(p[1], q[1]) - 2, FL - 3], "max": [max(p[0], q[0]) + 2, max(p[1], q[1]) + 2, FL], "fill": True})
for x, y, z in WW:
    if r2.random() < 0.25:
        F.d["mist"].append({"what": "dust blown down a windway", "center": [x, y, z + 3], "half": [3, 3, 3], "density": 0.04, "color": [0.75, 0.72, 0.68]})
    if r2.random() < 0.18:
        fire(x, y, z)
wh = (-1040 + 4 * 50, -480 + 10 * 50)
F.hall(wh[0] + 25, wh[1] + 25, FL, 40, 40, 22, "the Wind Harp", "Windways")
for k in range(9):
    F.d["spires"].append({"at": [wh[0] + 9 + k * 4, wh[1] + 25, FL], "height": 21, "radius": 0.45})   # the strings
F.d["glows"].append([wh[0] + 25, wh[1] + 25, FL + 18, 0.9, 0.85, 0.75, 400, 40])
F.d["mist"].append({"what": "wind through the Wind Harp", "center": [wh[0] + 25, wh[1] + 25, FL + 8], "half": [18, 18, 8], "density": 0.02, "color": [0.8, 0.78, 0.74]})
F.places.append((wh[0] + 25, wh[1] + 25, FL, 20, "the Wind Harp", "Windways"))
F.places.append((-840, 0, FL, 300, "the Windways", "Windways"))
connect(F, (-470, 0, FL), nearest(WW, (-640, 0)), carved=True, radius=2.4, wander=3)
connect(F, nearest(WW, (-640, 460)), nearest(RO, (-260, 560)), carved=False, radius=2.8)
connect(F, nearest(WW, (-640, -460)), nearest(WD, (-320, -560))[:3], carved=False, radius=2.8)

# ---------------- the Star Orrery (east), and the Abyss Stair down to floor 8 ----------------
so = (520.0, 0.0, FL)
F.tunnel((el[0] + el[3], 0, FL), (so[0] - 34, 0, FL), radius=3.4, carved=True, wander=2)
F.cave(so[0], so[1], FL, 34, "the Star Orrery", "Star Orrery", rough=0.03, height=38)
F.add("blocks", {"what": "the Orrery's floor", "min": [so[0] - 30, so[1] - 30, FL - 0.5], "max": [so[0] + 30, so[1] + 30, FL + 0.6], "fill": True})
for ring, n, h in ((8, 6, 6), (15, 12, 4), (24, 18, 2.4)):   # rings of standing stones, sighting posts for the stars
    for k in range(n):
        a = k * 2 * math.pi / n
        F.d["pillars"].append({"at": [so[0] + math.cos(a) * ring, so[1] + math.sin(a) * ring, FL + 0.6], "radius": 0.6, "height": h})
F.d["crystals"].append({"at": [so[0], so[1], FL + 0.6], "count": 7, "size": 2.4, "color": PALE})
for k in range(60):   # the false stars set in crystal in the dome
    a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0, 26)
    F.d["crystals"].append({"at": [so[0] + math.cos(a) * d, so[1] + math.sin(a) * d, FL + 37 - d * 0.5], "count": 2, "size": 0.35, "color": PALE, "down": True})
for a in range(0, 360, 45):
    fire(so[0] + math.cos(math.radians(a)) * 30, so[1] + math.sin(math.radians(a)) * 30, FL + 0.6)
F.places.append((so[0], so[1], FL, 30, "the Star Orrery", "Star Orrery"))
F.tunnel((so[0] + 34, 0, FL), (so[0] + 70, 0, FL), radius=3.0, carved=True)
F.add("stairs", {"what": "the Abyss Stair, down to floor 8", "from": [so[0] + 70, 0, FL], "to": [so[0] + 130, 0, FL - 30], "width": 4, "height": 5})
F.add("halls", {"from": [so[0] + 130, 0, FL - 30], "to": [so[0] + 170, 0, FL - 30], "radius": 3.6, "floor": 3.6, "carved": True})
ab = (so[0] + 170, 0.0, FL - 30)
F.d["arches"].append({"what": "the Abyss Door", "at": [ab[0], ab[1], ab[2]], "facing": [1, 0], "width": 7, "height": 8})
for dy in (-3.4, 3.4):
    F.d["braziers"].append([ab[0] - 4, ab[1] + dy, ab[2], 0.6, 0.35, 1.0])   # violet fires either side of it
F.d["glows"].append([ab[0] - 6, 0, ab[2] + 5, 0.6, 0.35, 1.0, 200, 30])
F.places.append((ab[0], ab[1], ab[2], 6, "the Abyss Stair: the way down to floor 8", "Star Orrery"))

# ---------------- views for pictures ----------------
br = max(F.d["bridges"], key=lambda b: math.dist(b["from"][:2], b["to"][:2]) if b["from"][0] > -280 else 0)   # a long span out in the middle
bx, by = br["to"][0] - br["from"][0], br["to"][1] - br["from"][1]
bl = math.hypot(bx, by)
F.d["views"].update({
    "gate-ledge": {"eye": [gl[0] - 6, gl[1] + 3, FL + 2.2], "look": [fs[0], fs[1], SZ + 40], "float": True},
    "fallen-star": {"eye": [fs[0] - 60, fs[1] - 30, SZ + 1.7], "look": [fs[0], fs[1], SZ + 14], "float": True},
    "chain-roads": {"eye": [br["from"][0] - bx / bl * 5, br["from"][1] - by / bl * 5, br["from"][2] + 1.7], "look": [br["to"][0], br["to"][1], br["to"][2] - 4], "float": True},
    "great-nest": {"eye": [gn[0] - 26, gn[1] - 18, FL + 1.7], "look": [gn[0], gn[1], FL + 2]},
    "white-tree": {"eye": [wt[0] - 30, wt[1] + 14, FL + 1.7], "look": [wt[0], wt[1], FL + 14], "float": True},
    "windways": {"eye": [WW[25][0], WW[25][1], FL + 1.7], "look": [WW[25][0], WW[25][1] + 40, FL + 4], "carry": "torch"},
    "orrery": {"eye": [so[0] - 11, so[1] - 4, FL + 2.3], "look": [so[0], so[1], FL + 10]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-7.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"beasts": ["Wing", "Night", "Moonhop"], "elementals": ["Air", "Water"], "spirits": ["Haunt", "Light", "Noise"], "plants": ["Wood", "Thorn"], "monster-folk": ["Sky"], "oddities": ["Gaze", "Dark"], "constructs": ["Golem"], "insects": ["Dust"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-6"
G.campers = [("scribe", "human"), ("lamplighter", "elf"), ("rope maker", "dwarf")]
START = (-557, 0, FL + 22.8)
# the windways: tall smooth slots, bent as one maze (their straight rough boxes made way for it)
G.d["blocks"] = [b for b in G.d["blocks"] if b["what"] != "a windway's floor"]
for b in G.d["blocks"]:
    if b["what"] == "a windway": b.pop("rough")
go = G.bend([(-1040, -480, -640, 470, 21, 230)], hold=[(wh[0] + 25, wh[1] + 25, 34)])
G.fill(-291, -9, SZ - 2, -271, 9, FL, "the Gate Ledge's nose, where the first rope bridge is tied")
G.d["unreached"] += [{"box": [x - 2 * r - 4, y - 2 * r - 4, x + 2 * r + 4, y + 2 * r + 4], "below": top - 2, "why": "shoulders of rock on a stone stack's sides"} for x, y, top, r in STACKS if top > SZ + 5]
G.steps((-293.5, -25, FL), (-293.5, -119, FL - 48), 4.5, SZ - 2, "the Long Stair, from the Gate Ledge down to the Mist Sea", landing=4)
G.dig(-299, -126, FL - 48, -288, -117, FL - 40, "the Long Stair's turn", 0.4); G.fill(-296, -125, SZ - 2, -289, -118.6, FL - 48, "the Long Stair's turn", built=True)
G.steps((-289, -122, FL - 48), (-243, -122, SZ - 1.6), 4.5, SZ - 2, "the Long Stair, from the Gate Ledge down to the Mist Sea", landing=1)
for k in range(9): fire(-291.8, -32 - k * 10, FL - 3.6 - k * 5.1)
G.dig(-341, -3, FL, -318, 3, FL + 6.5, "the way out on to the Gate Ledge", 0.4)
G.dig(-380, -2.75, FL, -340, 2.75, FL + 6, "the way out on to the Gate Ledge", 0.4); G.dig(276, -3.5, FL, 420, 3.5, FL + 6, "the way off the East Landing", 0.4); G.stone_bridge((-385, 0), (-341, 0), FL, 5.5, "the Gate Bridge, from the way in to the Gate Ledge", thick=3); G.stone_bridge((277, 0), (425, 0), FL, 5, "the Star Bridge, from the East Landing to the shore", thick=3)
for h_ in G.d["halls"]:   # these two were cut a man's height too low for the stairs they meet
    if h_["from"][2] == h_["to"][2] and h_["floor"] == 3.6 and h_["from"][2] in (FL, FL - 30) and abs(h_["from"][1]) < 0.1: h_["from"][2] += 3.6; h_["to"][2] += 3.6
DUSK, STAR = [0.55, 0.62, 0.95], [0.75, 0.88, 1.0]

# ---- the Comet's Grave (north-east): where something came down through the sky and didn't stop; the guardian's hall
G.district("the Comet's Grave", "a furrow 1,000 ft long, burnt smooth, ending at the thing that dug it", "blue-white at the far end, dark at the near one", "the Comet", (560, 400, FL, 70, "the Comet's Grave"), ("elementals", "beasts"))
CO = (590, 470)
G.cavern(FL, [(380, 250, 34, 20), (424, 292, 42, 26), (476, 340, 50, 32), (530, 392, 60, 42), (CO[0], CO[1], 84, 60)], "the Comet's Grave", rough=0.12)
for k in range(9):   # rock thrown up in rows either side of its furrow
    t = k / 8; x, y = 372 + 176 * t, 262 + 168 * t; s = 1.6 + 2.6 * t
    G.put("rocks", [x - 17 - 12 * t, y + 17 + 12 * t, FL, s, 0.35]); G.put("rocks", [x + 17 + 12 * t, y - 17 - 12 * t, FL, s, 0.35])
G.dig(CO[0] - 30, CO[1] - 26, FL - 4, CO[0] + 30, CO[1] + 26, FL + 2, "the Comet's crater", 1.2)
G.dig(CO[0] - 42, CO[1] - 38, FL - 2, CO[0] + 42, CO[1] + 38, FL + 2, "the Comet's crater, its lip", 1.0)
for dx, dy, r in ((0, 0, 9), (6, 5, 6), (-6, -4, 6.5), (4, -7, 5)): G.put("rocks", [CO[0] + dx, CO[1] + dy, FL + 1, r, 0.25])
for dx, dy, n, s in ((0, 0, 9, 7.0), (9, 8, 6, 3.4), (-10, -6, 6, 3.6), (6, -11, 5, 3.0)): G.put("crystals", {"what": "the Comet", "at": [CO[0] + dx, CO[1] + dy, FL + 4], "count": n, "size": s, "color": STAR})
G.roof_light(CO[0], CO[1], FL + 34, STAR, 2600, 190); G.roof_light(476, 340, FL + 26, DUSK, 260, 80)
G.put("mist", {"what": "frost-smoke off the Comet", "center": [CO[0], CO[1], FL + 1], "half": [44, 40, 3], "density": 0.03, "color": [0.7, 0.85, 1.0]})
G.guardian(CO[0] - 24, CO[1] - 30, FL - 2, 40, "the Sky's Hunger, a Cloud Eater that followed the comet down and has slept against its cold side since", "beasts", "the crater of the Comet's Grave")
G.vista((-274, 4, FL + 1.7), (fs[0], fs[1], SZ + 24), "the Fallen Star burning in the mist, 230 ft down and a thousand ahead")
q = min((p for p in RO), key=lambda p: math.dist(p[:2], (300, 420))); G.way([(384, 262, FL), ((q[0] + 384) / 2 + 8, (q[1] + 262) / 2, FL - 4 if q[2] < FL - 6 else FL), (q[0], q[1], max(q[2], FL - 24))] if q[2] > FL - 30 else [(384, 262, FL), (340, 330, FL - 9), (300, 390, FL - 22), q], "the way from the Roosts to the Comet's Grave", r=2.6)
G.way([(so[0], so[1] + 30, FL), (518, 90, FL), (490, 170, FL), (440, 230, FL), (408, 262, FL)], "the watchers' road, from the Orrery to the furrow", cut=True, width=4.4, hgt=5, lamps=WHITE, gap=30)
G.nook([(640, 500, FL), (690, 520, FL + 3), (716, 556, FL + 2), (706, 586, FL + 2)], "a splinter of the comet, still falling if you let go of it", STAR)

# ---- the Blind Plain (south-east): flat, black, no roof you can see; the standing stones have been moved since you came in
G.district("the Blind Plain", "a flat black cavern 1,100 ft long with no light of its own, one lane of standing stones across it and a rift to fall into", "truly dark", "the Last Lamp", (500, -430, FL, 60, "the Blind Plain"), ("oddities", "spirits"))
G.cavern(FL, [(500, -220, 54, 24), (560, -300, 62, 28), (520, -390, 74, 34), (440, -460, 66, 30), (520, -520, 78, 36), (580, -620, 56, 26)], "the Blind Plain", rough=0.1)
G.chasm(410, -428, 640, -412, FL, 70, "the Blind Plain's rift", glow=[0.35, 0.3, 0.7], roof=14, rough=2.2)
G.stone_bridge((500, -434), (500, -406), FL, 3.2, "the Blind Bridge, no rail and no light", rail=False)
G.stone_bridge((586, -434), (586, -406), FL, 2.4, "the narrow crossing", rail=False)
for k in range(26):   # the lane of stones: tall, thin, all leaning a little toward the way you came in
    y = -200 - k * 16; x = 500 + 26 * math.sin(k * 0.45)
    if -440 < y < -400: continue
    for e in (-1, 1): G.put("spires", {"at": [x + e * 7, y + 3 * e, FL - 0.4], "height": 4.5 + 2.5 * abs(math.sin(k * 1.7 + e)), "radius": 0.85})
G.put("braziers", [500, -530, FL, *WHITE]); G.put("glows", [500, -530, FL + 5, *WHITE, 300, 60, 0]); G.put("pillars", {"at": [500, -536, FL + 1], "radius": 1.0, "height": 9})
G.lair(520, -560, FL, 40, "oddities", "Gazer", "eyes that open when your lamp is lowered", 7)
G.vista((540, -250, FL + 1.7), (500, -530, FL + 8), "one white lamp, a long way off, on the wrong side of the rift")
G.way([(so[0], -14, FL), (514, -80, FL), (506, -130, FL), (502, -176, FL)], "the dark road south from the Orrery", cut=True, width=4, hgt=5)
q = min(WD, key=lambda w: math.dist(w[:2], (300, -640))); G.way([(540, -630, FL), (470, -680, FL), (390, -690, FL), (q[0] + q[3] * 0.6, q[1] - 6, FL)], "the way from the Sunless Woods to the Blind Plain", r=2.6)
G.nook([(620, -640, FL), (660, -650, FL - 3), (690, -690, FL - 6), (676, -720, FL - 6)], "a lamp that shows only what isn't there", [0.6, 0.4, 1.0])

# ---- the Ledge of Bells (north-west): a hanging walk above the windways, and a camp out of the wind
G.district("the Bell Stairs", "carved flights climbing round a well of wind, bronze bells hung in every turn", "lamplit", "the Low Bell", (-470, 300, FL, 30, "the Bell Stairs"), ("elementals", "monster-folk"))
BL = (-470, 300)
G.cavern(FL, [(BL[0], BL[1], 40, 46)], "the Bell Stairs", rough=0.1, label=False)
ring = [(BL[0] + 27 * math.cos(a), BL[1] + 27 * math.sin(a)) for a in (0.785, 2.356, 3.927, 5.498)]
for k, (z0, z1) in enumerate(((0, 6), (6, 12), (12, 18))):   # three flights round the walls, each with a landing
    a, b = ring[k], ring[k + 1]
    G.steps((b[0], b[1], FL + z1), (a[0], a[1], FL + z0), 4.0, FL, "the Bell Stairs", landing=5)
for k in range(4):
    x, y = ring[k]; G.put("ropes", {"top": [x * 0.6 + BL[0] * 0.4, y * 0.6 + BL[1] * 0.4, FL + 42], "length": 16 + 4 * k}); G.put("rocks", [x * 0.6 + BL[0] * 0.4, y * 0.6 + BL[1] * 0.4, FL + 25 - 4 * k, 1.7, 0.02])
    fire(BL[0] + 14 * math.cos(k * 1.57), BL[1] + 14 * math.sin(k * 1.57), FL)
G.roof_light(BL[0], BL[1], FL + 36, WARM, 500, 80)
G.way([(BL[0] - 34, BL[1], FL), (-540, 296, FL), (-590, 280, FL), go((-640, 270, FL))], "the way from the Windways to the Bell Stairs", cut=True, width=3.6, lamps=FIRE, gap=30)
G.way([(BL[0] + 32, BL[1] + 14, FL), (-400, 330, FL - 2), (-340, 380, FL - 6), (-300, 420, FL - 9), (-240, 375, SZ + 40), min((p for p in RO), key=lambda p: math.dist(p, (-240, 440, FL - 14)))], "the way from the Bell Stairs to the Roosts", r=2.5)
G.camp(BL[0], BL[1] - 4, FL, "the Low Bell, a safe camp")
x, y = ring[3]; G.reward(x + 1, y + 1, FL + 18, "the clapper of the smallest bell, wrapped in cloth so it wouldn't ring", STAR)

# ---- the ways down: the Abyss Door is shut until the comet's cold is brought to it; a crack under the White Tree isn't
G.exit(ab[0] - 8, 0, FL - 30, "the Abyss Stair, through the Abyss Door", "floor 8", ("the frost-lock grown over the Comet's heart", (CO[0] + 17, CO[1] + 2, FL - 4)), facing=0)
G.nook([(so[0] + 24, so[1] + 24, FL), (580, 60, FL + 2), (620, 70, FL + 2), (640, 96, FL + 2)], "the Orrery's missing star", STAR)

G.d["unreached"].append({"box": [-HR - 90, -345, HR + 90, 345], "above": SZ + 1.2, "below": FL - 25, "why": "the Hollow Sky's sloping walls, over the edge of the sea"})
G.d["unreached"].append({"box": [-20, 350, 40, 385], "above": FL - 46, "below": FL - 36, "why": "a shelf high in the Hollow Sky's north wall"})
# ---- who lives where
G.district("the Hollow Sky", "a cavern half a mile wide with stars in its roof and a sea of mist in its floor, rope bridges from stack to stack", "starlit", "the Fallen Star", None, ("beasts", "monster-folk", "elementals"))
G.lair(fs[0] - 34, fs[1] + 20, SZ, 30, "elementals", "Mist Walker", "the shapes that wade round the star")
G.district("the Roosts", "caves on three levels in the north cliff, hung with nest twigs", "dim", "the Great Nest", None, ("beasts", "monster-folk"))
G.lair(gn[0], gn[1], FL, 26, "monster-folk", "Thunder Harpy", "the mother of the Great Nest and her court", 8)
G.lair(*RO[2], 7, "beasts", "Dusk Wing", "sleepers hung in rows")
G.district("the Sunless Woods", "caverns of pale stone trees that never saw a leaf", "dim, grey", "the White Tree", None, ("plants", "spirits"))
G.lair(wt[0] + 26, wt[1] + 8, FL, 26, "plants", "Oak Treant", "one tree in the grove that isn't stone")
G.lair(*WD[3][:3], 34, "spirits", "Specter", "woodcutters who came for the White Tree", 6)
G.district("the Windways", "slots the wind cut, floor to roof, that hum when it blows", "mostly dark", "the Wind Harp", None, ("elementals", "spirits"))
G.lair(wh[0] + 25, wh[1] + 14, FL, 15, "elementals", "Tempest", "the harpist")
G.district("the Star Orrery", "a dome of false stars over rings of sighting stones", "firelit", "the Orrery", None, ("oddities",))
G.rename({"Hollow Sky": "the Hollow Sky", "Roosts": "the Roosts", "Sunless Woods": "the Sunless Woods", "Windways": "the Windways", "Star Orrery": "the Star Orrery"})
G.view("comets-grave", (512, 372, FL + 1.7), (CO[0], CO[1], FL + 9))
G.view("blind-plain", (500, -236, FL + 1.7), (506, -400, FL + 4), "torch")
G.view("bell-stairs", (BL[0] + 30, BL[1] + 4, FL + 1.7), (BL[0] - 16, BL[1] - 8, FL + 16))
G.finish("neverdeep-floor-7", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
