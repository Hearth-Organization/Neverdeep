"""Writes Neverdeep's floor 2, the Ossuary, at full size (data/labyrinths/neverdeep-floor-2.json): about a mile
across, a city of the dead under floor 1.

python3 floor2.py [neverdeep repo dir]

  The first galleries (south, hand-made: data/labyrinths/parts/floor-2-ossuary-galleries.json): the arrival, the
      long gallery and its cross galleries, the pillared hall, the sunken crypt, the collapse with its shaft to floor 3.
  The Endless Galleries (west and east): burial galleries in a grid that never seems to end, on two levels joined by
      stairs, the lower one half flooded.
  The Bone Fields (north-west): a wide low cavern whose floor is old bones. Landmark: the Ribcage, a giant's ribs
      standing in two curving rows, lit by a pale green light.
  The Sunken Necropolis (north): a cavern holding a town of tombs, its lanes a maze. Landmark: the Great Mausoleum,
      green fire burning in its pillared hall.
  The Weeping Caves (north-east): natural caves where water drips from the roof into black pools.
  The Charnel Pit (far north): a round pit 200 ft deep, a stair winding down its wall past fire bowls; at its bottom
      the way down to floor 3. (The collapse's shaft is the other, quicker and deadlier way.)
  The Urn Halls (west), the Hall of Kings, the Gravewood and its Chapel of Bells (north-west), the Chasm of Echoes and
      its hanging coffins (north-east), the Silent Cloister (east).
  The Lantern Barrows (south): low caverns of earthen burial mounds and spirit lanterns, each cavern's lanterns their own
      colour; a line of white stones leads through them to the King-Barrow, a stepped mound with a tomb inside.
  The Reliquary (far east): narrow passages of candle niches round the Reliquary Vault.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-2-ossuary-galleries.json"))
F = Floor("The Neverdeep, floor 2: the Ossuary", 0.7, 202, base)
F.solid = True   # full size: no hollows left in the rock under the caves
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
F.d["bounce"] = 0.5
F.d["ambient"] = [0.07, 0.07, 0.09]
rng = F.rng
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "remains", "dropped", "mist", "arches", "pillars",
          "braziers", "coffins", "stairs"):
    F.d.setdefault(k, [])
Z = -30.0


def grid_maze(x0, y0, nx, ny, s, z, what, flood_low=False, rng=rng):
    """A maze of carved galleries on a grid (some crossings missing, some loops), with burial niches along them."""
    cells = [(i, j) for i in range(nx) for j in range(ny)]
    links = maze(rng, [(x0 + i * s, y0 + j * s, 0) for i, j in cells], extra=0.18, max_len=s * 1.05)
    for a, b in links:
        (i, j), (k, l) = cells[a], cells[b]
        F.corridor((x0 + i * s, y0 + j * s, z), (x0 + k * s, y0 + l * s, z), 3.0, 3.6, what)
        if flood_low and rng.random() < 0.5:
            F.d["pools"].append({"what": "black water in a flooded gallery", "center": [x0 + (i + k) * s / 2, y0 + (j + l) * s / 2, z + 0.6], "size": [abs(k - i) * s + 3, abs(l - j) * s + 3]})
        # niches along the gallery walls: small dug boxes
        if rng.random() < 0.5:
            if i == k:
                for t in range(3):
                    y = y0 + (j + (l - j) * (t + 1) / 4) * s
                    side = rng.choice((-1, 1))
                    xm = x0 + i * s + side * 2.0
                    F.add("blocks", {"what": "a burial niche", "min": [xm - 0.5, y - 1.0, z + 0.6], "max": [xm + 0.5, y + 1.0, z + 1.6]})
            else:
                for t in range(3):
                    x = x0 + (i + (k - i) * (t + 1) / 4) * s
                    side = rng.choice((-1, 1))
                    ym = y0 + j * s + side * 2.0
                    F.add("blocks", {"what": "a burial niche", "min": [x - 1.0, ym - 0.5, z + 0.6], "max": [x + 1.0, ym + 0.5, z + 1.6]})
    for (i, j) in cells:
        F.places.append((x0 + i * s, y0 + j * s, z, 2, what, "Galleries"))
        if rng.random() < 0.05:
            F.d["remains"].append([x0 + i * s, y0 + j * s, z])
    return cells


# ---------------- the Endless Galleries ----------------
WX0, WY0, S = -410, -90, 20
grid_maze(WX0, WY0, 14, 16, S, Z, "a gallery of the west catacombs")
grid_maze(WX0 + 10, WY0 + 10, 13, 15, S, Z - 8, "a lower gallery, half flooded", flood_low=True)
for (i, j) in [(2, 3), (9, 5), (5, 12), (11, 13)]:   # stairs between the levels
    x, y = WX0 + i * S, WY0 + j * S
    F.d["stairs"].append({"what": "a stair between the catacomb levels", "from": [x, y, Z], "to": [x + 10, y, Z - 8], "width": 3, "height": 4})
EX0, EY0 = 130, -90
grid_maze(EX0, EY0, 14, 14, S, Z, "a gallery of the east catacombs")
# into them from the first galleries
F.corridor((-95, 0, -36), (WX0 + 13 * S, 0, -36), 3.0, 4.0, "the way west from the sunken crypt")
F.corridor((WX0 + 13 * S, 0, -36), (WX0 + 13 * S, WY0 + 4 * S, -36), 3.0, 4.0, "the way west from the sunken crypt")
F.add("stairs", {"what": "up into the west catacombs", "from": [WX0 + 13 * S, WY0 + 4 * S, -36], "to": [WX0 + 13 * S, WY0 + 4 * S + 8, Z], "width": 3, "height": 4})
F.corridor((95, 0, Z), (EX0, 0, Z), 3.2, 4.5, "the way east from the pillared hall")
F.d["torches"] += [[100, 1.6, Z + 2.5], [120, -1.6, Z + 2.5]]

# ---------------- the Bone Fields (north-west) ----------------
bf = (-300, 420, -40.0)
F.cave(bf[0], bf[1], bf[2], 95, "the Bone Fields, a low cavern floored with old bones", "Bone Fields", rough=0.22, height=26)
for _ in range(220):
    a = rng.uniform(0, 6.283); r = rng.uniform(0, 85)
    F.d["rocks"].append([bf[0] + math.cos(a) * r, bf[1] + math.sin(a) * r, bf[2], rng.uniform(0.3, 0.9)])
for side in (-1, 1):   # the Ribcage: two curving rows of tall pale spires leaning in
    for k in range(9):
        t = (k - 4) / 4
        x = bf[0] + 20 + k * 7
        y = bf[1] + side * (9 + 4 * t * t)
        F.d["spires"].append({"at": [x, y, bf[2]], "height": 13 - 6 * abs(t), "radius": 0.8})
F.d["glows"].append([bf[0] + 48, bf[1], bf[2] + 25, 0.5, 0.95, 0.6, 500, 90])   # set in the roof over the ribs
F.d["crystals"].append({"at": [bf[0] + 48, bf[1], bf[2] + 25], "count": 9, "size": 2.0, "color": [0.5, 0.95, 0.6], "down": True})
F.d["mist"].append({"what": "a pale haze over the bones", "center": [bf[0], bf[1], bf[2] + 3], "half": [70, 70, 4], "density": 0.02, "color": [0.6, 0.9, 0.65]})
F.places.append((bf[0] + 48, bf[1], bf[2], 12, "the Ribcage, a giant's ribs", "Bone Fields"))
F.burrow((WX0 + 4 * S, WY0 + 15 * S, Z), (bf[0] - 10, bf[1] - 70, bf[2]), radius=2.8, wander=5)

# ---------------- the Sunken Necropolis (north) ----------------
NX0, NY0, NX1, NY1 = -120, 330, 140, 560
nz = -46.0
F.add("blocks", {"what": "the Necropolis cavern", "min": [NX0, NY0, nz], "max": [NX1, NY1, nz + 34], "rough": 2.0})
F.add("blocks", {"what": "the Necropolis's lanes, paved level", "min": [NX0 + 3, NY0 + 3, nz - 6], "max": [NX1 - 3, NY1 - 3, nz], "fill": True})
# the lanes cleared flat over it (the cavern's broken rock left humps standing on the paving): flagstones underfoot
F.add("blocks", {"what": "the Necropolis's lanes, cleared", "min": [NX0 + 4, NY0 + 3, nz], "max": [NX1 - 4, NY1 - 4, nz + 5]})
tombs = []
for gx in range(NX0 + 18, NX1 - 10, 22):
    for gy in range(NY0 + 18, NY1 - 10, 22):
        if math.dist((gx, gy), (10, 445)) < 26 or rng.random() < 0.18:
            continue
        w, l, h = rng.uniform(8, 13), rng.uniform(8, 13), rng.uniform(6, 10)
        F.add("blocks", {"what": "a tomb", "min": [gx - w / 2, gy - l / 2, nz - 1], "max": [gx + w / 2, gy + l / 2, nz + h], "fill": True})
        # dressed like a building, not a box: a cornice under the roof and a stepped roof (or a flat
        # one with a little lantern of stone on top); its own fixed choice, so the floor's other draws don't move
        style = (gx * 7 + gy * 13) % 3
        F.add("blocks", {"what": "a tomb's cornice", "min": [gx - w / 2 - 0.35, gy - l / 2 - 0.35, nz + h - 0.5], "max": [gx + w / 2 + 0.35, gy + l / 2 + 0.35, nz + h], "fill": True})
        if style < 2:
            for k in range(3):
                inset = 0.9 + k * (min(w, l) * 0.16)
                F.add("blocks", {"what": "a tomb's roof", "min": [gx - w / 2 + inset, gy - l / 2 + inset, nz + h + k * 0.7], "max": [gx + w / 2 - inset, gy + l / 2 - inset, nz + h + (k + 1) * 0.7], "fill": True})
        else:
            F.add("blocks", {"what": "a tomb's lantern of stone", "min": [gx - 1.1, gy - 1.1, nz + h], "max": [gx + 1.1, gy + 1.1, nz + h + 2.2], "fill": True})
            F.add("blocks", {"what": "a tomb's lantern's cap", "min": [gx - 1.5, gy - 1.5, nz + h + 2.2], "max": [gx + 1.5, gy + 1.5, nz + h + 2.6], "fill": True})
        tombs.append((gx, gy, w, l, h))
for gx, gy, w, l, h in tombs:   # a doorway and a chamber inside each tomb
    side = rng.choice(("n", "s", "e", "w"))
    F.add("blocks", {"what": "inside a tomb", "min": [gx - w / 2 + 1.2, gy - l / 2 + 1.2, nz], "max": [gx + w / 2 - 1.2, gy + l / 2 - 1.2, nz + h - 1.5]})
    if side in ("n", "s"):
        yy = gy + (l / 2 if side == "n" else -l / 2)
        F.add("blocks", {"what": "a tomb's door", "min": [gx - 1.2, yy - 2.4, nz], "max": [gx + 1.2, yy + 1.5, nz + 3.2]} if side == "s" else
          {"what": "a tomb's door", "min": [gx - 1.2, yy - 1.5, nz], "max": [gx + 1.2, yy + 2.4, nz + 3.2]})
    else:
        xx = gx + (w / 2 if side == "e" else -w / 2)
        F.add("blocks", {"what": "a tomb's door", "min": [xx - 1.5, gy - 1.2, nz], "max": [xx + 2.4, gy + 1.2, nz + 3.2]} if side == "e" else
          {"what": "a tomb's door", "min": [xx - 2.4, gy - 1.2, nz], "max": [xx + 1.5, gy + 1.2, nz + 3.2]})
    if rng.random() < 0.4:
        F.d["coffins"].append([gx, gy, nz, rng.randint(0, 1)])
# the Great Mausoleum
gm = (10, 445)
F.add("blocks", {"what": "the Great Mausoleum", "min": [gm[0] - 16, gm[1] - 13, nz - 1], "max": [gm[0] + 16, gm[1] + 13, nz + 20], "fill": True, "built": True})
F.add("blocks", {"what": "the Great Mausoleum's hall", "min": [gm[0] - 13, gm[1] - 10, nz], "max": [gm[0] + 13, gm[1] + 10, nz + 16]})
F.add("blocks", {"what": "the Great Mausoleum's door", "min": [gm[0] - 2.5, gm[1] - 14, nz], "max": [gm[0] + 2.5, gm[1] - 9, nz + 7]})
for dx in (-7, 7):
    for dy in (-5, 0, 5):
        F.d["pillars"].append({"at": [gm[0] + dx, gm[1] + dy, nz + 1], "radius": 1.0, "height": 0})
F.d["braziers"] += [[gm[0] - 3, gm[1] + 7, nz, 0.4, 1.0, 0.5], [gm[0] + 3, gm[1] + 7, nz, 0.4, 1.0, 0.5],
                    [gm[0] - 5, gm[1] - 17, nz, 0.4, 1.0, 0.5], [gm[0] + 5, gm[1] - 17, nz, 0.4, 1.0, 0.5]]
F.d["coffins"].append([gm[0], gm[1] + 4, nz, 1])
F.d["arches"].append({"what": "the Great Mausoleum's door", "at": [gm[0], gm[1] - 13.2, nz], "facing": [0, -1], "width": 5, "height": 7})
# its front dressed: pilasters up it, a band of carving under its roof, and the grave-lights' glow washing its face
for dx in (-14, -8, 8, 14):
    F.add("blocks", {"what": "a pilaster of the Great Mausoleum", "min": [gm[0] + dx - 0.7, gm[1] - 13.7, nz - 1], "max": [gm[0] + dx + 0.7, gm[1] - 12.5, nz + 19.5], "fill": True, "built": True})
F.add("blocks", {"what": "the Great Mausoleum's frieze", "min": [gm[0] - 16.6, gm[1] - 13.8, nz + 17.2], "max": [gm[0] + 16.6, gm[1] - 12.5, nz + 18.6], "fill": True, "built": True})
F.add("blocks", {"what": "the Great Mausoleum's cornice", "min": [gm[0] - 17.2, gm[1] - 14.3, nz + 19.4], "max": [gm[0] + 17.2, gm[1] + 13.6, nz + 20.4], "fill": True, "built": True})
F.d["glows"].append([gm[0], gm[1] - 22, nz + 6, 0.45, 0.9, 0.55, 160, 30, 0])
F.places.append((gm[0], gm[1], nz, 16, "the Great Mausoleum", "Necropolis"))
F.places.append(((NX0 + NX1) / 2, (NY0 + NY1) / 2, nz, 100, "the Sunken Necropolis, a town of tombs", "Necropolis"))
# the cavern's light: a cluster of pale green crystal in the roof, its light spread soft and wide from below it
# (no hot white knot of light), and grave-lights at the foot of the stair so the way in isn't black
F.d["glows"].append([(NX0 + NX1) / 2, (NY0 + NY1) / 2, nz + 18, 0.45, 0.9, 0.55, 900, 210, 0])
F.d["crystals"].append({"at": [(NX0 + NX1) / 2, (NY0 + NY1) / 2, nz + 33], "count": 6, "size": 1.0, "color": [0.12, 0.3, 0.2], "down": True})
F.d["braziers"] += [[-3.5, NY0 + 30, nz, 0.4, 1.0, 0.5], [3.5, NY0 + 30, nz, 0.4, 1.0, 0.5]]
for k in range(60):   # green grave-lights along the lanes
    x = rng.uniform(NX0 + 10, NX1 - 10); y = rng.uniform(NY0 + 10, NY1 - 10)
    if all(not (abs(x - t[0]) < t[2] / 2 + 1 and abs(y - t[1]) < t[3] / 2 + 1) for t in tombs):
        F.d["braziers"].append([x, y, nz, 0.4, 1.0, 0.5])
# into the Necropolis: north from the long gallery, down a stair; and from both catacombs
F.corridor((0, 58, Z), (0, 280, Z), 3.0, 4.0, "the long gallery, on north")
F.add("stairs", {"what": "down into the Necropolis", "from": [0, 280, Z], "to": [0, NY0 + 2, nz], "width": 4, "height": 5})
F.tunnel((WX0 + 13 * S, WY0 + 15 * S, Z), (NX0, NY0 + 60, nz), radius=2.6, wander=5)
F.tunnel((EX0, EY0 + 13 * S, Z), (NX1, NY0 + 40, nz), radius=2.6, wander=5)

# ---------------- the Weeping Caves (north-east) ----------------
Wp = []
for x, y in scatter(rng, (190, 300, 440, 620), 22, 30):
    z = -40 - 10 * (0.5 + 0.5 * math.sin(x * 0.03 + y * 0.02))
    r = rng.uniform(5, 10)
    F.cave(x, y, z, r, "a weeping cave", "Weeping Caves", rough=0.3)
    Wp.append((x, y, z))
    if rng.random() < 0.6:
        F.add("blocks", {"what": "a black pool", "min": [x - r * 0.6, y - r * 0.5, z - 1.2], "max": [x + r * 0.6, y + r * 0.5, z + 0.3], "rough": 0.8})
        F.d["pools"].append({"what": "a black pool", "center": [x, y, z - 0.4], "size": [r * 1.2, r]})
    for _ in range(rng.randint(1, 4)):
        F.d["spires"].append({"at": [x + rng.uniform(-r, r) * 0.6, y + rng.uniform(-r, r) * 0.6, z + r * 1.0], "height": rng.uniform(2, 5), "radius": rng.uniform(0.4, 0.8), "down": True})
    if rng.random() < 0.3:
        F.d["crystals"].append({"at": [x, y, z + r * 0.9], "count": 4, "size": 0.8, "color": [0.4, 0.8, 0.9], "down": True})
for i, j in maze(rng, Wp, extra=0.25, max_len=70):
    F.burrow(Wp[i], Wp[j], radius=2.6, rough=0.28, wander=4)
F.tunnel((EX0 + 13 * S, EY0 + 13 * S, Z), min(Wp, key=lambda p: p[1]), radius=2.6, wander=5)
F.tunnel((NX1, NY1 - 40, nz), min(Wp, key=lambda p: p[0]), radius=2.6, wander=5)

# ---------------- the Charnel Pit (far north) ----------------
cp = (60, 650)
top, depth, R = -40.0, 62.0, 26.0
F.cave(cp[0], cp[1], top, 34, "the rim of the Charnel Pit", "Charnel Pit", rough=0.2, height=22)
F.add("blocks", {"what": "the Charnel Pit, 200 ft deep", "min": [cp[0] - R, cp[1] - R, top - depth], "max": [cp[0] + R, cp[1] + R, top + 1], "rough": 2.5})
# a stair winding down the wall: a ledge of rock left along the pit's sides, wall after wall, stepping down
walls = [(+1, 0), (0, +1), (-1, 0), (0, -1)]   # east wall going north, north wall going west, ...
steps_per_wall, step_len, ledge = 16, (2 * R - 6) / 16, 4.5
nwall = 9
drop = depth / (nwall * steps_per_wall)
z = top
for w in range(nwall):
    nxw, nyw = walls[w % 4]
    for k in range(steps_per_wall):
        u = -R + 3 + k * step_len
        if nxw:   # an east or west wall: the steps run along y
            x0, x1 = (cp[0] + R - ledge, cp[0] + R + 1) if nxw > 0 else (cp[0] - R - 1, cp[0] - R + ledge)
            yy = cp[1] + (u if nxw > 0 else -u)
            y0, y1 = min(yy, yy + (step_len if nxw > 0 else -step_len)), max(yy, yy + (step_len if nxw > 0 else -step_len))
        else:
            y0, y1 = (cp[1] + R - ledge, cp[1] + R + 1) if nyw > 0 else (cp[1] - R - 1, cp[1] - R + ledge)
            xx = cp[0] + (-u if nyw > 0 else u)
            x0, x1 = min(xx, xx + (-step_len if nyw > 0 else step_len)), max(xx, xx + (-step_len if nyw > 0 else step_len))
        z -= drop
        # a slab out of the wall, not solid to the bottom: the stair goes round more than twice, and buried its own lower turns
        F.add("blocks", {"what": "a step of the ledge stair down the Charnel Pit", "min": [x0, y0, max(top - depth - 1, z - 2.4)], "max": [x1, y1, z], "fill": True})
        if k == steps_per_wall // 2:
            F.d["braziers"].append([(x0 + x1) / 2, (y0 + y1) / 2, z, 1.0, 0.5, 0.2])
F.d["glows"].append([cp[0], cp[1], top - depth + 0.6, 1.0, 0.45, 0.15, 2600, 140])   # a pyre burning at the bottom
for a in range(45, 360, 90):   # fire bowls round the rim
    F.d["braziers"].append([cp[0] + math.cos(math.radians(a)) * 30, cp[1] + math.sin(math.radians(a)) * 30, top, 1.0, 0.5, 0.2])
F.d["mist"].append({"what": "smoke rising from the pyre", "center": [cp[0], cp[1], top - depth / 2], "half": [R - 4, R - 4, depth / 2], "density": 0.012, "color": [1.0, 0.6, 0.35]})
F.cave(cp[0], cp[1], top - depth, 14, "the bottom of the Charnel Pit: the way down to floor 3", "Charnel Pit", rough=0.15, height=12)
F.places.append((cp[0], cp[1], top - depth, 6, "the bottom of the Charnel Pit: the way down to floor 3", "Charnel Pit"))
F.tunnel((gm[0], NY1 - 2, nz), (cp[0] - 20, cp[1] - 32, top), radius=2.8, wander=4)
F.tunnel(max(Wp, key=lambda p: p[1] - p[0] * 0.5), (cp[0] + 30, cp[1] - 15, top), radius=2.6, wander=5)
F.tunnel((bf[0] + 80, bf[1] + 40, bf[2]), (cp[0] - 33, cp[1] + 5, top), radius=2.6, wander=6)

# ================= the outer floor (a mile across): drawn from a second stream, so the middle stays as it was ======
import random  # noqa: E402
r2 = random.Random(2022)
FIRE = [1.0, 0.55, 0.25]
GREEN = [0.4, 1.0, 0.5]
for k in ("ropes", "bridges", "torches", "lava"):
    F.d.setdefault(k, [])

# ---------------- the Urn Halls (far west): small vaults full of niches for the ashes of the dead ----------------
UX0, UY0, US = -980, -120, 22
grid_maze(UX0, UY0, 24, 36, US, Z, "an urn hall", rng=r2)
UV = []
for i in range(0, 24, 3):
    for j in range(0, 36, 3):
        if r2.random() < 0.5:
            x, y = UX0 + i * US, UY0 + j * US
            F.add("blocks", {"what": "an urn vault", "min": [x - 6, y - 6, Z], "max": [x + 6, y + 6, Z + 5]})
            UV.append((x, y))
            F.d["braziers"].append([x + 4.5, y + 4.5, Z, *FIRE])
F.places.append((UX0 + 12 * US, UY0 + 18 * US, Z, 260, "the Urn Halls", "Urn Halls"))
F.corridor((WX0, WY0 + 8 * S, Z), (UX0 + 23 * US, WY0 + 8 * S, Z), 3.0, 4.0, "a gallery west into the Urn Halls")

# ---------------- the Hall of Kings (west): a royal crypt, a great carved hall of tombs ----------------
kx, ky0, ky1, kz = -560, 700, 1000, -36.0
F.add("blocks", {"what": "the Hall of Kings", "min": [kx - 22, ky0, kz], "max": [kx + 22, ky1, kz + 26]})
for y in range(ky0 + 14, ky1 - 6, 16):
    for side in (-1, 1):
        F.d["pillars"].append({"at": [kx + side * 13, y, kz + 1], "radius": 1.8, "height": 0})
        F.d["coffins"].append([kx + side * 18, y + 8, kz + 1.2, 90])   # a king's tomb on its plinth between the columns
        F.add("blocks", {"what": "a royal tomb's plinth", "min": [kx + side * 18 - 2.2, y + 5, kz], "max": [kx + side * 18 + 2.2, y + 11, kz + 1.2], "fill": True})
        F.d["braziers"].append([kx + side * 9, y + 8, kz, *GREEN])
for k, y in enumerate(range(ky0 + 30, ky1 - 20, 60)):   # side chapels, one per dynasty
    for side in (-1, 1):
        F.add("blocks", {"what": "a dynasty's chapel", "min": [kx + side * 22 - (14 if side < 0 else 0), y - 9, kz], "max": [kx + side * 22 + (14 if side > 0 else 0), y + 9, kz + 10]})
        F.d["coffins"].append([kx + side * 30, y, kz, 0])
        F.d["torches"].append([kx + side * 35.4, y, kz + 2.6])
F.add("blocks", {"what": "the First King's dais", "min": [kx - 10, ky1 - 22, kz], "max": [kx + 10, ky1 - 2, kz + 2.0], "fill": True})
F.d["coffins"].append([kx, ky1 - 12, kz + 2.0, 0])
F.d["glows"].append([kx, ky1 - 12, kz + 24, 0.45, 1.0, 0.55, 1200, 90])
F.d["crystals"].append({"at": [kx, ky1 - 12, kz + 26], "count": 9, "size": 2.0, "color": [0.4, 1.0, 0.5], "down": True})
F.d["arches"].append({"what": "the Hall of Kings' door", "at": [kx, ky0, kz], "facing": [0, -1], "width": 9, "height": 12})
F.places.append((kx, (ky0 + ky1) / 2, kz, 40, "the Hall of Kings", "Hall of Kings"))
F.places.append((kx, ky1 - 12, kz + 2.0, 6, "the First King's tomb", "Hall of Kings"))
F.tunnel((bf[0] - 60, bf[1] + 60, bf[2]), (kx, ky0 - 30, kz), radius=3.0, carved=True, wander=6)
F.corridor((kx, ky0 - 30, kz), (kx, ky0, kz), 6.0, 8.0, "the way to the Hall of Kings")
F.tunnel((UX0 + 12 * US, UY0 + 35 * US, Z), (kx - 22, ky0 + 40, kz), radius=2.8, carved=True, wander=6)

# ---------------- the Gravewood (north-west): an underground graveyard among dead stone trees ----------------
GB = (-1000, 1020, -300, 1360)
gwz = -42.0
GW = []
for x, y in scatter(r2, GB, 9, 140):
    w, l, h = r2.uniform(120, 190), r2.uniform(100, 160), r2.uniform(22, 34)
    rr = (w + l) / 4 * 0.8
    F.cave(x, y, gwz, rr, "the Gravewood", "Gravewood", rough=0.25, height=h)
    GW.append((x, y, gwz))
    w = l = rr * 1.4
    for gx, gy in scatter(r2, (x - w / 2, y - l / 2, x + w / 2, y + l / 2), 70, 5):
        if r2.random() < 0.18:   # a dead tree of stone, bare branches of spires
            F.d["spires"].append({"at": [gx, gy, gwz], "height": r2.uniform(8, 16), "radius": r2.uniform(0.8, 1.4)})
        else:                    # a grave marker, leaning a little out of true
            t = r2.uniform(0.25, 0.45)
            F.add("blocks", {"what": "a grave marker", "min": [gx - 0.6, gy - t, gwz - 0.5], "max": [gx + 0.6, gy + t, gwz + r2.uniform(1.0, 1.9)], "fill": True})
    F.d["mist"].append({"what": "grave mist", "center": [x, y, gwz + 1.5], "half": [w / 2 - 6, l / 2 - 6, 2], "density": 0.03, "color": [0.55, 0.7, 0.6]})
    F.d["glows"].append([x, y, gwz + h + 1, 0.55, 0.8, 0.65, 700, 130])
    for _ in range(3):
        F.d["braziers"].append([x + r2.uniform(-w / 3, w / 3), y + r2.uniform(-l / 3, l / 3), gwz, *GREEN])
for i, j in maze(r2, GW, extra=0.3, max_len=220):
    F.burrow(GW[i], GW[j], radius=3.4, wander=8)
cb = max(GW, key=lambda c: c[0])
cbx, cby = cb[0], cb[1]
F.add("blocks", {"what": "the Chapel of Bells", "min": [cbx - 9, cby - 14, gwz - 1], "max": [cbx + 9, cby + 14, gwz + 12], "fill": True})
F.add("blocks", {"what": "inside the Chapel of Bells", "min": [cbx - 7.6, cby - 12.6, gwz], "max": [cbx + 7.6, cby + 12.6, gwz + 9]})
F.add("blocks", {"what": "the Chapel of Bells' door", "min": [cbx - 1.6, cby - 15, gwz], "max": [cbx + 1.6, cby - 12, gwz + 4]})
F.add("blocks", {"what": "the bell tower", "min": [cbx - 4, cby + 6, gwz + 12], "max": [cbx + 4, cby + 14, gwz + 22], "fill": True})
for dx in (-1, 1):
    F.add("blocks", {"what": "the bell tower's opening", "min": [cbx + dx * 4 - 0.6, cby + 8.5, gwz + 17], "max": [cbx + dx * 4 + 0.6, cby + 11.5, gwz + 20]})
F.d["glows"].append([cbx, cby + 10, gwz + 18.5, 0.5, 1.0, 0.55, 500, 60])
F.d["braziers"] += [[cbx - 4, cby + 8, gwz, *GREEN], [cbx + 4, cby + 8, gwz, *GREEN]]
F.places.append((cbx, cby, gwz, 14, "the Chapel of Bells", "Gravewood"))
F.places.append(((GB[0] + GB[2]) / 2, (GB[1] + GB[3]) / 2, gwz, 300, "the Gravewood", "Gravewood"))
F.corridor((kx, ky1, kz), (kx, ky1 + 20, kz), 5.0, 6.0, "the back of the Hall of Kings")
connect(F, (kx, ky1 + 20, kz), nearest(GW, (kx, ky1 + 60)), carved=False, radius=3.2)

# ---------------- the Chasm of Echoes (north-east): ledges and bridges, coffins left on the walls ----------------
CHX, CHY0, CHY1, chz = 330, 760, 1340, -40.0
F.add("blocks", {"what": "the Chasm of Echoes", "min": [CHX - 18, CHY0, chz - 80], "max": [CHX + 18, CHY1, chz + 22], "rough": 2.2})
LEDGES = []
for k, y in enumerate(range(CHY0 + 30, CHY1 - 20, 46)):
    z = chz - (0, 1, 2, 3, 2, 1)[k % 6] * 14   # down and up again, one drop at a time, so a bridge can join each to the next
    side = 1 if k % 2 else -1
    F.add("blocks", {"what": "a ledge on the chasm wall", "min": [CHX + side * 18 - (10 if side > 0 else -0), y - 14, chz - 82], "max": [CHX + side * 18 + (0 if side > 0 else 10), y + 14, z], "fill": True})
    F.add("blocks", {"what": "a cave behind a ledge", "min": [CHX + side * 18 + (0 if side > 0 else -16), y - 9, z], "max": [CHX + side * 18 + (16 if side > 0 else 0), y + 9, z + 7]})
    LEDGES.append((CHX + side * 13, y, z))
    for c in range(3):   # coffins set along the ledge, as the old custom was: the dead put high on the walls
        F.d["coffins"].append([CHX + side * 12, y - 8 + c * 8, z, 0])
    F.d["braziers"].append([CHX + side * 17, y + 12, z, *FIRE])
for a, b in zip(LEDGES, LEDGES[1:]):   # rope bridges from ledge to ledge, across the chasm
    F.d["bridges"].append({"what": "a rope bridge across the Chasm of Echoes", "from": [a[0], a[1] + 6, a[2]], "to": [b[0], b[1] - 6, b[2]], "width": 2.0})
for y in range(CHY0 + 40, CHY1 - 20, 70):   # the embers' light thrown up the walls
    F.d["glows"].append([CHX, y, chz - 60, 1.0, 0.5, 0.2, 900, 90])
F.d["lava"].append({"what": "embers glowing far down the chasm", "center": [CHX, (CHY0 + CHY1) / 2, chz - 78], "size": [20, CHY1 - CHY0 - 10]})
F.d["mist"].append({"what": "haze in the chasm", "center": [CHX, (CHY0 + CHY1) / 2, chz - 40], "half": [16, (CHY1 - CHY0) / 2, 36], "density": 0.008, "color": [0.8, 0.6, 0.45]})
F.places.append((CHX, (CHY0 + CHY1) / 2, chz, 30, "the Chasm of Echoes", "Chasm of Echoes"))
F.places.append((LEDGES[3][0], LEDGES[3][1], LEDGES[3][2], 6, "the Hanging Coffins", "Chasm of Echoes"))
F.tunnel(max(Wp, key=lambda p: p[1]), (LEDGES[0][0] + 10, LEDGES[0][1], LEDGES[0][2]), radius=2.8, wander=6)
F.tunnel((cp[0] + 30, cp[1] + 30, top), (LEDGES[1][0] - 10, LEDGES[1][1], LEDGES[1][2]), radius=2.8, wander=6)
# caves round the chasm's far end
CC = cave_maze(F, r2, (-250, 1000, 250, 1360), -40.0, 16, 60, 6, 11, "a cave of echoes", "Chasm of Echoes", zvar=4)
connect(F, nearest(CC, (300, 1300)), (LEDGES[-1][0] - 10, LEDGES[-1][1], LEDGES[-1][2]), carved=False)
connect(F, nearest(CC, (-260, 1200)), nearest(GW, (-260, 1200)), carved=False)
connect(F, nearest(CC, (60, 1000)), (cp[0], cp[1] + 34, top), carved=False)

# ---------------- the Silent Cloister (far east): a monastery of the dead, courts and cells ----------------
cx0, cy0, clz = 520, 120, -32.0
for (dx, dy) in ((0, 0), (0, 110), (0, 220)):
    x, y = cx0 + dx, cy0 + dy
    F.add("blocks", {"what": "a cloister court", "min": [x - 30, y - 30, clz], "max": [x + 30, y + 30, clz + 14]})
    for t in range(-24, 25, 8):   # the arcade round the court
        for px, py in ((x + t, y - 22), (x + t, y + 22), (x - 22, y + t), (x + 22, y + t)):
            F.d["pillars"].append({"at": [px, py, clz + 1], "radius": 0.9, "height": 0})
    for t in range(-24, 25, 12):  # monks' cells off the court
        for sx_ in (-1, 1):
            F.add("blocks", {"what": "a cell off the cloister", "min": [x + sx_ * 30 - (8 if sx_ < 0 else 0), y + t - 3, clz], "max": [x + sx_ * 30 + (8 if sx_ > 0 else 0), y + t + 3, clz + 4]})
    F.add("blocks", {"what": "a cloister garden of pale stone", "min": [x - 8, y - 8, clz - 0.5], "max": [x + 8, y + 8, clz + 0.4], "fill": True})
    F.d["braziers"] += [[x - 12, y - 12, clz, *FIRE], [x + 12, y + 12, clz, *FIRE], [x - 12, y + 12, clz, *FIRE], [x + 12, y - 12, clz, *FIRE]]
F.corridor((cx0, cy0 + 30, clz), (cx0, cy0 + 80, clz), 4.0, 5.0, "a walk between the courts")
F.corridor((cx0, cy0 + 140, clz), (cx0, cy0 + 190, clz), 4.0, 5.0, "a walk between the courts")
F.d["glows"].append([cx0, cy0 + 220, clz + 12, 0.95, 0.9, 0.75, 700, 60])
F.places.append((cx0, cy0 + 110, clz, 90, "the Silent Cloister", "Silent Cloister"))
F.tunnel((EX0 + 13 * S, EY0 + 6 * S, Z), (cx0 - 30, cy0, clz), radius=2.8, carved=True, wander=4)
F.tunnel((cx0, cy0 + 250, clz), min(Wp, key=lambda p: math.dist(p[:2], (cx0, cy0 + 300))), radius=2.8, wander=5)

# ---------------- the Lantern Barrows (south): low caverns of burial mounds, spirit lanterns on posts ----------------
# each cavern's lanterns burn their own colour, so you can tell where you are; one line of white lanterns leads
# through them all to the King-Barrow
BZ = -38.0
LANT = [[0.45, 1.0, 0.55], [0.45, 0.7, 1.0], [0.85, 0.5, 1.0], [1.0, 0.85, 0.4]]
BC = []
for k, (x, y, rr) in enumerate(((-480, -330, 110), (-200, -470, 120), (110, -400, 105), (380, -560, 115), (-40, -760, 125), (-380, -700, 100))):
    F.cave(x, y, BZ, rr, "a cavern of barrows", "Lantern Barrows", rough=0.25, height=22)
    BC.append((x, y, BZ, rr))
    col = LANT[k % len(LANT)]
    for mx, my in scatter(r2, (x - rr * 0.65, y - rr * 0.65, x + rr * 0.65, y + rr * 0.65), 14, 26):   # barrows: mounds of earth
        if math.dist((mx, my), (x, y)) > rr * 0.7:
            continue
        m = r2.uniform(6, 10)
        F.d["rocks"].append([mx, my, BZ - m * 0.6, m, 0.06])   # smooth, earthen
        F.d["rocks"].append([mx + r2.uniform(-3, 3), my + r2.uniform(-3, 3), BZ - m * 0.65, m * 0.8, 0.06])
        if r2.random() < 0.6:   # a spirit lantern on a post before it
            lx, ly = mx + m * 0.9, my
            F.d["pillars"].append({"at": [lx, ly, BZ], "radius": 0.35, "height": 2.4})
            F.d["crystals"].append({"at": [lx, ly, BZ + 2.4], "count": 3, "size": 0.45, "color": col})
            F.d["glows"].append([lx, ly, BZ + 2.8, *col, 22, 9])
    F.d["glows"].append([x, y, BZ + 20, *col, 500, rr * 1.2])
    F.d["mist"].append({"what": "low mist among the barrows", "center": [x, y, BZ + 1.2], "half": [rr * 0.7, rr * 0.7, 1.2], "density": 0.03, "color": [0.75, 0.8, 0.85]})
for i, j in maze(r2, BC, extra=0.35, max_len=360):
    F.burrow(BC[i][:3], BC[j][:3], radius=3.4, wander=9)
# the King-Barrow: a great stepped mound in the deepest cavern, a stone doorway into the tomb inside
kb = BC[4]
for t, (hw, hh) in enumerate(((30, 4), (24, 8), (17, 12), (10, 15))):
    F.add("blocks", {"what": "the King-Barrow", "min": [kb[0] - hw, kb[1] - hw, BZ - 1], "max": [kb[0] + hw, kb[1] + hw, BZ + hh], "fill": True})
F.add("blocks", {"what": "the King-Barrow's passage", "min": [kb[0] - 2, kb[1] - 31, BZ], "max": [kb[0] + 2, kb[1] - 6, BZ + 3.6]})
F.add("blocks", {"what": "the King-Barrow's tomb", "min": [kb[0] - 7, kb[1] - 7, BZ], "max": [kb[0] + 7, kb[1] + 7, BZ + 6]})
F.d["arches"].append({"what": "the King-Barrow's door", "at": [kb[0], kb[1] - 30, BZ], "facing": [0, -1], "width": 4, "height": 4})
F.d["coffins"].append([kb[0], kb[1] + 2, BZ, 0])
for dx, dy in ((-34, -34), (34, -34), (-34, 34), (34, 34), (-6, -36), (6, -36)):   # green fires round the King-Barrow
    F.d["braziers"].append([kb[0] + dx, kb[1] + dy, BZ, *GREEN])
F.d["glows"].append([kb[0], kb[1], BZ + 4, 1.0, 0.95, 0.85, 200, 14])
F.places.append((kb[0], kb[1], BZ, 30, "the King-Barrow", "Lantern Barrows"))
F.places.append((-60, -540, BZ, 380, "the Lantern Barrows", "Lantern Barrows"))
WHITE = [0.8, 0.8, 0.85]
way = [(WX0 + 3 * S, WY0 - 10), BC[0][:2], BC[1][:2], BC[4][:2]]
for (ax, ay), (bx, by) in zip(way, way[1:]):   # the white lanterns, every 30 m, to the King-Barrow
    n = int(math.dist((ax, ay), (bx, by)) / 30)
    for k in range(1, n):
        x, y = ax + (bx - ax) * k / n + 5, ay + (by - ay) * k / n
        F.d["crystals"].append({"at": [x, y, BZ + 0.2], "count": 2, "size": 0.5, "color": WHITE})
F.corridor((WX0 + 3 * S, WY0, Z), (WX0 + 3 * S, WY0 - 30, Z), 3.0, 3.6, "a gallery south to the barrows")
connect(F, (WX0 + 3 * S, WY0 - 30, Z), BC[0][:3], carved=False, radius=3.0)
F.corridor((EX0 + 8 * S, EY0, Z), (EX0 + 8 * S, EY0 - 30, Z), 3.0, 3.6, "a gallery south to the barrows")
connect(F, (EX0 + 8 * S, EY0 - 30, Z), BC[2][:3], carved=False, radius=3.0)

# ---------------- the Reliquary (far east): narrow passages of niches, candles, and the vault of relics ----------------
RQ = carved_grid(F, r2, 660, 300, 12, 16, 26, clz, "a passage of the Reliquary", "Reliquary", width=2.8, height=3.6, room=0.12)
for x, y, z in RQ:
    if r2.random() < 0.35:   # a candle in a niche: a small warm light
        F.add("blocks", {"what": "a candle niche", "min": [x + 1.4, y - 0.6, z + 1.0], "max": [x + 2.2, y + 0.6, z + 2.2]})
        F.d["glows"].append([x + 1.6, y, z + 1.4, 1.0, 0.75, 0.45, 30, 9])
rv = (660 + 6 * 26, 300 + 8 * 26, clz)
F.cave(rv[0], rv[1], clz, 18, "the Reliquary Vault", "Reliquary", rough=0.03, height=26)
F.add("blocks", {"what": "the vault's dais", "min": [rv[0] - 4, rv[1] - 4, clz], "max": [rv[0] + 4, rv[1] + 4, clz + 1.2], "fill": True})
F.d["crystals"].append({"at": [rv[0], rv[1], clz + 1.2], "count": 9, "size": 1.6, "color": [0.6, 0.45, 0.18]})
for a in range(0, 360, 30):
    F.d["glows"].append([rv[0] + math.cos(math.radians(a)) * 14, rv[1] + math.sin(math.radians(a)) * 14, clz + 1.2, 1.0, 0.75, 0.45, 18, 8])
F.d["glows"].append([rv[0], rv[1], clz + 18, 1.0, 0.85, 0.55, 180, 36])
F.places.append((rv[0], rv[1], clz, 18, "the Reliquary Vault", "Reliquary"))
F.places.append((820, 500, clz, 220, "the Reliquary", "Reliquary"))
connect(F, (cx0 + 30, cy0 + 110, clz), nearest(RQ, (660, 430)), carved=True, radius=2.4, wander=3)
connect(F, nearest(RQ, (950, 690)), nearest(CC, (250, 1100)), carved=False, radius=3.0)

# ---------------- views ----------------
F.d["views"].update({
    "west-catacombs": {"eye": [WX0 + 6 * S, WY0 + 6 * S, Z + 2], "look": [WX0 + 6 * S, WY0 + 10 * S, Z + 2], "carry": "torch"},
    "bone-fields": {"eye": [bf[0] - 10, bf[1] - 12, bf[2] + 2], "look": [bf[0] + 48, bf[1], bf[2] + 5]},
    "necropolis": {"eye": [0, NY0 + 6, nz + 2], "look": [gm[0], gm[1], nz + 8]},
    "mausoleum": {"eye": [gm[0], gm[1] - 8, nz + 2], "look": [gm[0], gm[1] + 10, nz + 4]},
    "weeping": {"eye": [Wp[5][0] + 2, Wp[5][1] + 2, Wp[5][2] + 2], "look": [Wp[5][0] - 6, Wp[5][1] - 4, Wp[5][2] + 3], "carry": "magic"},
    "charnel-pit": {"eye": [cp[0] - 26.5, cp[1] - 3, top + 2.4], "look": [cp[0] + 6, cp[1], top - 34], "float": True},
})
F.d["views"].update({
    "urn-halls": {"eye": [UV[4][0] - 4.5, UV[4][1] - 4.5, Z + 1.7], "look": [UV[4][0] + 6, UV[4][1] + 6, Z + 1.2]},
    "barrows": {"eye": [BC[1][0] - 40, BC[1][1] + 10, BZ + 1.7], "look": [BC[1][0] + 10, BC[1][1], BZ + 2], "float": True},
    "king-barrow": {"eye": [kb[0] + 8, kb[1] - 62, BZ + 1.7], "look": [kb[0], kb[1], BZ + 8], "float": True},
    "reliquary": {"eye": [rv[0] - 7, rv[1] - 4, clz + 1.7], "look": [rv[0], rv[1], clz + 3]},
    "kings": {"eye": [kx, ky0 + 8, kz + 1.7], "look": [kx, ky1, kz + 6]},
    "gravewood": {"eye": [cbx - 6, cby - 42, gwz + 1.9], "look": [cbx, cby, gwz + 8]},
    "chasm": {"eye": [LEDGES[2][0], LEDGES[2][1] - 6, LEDGES[2][2] + 1.7], "look": [CHX, LEDGES[2][1] + 70, LEDGES[2][2] - 6]},
    "cloister": {"eye": [cx0 - 18, cy0 - 18, clz + 1.7], "look": [cx0 + 10, cy0 + 10, clz + 4]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-2.json"

# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"beasts": ["Night", "Wing", "Plague"], "plants": ["Thorn", "Maw"], "spirits": ["Light", "Haunt", "Noise"], "constructs": ["Hoard", "Steel"]}
G.facing_in, G.came_from = 90, "neverdeep-floor-1"
START = (0, -74, -24.8)
G.d["unreached"] += [{"box": [CHX - 40, CHY0 - 8, CHX + 40, CHY1 + 8], "below": chz - 58, "why": "the bottom of the Chasm of Echoes: a deadly drop"},
                     {"box": [12, 34, 52, 72], "below": -36, "why": "the collapse's shaft: the quick and deadly way to floor 3"}]
go = G.bend([(-990, -130, -460, 660, 15, 180), (WX0 - 10, WY0 - 10, -120, 225, 6, 105), (EX0 - 5, EY0 - 10, EX0 + 13 * S + 10, EY0 + 13 * S + 10, 6, 105),
             (650, 290, 960, 700, 8, 115), (-1015, 1010, -285, 1375, 21, 260), (-640, -900, 660, -240, 22, 300)],
            hold=[(816, 508, 26), (cbx, cby, 24), (-40, -760, 60), (WX0 + 13 * S, 0, 14), (EX0, 0, 10)])

# ---- the Undertakers' Gulf (between the Hall of Kings and the Charnel Pit): the dead were carried over it to the kings
G.district("the Undertakers' Gulf", "a cavern cut in two by a gulf with green fire far down in it, bier-stones along its lip", "dim green", "the Bier Bridge",
           (-300, 822, -46, 40, "the Undertakers' Gulf"), ("undead", "beasts"))
UG = -46.0
G.cavern(UG, [(-396, 752, 52, 28), (-318, 806, 66, 33), (-176, 806, 62, 33), (-116, 866, 46, 27)], "the Undertakers' Gulf", rough=0.15)
G.chasm(-268, 706, -226, 912, UG, 64, "the Gulf", glow=[0.35, 0.95, 0.5], roof=13, mist=[0.4, 0.8, 0.5])
G.stone_bridge((-278, 812), (-216, 812), UG, 4.4, "the Bier Bridge", thick=3)
for k in range(6):   # bier-stones where the bearers set the dead down and rested
    y = 756 + k * 19
    G.fill(-284, y - 1.2, UG - 0.5, -280, y + 1.2, UG + 0.9, "a bier-stone", built=True)
    if k % 2 == 0: G.put("braziers", [-287, y, UG, *GREEN])
    if k == 4: G.put("coffins", [-282, y, UG + 0.9, 90])
G.ground(-396, 752, 52, UG, 3, 9, 7, 8); G.ground(-318, 806, 66, UG, 4, 8, 6, 9); G.ground(-176, 806, 62, UG, 5, 9, 7, 9); G.ground(-116, 866, 46, UG, 6, 7, 5, 7)
G.way([(kx + 30, 790, kz), (kx + 58, 790, kz), (-468, 778, -41), (-434, 762, UG)], "the bearers' way from the Hall of Kings", cut=True, width=4, hgt=5, lamps=GREEN, gap=30)
G.way([(-104, 838, UG), (-64, 790, -44), (-20, 730, -41), (34, 676, top)], "the way from the Gulf to the Charnel Pit", r=2.4)
q = nearest(CC, (-150, 1010))
G.way([(-118, 900, UG), (-126, 934, -44), ((q[0] - 126) / 2, (q[1] + 934) / 2, (q[2] - 44) / 2), q[:3]], "a crack up to the caves of echoes", r=2.1)
G.vista((-440, 768, UG + 1.7), (-150, 806, UG + 6), "the far side of the Gulf, green fire under the bridge between")
G.lair(-150, 850, UG, 26, "undead", "Bone Wyvern", "a wyvern's bones that fold themselves together")
G.nook([(-330, 868, UG), (-346, 898, -46), (-330, 926, -47), (-352, 944, -47)], "a bearer's purse: a hundred years of coins for the dead", GREEN)

# ---- the Mourners' Hall (east): the longest hall on the floor, where the living said goodbye
G.district("the Mourners' Hall", "a carved hall 590 ft long, benches of stone down its aisles, a black pool at its end", "dim; a fire bowl at every second column",
           "the Mourners' Hall", None, ("spirits",))
MH = (704, -70, -34.0)
G.vaulted(MH[0], MH[1], MH[2], 50, 180, 25, "the Mourners' Hall", bay=11, label=True)
G.dig(MH[0] - 11, MH[1] - 84, MH[2] - 1.2, MH[0] + 11, MH[1] - 62, MH[2] + 1, "the pool of the Mourners' Hall")
G.put("pools", {"what": "the black pool of the Mourners' Hall", "center": [MH[0], MH[1] - 73, MH[2] - 0.4], "size": [22, 22], "color": [0.03, 0.05, 0.08]})
for k in range(9):   # benches down the nave
    for e in (-1, 1):
        G.fill(MH[0] + e * 6 - 2.6, MH[1] - 40 + k * 12, MH[2] - 0.5, MH[0] + e * 6 + 2.6, MH[1] - 39 + k * 12, MH[2] + 0.55, "a mourners' bench", built=True)
G.way([(521, 96, -32), (521, 62, -32), (596, 30, -33), (650, 6, MH[2]), (684, 6, MH[2])], "the way from the Silent Cloister to the Mourners' Hall", cut=True, width=4, hgt=5, lamps=FIRE, gap=34)
b_ = go((383, -560))
G.way([(MH[0], -158, MH[2]), (MH[0], -190, MH[2]), (650, -300, -36), (560, -430, -38), (470, -520, -38), (b_[0] + 40, b_[1] + 12, -38)], "the white-stone way to the Lantern Barrows", r=2.6)
G.shortcut([(682, -60, MH[2]), (600, -50, -33), (480, -62, -31), (*go((EX0 + 13 * S, EY0 + 2 * S)), Z)], "the vergers' passage, back to the east catacombs", "its bar lifts from the Mourners' Hall", cut=True, width=2.8, hgt=3.6)
G.lair(MH[0], -40, MH[2], 24, "spirits", "Haunt Lord", "mourners who never went home, singing")

# ---- the Court of the Last Bier (under the Charnel Pit): the guardian's hall, and behind it the stair nobody sees
G.district("the Court of the Last Bier", "a carved hall at the pit's foot, green fire, a throne of stacked coffins", "dim green", "the coffin throne", None, ("undead",))
PB = top - depth
G.vaulted(168, 650, PB, 96, 42, 22, "the Court of the Last Bier", along="x", bay=11, lamps=GREEN, label=True)
G.way([(66, 650, PB), (104, 650, PB), (124, 650, PB)], "the way from the pit's foot to the Court", cut=True, width=5, hgt=6)
z_ = G.dais(203, 650, PB, 18, 26, 4, "the coffin throne's dais")
G.fill(205, 645, z_, 210, 655, z_ + 5, "the coffin throne", built=True)
G.way([(213, 666, PB), (228, 667, PB), (246, 667, PB)], "a crack behind the throne", r=1.5)
G.way([(246, 667, PB), (252, 660, PB), (252, 610, PB - 26), (252, 600, PB - 26)], "the hidden stair down to floor 3", cut=True, width=3.4)
G.hall(252, 592, PB - 26, 14, 16, 7, "the landing under the hidden stair")
G.exit(252, 590, PB - 26, "the hidden stair behind the coffin throne, the way to floor 3", "floor 3, the Glowroot Caverns", facing=270)
G.guardian(185, 650, PB, 26, "the Last Bearer, a Black Bone Knight who carried every king here and was never carried himself", "undead", "the Court of the Last Bier, at the foot of the Charnel Pit")

# ---- who lives where
G.district("the first galleries", "carved burial galleries, niches in every wall", "torch-lit near the stair, then dark", "the sunken crypt", (0, 0, -30, 20, "the first galleries"), ("undead",))
G.district("the Endless Galleries", "burial galleries on two levels, the lower one half flooded", "dark", "the stairs between the levels", (WX0 + 130, 65, Z, 50, "the Endless Galleries"), ("undead", "ooze"))
G.lair(*go((WX0 + 10 + 6 * S, WY0 + 10 + 7 * S, Z - 8)), 8, "ooze", "Corpse Brute", "something large in the black water")
G.district("the Bone Fields", "a wide low cavern floored with bones", "pale green", "the Ribcage", (bf[0], bf[1], bf[2], 40, "the Bone Fields"), ("undead", "beasts"))
G.lair(bf[0] - 40, bf[1] - 20, bf[2], 30, "undead", "Bone Hound", "a pack that was buried with its masters", 8)
G.district("the Sunken Necropolis", "a town of tombs, its lanes a maze", "dim green", "the Great Mausoleum", (gm[0], gm[1] - 60, nz, 40, "the Sunken Necropolis"), ("undead", "spirits"))
G.lair(gm[0], gm[1] + 4, nz, 12, "undead", "Vampire Noble", "the household of the Great Mausoleum", 2)
G.district("the Gravewood", "a graveyard among dead stone trees, mist to the knee", "dim", "the Chapel of Bells", None, ("undead", "plants"))
G.lair(*go(GW[0]), 34, "undead", "Night Walker", "the graves nearest the middle are open")
G.district("the Lantern Barrows", "low caverns of burial mounds, a lantern on each", "lantern-lit", "the King-Barrow", (-60, -540, -38, 60, "the Lantern Barrows"), ("spirits",))
G.lair(*go((-480, -330, -38)), 40, "spirits", "Lantern Spirit", "lanterns that move when you look away")
G.district("the Silent Cloister", "three courts of columns where no sound carries", "firelit; nothing hunts here", "the middle court", None)
G.camp(521, 118, -32, "the Silent Cloister, a safe camp", 4)
G.district("the Reliquary", "narrow passages of candle niches", "candle-lit", "the Reliquary Vault", None, ("constructs",))
G.lair(816, 500, clz, 8, "constructs", "Treasure Hoarder", "a chest among the relics that has eaten better thieves than you", 2)
G.district("the Chasm of Echoes", "ledges and rope bridges, coffins set high on the walls", "dark", "the Hanging Coffins", (CHX, 1050, chz, 20, "the Chasm of Echoes"), ("beasts",))
G.lair(*CC[3][:3], 6, "beasts", "Echo Bat", "bats that answer in your own voice")
# the ways on to the ledges, which used to come out of the chasm's walls into the air
q = G.on(236, 760, -47); G.way([q, (268, 778, -44), (290, 790, chz), (302, 790, chz)], "the coffin-bearers' way to the first ledge", r=2.1)
q = nearest(CC, (220, 1070)); G.way([q[:3], ((q[0] + 290) / 2, (q[1] + 1066) / 2 + 6, (q[2] + chz) / 2), (290, 1066, chz), (302, 1066, chz)], "a way from the caves of echoes to the middle ledge", r=2.1)
q = G.on(420, 1040, -40); G.way([q, (394, 1092, -48), (370, 1112, chz - 14), (358, 1112, chz - 14)], "a way in from the east to a ledge", r=2.1)
p = nearest(Wp, (380, 420)); G.dist = "the Weeping Caves"
G.nook([p[:3], (p[0] + 22, p[1] - 20, p[2] - 1), (p[0] + 44, p[1] - 14, p[2] - 2)], "a tear-shaped stone that never dries")
p = go((UX0 + 0 * US, UY0 + 20 * US, Z)); G.dist = "the Urn Halls"
G.nook([p, (p[0] - 26, p[1] + 10, Z - 1), (p[0] - 48, p[1] - 4, Z - 1)], "an urn with a map inside it, and no ashes")
G.rename({"Shrine": "", "Gravewood": "the Gravewood", "Bone Fields": "the Bone Fields", "Necropolis": "the Sunken Necropolis", "Lantern Barrows": "the Lantern Barrows", "Reliquary": "the Reliquary",
          "Silent Cloister": "the Silent Cloister", "Chasm of Echoes": "the Chasm of Echoes", "Weeping Caves": "the Weeping Caves", "Urn Halls": "the Urn Halls", "Hall of Kings": "the Hall of Kings",
          "Charnel Pit": "the Charnel Pit", "Galleries": "the Endless Galleries"})
G.view("bier-bridge", (-290, 806, UG + 1.7), (-190, 814, UG + 1))
G.view("mourners-hall", (MH[0], 14, MH[2] + 1.7), (MH[0], -150, MH[2] + 7))
G.view("last-bier", (128, 650, PB + 1.7), (205, 650, PB + 5))
G.finish("neverdeep-floor-2", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
