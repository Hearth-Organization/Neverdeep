"""Writes Neverdeep's floor 1, the Threshold, at full size (data/labyrinths/neverdeep-floor-1.json): about a mile
across, the first floor's world of districts around the carved halls you come down into.

python3 floor1.py [neverdeep repo dir]

  The Threshold halls (south, hand-made: data/labyrinths/parts/floor-1-threshold-halls.json): the way in, the great
      hall, the guard room, the flooded crypt, the Hollow and its fire chasm.
  The Warrens (west): a tangle of rough natural burrows and little caves. Landmark: the Wind Hole, a shaft where cold
      air and a grey light fall from far above. The Long Drop: a deadly shaft straight down to floor 2.
  The Old Quarry (east): a vast stepped pit where the old people cut their stone, half-cut blocks left on its
      terraces, side galleries. Landmark: the Blue Seam, a vein of crystal glowing in its north face.
  The Crossways (middle): passages on two levels, crossing and recrossing. Landmark: the Ring of Pillars.
  The Drowned Catacombs (north-west): a maze of carved galleries, the low ones flooded. Landmark: the Drowned Chapel.
  The Crystal Vault (north): a great cavern, its roof hung with glowing crystal over a still lake.
  The Buried Shrine (north-east): a carved temple, pillared nave and chapels; behind its altar the Great Stair, the
      way down to floor 2. A rolling stone door at the shrine's back way is the shortcut home to the landing.
  The Old Mine (far west), the Stone Forest and its Great Column, the Delvers' Camp and the Long Gallery, the Wells and
      the Bottomless Well: the outer floor, out to about a mile.
  The Swallowed Village (south): a village from the surface, swallowed by the ground, its houses half sunk in earth,
      roots hanging through the roof. Landmark: the Sunken Belltower, daylight falling where its top broke the ground.
  The Root Tunnels (south-east): burrows where roots came down, some of them glowing a faint green.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-1-threshold-halls.json"))
F = Floor("The Neverdeep, floor 1: the Threshold", 0.8, 101, base)
F.solid = True   # full size: no hollows left in the rock under the caves
F.d["bounce"] = 0.5
F.d["ambient"] = [0.09, 0.08, 0.1]
F.d["rock_style"] = "fine"                  # the rock's grain, not big quilted plates, on walls seen close up
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
rng = F.rng
for r in F.d["rooms"]:
    if r["what"].startswith("the landing"):
        r["what"] = "the landing at the stair's foot, the way north"
F.d["stairs"][0]["what"] = "the carved stair down to the landing"
F.d.setdefault("burrows", []); F.d.setdefault("pools", []); F.d.setdefault("glows", []); F.d.setdefault("crystals", [])
F.d.setdefault("rocks", []); F.d.setdefault("spires", []); F.d.setdefault("remains", []); F.d.setdefault("dropped", [])
F.d.setdefault("mist", []); F.d.setdefault("arches", []); F.d.setdefault("pillars", [])

# the Threshold halls dressed: the great hall's two rows of square-cut pillars, fire bowls at its ends, the roof
# lifted out of the dark; the chasm's smoke thinned so its walls and fire read through it
WARM_FIRE = [1.0, 0.55, 0.22]
for y in range(-36, 37, 12):
    for x in (-6.5, 6.5):
        F.d["pillars"].append({"at": [x, y, -19.5], "radius": 1.1, "height": 0})
F.d.setdefault("braziers", [])
F.d["braziers"] += [[-3.5, -40, -20.5, *WARM_FIRE], [3.5, -40, -20.5, *WARM_FIRE], [-3.5, 36, -20.5, *WARM_FIRE], [3.5, 36, -20.5, *WARM_FIRE],
                    [0, 0, -20.5, *WARM_FIRE]]
for y in (-28, 0, 28):
    F.d["glows"].append([0, y, -11, 1.0, 0.7, 0.45, 80, 36, 0])
for m in F.d["mist"]:
    if m["what"].startswith("smoke rising from the fire in the chasm"):
        m["density"], m["color"] = 0.012, [0.55, 0.3, 0.2]
for b in F.d["blocks"]:
    if b["what"].startswith("the chasm across the Hollow"):
        b["rough"] = 1.4                                     # big broken faces, not crumpled small ones
for g in F.d["glows"]:
    if len(g) == 6 and g[2] == -99:                          # the chasm fire's light: no balls hanging over it
        g += [500, 90, 0]

# where the hand-made halls open onto the rest of the floor
GUARD_EAST = (91, 4, -20.3)
CRYPT_WEST = (-79, 38, -20.3)
LANDING_NORTH = (0, 158, -38.4)
HOLLOW_EAST = (97, 113, -51.5)


def link_nodes(nodes, links, kind, radius, district, wander=5.0):
    for i, j in links:
        a, b = nodes[i], nodes[j]
        if kind == "burrow":
            F.burrow(a, b, radius=radius * rng.uniform(0.85, 1.15), rough=0.28, wander=wander)
        else:
            F.tunnel(a, b, radius=radius, wander=wander)


# ---------------- the Warrens (west) ----------------
W = []
for i, (x, y) in enumerate(scatter(rng, (-380, -100, -125, 300), 30, 30)):
    z = -24 - 18 * (0.5 + 0.5 * math.sin(x * 0.02 + y * 0.013)) + rng.uniform(-2, 2)
    r = rng.uniform(4.5, 8.5)
    F.cave(x, y, z, r, "a cave in the Warrens", "Warrens", rough=0.3)
    W.append((x, y, z))
    if rng.random() < 0.5:
        for _ in range(rng.randint(1, 3)):
            F.d["spires"].append({"at": [x + rng.uniform(-r, r) * 0.6, y + rng.uniform(-r, r) * 0.6, z], "height": rng.uniform(2, 5), "radius": rng.uniform(0.5, 1.0)})
    if rng.random() < 0.25:
        F.d["remains"].append([x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), z])
    if rng.random() < 0.15:
        F.d["dropped"].append([x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), z])
link_nodes(W, maze(rng, W, extra=0.2, max_len=70), "burrow", 2.6, "Warrens", wander=5)
# dead ends: burrows that go nowhere
for x, y, z in rng.sample(W, 8):
    ang = rng.uniform(0, 6.28); L = rng.uniform(18, 35)
    F.burrow((x, y, z), (x + math.cos(ang) * L, y + math.sin(ang) * L, z + rng.uniform(-3, 2)), radius=2.2, wander=4)
# the Wind Hole: a shaft up into darkness with cold air and a grey light falling down it
wh = min(W, key=lambda p: math.dist(p[:2], (-250, 110)))
F.cave(wh[0], wh[1], wh[2], 13, "the Wind Hole, where cold air falls from a shaft far above", "Warrens", rough=0.25, height=16)
F.add("blocks", {"what": "the Wind Hole's shaft", "min": [wh[0] - 4, wh[1] - 4, wh[2] + 10], "max": [wh[0] + 4, wh[1] + 4, -2], "rough": 1.5})
F.d["glows"].append([wh[0], wh[1], -6.0, 0.55, 0.65, 0.8, 250, 90])
F.d["mist"].append({"what": "cold air falling down the Wind Hole", "center": [wh[0], wh[1], wh[2] + 14], "half": [5, 5, 16], "density": 0.03, "color": [0.7, 0.78, 0.9]})
# the Long Drop: a shaft straight down to floor 2, far west
ld = min(W, key=lambda p: math.dist(p[:2], (-380, 250)))
F.add("blocks", {"what": "the Long Drop, a shaft straight down to floor 2", "min": [ld[0] - 3.5, ld[1] - 3.5, ld[2] - 90], "max": [ld[0] + 3.5, ld[1] + 3.5, ld[2] + 1], "rough": 1.2})
F.places.append((ld[0], ld[1], ld[2], 4, "the Long Drop, a shaft straight down to floor 2", "Warrens"))
# into the Warrens from the flooded crypt
F.burrow(CRYPT_WEST, min(W, key=lambda p: math.dist(p[:2], CRYPT_WEST[:2])), radius=2.6, wander=4)

# ---------------- the Old Quarry (east) ----------------
# mined room and pillar: a vast flat-roofed hall with great square pillars of rock left standing to hold the roof up,
# and in its middle a pit cut down in terraces, the pillars standing on through it
QX0, QY0, QX1, QY1 = 150, -90, 380, 210
top = -38.0
F.add("blocks", {"what": "the Old Quarry: a mined hall, its roof flat", "min": [QX0, QY0, top], "max": [QX1, QY1, top + 30]})
for k in range(5):  # the pit: terraces stepping down, each 4.5 m lower and 14 m in
    i = 30 + k * 14
    F.add("blocks", {"what": f"a quarry terrace, {k + 1} down", "min": [QX0 + i, QY0 + i, top - 4.5 * (k + 1)], "max": [QX1 - i, QY1 - i, top + 1]})
F.places.append(((QX0 + QX1) / 2, (QY0 + QY1) / 2, top - 22.5, 60, "the Old Quarry, a stepped pit among pillars", "Quarry"))
for gx in range(QX0 + 24, QX1 - 10, 38):
    for gy in range(QY0 + 22, QY1 - 10, 38):
        if rng.random() < 0.12:
            continue  # a pillar that was cut away (or fell)
        F.add("blocks", {"what": "a pillar of rock left to hold up the roof", "min": [gx - 4, gy - 4, top - 30], "max": [gx + 4, gy + 4, top + 31], "fill": True})
# the Skylight: where the roof cracked open toward the ground above, a grey light falls into the pit
sk = (265.0, 60.0)
F.add("blocks", {"what": "the Skylight, a crack in the quarry's roof", "min": [sk[0] - 7, sk[1] - 5, top + 25], "max": [sk[0] + 7, sk[1] + 5, -1.5], "rough": 1.2})
F.d["glows"].append([sk[0], sk[1], top + 27, 0.75, 0.82, 0.95, 2500, 170])
F.d["mist"].append({"what": "grey light falling through the Skylight", "center": [sk[0], sk[1], top + 8], "half": [8, 7, 22], "density": 0.035, "color": [0.75, 0.82, 0.95]})
F.places.append((sk[0], sk[1], top - 22.5, 8, "the Skylight, grey light falling into the pit", "Quarry"))
# ramps down the terraces (carved stairs), on alternating sides
for k in range(5):
    i = 30 + k * 14
    if k % 2 == 0:
        x = QX0 + i + 7; F.add("stairs", {"what": "a ramp down the quarry's terraces", "from": [x, QY0 + i + 34, top - 4.5 * k], "to": [x, QY0 + i + 34 + 14, top - 4.5 * (k + 1)], "width": 4, "height": 5})
    else:
        x = QX1 - i - 7; F.add("stairs", {"what": "a ramp down the quarry's terraces", "from": [x, QY1 - i - 34, top - 4.5 * k], "to": [x, QY1 - i - 34 - 14, top - 4.5 * (k + 1)], "width": 4, "height": 5})
# fire bowls the quarrymen left, round the rim and down the terraces
for k in range(6):
    i = 26 + k * 14
    z = top - 4.5 * k
    for (x, y) in ((QX0 + i, QY0 + i), (QX1 - i, QY1 - i), (QX0 + i, QY1 - i), (QX1 - i, QY0 + i)):
        if rng.random() < 0.7:
            F.d.setdefault("braziers", []).append([x, y, z, 1.0, 0.6, 0.3])
# more fire bowls along each terrace's edge, so the pit reads as rings of light stepping down
for k in range(-1, 4):
    i = 30 + (k + 1) * 14 - 2.2
    z = top - 4.5 * (k + 1)
    for t in range(0, 1000, 26):
        for x, y in ((QX0 + i + t, QY0 + i), (QX0 + i + t, QY1 - i), (QX0 + i, QY0 + i + t), (QX1 - i, QY0 + i + t)):
            if QX0 + i <= x <= QX1 - i and QY0 + i <= y <= QY1 - i and not any(abs(x - px) < 6 and abs(y - py) < 6 for px in range(QX0 + 24, QX1 - 10, 38) for py in range(QY0 + 22, QY1 - 10, 38)):
                F.d["braziers"].append([x, y, z, 1.0, 0.6, 0.3])
# the quarrymen's old camp fire at the bottom of the pit
for dx, dy in ((0, 0), (2.2, 0.8), (-1.6, 1.9), (0.4, -2.3)):
    F.d["braziers"].append([238 + dx, 36 + dy, top - 22.5, 1.0, 0.55, 0.25])
F.d["glows"].append([238, 36, top - 19, 1.0, 0.58, 0.28, 900, 80])
# half-cut blocks left on the terraces
for _ in range(60):
    k = rng.randint(0, 4); i = 30 + k * 14 + rng.uniform(2, 12)
    side = rng.randint(0, 3)
    if side == 0: x, y = rng.uniform(QX0 + i, QX1 - i), QY0 + i
    elif side == 1: x, y = rng.uniform(QX0 + i, QX1 - i), QY1 - i
    elif side == 2: x, y = QX0 + i, rng.uniform(QY0 + i, QY1 - i)
    else: x, y = QX1 - i, rng.uniform(QY0 + i, QY1 - i)
    z = top - 4.5 * (k + 1) if k < 4 else top - 22.5
    s = rng.uniform(1.2, 2.6)
    F.add("blocks", {"what": "a cut block of stone", "min": [x - s, y - s * 0.7, z - 0.1], "max": [x + s, y + s * 0.7, z + s * 1.2], "fill": True})
# the Blue Seam: crystal in the quarry's north face
for i in range(9):
    x = QX0 + 40 + i * 18
    F.d["crystals"].append({"at": [x, QY1 + 3, top + 6 + rng.uniform(-3, 8)], "count": 9, "size": 2.2, "color": [0.35, 0.75, 1.0]})
    F.d["glows"].append([x, QY1 - 2, top + 10, 0.3, 0.6, 1.0])
F.places.append(((QX0 + QX1) / 2, QY1 - 2, top, 10, "the Blue Seam, crystal glowing in the quarry's north face", "Quarry"))
# side galleries cut off the quarry's rim: carved, dead ends and one through to the Crossways
for (a, b) in [((QX0 - 6, 0, top), (QX0 - 46, 0, top)), ((QX1 + 6, 60, top), (QX1 + 30, 60, top)),
               ((260, QY0 - 6, top), (260, QY0 - 30, top)), ((QX1 + 6, -40, top), (QX1 + 22, -40, top))]:
    F.corridor(a, b, 3.2, 4.0, "a quarrymen's gallery")
F.d["torches"] += [[QX0 + 2, 0, top + 2.5], [QX1 - 2, 60, top + 2.5], [260, QY0 + 2, top + 2.5]]
F.tunnel(GUARD_EAST, (QX0 - 46, 0, top), radius=2.8, wander=3)

# ---------------- the Crossways (middle) ----------------
C = []
for x, y in scatter(rng, (-95, 175, 125, 320), 18, 30):
    z = -30.0 if rng.random() < 0.55 else -44.0
    F.cave(x, y, z, rng.uniform(4, 7), "a crossing in the Crossways", "Crossways", rough=0.18)
    C.append((x, y, z))
link_nodes(C, maze(rng, C, extra=0.45, max_len=75), "tunnel", 2.6, "Crossways", wander=4)
# the Ring of Pillars: a round carved chamber
rp = (15, 245, -30.0)
F.cave(rp[0], rp[1], rp[2], 16, "the Ring of Pillars", "Crossways", rough=0.0, height=14)
for i in range(10):
    a = i / 10 * 6.283
    F.d["pillars"].append({"at": [rp[0] + math.cos(a) * 11, rp[1] + math.sin(a) * 11, rp[2]], "radius": 1.1, "height": 9})
F.d["glows"].append([rp[0], rp[1], rp[2] + 2, 0.9, 0.55, 0.25])
F.d.setdefault("braziers", []).append([rp[0], rp[1], rp[2], 1.0, 0.55, 0.25])
C.append(rp)
F.tunnel(LANDING_NORTH, min(C, key=lambda p: math.dist(p[:2], LANDING_NORTH[:2])), radius=2.8, wander=3)
F.tunnel(rp, min([c for c in C if c != rp], key=lambda p: math.dist(p[:2], rp[:2])), radius=2.6)
# the Crossways to the Warrens, and to the quarry's north gallery
F.tunnel(min(C, key=lambda p: p[0]), max(W, key=lambda p: p[0] + p[1] * 0.3), radius=2.6, wander=6)
F.tunnel(max(C, key=lambda p: p[0]), (QX0 + 20, QY1 + 10, top), radius=2.6, wander=6)
F.burrow(HOLLOW_EAST, (QX0 + 30, QY1 - 14, top - 4.5), radius=2.4, wander=4)

# ---------------- the Drowned Catacombs (north-west) ----------------
GX0, GY0, S, NX, NY = -370, 350, 24, 10, 11
cz = -30.0
cells = [(i, j) for i in range(NX) for j in range(NY)]
links = maze(rng, [(GX0 + i * S, GY0 + j * S, 0) for i, j in cells], extra=0.2, max_len=S * 1.05)
for a, b in links:
    (i, j), (k, l) = cells[a], cells[b]
    low = (i + j) % 5 == 0 or (j > 6 and i < 4)
    z = cz - (1.5 if low else 0)
    F.corridor((GX0 + i * S, GY0 + j * S, z), (GX0 + k * S, GY0 + l * S, z), 3.0, 4.0, "a catacomb gallery")
    if low:
        F.d["pools"].append({"what": "black water in a flooded gallery", "center": [GX0 + (i + k) * S / 2, GY0 + (j + l) * S / 2, z + 0.8], "size": [abs(k - i) * S + 3, abs(l - j) * S + 3]})
for (i, j) in cells:
    F.places.append((GX0 + i * S, GY0 + j * S, cz, 2, "a catacomb crossing", "Catacombs"))
# the Drowned Chapel in the middle
ch = (GX0 + 5 * S, GY0 + 5 * S, cz - 1.5)
F.hall(ch[0], ch[1], ch[2], 22, 30, 10, "the Drowned Chapel", "Catacombs")
F.d["pools"].append({"what": "the chapel's flood", "center": [ch[0], ch[1], ch[2] + 0.7], "size": [22, 30]})
for dx in (-6, 6):
    for dy in (-10, 0, 10):
        F.d["pillars"].append({"at": [ch[0] + dx, ch[1] + dy, ch[2]], "radius": 0.9, "height": 10})
F.d.setdefault("braziers", []).extend([[ch[0], ch[1] + 13, ch[2] + 0.6, 0.45, 0.75, 1.0], [ch[0], ch[1] - 13, ch[2] + 0.6, 0.45, 0.75, 1.0]])
F.d.setdefault("coffins", []).extend([[ch[0] + rng.uniform(-8, 8), ch[1] + rng.uniform(-12, 12), ch[2], rng.randint(0, 1)] for _ in range(5)])
# into the catacombs from the Warrens and the Crossways
F.burrow(max(W, key=lambda p: p[1]), (GX0 + 2 * S, GY0, cz), radius=2.6, wander=5)
F.tunnel(min(C, key=lambda p: p[0] - p[1]), (GX0 + (NX - 1) * S, GY0 + 2 * S, cz), radius=2.6, wander=5)

# ---------------- the Crystal Vault (north) ----------------
cv = (30, 470, -42.0)
F.cave(cv[0], cv[1], cv[2], 52, "the Crystal Vault, a great cavern roofed with glowing crystal", "Vault", rough=0.22, height=34)
F.add("blocks", {"what": "the Crystal Vault's lake", "min": [cv[0] - 22, cv[1] - 18, cv[2] - 3], "max": [cv[0] + 22, cv[1] + 18, cv[2] + 0.5], "rough": 2.0})
F.d["pools"].append({"what": "the Crystal Vault's lake", "center": [cv[0], cv[1], cv[2] - 0.6], "size": [44, 36]})
for _ in range(26):
    a = rng.uniform(0, 6.283); r = rng.uniform(5, 38)
    F.d["crystals"].append({"at": [cv[0] + math.cos(a) * r, cv[1] + math.sin(a) * r, cv[2] + 28 + rng.uniform(-4, 3)], "count": 8, "size": rng.uniform(1.6, 3.2), "color": [0.6, 0.55, 1.0], "down": True})
for _ in range(10):
    a = rng.uniform(0, 6.283); r = rng.uniform(26, 44)
    F.d["crystals"].append({"at": [cv[0] + math.cos(a) * r, cv[1] + math.sin(a) * r, cv[2]], "count": 6, "size": rng.uniform(1.2, 2.4), "color": [0.6, 0.55, 1.0]})
for _ in range(6):
    a = rng.uniform(0, 6.283)
    F.d["glows"].append([cv[0] + math.cos(a) * 20, cv[1] + math.sin(a) * 20, cv[2] + 30, 0.55, 0.5, 1.0])
for _ in range(8):
    a = rng.uniform(0, 6.283); r = rng.uniform(26, 44)
    F.d["spires"].append({"at": [cv[0] + math.cos(a) * r, cv[1] + math.sin(a) * r, cv[2]], "height": rng.uniform(5, 12), "radius": rng.uniform(1.2, 2.2)})
F.tunnel(max(C, key=lambda p: p[1]), (cv[0] - 10, cv[1] - 50, cv[2]), radius=2.8, wander=5)
F.tunnel((GX0 + (NX - 1) * S, GY0 + 7 * S, cz), (cv[0] - 50, cv[1] + 4, cv[2]), radius=2.6, wander=6)

# ---------------- the Buried Shrine (north-east) ----------------
sx, sy, sz = 285, 470, -28.0
F.hall(sx, sy, sz, 30, 100, 22, "the Buried Shrine's nave", "Shrine")
for dy in range(-40, 41, 12):
    for dx in (-9, 9):
        F.d["pillars"].append({"at": [sx + dx, sy + dy, sz + 1], "radius": 1.4, "height": 0})
for dy in (-30, 0, 30):
    for side in (-1, 1):
        cx = sx + side * 27
        F.hall(cx, sy + dy, sz, 20, 14, 10, "a chapel off the shrine's nave", "Shrine")
        F.d["torches"].append([cx + side * 8, sy + dy, sz + 2.5])
F.add("blocks", {"what": "the altar dais", "min": [sx - 10, sy + 38, sz], "max": [sx + 10, sy + 50, sz + 1.5], "fill": True})
F.d.setdefault("braziers", []).extend([[sx - 6, sy + 44, sz + 1.5, 1.0, 0.55, 0.25], [sx + 6, sy + 44, sz + 1.5, 1.0, 0.55, 0.25],
                                       [sx - 6, sy - 46, sz, 1.0, 0.55, 0.25], [sx + 6, sy - 46, sz, 1.0, 0.55, 0.25]])
F.d["arches"].append({"what": "the shrine's great door", "at": [sx, sy - 50, sz], "facing": [0, -1], "width": 8, "height": 12})
# the Great Stair behind the altar: the way down to floor 2
F.add("stairs", {"what": "the Great Stair down, the way to floor 2", "from": [sx, sy + 50, sz], "to": [sx, sy + 110, sz - 30], "width": 7, "height": 7})
F.cave(sx, sy + 118, sz - 30, 9, "the landing at the Great Stair's foot: the way to floor 2", "Shrine", rough=0.1)
F.d["arches"].append({"what": "the head of the Great Stair", "at": [sx, sy + 50, sz + 1.5], "facing": [0, 1], "width": 7, "height": 9})
# into the shrine: from the Crystal Vault and from the quarry; the back way home with its rolling stone door
F.tunnel((cv[0] + 50, cv[1], cv[2]), (sx - 37, sy, sz), radius=2.8, wander=5)
F.corridor((sx, sy - 50, sz), (sx, QY1 + 40, sz), 4.0, 5.0, "the shrine's processional way, south to the quarry")
F.tunnel((sx, QY1 + 40, sz), (sx - 40, QY1 + 6, top), radius=2.8)
back = [(sx - 37, sy - 30, sz), (150, 380, -30.0), (60, 330, -34.0), (LANDING_NORTH[0] + 6, LANDING_NORTH[1] + 4, LANDING_NORTH[2])]
for a, b in zip(back, back[1:]):
    F.tunnel(a, b, radius=2.6, carved=True)
F.d.setdefault("door_stones", []).append({"at": [LANDING_NORTH[0] + 10, LANDING_NORTH[1] + 8, LANDING_NORTH[2] + 1.5], "facing": [0.7, 0.7], "radius": 3.0})
F.places.append((LANDING_NORTH[0] + 10, LANDING_NORTH[1] + 8, LANDING_NORTH[2], 3, "the rolling stone door: the shrine's back way home (opens from the shrine side)", "Threshold"))

# ================= the outer floor (a mile across): drawn from a second stream, so the middle stays as it was ======
import random  # noqa: E402
r2 = random.Random(1011)
FIRE = [1.0, 0.58, 0.28]

# ---------------- the Old Mine (far west): tunnels on two levels, shafts between them ----------------
MX0, MY0, MS = -880, -120, 34
M1 = carved_grid(F, r2, MX0, MY0, 13, 21, MS, -40.0, "a mine tunnel", "Old Mine", width=3.0, height=3.6, room=0.12,
                 skip=lambda x, y: math.dist((x, y), (-660, 220)) < 30)
M2 = carved_grid(F, r2, MX0 + MS / 2, MY0 + MS / 2, 12, 20, MS, -58.0, "a lower mine tunnel", "Old Mine", width=3.0, height=3.6,
                 room=0.12, skip=lambda x, y: math.dist((x, y), (-660, 220)) < 30)
for k, p in enumerate(r2.sample(M1, 12)):   # ladder shafts between the levels
    q = nearest(M2, p)
    F.add("blocks", {"what": "a mine shaft between the levels", "min": [q[0] - 2, q[1] - 2, -58.0], "max": [q[0] + 2, q[1] + 2, -40.0 + 3.6]})
    F.corridor(p, (q[0], q[1], -40.0), 3.0, 3.6, "a mine tunnel to a shaft")
    F.d["ladders"].append({"top": [q[0] - 1.6, q[1], -40.0], "depth": 18, "toward": [1, 0]})
MT = []   # torches the miners left, at about half the crossings
for p in M1 + M2:
    if r2.random() < 0.45:
        F.d["torches"].append([p[0] + 1.4, p[1] + 1.4, p[2] + 2.4])
        MT.append(p)
for p in r2.sample(M1, 10) + r2.sample(M2, 10):
    F.d["remains"].append([p[0] + r2.uniform(-1, 1), p[1] + r2.uniform(-1, 1), p[2]])
# the Headframe Shaft: a great square shaft through both levels, timber landings and ladders down it
hs = (-660, 220)
F.add("blocks", {"what": "the Headframe Shaft", "min": [hs[0] - 12, hs[1] - 12, -95], "max": [hs[0] + 12, hs[1] + 12, -6], "rough": 0.6})
for z in (-40.0, -58.0, -76.0):
    F.add("blocks", {"what": "a landing in the Headframe Shaft", "min": [hs[0] - 12, hs[1] - 12, z - 1.2], "max": [hs[0] + 12, hs[1] - 5, z], "fill": True})
    F.d["ladders"].append({"top": [hs[0] + 6, hs[1] - 5.6, z], "depth": 18, "toward": [0, -1]})
    F.d["braziers"].append([hs[0] - 9, hs[1] - 8, z, *FIRE]); F.d["braziers"].append([hs[0] + 9, hs[1] - 8, z, *FIRE])
for z in (-40.0, -58.0):
    q = nearest(M1 if z == -40.0 else M2, (hs[0], hs[1] - 40))
    F.corridor((hs[0], hs[1] - 12, z), (hs[0], q[1], z), 3.4, 3.8, "a mine tunnel to the Headframe Shaft")
    F.corridor((hs[0], q[1], z), (q[0], q[1], z), 3.4, 3.8, "a mine tunnel to the Headframe Shaft")
F.d["glows"].append([hs[0], hs[1], -8, 0.55, 0.65, 0.8, 600, 110])   # grey light from far up the shaft
F.d["mist"].append({"what": "dust in the Headframe Shaft", "center": [hs[0], hs[1], -50], "half": [11, 11, 42], "density": 0.012, "color": [0.7, 0.72, 0.8]})
F.places.append((hs[0], hs[1], -40.0, 12, "the Headframe Shaft", "Old Mine"))
F.places.append((MX0 + 6 * MS, MY0 + 10 * MS, -40.0, 200, "the Old Mine", "Old Mine"))
connect(F, max(W, key=lambda p: -p[0] + p[1] * 0.3), nearest(M1, (-430, 80)), carved=False)

# ---------------- the Stone Forest (far north-west): a vast cavern grown thick with rock columns ----------------
SFB = (-880, 640, -140, 1340)
sfz = -46.0
cav = []
for x, y in scatter(r2, SFB, 16, 150):
    w, l, h = r2.uniform(130, 220), r2.uniform(110, 200), r2.uniform(28, 44)
    h = min(h, 33.0)                       # no taller: the ground is only 150 ft above, and the roof must hold
    rr = (w + l) / 4 * 0.8
    F.cave(x, y, sfz, rr, "the Stone Forest", "Stone Forest", rough=0.25, height=h)
    cav.append((x, y, sfz, h, rr))
for x, y, z, h, rr in cav:
    for px, py in scatter(r2, (x - rr * 0.7, y - rr * 0.7, x + rr * 0.7, y + rr * 0.7), 26, 9):
        tall = r2.random() < 0.3
        F.d["spires"].append({"at": [px, py, sfz], "height": r2.uniform(14, h + 4) if tall else r2.uniform(3, 9), "radius": r2.uniform(1.5, 3.4) if tall else r2.uniform(0.6, 1.4)})
        if tall or r2.random() < 0.4:
            F.d["spires"].append({"at": [px + r2.uniform(-1, 1), py + r2.uniform(-1, 1), sfz + h - 1], "height": r2.uniform(6, h * 0.6), "radius": r2.uniform(1.0, 2.6), "down": True})
    for _ in range(4):   # pale moss glowing on the stone
        F.d["crystals"].append({"at": [x + r2.uniform(-rr, rr) * 0.6, y + r2.uniform(-rr, rr) * 0.6, sfz], "count": 5, "size": 1.1, "color": [0.4, 0.8, 0.5]})
    F.d["glows"].append([x, y, sfz + h + 1, 0.5, 0.8, 0.6, 900, 150])
for i, j in maze(r2, [c[:3] for c in cav], extra=0.35, max_len=260):   # the Stone Forest's caverns run into each other
    F.burrow(cav[i][:3], cav[j][:3], radius=4.5, rough=0.3, wander=10)
gcol = max(cav, key=lambda c: c[3] + c[4] * 0.2)
F.d["spires"].append({"what": "the Great Column", "at": [gcol[0], gcol[1], sfz], "height": gcol[3] * 0.62, "radius": 11})
F.d["spires"].append({"what": "the Great Column", "at": [gcol[0], gcol[1], sfz + gcol[3] + 2], "height": gcol[3] * 0.5, "radius": 10, "down": True})
for a in range(0, 360, 30):
    F.d["braziers"].append([gcol[0] + math.cos(math.radians(a)) * 16, gcol[1] + math.sin(math.radians(a)) * 16, sfz, *FIRE])
F.places.append((gcol[0], gcol[1], sfz, 12, "the Great Column", "Stone Forest"))
F.places.append(((SFB[0] + SFB[2]) / 2, (SFB[1] + SFB[3]) / 2, sfz, 300, "the Stone Forest", "Stone Forest"))
connect(F, (GX0 + 2 * S, GY0 + (NY - 1) * S, cz), nearest(cav, (-300, 700))[:3], carved=False, radius=3.2)
connect(F, nearest(M1, (-700, 560)), nearest(cav, (-700, 700))[:3], carved=True)

# ---------------- the Delvers' Camp (far north-east): the last camp of an expedition that went down before ----------------
cpx, cpy, cpz = 250, 1050, -36.0
F.cave(cpx, cpy, cpz, 70, "the Delvers' Camp, a great cavern", "Delvers' Camp", rough=0.2, height=28)
F.d["braziers"] += [[cpx + dx, cpy + dy, cpz, 1.0, 0.55, 0.25] for dx, dy in ((0, 0), (2, 1), (-1.6, 1.6), (0.6, -2))]
F.d["glows"].append([cpx, cpy, cpz + 4, 1.0, 0.6, 0.3, 1200, 90])
for k in range(12):   # a fire at every shelter and lamps at the Ring of Names
    a = (k + 0.5) * 2 * math.pi / 12
    F.d["braziers"].append([cpx + math.cos(a) * 30, cpy + math.sin(a) * 30, cpz, 1.0, 0.55, 0.25])
    F.d["braziers"].append([cpx + math.cos(a) * 44, cpy + math.sin(a) * 44, cpz, 1.0, 0.55, 0.25])
AW = [[0.55, 0.42, 0.3], [0.4, 0.45, 0.3], [0.5, 0.3, 0.25]]
for k in range(10):   # the delvers' shelters, round the fire
    a = k * 2 * math.pi / 10
    F.d["stalls"] = F.d.get("stalls", [])
    F.d["stalls"].append({"at": [cpx + math.cos(a) * 24, cpy + math.sin(a) * 24, cpz + 1], "facing": [-math.cos(a), -math.sin(a)], "width": 3.0, "color": AW[k % 3]})
    F.d["rocks"].append([cpx + math.cos(a + 0.3) * 18, cpy + math.sin(a + 0.3) * 18, cpz, 0.9])
for k in range(6):
    a = r2.uniform(0, 6.283)
    F.d["remains"].append([cpx + math.cos(a) * r2.uniform(28, 50), cpy + math.sin(a) * r2.uniform(28, 50), cpz])
for k in range(12):   # the Ring of Names: columns where the delvers carved the names of their dead
    a = k * 2 * math.pi / 12
    F.d["pillars"].append({"at": [cpx + math.cos(a) * 48, cpy + math.sin(a) * 48, cpz + 1], "radius": 1.5, "height": 9})
F.places.append((cpx, cpy, cpz, 30, "the Delvers' Camp", "Delvers' Camp"))
F.places.append((cpx, cpy + 48, cpz, 6, "the Ring of Names", "Delvers' Camp"))
# the Long Gallery: a straight carved hall a quarter mile long, arches all the way, north from the Crystal Vault
lg0, lg1 = (cv[0] + 30, cv[1] + 40), (cpx - 60, cpy - 40)
F.tunnel((cv[0] + 30, cv[1] + 40, cv[2]), (cv[0] + 30, 640, -36.0), radius=3.0, carved=True, wander=4)
F.corridor((cv[0] + 30, 640, -36.0), (cv[0] + 30, 980, -36.0), 8.0, 9.0, "the Long Gallery")
for y in range(650, 980, 22):
    F.d["arches"].append({"what": "an arch of the Long Gallery", "at": [cv[0] + 30, y, -36.0], "facing": [0, 1], "width": 7.4, "height": 8.4})
    if (y // 22) % 2 == 0:
        F.d["torches"].append([cv[0] + 30 - 3.6, y + 11, -33.4]); F.d["torches"].append([cv[0] + 30 + 3.6, y + 11, -33.4])
F.corridor((cv[0] + 30, 980, -36.0), (cpx - 60, 980, -36.0), 5.0, 6.0, "the end of the Long Gallery")
F.places.append((cv[0] + 30, 810, -36.0, 8, "the Long Gallery", "Delvers' Camp"))
# the camp's outskirts: caves where the delvers dug for water and ore
DC = cave_maze(F, r2, (-80, 760, 640, 1340), -36.0, 20, 60, 7, 13, "a cave by the delvers' camp", "Delvers' Camp", zvar=3)
connect(F, (cpx, cpy, cpz), nearest(DC, (cpx + 80, cpy)), carved=False)
connect(F, (cpx, cpy, cpz), nearest(DC, (cpx - 80, cpy + 40)), carved=False)
connect(F, nearest(DC, (-140, 900)), nearest(cav, (-140, 900))[:3], carved=False)
connect(F, (sx + 10, sy + 60, sz), nearest(DC, (sx + 40, sy + 300)), carved=True)

# ---------------- the Wells (far east): a cavern floor pocked with round shafts ----------------
WB = (430, -140, 690, 640)
WS = []
for x, y in scatter(r2, WB, 9, 90):
    w, l, h = r2.uniform(80, 130), r2.uniform(80, 130), r2.uniform(18, 30)
    F.cave(x, y, top, (w + l) / 4 * 0.85, "the cavern of the Wells", "Wells", rough=0.25, height=h)
    WS.append((x, y, top))
    F.d["glows"].append([x, y, top + h + 1, 0.6, 0.7, 0.9, 700, 120])   # grey light from cracks in the roof
wells = []
for x, y in scatter(r2, (WB[0] + 20, WB[1] + 20, WB[2] - 20, WB[3] - 20), 60, 22):
    if not any(math.dist((x, y), c[:2]) < 36 for c in WS):
        continue
    r = r2.uniform(3, 8)
    F.add("blocks", {"what": "a well, a round shaft in the floor", "min": [x - r, y - r, top - 40], "max": [x + r, y + r, top + 0.5], "rough": 1.0})
    wells.append((x, y, r))
bw = max(WS, key=lambda c: c[1])
F.add("blocks", {"what": "the Bottomless Well", "min": [bw[0] - 16, bw[1] - 16, top - 160], "max": [bw[0] + 16, bw[1] + 16, top + 0.5], "rough": 1.6})
F.d["glows"].append([bw[0], bw[1], top - 150, 0.5, 0.6, 0.9, 500, 60])   # something pale, far down
F.d["mist"].append({"what": "cold air rising from the Bottomless Well", "center": [bw[0], bw[1], top - 30], "half": [14, 14, 34], "density": 0.02, "color": [0.6, 0.68, 0.85]})
for a in range(0, 360, 45):
    F.d["braziers"].append([bw[0] + math.cos(math.radians(a)) * 21, bw[1] + math.sin(math.radians(a)) * 21, top, *FIRE])
for x, y, r in wells[::3]:
    F.d["braziers"].append([x + r + 2, y, top, *FIRE])
for i, j in maze(r2, WS, extra=0.3, max_len=200):
    F.burrow(WS[i], WS[j], radius=3.2, wander=6)
F.places.append((bw[0], bw[1], top, 16, "the Bottomless Well", "Wells"))
F.places.append(((WB[0] + WB[2]) / 2, (WB[1] + WB[3]) / 2, top, 150, "the Wells", "Wells"))
connect(F, (QX1 + 30, 60, top), nearest(WS, (QX1 + 80, 60)), carved=True)
connect(F, nearest(WS, (600, 640)), nearest(DC, (600, 760)), carved=False)

# ---------------- the Swallowed Village (south): a surface village the ground swallowed, under its own sinkhole ----------
# its houses half sunk in earth, roots of the forest above hanging through the roof, daylight falling where the
# Sunken Belltower broke up through the ground; round it the Root Tunnels, a tangle of burrows full of roots
VZ = -34.0
F.d.setdefault("roots", [])
WARM = [1.0, 0.6, 0.3]
SV = (-260, -470)
F.cave(SV[0], SV[1], VZ, 150, "the cavern of the Swallowed Village", "Swallowed Village", rough=0.3, height=26)
for i in range(-4, 5):
    for j in range(-4, 5):
        x, y = SV[0] + i * 30 + r2.uniform(-6, 6), SV[1] + j * 30 + r2.uniform(-6, 6)
        if math.dist((x, y), SV) > 125 or math.dist((x, y), SV) < 22 or r2.random() < 0.35:
            continue
        w, l, h, sink = r2.uniform(9, 14), r2.uniform(8, 12), r2.uniform(6, 8), r2.uniform(1.0, 3.5)   # sunk into the earth
        F.add("blocks", {"what": "a swallowed house", "min": [x - w / 2, y - l / 2, VZ - sink], "max": [x + w / 2, y + l / 2, VZ - sink + h], "fill": True})
        F.add("blocks", {"what": "inside a swallowed house", "min": [x - w / 2 + 1, y - l / 2 + 1, VZ], "max": [x + w / 2 - 1, y + l / 2 - 1, VZ - sink + h - 1]})
        F.add("blocks", {"what": "a swallowed house's doorway", "min": [x - 1.3, y - l / 2 - 0.5, VZ], "max": [x + 1.3, y - l / 2 + 1.5, VZ + 2.6]})
        F.d["rocks"].append([x + r2.uniform(-w, w) * 0.6, y + r2.uniform(-l, l) * 0.6, VZ - 1.5, r2.uniform(2.5, 4.5), 0.1])   # earth heaped against it
        if r2.random() < 0.3:
            F.d["braziers"].append([x, y - l / 2 - 3, VZ, *WARM])   # a delvers' fire in the old street
for _ in range(12):   # roots of the forest above, hanging through the cavern's roof
    a, d = r2.uniform(0, 2 * math.pi), r2.uniform(20, 130)
    F.d["roots"].append([SV[0] + math.cos(a) * d, SV[1] + math.sin(a) * d, VZ + 20, 5, 8, 0.55, 0.45, 0.3, 14])
# the Sunken Belltower: its top broke up through the ground, and daylight falls in round it
bt = (SV[0] + 8, SV[1] + 8)
F.add("blocks", {"what": "the Sunken Belltower", "min": [bt[0] - 5, bt[1] - 5, VZ - 2], "max": [bt[0] + 5, bt[1] + 5, -1.0], "fill": True})
F.add("blocks", {"what": "inside the Sunken Belltower", "min": [bt[0] - 3.8, bt[1] - 3.8, VZ], "max": [bt[0] + 3.8, bt[1] + 3.8, -3.0]})
F.add("blocks", {"what": "the Sunken Belltower's door", "min": [bt[0] - 1.4, bt[1] - 5.5, VZ], "max": [bt[0] + 1.4, bt[1] - 3.5, VZ + 3.2]})
for k in range(4):   # windows up the tower
    F.add("blocks", {"what": "a belltower window", "min": [bt[0] - 1.0, bt[1] - 5.5, VZ + 8 + k * 6], "max": [bt[0] + 1.0, bt[1] + 5.5, VZ + 10 + k * 6]})
F.add("blocks", {"what": "the hole the Sunken Belltower broke in the ground", "min": [bt[0] - 11, bt[1] - 9, VZ + 18], "max": [bt[0] + 11, bt[1] + 9, -0.5], "rough": 1.2})
F.d["glows"].append([bt[0], bt[1], VZ + 22, 0.95, 0.92, 0.8, 2600, 160])
F.d["mist"].append({"what": "daylight falling round the Sunken Belltower", "center": [bt[0], bt[1], VZ + 12], "half": [11, 9, 13], "density": 0.035, "color": [0.95, 0.92, 0.8]})
F.places.append((bt[0], bt[1], VZ, 10, "the Sunken Belltower", "Swallowed Village"))
F.places.append((SV[0], SV[1], VZ, 150, "the Swallowed Village", "Swallowed Village"))
# the Root Tunnels (south-east): burrows where the forest's roots came down after the water
RT = cave_maze(F, r2, (-60, -760, 520, -260), VZ - 4, 20, 64, 5, 9, "a root cave", "Root Tunnels", zvar=3, tunnel=2.4, height=1.1)
RG = []   # the caves where the roots glow
for x, y, z, r in RT:
    F.d["roots"].append([x, y, z + r * 1.1, r * 0.6, r2.randint(4, 9), 0.55, 0.45, 0.3, r])
    if r2.random() < 0.25:
        F.d["roots"].append([x, y, z + r * 1.1, r * 0.4, 3, 0.4, 0.9, 0.5, r * 0.8])   # a few that glow, a faint green
        RG.append((x, y, z, r))
    elif r2.random() < 0.3:
        F.d["braziers"].append([x, y, z, *WARM])
F.places.append((230, -510, VZ, 250, "the Root Tunnels", "Root Tunnels"))
connect(F, nearest(RT, (-80, -470)), (SV[0] + 140, SV[1], VZ), carved=False, radius=3.0)
connect(F, (SV[0], SV[1] + 140, VZ), nearest(W, (SV[0], -120)), carved=False, radius=3.0)
connect(F, nearest(RT, (300, -260)), (QX0 + 10, QY0 + 10, top), carved=False, radius=3.0)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "warrens": {"eye": [W[3][0] + 3, W[3][1] + 3, W[3][2] + 2], "look": [W[3][0] - 10, W[3][1] - 8, W[3][2] + 1], "carry": "torch"},
    "wind-hole": {"eye": [wh[0] + 9, wh[1] - 6, wh[2] + 2], "look": [wh[0], wh[1], wh[2] + 12]},
    "quarry": {"eye": [QX0 + 22, 20, top + 1.7], "look": [250, 45, top - 9]},
    "blue-seam": {"eye": [(QX0 + QX1) / 2, QY1 - 70, top - 18], "look": [(QX0 + QX1) / 2, QY1, top + 6]},
    "pillars": {"eye": [rp[0] - 5, rp[1] - 6, rp[2] + 2], "look": [rp[0] + 5, rp[1] + 5, rp[2] + 3]},
    "catacombs": {"eye": [GX0 + 2 * S, GY0 + 2 * S, cz + 2], "look": [GX0 + 2 * S, GY0 + 6 * S, cz + 2], "carry": "torch"},
    "chapel": {"eye": [ch[0], ch[1] - 13, ch[2] + 2], "look": [ch[0], ch[1] + 15, ch[2] + 3]},
    "vault": {"eye": [cv[0] - 30, cv[1] - 18, cv[2] + 2], "look": [cv[0] + 15, cv[1] + 12, cv[2] + 12]},
    "shrine": {"eye": [sx, sy - 44, sz + 2], "look": [sx, sy + 40, sz + 4]},
    "great-stair": {"eye": [sx, sy + 46, sz + 3.5], "look": [sx, sy + 100, sz - 25]},
})
mt = nearest([p for p in MT if p[2] == -40.0 and (p[0], p[1] + MS, p[2]) in MT], (-700, 40))
F.d["views"].update({
    "mine": {"eye": [mt[0], mt[1] - 2, -40.0 + 1.7], "look": [mt[0], mt[1] + 30, -40.0 + 1.6]},
    "headframe": {"eye": [hs[0] - 3, hs[1] - 6.5, -40.0 + 1.7], "look": [hs[0] + 3, hs[1] + 12, -50]},
    "stone-forest": {"eye": [gcol[0] - 32, gcol[1] - 16, sfz + 1.7], "look": [gcol[0], gcol[1], sfz + 12]},
    "camp": {"eye": [cpx - 38, cpy - 18, cpz + 1.7], "look": [cpx, cpy, cpz + 3]},
    "gallery": {"eye": [cv[0] + 30, 655, -36.0 + 1.7], "look": [cv[0] + 30, 800, -36.0 + 3]},
    "wells": {"eye": [bw[0] - 26, bw[1] - 10, top + 1.7], "look": [bw[0], bw[1], top - 6]},
    "village": {"eye": [SV[0] + 15, SV[1] - 72, VZ + 1.7], "look": [bt[0], bt[1], VZ + 12], "float": True},
    "root-tunnels": {"eye": [RG[0][0] + RG[0][3] * 0.7, RG[0][1], RG[0][2] + 1.7], "look": [RG[0][0] - RG[0][3], RG[0][1], RG[0][2] + 2.5]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-1.json"

# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"elementals": ["Earth"], "oddities": ["Gaze"], "plants": ["Thorn", "Wood"]}
G.facing_in = 90
START = (0, -98, -8.0)
G.exit(sx, sy + 116, sz - 30, "the Great Stair's foot, the way to floor 2", "floor 2, the Ossuary", facing=90)
G.d["open_sky"] += [[0, -112, 24], [bt[0], bt[1], 30], [wh[0], wh[1], 14], [sk[0], sk[1], 16], [hs[0], hs[1], 20]]
G.d["unreached"] += [{"box": [ld[0] - 6, ld[1] - 6, ld[0] + 6, ld[1] + 6], "below": ld[2] - 3, "why": "the Long Drop: a deadly shaft to floor 2"},
                     {"box": [WB[0] - 60, WB[1] - 60, WB[2] + 60, WB[3] + 60], "below": top - 3, "why": "the Wells: deadly shafts"},
                     {"box": [20, 66, 100, 84], "below": -53, "why": "the Hollow's fire chasm"}]
# the quarry's ramps were cut in open air and never stood: built up now, terrace to terrace, against alternate walls
F.d["stairs"] = [s for s in F.d["stairs"] if s.get("what") != "a ramp down the quarry's terraces"]
for k in range(5):
    i = 30 + k * 14; hi, lo = top - 4.5 * k, top - 4.5 * (k + 1)
    if k % 2 == 0: G.steps((QX0 + i + 2, QY0 + i + 20, hi), (QX0 + i + 2, QY0 + i + 30, lo), 4, lo, "a stair down the quarry's terraces")
    else: G.steps((QX1 - i - 2, QY1 - i - 20, hi), (QX1 - i - 2, QY1 - i - 30, lo), 4, lo, "a stair down the quarry's terraces")
G.dig(sx - 3.6, sy + 47, sz + 0.75, sx + 3.6, sy + 51, sz + 8, "a step down behind the altar to the Great Stair")
# the mine, the catacombs and the Stone Forest bent out of their straight grids and rounds
go = G.bend([(-900, -140, -460, 580, 14, 170), (GX0 - 10, GY0 - 10, GX0 + 9 * S + 10, GY0 + 10 * S + 10, 8, 120), (-960, 600, -90, 1410, 24, 270)],
            hold=[(hs[0], hs[1], 18), (ch[0], ch[1], 18), (gcol[0], gcol[1], 45)])

# ---- the Sundered Deep (south-west): a cavern split end to end. From the mine's side you see a camp fire burning on the
# far lip, and the bridge to it broken; the way over is a rope bridge lower down, off a stair nobody marks.
G.district("the Sundered Deep", "a long cavern of grey stone split by a black chasm, a broken bridge reaching out over it", "dark; one fire, far off",
           "the Broken Bridge", (-660, -480, -44, 30, "the Sundered Deep"), ("beasts", "spirits"))
SD = -44.0
G.cavern(SD, [(-812, -480, 58, 27), (-742, -436, 60, 31), (-588, -452, 62, 31), (-520, -506, 50, 26)], "the Sundered Deep", rough=0.16)
G.chasm(-684, -570, -640, -326, SD, 74, "the Sundering", glow=[0.3, 0.45, 0.8], roof=11, mist=[0.45, 0.55, 0.75])
G.stone_bridge((-694, -452), (-671, -452), SD, 6, "the Broken Bridge, west half")
G.stone_bridge((-653, -452), (-630, -452), SD, 6, "the Broken Bridge, east half")
G.ground(-812, -480, 58, SD, 3, 10, 9, 9); G.ground(-742, -436, 60, SD, 4, 8, 6, 11); G.ground(-588, -452, 62, SD, 5, 9, 6, 10); G.ground(-520, -506, 50, SD, 6, 8, 6, 8)
G.way([(-742, -396, SD), (-752, -362, -52), (-732, -336, -61), (-706, -334, -62), (-688, -338, -62)], "the unmarked stair down to the rope bridge", cut=True, width=2.6)
G.rope_bridge((-685, -338, -62), (-639, -338, -62), 2.0, "the low rope bridge over the Sundering")
G.way([(-636, -338, -62), (-612, -334, -60), (-590, -356, -50), (-588, -398, SD)], "the stair up to the far lip", cut=True, width=2.6)
G.way([go(nearest(M1, (-710, -120))), (-738, -200, -41), (-790, -300, -43), (-806, -400, SD), (-808, -440, SD)], "the miners' way to the Sundered Deep", r=2.3)
G.way([(-486, -508, SD), (-450, -490, -42), (-404, -474, VZ), (-380, -470, VZ)], "the way from the far lip to the Swallowed Village", r=2.4)
G.camp(-560, -478, SD, "the Far Lip camp: the fire seen from across the Sundering")
G.vista((-690, -462, SD + 1.7), (-560, -478, SD + 1), "the camp fire on the far lip, a mile's walk away")
G.lair(-812, -480, SD, 40, "beasts", "Howler", "a pack of shadow wolves denned among the fallen stone")
G.nook([(-770, -520, SD), (-762, -556, -45), (-732, -590, -46), (-742, -622, -47)], "the bridge-builders' last tool chest, their drawings of the bridge still in it")

# ---- the Hall of First Names (south-east): the largest carved hall of the floor, where everyone who came down first signed
G.district("the Hall of First Names", "a carved hall 500 ft long under a stepped vault, names cut in every column", "dim; fire bowls down its aisles",
           "the Hall of First Names", None, ("constructs", "undead"))
HN = (640, -500, -44.0)
G.vaulted(HN[0], HN[1], HN[2], 48, 156, 28, "the Hall of First Names", bay=12, label=True)
z_ = G.dais(HN[0], HN[1] - 62, HN[2], 26, 18, 4, "the dais of the Hall of First Names")
G.put("coffins", [HN[0], HN[1] - 62, z_, 0]); G.put("braziers", [HN[0] - 9, HN[1] - 62, z_ - 0.4, *BLUE]); G.put("braziers", [HN[0] + 9, HN[1] - 62, z_ - 0.4, *BLUE])
q = nearest(RT, (520, -480))
G.way([(q[0], q[1], q[2]), ((q[0] + 612) / 2, (q[1] - 500) / 2 + 14, -41), (614, -500, HN[2]), (622, -500, HN[2])], "the way from the Root Tunnels to the Hall of First Names", r=2.4)
q = nearest(WS, (600, -140))
G.way([(HN[0], -424, HN[2]), (HN[0], -396, HN[2]), (HN[0] + 14, -330, -42), (q[0] + 20, q[1] - 70, -39), (q[0], q[1] - 20, q[2])], "the processional way north to the Wells", cut=True, width=4, hgt=5, lamps=FIRE, gap=40)
for e, what in ((-1, "a clerk's cell: a ledger of who went down, and who came back"), (1, "a burial cell with a good sword laid in it")):
    G.hall(HN[0] + e * 34, -548, HN[2], 9, 8, 5, "a side cell of the Hall of First Names")
    G.way([(HN[0] + e * 22, -548, HN[2]), (HN[0] + e * 33, -548, HN[2])], "a low door off the Hall of First Names", cut=True, width=2.2, hgt=2.8)
    G.reward(HN[0] + e * 36, -548, HN[2], what)
G.lair(HN[0], -470, HN[2], 30, "constructs", "Rusted Armor", "empty armor standing in two rows; not all of it is empty")

# ---- the Whispering Cut (north): a chasm beside the Long Gallery, seen through its windows
G.district("the Whispering Cut", "a narrow chasm beside the Long Gallery; whispers cross it that nobody spoke", "dark, a cold glow far down", "the Seven Windows", None, ("spirits",))
GX_ = cv[0] + 30
G.dig(88, 652, -36, 122, 846, -14, "the Whispering Cut", 1.5)
G.fill(86, 650, -39, 124, 848, -36, "the Whispering Cut: its floor")
G.place(105, 750, -36, 16, "the Whispering Cut", 20, label=True)
G.chasm(93, 645, 113, 853, -36, 62, "the Whispering Cut's deep", glow=[0.35, 0.7, 0.8], roof=16, rough=1.3, mist=[0.4, 0.65, 0.7])
for k in range(7):   # the Seven Windows, from the gallery to the chasm's edge
    y = 668 + k * 26
    G.way([(GX_ + 2, y, -36), (91, y, -36)], "one of the Seven Windows", cut=True, width=3.4 if k != 3 else 5, hgt=4.6)
G.rope_bridge((92.5, 746, -36), (114.5, 746, -36), 2.0, "the Whisperers' bridge")
G.way([(118, 838, -36), (134, 846, -36), (150, 880, -36), (nearest(DC, (154, 898))[0], nearest(DC, (154, 898))[1], nearest(DC, (154, 898))[2])], "the ledge way to the delvers' caves", r=2.1)
G.nook([(118, 662, -36), (136, 650, -38), (150, 668, -39)], "a whisper kept in a stoppered bottle", GREEN)
G.vista((GX_ + 2, 668, -34.3), (118, 838, -35), "a ledge with a way out, across the drop")

# ---- who lives where, what the dead ends hold, the ways home
G.dist = "Threshold"
G.district("the Buried Shrine", "a carved temple, its nave lit by fire bowls", "dim", "the altar and the Great Stair behind it", None, ("constructs",))
G.guardian(sx, sy + 20, sz, 24, "the Shrine Warden, a Cursed Armor that has kept this altar since before the town above had a name", "constructs", "the Buried Shrine's nave: the Great Stair is behind its altar")
G.district("the Warrens", "rough burrows and little caves", "dark", "the Wind Hole", (-250, 110, -30, 60, "the Warrens"), ("goblin-kin", "beasts"))
G.lair(*W[5], 6, "goblin-kin", "Goblin Chief", "a goblin den, its loot in heaps")
G.lair(*W[20], 6, "beasts", "Ratkin Thief", "a rat town in the walls")
G.district("the Old Mine", "mine tunnels on two levels, wound about each other", "mostly dark, a miner's torch here and there", "the Headframe Shaft", None, ("goblin-kin", "crawlers"))
p = go(nearest(M2, (-560, 60))); G.lair(*p, 8, "goblin-kin", "Kobold Chief", "kobolds still working a seam the miners left")
G.district("the Drowned Catacombs", "carved galleries, the low ones under black water", "dark", "the Drowned Chapel", None, ("undead", "ooze"))
G.lair(ch[0], ch[1] + 4, ch[2], 10, "undead", "Bone Caller", "the chapel's dead, who answer when the water moves", 6)
G.district("the Stone Forest", "caverns thick with stone columns, pale moss on them", "dim green", "the Great Column", None, ("crawlers", "beasts"))
G.lair(*go(cav[0][:3]), 30, "crawlers", "Cave Crawler", "webs from column to column")
G.district("the Old Quarry", "a mined hall and a stepped pit", "firelit rings", "the Skylight", ((QX0 + QX1) / 2, (QY0 + QY1) / 2 - 90, top, 40, "the Old Quarry"), ("constructs", "elementals"))
G.lair(265, 60, top - 22.5, 20, "constructs", "Granite Golem", "half-cut blocks that stand up")
G.district("the Wells", "a cavern floor full of round shafts", "grey light", "the Bottomless Well", None, ("oddities",))
G.lair(*WS[0], 20, "oddities", "Gazer", "something that watches from the wells")
G.district("the Swallowed Village", "a village the ground took, half sunk in earth", "daylight at its middle, dark at its edges", "the Sunken Belltower", None, ("spirits",))
G.lair(SV[0] - 70, SV[1] - 40, VZ, 20, "spirits", "Wandering Ghost", "the villagers, still at their doors")
G.district("the Root Tunnels", "burrows full of roots, a few glowing", "dark", "the glowing roots", None, ("plants", "ooze"))
G.lair(*RT[4][:3], 6, "plants", "Strangler Fig", "roots that close behind you")
G.district("the Delvers' Camp", "a great cavern round an old expedition's fire", "bright", "the Ring of Names", None)
G.put("camps", {"what": "the Delvers' Camp", "at": [cpx, cpy, cpz], "district": "the Delvers' Camp"})
G.put("shortcuts", {"what": "the shrine's back way home, behind a rolling stone door", "from": [sx - 37, sy - 30, sz], "to": list(LANDING_NORTH), "opens": "rolled aside from the shrine's side"})
G.put("rewards", {"what": "a quarryman's strongbox at the end of a gallery", "at": [260, QY0 - 28, top], "district": "the Old Quarry"})
G.put("rewards", {"what": "a seam of blue crystal nobody cut", "at": [QX1 + 20, -40, top], "district": "the Old Quarry"})
G.nook([(cv[0] + 30, cv[1] - 30, cv[2]), (cv[0] + 62, cv[1] - 52, -43), (cv[0] + 80, cv[1] - 40, -44)], "a crystal that rings when danger is near", [0.6, 0.55, 1.0])
G.rename({"Shrine": "the Buried Shrine", "Warrens": "the Warrens", "Old Mine": "the Old Mine", "Catacombs": "the Drowned Catacombs", "Stone Forest": "the Stone Forest",
          "Quarry": "the Old Quarry", "Wells": "the Wells", "Swallowed Village": "the Swallowed Village", "Root Tunnels": "the Root Tunnels", "Delvers' Camp": "the Delvers' Camp"})
G.d["joins"] += [["the Whispering Cut", "the Delvers' Camp"]]
G.view("sundered-deep", (-697.7, -454.7, SD + 1.9), (-560, -470, SD + 2), "torch")
G.view("sundering-low-bridge", (-683, -339, -60.3), (-640, -430, -58), None, True)
G.view("first-names", (HN[0], -428, HN[2] + 1.7), (HN[0], -560, HN[2] + 8))
G.view("seven-windows", (90.3, 728.5, -34.1), (118, 800, -36), None, True)
G.finish("neverdeep-floor-1", START)
F.save(out)
xs = [p[0] for p in F.places]; ys = [p[1] for p in F.places]
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)},
      f"spans {(max(xs) - min(xs)) / 0.3048:.0f} by {(max(ys) - min(ys) + 125) / 0.3048:.0f} ft")
json.dump(F.places, open(os.environ.get("PLACES", os.devnull), "w"))
