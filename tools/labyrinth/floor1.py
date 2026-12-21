"""Writes Neverdeep's floor 1, the Threshold, at full size (data/labyrinths/neverdeep-floor-1.json): about half a mile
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
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-1-threshold-halls.json"))
F = Floor("The Neverdeep, floor 1: the Threshold", 0.8, 101, base)
F.d["bounce"] = 0.5
F.d["ambient"] = [0.09, 0.08, 0.1]
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
rng = F.rng
for r in F.d["rooms"]:
    if r["what"].startswith("the landing"):
        r["what"] = "the landing at the stair's foot, the way north"
F.d["stairs"][0]["what"] = "the carved stair down to the landing"
F.d.setdefault("burrows", []); F.d.setdefault("pools", []); F.d.setdefault("glows", []); F.d.setdefault("crystals", [])
F.d.setdefault("rocks", []); F.d.setdefault("spires", []); F.d.setdefault("remains", []); F.d.setdefault("dropped", [])
F.d.setdefault("mist", []); F.d.setdefault("arches", []); F.d.setdefault("pillars", [])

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
out = f"{REPO}/data/labyrinths/neverdeep-floor-1.json"
F.save(out)
xs = [p[0] for p in F.places]; ys = [p[1] for p in F.places]
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)},
      f"spans {(max(xs) - min(xs)) / 0.3048:.0f} by {(max(ys) - min(ys) + 125) / 0.3048:.0f} ft")
json.dump(F.places, open(os.environ.get("PLACES", os.devnull), "w"))
