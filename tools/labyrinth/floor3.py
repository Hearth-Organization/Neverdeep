"""Writes Neverdeep's floor 3, the Glowroot Caverns, at full size (data/labyrinths/neverdeep-floor-3.json): about half
a mile across, a world of giant fungus and water below the Ossuary.

python3 floor3.py [neverdeep repo dir]

  The Great Glowroot and the east grotto (middle, hand-made: data/labyrinths/parts/floor-3-glowroot-caverns.json):
      where floor 2's shaft comes down, the river, the low passage of glowing roots, the hole the river pours down.
  The River Canyons (west): the river winding down a deep, narrow canyon, a ledge path along it. Landmark: the Veil,
      where the river falls into the canyon from a cleft high in the rock.
  The Spore Forest (north): the biggest cavern on the floor, a forest of giant glowing mushrooms. Landmark: the Elder
      Cap, a mushroom over a hundred feet tall.
  The Mire (south): a low wet cavern of shallow pools and mist, roots hanging into the water. The Sinkhole in its
      middle drops to floor 4.
  The Root Halls (east): a maze of burrows braided with glowing roots.
  The Sporewell (north-east): a tall round chimney filled with drifting, glowing spores.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-3-glowroot-caverns.json"))
F = Floor("The Neverdeep, floor 3: the Glowroot Caverns", 0.75, 303, base)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
rng = F.rng
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "remains", "mist", "mushrooms", "roots", "falls", "halls", "blocks", "rooms"):
    F.d.setdefault(k, [])
COLORS = [(0.3, 0.9, 1.0), (0.55, 0.45, 1.0), (0.35, 1.0, 0.6), (0.9, 0.45, 1.0)]


def mushroom(x, y, z, h, cap):
    c = rng.choice(COLORS)
    F.d["mushrooms"].append([round(x, 2), round(y, 2), z, round(h, 2), round(cap, 2), *c])


def grove(cx, cy, z, r, n, hmax=7.0):
    pts = scatter(rng, (cx - r, cy - r, cx + r, cy + r), n * 3, 4.0)
    k = 0
    for x, y in pts:
        if math.dist((x, y), (cx, cy)) > r or k >= n:
            continue
        h = rng.uniform(1.5, hmax) * (1.0 if rng.random() < 0.8 else 1.6)
        mushroom(x, y, z, h, h * rng.uniform(0.3, 0.45))
        k += 1


# ---------------- the River Canyons (west) ----------------
path = [(-34, -20)]
x, y = -34.0, -20.0
for i in range(24):   # upstream: west and north, winding
    ang = math.radians(150 + 35 * math.sin(i * 0.7) + rng.uniform(-15, 15))
    x += math.cos(ang) * 16; y += math.sin(ang) * 16
    path.append((x, y))
bed = -62.5
for i, (a, b) in enumerate(zip(path, path[1:])):
    lift = i * 0.35    # the river climbs gently upstream
    lo = (min(a[0], b[0]) - 6, min(a[1], b[1]) - 6)
    hi = (max(a[0], b[0]) + 6, max(a[1], b[1]) + 6)
    F.add("blocks", {"what": "the river canyon", "min": [lo[0], lo[1], bed + lift - 1], "max": [hi[0], hi[1], bed + lift + 26], "rough": 2.2})
    F.d["pools"].append({"what": "the river", "center": [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, bed + lift + 1.0], "size": [abs(a[0] - b[0]) + 8, abs(a[1] - b[1]) + 8]})
    # the ledge path along the canyon's north side, a little above the water
    F.add("blocks", {"what": "the ledge path along the canyon", "min": [lo[0], hi[1] - 4, bed + lift - 1], "max": [hi[0], hi[1] + 1, bed + lift + 2.6], "fill": True})
    if i % 3 == 1:
        mushroom((a[0] + b[0]) / 2, hi[1] - 2, bed + lift + 2.6, rng.uniform(3, 6), 1.6)
    # small glowing caps along the ledge (no draw from the seed, so the rest of the floor stays as it was)
    for t, (h, c) in enumerate(((1.2, COLORS[0]), (0.8, COLORS[2]), (1.5, COLORS[1]))):
        x = a[0] + (b[0] - a[0]) * (0.2 + 0.3 * t)
        F.d["mushrooms"].append([round(x, 2), round(hi[1] - 1.6 - 0.8 * (t % 2), 2), bed + lift + 2.6, h, h * 0.5, *c])
    # a glow under the water, lighting the canyon walls
    F.d["glows"].append([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, bed + lift + 0.1, 0.3, 0.75, 0.9, 90, 24])
F.places.append((path[len(path) // 2][0], path[len(path) // 2][1], bed + 4, 10, "the River Canyons", "Canyons"))
# the Veil: the river falling into the canyon's head from a cleft high above
hx, hy = path[-1]
top = bed + len(path) * 0.35
F.add("blocks", {"what": "the cleft the river falls from", "min": [hx - 9, hy - 9, top], "max": [hx + 9, hy + 9, top + 34], "rough": 2.0})
F.d["falls"].append({"top": [hx - 4, hy, top + 30], "bottom": top + 1, "width": 6})
F.d["glows"].append([hx, hy, top + 33, 0.5, 0.8, 1.0, 600, 80])
F.d["mist"].append({"what": "spray rising from the Veil", "center": [hx, hy, top + 6], "half": [8, 8, 6], "density": 0.04, "color": [0.7, 0.85, 1.0]})
F.places.append((hx, hy, top, 8, "the Veil, where the river falls into the canyon", "Canyons"))

# ---------------- the Spore Forest (north) ----------------
sf = (-10, 250, -62.0)
F.cave(sf[0], sf[1], sf[2], 115, "the Spore Forest, a cavern of giant mushrooms", "Spore Forest", rough=0.22, height=50)
for _ in range(14):
    a = rng.uniform(0, 6.283); r = rng.uniform(10, 95)
    grove(sf[0] + math.cos(a) * r, sf[1] + math.sin(a) * r, sf[2], rng.uniform(10, 18), rng.randint(5, 10), hmax=14)
# the Elder Cap
mushroom(sf[0] + 8, sf[1] + 10, sf[2], 34, 15)
F.places.append((sf[0] + 8, sf[1] + 10, sf[2], 15, "the Elder Cap, a mushroom over a hundred feet tall", "Spore Forest"))
F.d["mist"].append({"what": "spores drifting in the forest", "center": [sf[0], sf[1], sf[2] + 10], "half": [90, 90, 10], "density": 0.012, "color": [0.5, 0.9, 0.9]})
F.tunnel((0, 34, -60), (sf[0], sf[1] - 105, sf[2]), radius=4.0, wander=5)

# ---------------- the Mire (south) ----------------
mr = (-60, -250, -64.0)
F.cave(mr[0], mr[1], mr[2], 95, "the Mire, a low cavern of shallow pools", "Mire", rough=0.25, height=22)
for _ in range(26):
    a = rng.uniform(0, 6.283); r = rng.uniform(0, 80)
    px, py = mr[0] + math.cos(a) * r, mr[1] + math.sin(a) * r
    w, l = rng.uniform(6, 16), rng.uniform(6, 14)
    F.add("blocks", {"what": "a shallow pool in the Mire", "min": [px - w / 2, py - l / 2, mr[2] - 1.2], "max": [px + w / 2, py + l / 2, mr[2] + 0.2], "rough": 0.6})
    F.d["pools"].append({"what": "a shallow pool in the Mire", "center": [px, py, mr[2] - 0.35], "size": [w, l]})
for _ in range(10):
    a = rng.uniform(0, 6.283); r = rng.uniform(0, 80)
    F.d["roots"].append([mr[0] + math.cos(a) * r, mr[1] + math.sin(a) * r, mr[2] + 19, 6, 20, 0.9, 0.85, 0.4, 9])
for _ in range(6):
    a = rng.uniform(0, 6.283); r = rng.uniform(10, 80)
    grove(mr[0] + math.cos(a) * r, mr[1] + math.sin(a) * r, mr[2], 8, 5, hmax=4)
F.d["mist"].append({"what": "mist over the Mire", "center": [mr[0], mr[1], mr[2] + 2], "half": [85, 85, 3], "density": 0.03, "color": [0.6, 0.85, 0.75]})
# the Sinkhole: a drop to floor 4
F.add("blocks", {"what": "the Sinkhole, a drop to floor 4", "min": [mr[0] - 7, mr[1] - 7, mr[2] - 70], "max": [mr[0] + 7, mr[1] + 7, mr[2] + 1], "rough": 1.8})
F.places.append((mr[0], mr[1], mr[2], 7, "the Sinkhole, a drop to floor 4", "Mire"))
F.burrow((-6, -30, -61), (mr[0] + 20, mr[1] + 92, mr[2]), radius=3.2, wander=6)
F.burrow((path[6][0], path[6][1] - 6, bed + 2), (mr[0] - 70, mr[1] + 50, mr[2]), radius=3.0, wander=6)

# ---------------- the Root Halls (east) ----------------
R = []
for x, y in scatter(rng, (130, -230, 390, 200), 26, 34):
    z = -60 - 6 * math.sin(x * 0.02) + rng.uniform(-1.5, 1.5)
    r = rng.uniform(6, 11)
    F.cave(x, y, z, r, "a root hall", "Root Halls", rough=0.28, height=r * 1.3)
    R.append((x, y, z))
    F.d["roots"].append([x, y, z + r * 1.25, rng.randint(3, 7), r * 1.8, 0.9, 0.85, 0.4, max(3, r * 0.9)])
    F.d["glows"].append([x, y, z + r * 1.35, 0.9, 0.82, 0.4, 160, r * 2.6])   # the roots' light, from the roof
for i, j in maze(rng, R, extra=0.3, max_len=75):
    F.burrow(R[i], R[j], radius=2.8, rough=0.28, wander=5)
    mid = ((R[i][0] + R[j][0]) / 2, (R[i][1] + R[j][1]) / 2, (R[i][2] + R[j][2]) / 2)
    if rng.random() < 0.5:
        F.d["roots"].append([mid[0], mid[1], mid[2] + 4.2, 3, 6, 0.9, 0.85, 0.4, 3])
F.burrow((86, 30, -60.6), min(R, key=lambda p: math.dist(p[:2], (86, 30))), radius=3.0, wander=4)

# ---------------- the Sporewell (north-east) ----------------
sw = (260, 300, -60.0)
F.cave(sw[0], sw[1], sw[2], 18, "the Sporewell", "Sporewell", rough=0.2, height=20)
F.add("blocks", {"what": "the Sporewell's chimney", "min": [sw[0] - 12, sw[1] - 12, sw[2] + 10], "max": [sw[0] + 12, sw[1] + 12, -8], "rough": 2.5})
F.d["mist"].append({"what": "glowing spores drifting up the Sporewell", "center": [sw[0], sw[1], -32], "half": [11, 11, 26], "density": 0.03, "color": [0.4, 1.0, 0.7]})
F.d["glows"].append([sw[0], sw[1], -10, 0.4, 1.0, 0.7, 900, 90])
grove(sw[0], sw[1], sw[2], 12, 12, hmax=5)
F.places.append((sw[0], sw[1], sw[2], 18, "the Sporewell, glowing spores drifting up a chimney", "Sporewell"))
F.tunnel((sf[0] + 110, sf[1] + 20, sf[2]), (sw[0] - 18, sw[1], sw[2]), radius=3.2, wander=6)
F.burrow(max(R, key=lambda p: p[1]), (sw[0], sw[1] - 18, sw[2]), radius=3.0, wander=5)

# ================= the outer floor (a mile across): drawn from a second stream, so the middle stays as it was ======
import random  # noqa: E402
r2 = random.Random(3033)
for k in ("bridges", "torches", "lava", "ladders"):
    F.d.setdefault(k, [])


def cap(x, y, z, h, c=None):
    c = c or r2.choice(COLORS)
    F.d["mushrooms"].append([round(x, 2), round(y, 2), z, round(h, 2), round(h * r2.uniform(0.3, 0.45), 2), *c])


# ---------------- the Drowned Grove (far west): giant mushrooms standing in shallow glowing water ----------------
dgz = -66.0
DG = []
for x, y in scatter(r2, (-1000, -380, -420, 380), 10, 150):
    rr, h = r2.uniform(60, 90), r2.uniform(30, 44)
    F.cave(x, y, dgz, rr, "the Drowned Grove", "Drowned Grove", rough=0.22, height=h)
    F.d["pools"].append({"what": "glowing water in the Drowned Grove", "center": [x, y, dgz + 0.7], "size": [rr * 2.2, rr * 2.2]})
    DG.append((x, y, dgz, rr))
    for mx, my in scatter(r2, (x - rr * 0.7, y - rr * 0.7, x + rr * 0.7, y + rr * 0.7), 22, 9):
        cap(mx, my, dgz, r2.uniform(6, 16) if r2.random() < 0.6 else r2.uniform(2, 4))
    F.d["glows"].append([x, y, dgz + 0.2, 0.3, 0.8, 0.9, 500, rr * 1.4])   # light from under the water
for i, j in maze(r2, [d[:3] for d in DG], extra=0.3, max_len=260):
    F.burrow(DG[i][:3], DG[j][:3], radius=3.4, wander=8)
mc = max(DG, key=lambda d: d[3])
F.d["mushrooms"].append([mc[0], mc[1], dgz, 34.0, 15.0, 0.4, 1.0, 0.8])
F.places.append((mc[0], mc[1], dgz, 15, "the Mother Cap", "Drowned Grove"))
F.places.append((-710, 0, dgz, 300, "the Drowned Grove", "Drowned Grove"))
connect(F, (path[-6][0], path[-6][1] + 8, bed + 2), nearest(DG, (-400, 0))[:3], carved=False, radius=3.2)
connect(F, nearest(DG, (-420, -300))[:3], (mr[0] - 90, mr[1], mr[2]), carved=False, radius=3.0)

# ---------------- the Hive (north): round chambers stacked on three levels, a nest of the deep's creatures ----------------
HV = []
for lvl, hz in enumerate((-70.0, -56.0, -42.0)):
    for x, y in scatter(r2, (-720, 440, 80, 1100), 34, 46):
        r = r2.uniform(5, 9)
        F.add("rooms", {"what": "a hive chamber", "at": [x, y, hz + r * 0.5], "radius": r, "rough": 0.12})
        F.add("blocks", {"what": "a hive chamber's floor", "min": [x - r, y - r, hz - 3], "max": [x + r, y + r, hz], "fill": True})
        HV.append((x, y, hz))
        if r2.random() < 0.3:
            F.d["crystals"].append({"at": [x, y, hz + r * 1.1], "count": 5, "size": 1.0, "color": [1.0, 0.75, 0.3], "down": True})
for i, j in maze(r2, HV, extra=0.2, max_len=70):
    a, b = HV[i], HV[j]
    F.burrow(a, b, radius=2.4, rough=0.12, wander=3)
qc = (-320, 780, -56.0)
F.cave(qc[0], qc[1], qc[2], 26, "the Queen's Chamber", "Hive", rough=0.1, height=30)
F.d["glows"].append([qc[0], qc[1], qc[2] + 28, 1.0, 0.7, 0.3, 900, 70])
F.d["crystals"].append({"at": [qc[0], qc[1], qc[2] + 29], "count": 12, "size": 2.4, "color": [1.0, 0.7, 0.3], "down": True})
F.burrow(qc, nearest(HV, (qc[0] + 40, qc[1])), radius=3.0, wander=3)
F.burrow(qc, nearest(HV, (qc[0] - 40, qc[1] + 20)), radius=3.0, wander=3)
F.places.append((qc[0], qc[1], qc[2], 20, "the Queen's Chamber", "Hive"))
F.places.append((-320, 770, -56.0, 300, "the Hive", "Hive"))
connect(F, (sf[0] - 60, sf[1] + 100, sf[2]), nearest(HV, (-60, 440)), carved=False)
connect(F, nearest(DG, (-600, 380))[:3], nearest(HV, (-650, 460)), carved=False)

# ---------------- the Moonpool Caverns (north-east): caves of still white pools ----------------
MP = cave_maze(F, r2, (150, 460, 800, 1100), -60.0, 22, 70, 8, 15, "a moonpool cave", "Moonpool Caverns", zvar=4, height=1.3)
for x, y, z, r in MP:
    if r2.random() < 0.7:
        F.add("blocks", {"what": "a moonpool", "min": [x - r * 0.5, y - r * 0.5, z - 1.5], "max": [x + r * 0.5, y + r * 0.5, z + 0.2], "rough": 0.6})
        F.d["pools"].append({"what": "a moonpool", "center": [x, y, z - 0.3], "size": [r, r]})
        F.d["glows"].append([x, y, z - 1.0, 0.75, 0.85, 1.0, 220, r * 2.2])
    for _ in range(r2.randint(2, 5)):
        F.d["spires"].append({"at": [x + r2.uniform(-r, r) * 0.6, y + r2.uniform(-r, r) * 0.6, z + r * 1.25], "height": r2.uniform(2, 6), "radius": r2.uniform(0.4, 0.9), "down": True})
mpb = (480, 800, -62.0)
F.cave(mpb[0], mpb[1], mpb[2], 40, "the Moonpool", "Moonpool Caverns", rough=0.15, height=36)
F.add("blocks", {"what": "the Moonpool's water", "min": [mpb[0] - 20, mpb[1] - 20, mpb[2] - 3], "max": [mpb[0] + 20, mpb[1] + 20, mpb[2] + 0.3], "rough": 1.2})
F.d["pools"].append({"what": "the Moonpool", "center": [mpb[0], mpb[1], mpb[2] - 0.3], "size": [40, 40]})
F.add("blocks", {"what": "the crack over the Moonpool", "min": [mpb[0] - 3, mpb[1] - 3, mpb[2] + 30], "max": [mpb[0] + 3, mpb[1] + 3, -8], "rough": 1.0})
F.d["glows"].append([mpb[0], mpb[1], mpb[2] + 34, 0.8, 0.88, 1.0, 1600, 120])
F.d["mist"].append({"what": "a beam of pale light on the Moonpool", "center": [mpb[0], mpb[1], mpb[2] + 16], "half": [3.5, 3.5, 17], "density": 0.06, "color": [0.8, 0.88, 1.0]})
F.places.append((mpb[0], mpb[1], mpb[2], 20, "the Moonpool", "Moonpool Caverns"))
F.places.append((470, 780, -60.0, 300, "the Moonpool Caverns", "Moonpool Caverns"))
connect(F, mpb, nearest(MP, (mpb[0] - 60, mpb[1]))[:3], carved=False)
connect(F, mpb, nearest(MP, (mpb[0] + 60, mpb[1] + 40))[:3], carved=False)
connect(F, (sw[0], sw[1] + 18, sw[2]), nearest(MP, (sw[0], 470))[:3], carved=False)
connect(F, nearest(HV, (80, 800)), nearest(MP, (150, 800))[:3], carved=False)

# ---------------- the Fallen Giant (south): a huge dead stalk of fungus lying across a gorge ----------------
gz = -66.0
GX0, GX1, GY = -300, 500, -620
F.add("blocks", {"what": "the Gorge", "min": [GX0, GY - 24, gz - 60], "max": [GX1, GY + 24, gz + 30], "rough": 1.2})
F.d["lava"].append({"what": "embers deep in the Gorge", "center": [(GX0 + GX1) / 2, GY, gz - 56], "size": [GX1 - GX0 - 20, 30]})
FG = []
for k in range(18):   # the Fallen Giant: a great trunk lying north-south across the gorge, its top a walkway
    y = GY - 34 + k * 4
    F.add("blocks", {"what": "the Fallen Giant", "min": [96 - 5 + (k % 3) * 0.3, y, gz - 7], "max": [104 + 5 - (k % 3) * 0.3, y + 4.4, gz + 0.4], "fill": True})
F.d["mushrooms"].append([100, GY + 40, gz, 7.0, 9.0, 0.35, 1.0, 0.6])   # its cap, broken off at the far side
for y in range(GY - 30, GY + 40, 14):   # small glowing caps grown along the trunk
    F.d["mushrooms"].append([97.5 if (y // 14) % 2 else 102.5, y, gz + 0.4, 1.3, 0.6, 0.35, 1.0, 0.7])
for x in range(GX0 + 40, GX1 - 20, 80):   # the embers' light up the gorge's walls
    F.d["glows"].append([x, GY, gz - 30, 1.0, 0.5, 0.2, 700, 70])
for x in range(GX0 + 30, GX1 - 20, 60):
    F.d["roots"].append([x, GY, gz + 26, 4, 10, 0.9, 0.85, 0.4, 5])
for side in (-1, 1):
    for x, y in scatter(r2, (GX0, GY + side * 60 - 70, GX1, GY + side * 60 + 70), 12, 70):
        r = r2.uniform(7, 12)
        F.cave(x, y, gz, r, "a cave by the Gorge", "Gorge", rough=0.25, height=r * 1.2)
        FG.append((x, y, gz))
for i, j in maze(r2, FG, extra=0.25, max_len=150):
    F.burrow(FG[i], FG[j], radius=3.0, wander=6)
F.burrow((100, GY - 36, gz), nearest(FG, (100, GY - 80)), radius=3.4, wander=3)
F.burrow((100, GY + 36, gz), nearest(FG, (100, GY + 80)), radius=3.4, wander=3)
F.places.append((100, GY, gz, 20, "the Fallen Giant", "Gorge"))
F.places.append((100, GY, gz, 200, "the Gorge", "Gorge"))
connect(F, (mr[0], mr[1] - 95, mr[2]), nearest(FG, (mr[0], GY + 60)), carved=False)
connect(F, min(R, key=lambda p: p[1]), nearest(FG, (300, GY + 60)), carved=False)
connect(F, nearest(DG, (-450, -380))[:3], nearest(FG, (-300, GY + 60)), carved=False)

# ---------------- views ----------------
F.d["views"].update({
    "canyon": {"eye": [path[8][0], path[8][1] + 4, bed + 3 * 0.35 + 6], "look": [path[12][0], path[12][1], bed + 6]},
    "veil": {"eye": [path[-4][0], path[-4][1] + 4, bed + (len(path) - 5) * 0.35 + 6], "look": [hx, hy, top + 14]},
    "spore-forest": {"eye": [sf[0] - 40, sf[1] - 60, sf[2] + 2], "look": [sf[0] + 8, sf[1] + 10, sf[2] + 16]},
    "mire": {"eye": [mr[0] + 50, mr[1] + 30, mr[2] + 2], "look": [mr[0], mr[1], mr[2] + 2]},
    "root-halls": {"eye": [R[4][0] + 3, R[4][1] + 2, R[4][2] + 2], "look": [R[4][0] - 6, R[4][1] - 5, R[4][2] + 5]},
    "sporewell": {"eye": [sw[0] - 12, sw[1] - 8, sw[2] + 2], "look": [sw[0], sw[1], sw[2] + 30]},
})
F.d["views"].update({
    "drowned-grove": {"eye": [mc[0] + mc[3] * 0.55, mc[1], dgz + 1.7], "look": [mc[0], mc[1], dgz + 14], "float": True},
    "hive": {"eye": [qc[0] + 17, qc[1] - 5, qc[2] + 1.7], "look": [qc[0] - 10, qc[1] + 3, qc[2] + 6]},
    "moonpool": {"eye": [mpb[0] + 26, mpb[1] - 8, mpb[2] + 1.7], "look": [mpb[0], mpb[1], mpb[2] + 10]},
    "fallen-giant": {"eye": [70, GY - 20, gz + 3], "look": [100, GY + 4, gz - 8], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-3.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
