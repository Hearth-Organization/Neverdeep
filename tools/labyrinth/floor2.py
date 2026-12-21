"""Writes Neverdeep's floor 2, the Ossuary, at full size (data/labyrinths/neverdeep-floor-2.json): about half a mile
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
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-2-ossuary-galleries.json"))
F = Floor("The Neverdeep, floor 2: the Ossuary", 0.7, 202, base)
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
tombs = []
for gx in range(NX0 + 18, NX1 - 10, 22):
    for gy in range(NY0 + 18, NY1 - 10, 22):
        if math.dist((gx, gy), (10, 445)) < 26 or rng.random() < 0.18:
            continue
        w, l, h = rng.uniform(8, 13), rng.uniform(8, 13), rng.uniform(6, 10)
        F.add("blocks", {"what": "a tomb", "min": [gx - w / 2, gy - l / 2, nz - 1], "max": [gx + w / 2, gy + l / 2, nz + h], "fill": True})
        tombs.append((gx, gy, w, l, h))
for gx, gy, w, l, h in tombs:   # a doorway and a chamber inside each tomb
    side = rng.choice(("n", "s", "e", "w"))
    F.add("blocks", {"what": "inside a tomb", "min": [gx - w / 2 + 1.2, gy - l / 2 + 1.2, nz], "max": [gx + w / 2 - 1.2, gy + l / 2 - 1.2, nz + h - 1.5]})
    if side in ("n", "s"):
        yy = gy + (l / 2 if side == "n" else -l / 2)
        F.add("blocks", {"what": "a tomb's door", "min": [gx - 1.2, yy - 1.5, nz], "max": [gx + 1.2, yy + 1.5, nz + 3.2]})
    else:
        xx = gx + (w / 2 if side == "e" else -w / 2)
        F.add("blocks", {"what": "a tomb's door", "min": [xx - 1.5, gy - 1.2, nz], "max": [xx + 1.5, gy + 1.2, nz + 3.2]})
    if rng.random() < 0.4:
        F.d["coffins"].append([gx, gy, nz, rng.randint(0, 1)])
# the Great Mausoleum
gm = (10, 445)
F.add("blocks", {"what": "the Great Mausoleum", "min": [gm[0] - 16, gm[1] - 13, nz - 1], "max": [gm[0] + 16, gm[1] + 13, nz + 20], "fill": True})
F.add("blocks", {"what": "the Great Mausoleum's hall", "min": [gm[0] - 13, gm[1] - 10, nz], "max": [gm[0] + 13, gm[1] + 10, nz + 16]})
F.add("blocks", {"what": "the Great Mausoleum's door", "min": [gm[0] - 2.5, gm[1] - 14, nz], "max": [gm[0] + 2.5, gm[1] - 9, nz + 7]})
for dx in (-7, 7):
    for dy in (-5, 0, 5):
        F.d["pillars"].append({"at": [gm[0] + dx, gm[1] + dy, nz + 1], "radius": 1.0, "height": 0})
F.d["braziers"] += [[gm[0] - 3, gm[1] + 7, nz, 0.4, 1.0, 0.5], [gm[0] + 3, gm[1] + 7, nz, 0.4, 1.0, 0.5],
                    [gm[0] - 5, gm[1] - 17, nz, 0.4, 1.0, 0.5], [gm[0] + 5, gm[1] - 17, nz, 0.4, 1.0, 0.5]]
F.d["coffins"].append([gm[0], gm[1] + 4, nz, 1])
F.d["arches"].append({"what": "the Great Mausoleum's door", "at": [gm[0], gm[1] - 13.2, nz], "facing": [0, -1], "width": 5, "height": 7})
F.places.append((gm[0], gm[1], nz, 16, "the Great Mausoleum", "Necropolis"))
F.places.append(((NX0 + NX1) / 2, (NY0 + NY1) / 2, nz, 100, "the Sunken Necropolis, a town of tombs", "Necropolis"))
F.d["glows"].append([(NX0 + NX1) / 2, (NY0 + NY1) / 2, nz + 33, 0.45, 0.9, 0.55, 1800, 170])
F.d["crystals"].append({"at": [(NX0 + NX1) / 2, (NY0 + NY1) / 2, nz + 33], "count": 14, "size": 3.0, "color": [0.45, 0.9, 0.55], "down": True})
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
        F.add("blocks", {"what": "a step of the ledge stair down the Charnel Pit", "min": [x0, y0, top - depth - 1], "max": [x1, y1, z], "fill": True})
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
    z = chz - (k % 4) * 14
    side = 1 if k % 2 else -1
    F.add("blocks", {"what": "a ledge on the chasm wall", "min": [CHX + side * 18 - (10 if side > 0 else -0), y - 14, chz - 82], "max": [CHX + side * 18 + (0 if side > 0 else 10), y + 14, z], "fill": True})
    F.add("blocks", {"what": "a cave behind a ledge", "min": [CHX + side * 18 + (0 if side > 0 else -16), y - 9, z], "max": [CHX + side * 18 + (16 if side > 0 else 0), y + 9, z + 7]})
    LEDGES.append((CHX + side * 13, y, z))
    for c in range(3):   # coffins set along the ledge, as the old custom was: the dead put high on the walls
        F.d["coffins"].append([CHX + side * 12, y - 8 + c * 8, z, 0])
    F.d["braziers"].append([CHX + side * 17, y + 12, z, *FIRE])
for a, b in zip(LEDGES, LEDGES[1:]):   # rope bridges from ledge to ledge, across the chasm
    if a[2] == b[2]:
        F.d["bridges"].append({"from": [a[0], a[1] + 6, a[2]], "to": [b[0], b[1] - 6, b[2]], "width": 2.0})
    else:
        lo, hi = (a, b) if a[2] < b[2] else (b, a)
        F.d["ropes"].append({"top": [hi[0], hi[1] + (6 if hi is a else -6), hi[2]], "length": hi[2] - lo[2]})
        F.d["bridges"].append({"from": [a[0], a[1] + 6, lo[2]], "to": [b[0], b[1] - 6, lo[2]], "width": 2.0})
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
    "kings": {"eye": [kx, ky0 + 8, kz + 1.7], "look": [kx, ky1, kz + 6]},
    "gravewood": {"eye": [cbx - 6, cby - 42, gwz + 1.9], "look": [cbx, cby, gwz + 8]},
    "chasm": {"eye": [LEDGES[2][0], LEDGES[2][1] - 6, LEDGES[2][2] + 1.7], "look": [CHX, LEDGES[2][1] + 70, LEDGES[2][2] - 6]},
    "cloister": {"eye": [cx0 - 18, cy0 - 18, clz + 1.7], "look": [cx0 + 10, cy0 + 10, clz + 4]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
