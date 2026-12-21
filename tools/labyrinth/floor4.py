"""Writes Neverdeep's floor 4, the Drowned Colonnade, at full size (data/labyrinths/neverdeep-floor-4.json): about half
a mile across, the flooded works of an older people below the Glowroot Caverns.

python3 floor4.py [neverdeep repo dir]

  The Colonnade (east, hand-made: data/labyrinths/parts/floor-4-drowned-colonnade.json): where floor 3's river falls
      in, the causeway, the columns, the dais and the east door, the way to floor 5.
  The Cistern (middle): a vast pillared hall flooded knee deep, a forest of columns. Landmark: the Drowned Throne.
  The Flooded Streets (south): a drowned town of carved houses, its lanes canals and causeways. Landmark: the Sunken
      Spire, a tower with a lamp still burning at its top. The Whirlpool, a drain in the town's square, drops to floor 5.
  The Aqueducts (north): carved channels of running water on two levels, crossing like a maze.
  The Salt Grottos (west): natural caves crusted white, salt crystals glowing in them.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
base = json.load(open(f"{REPO}/data/labyrinths/parts/floor-4-drowned-colonnade.json"))
F = Floor("The Neverdeep, floor 4: the Drowned Colonnade", 0.7, 404, base)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
rng = F.rng
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "remains", "mist", "arches", "pillars", "braziers", "stairs", "halls", "blocks", "rooms"):
    F.d.setdefault(k, [])
FL, WL = -140.0, -138.6   # floor and water level
BLUE = [0.34, 0.68, 0.78]


def blue_fire(x, y, z):
    F.d["braziers"].append([x, y, z, *BLUE])


# ---------------- the Cistern (middle) ----------------
CX0, CY0, CX1, CY1 = -110, -20, 40, 90
F.add("blocks", {"what": "the Cistern, a pillared hall flooded knee deep", "min": [CX0, CY0, FL], "max": [CX1, CY1, FL + 22]})
F.d["pools"].append({"what": "the Cistern's flood", "center": [(CX0 + CX1) / 2, (CY0 + CY1) / 2, WL], "size": [CX1 - CX0, CY1 - CY0]})
for x in range(CX0 + 8, CX1 - 4, 11):
    for y in range(CY0 + 8, CY1 - 4, 11):
        if abs(x + 35) < 14 and abs(y - 35) < 14:
            continue   # the throne's island
        F.d["pillars"].append({"at": [x, y, FL + 1], "radius": 1.3, "height": 0, **({"broken": 0.4} if rng.random() < 0.08 else {})})
F.add("blocks", {"what": "the Drowned Throne's island", "min": [-46, 24, FL - 1], "max": [-24, 46, FL + 2.0], "fill": True})
F.add("blocks", {"what": "the throne", "min": [-37, 38, FL + 2.0], "max": [-33, 42, FL + 5.5], "fill": True})
for dx, dy in ((-8, -8), (8, -8), (-8, 8), (8, 8)):
    blue_fire(-35 + dx, 35 + dy, FL + 2.0)
F.places.append((-35, 35, FL + 2, 11, "the Drowned Throne", "Cistern"))
F.places.append(((CX0 + CX1) / 2, (CY0 + CY1) / 2, FL, 60, "the Cistern", "Cistern"))
F.d["mist"].append({"what": "mist on the Cistern's water", "center": [-35, 35, FL + 1.5], "half": [70, 52, 1.6], "density": 0.015, "color": [0.4, 0.55, 0.65]})
# a passage from the Colonnade's west end into the Cistern
F.corridor((60, 35, FL + 1.4), (CX1, 35, FL + 1.4), 5.0, 7.0, "the way west from the Colonnade")
F.d["pools"].append({"what": "water in the west way", "center": [(60 + CX1) / 2, 35, WL], "size": [60 - CX1, 5]})

# ---------------- the Flooded Streets (south) ----------------
SX0, SY0, SX1, SY1 = -330, -330, 150, -70
F.add("blocks", {"what": "the cavern of the Flooded Streets", "min": [SX0, SY0, FL], "max": [SX1, SY1, FL + 32], "rough": 2.0})
F.add("blocks", {"what": "the drowned town's floor", "min": [SX0 + 3, SY0 + 3, FL - 4], "max": [SX1 - 3, SY1 - 3, FL], "fill": True})
F.d["pools"].append({"what": "the canals of the drowned town", "center": [(SX0 + SX1) / 2, (SY0 + SY1) / 2, WL], "size": [SX1 - SX0 - 6, SY1 - SY0 - 6]})
houses = []
sq = (-90, -200)
for gx in range(SX0 + 20, SX1 - 12, 26):
    for gy in range(SY0 + 20, SY1 - 12, 26):
        if math.dist((gx, gy), sq) < 30 or math.dist((gx, gy), (40, -260)) < 46 or rng.random() < 0.12:
            continue
        w, l, h = rng.uniform(12, 17), rng.uniform(12, 17), rng.uniform(8, 16)
        F.add("blocks", {"what": "a drowned house", "min": [gx - w / 2, gy - l / 2, FL - 1], "max": [gx + w / 2, gy + l / 2, FL + h], "fill": True})
        houses.append((gx, gy, w, l, h))
for gx, gy, w, l, h in houses:
    F.add("blocks", {"what": "inside a drowned house", "min": [gx - w / 2 + 1.4, gy - l / 2 + 1.4, FL], "max": [gx + w / 2 - 1.4, gy + l / 2 - 1.4, FL + min(h - 1.5, 6)]})
    side = rng.choice((-1, 1))
    F.add("blocks", {"what": "a house's door", "min": [gx - 1.3, gy + side * l / 2 - 1.6, FL], "max": [gx + 1.3, gy + side * l / 2 + 1.6, FL + 3.4]})
# causeways along the lanes (every other lane), a little above the water
for gy in range(SY0 + 33, SY1 - 5, 52):
    F.add("blocks", {"what": "a causeway along a lane", "min": [SX0 + 6, gy - 2, FL - 1], "max": [SX1 - 6, gy + 2, WL + 0.6], "fill": True})
    for x in range(SX0 + 20, SX1 - 10, 40):
        blue_fire(x, gy, WL + 0.6)
for gx in range(SX0 + 33, SX1 - 5, 52):
    F.add("blocks", {"what": "a causeway along a lane", "min": [gx - 2, SY0 + 6, FL - 1], "max": [gx + 2, SY1 - 6, WL + 0.6], "fill": True})
# the square: the Whirlpool, a drain dropping to floor 5
F.add("blocks", {"what": "the Whirlpool, a drain dropping to floor 5", "min": [sq[0] - 6, sq[1] - 6, FL - 60], "max": [sq[0] + 6, sq[1] + 6, FL + 1], "rough": 1.4})
F.d["mist"].append({"what": "spray over the Whirlpool", "center": [sq[0], sq[1], FL + 2], "half": [9, 9, 3], "density": 0.04, "color": [0.6, 0.75, 0.85]})
F.places.append((sq[0], sq[1], FL, 6, "the Whirlpool, a drain dropping to floor 5", "Streets"))
# the Sunken Spire
sp = (40, -260)   # stands alone in a square of open water
for half, top in ((8, FL + 12), (6, FL + 21), (4, FL + 27)):
    F.add("blocks", {"what": "the Sunken Spire", "min": [sp[0] - half, sp[1] - half, FL - 1], "max": [sp[0] + half, sp[1] + half, top], "fill": True})
    F.add("blocks", {"what": "a ledge round the Spire", "min": [sp[0] - half - 0.6, sp[1] - half - 0.6, top - 0.8], "max": [sp[0] + half + 0.6, sp[1] + half + 0.6, top], "fill": True})
for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):   # the lamp room's windows, one each side
    wx, wy = sp[0] + dx * 4, sp[1] + dy * 4
    F.add("blocks", {"what": "the Spire's lit window", "min": [wx - (0.4 if dx else 1.2), wy - (1.2 if dx else 0.4), FL + 23], "max": [wx + (0.4 if dx else 1.2), wy + (1.2 if dx else 0.4), FL + 25.5]})
F.d["glows"].append([sp[0], sp[1], FL + 24, 0.55, 0.85, 1.0, 1400, 170])
for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    blue_fire(sp[0] + dx * 9.2, sp[1] + dy * 9.2, FL + 12)
F.places.append((sp[0], sp[1], FL, 7, "the Sunken Spire, a lamp burning at its top", "Streets"))
F.places.append(((SX0 + SX1) / 2, (SY0 + SY1) / 2, FL, 100, "the Flooded Streets", "Streets"))
F.d["mist"].append({"what": "mist on the canals", "center": [(SX0 + SX1) / 2, (SY0 + SY1) / 2, FL + 1.5], "half": [230, 120, 1.8], "density": 0.012, "color": [0.4, 0.55, 0.65]})
# from the Colonnade and the Cistern down into the streets
F.tunnel((100, 10, FL + 1.6), (100, SY1 + 3, WL + 0.6), radius=3.2, carved=True)
F.corridor((-60, CY0, FL + 1.4), (-60, SY1, FL + 1.4), 4.0, 6.0, "the way south from the Cistern")

# ---------------- the Aqueducts (north) ----------------
AX0, AY0, S = -300, 140, 28
cells = [(i, j) for i in range(16) for j in range(10)]
for lvl, (dz, off) in enumerate(((0.0, 0), (9.0, 14))):
    links = maze(rng, [(AX0 + off + i * S, AY0 + off + j * S, 0) for i, j in cells], extra=0.15, max_len=S * 1.05)
    z = FL + dz
    for a, b in links:
        (i, j), (k, l) = cells[a], cells[b]
        p, q = (AX0 + off + i * S, AY0 + off + j * S, z), (AX0 + off + k * S, AY0 + off + l * S, z)
        F.corridor(p, q, 5.0, 6.5, "an aqueduct channel" if lvl == 0 else "an upper aqueduct")
        # the water channel down the middle, a walkway each side
        F.d["pools"].append({"what": "running water in the aqueduct", "center": [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z - 0.4], "size": [abs(p[0] - q[0]) + (1.6 if p[0] == q[0] else 0) or 1.6, abs(p[1] - q[1]) + (1.6 if p[1] == q[1] else 0) or 1.6]})
        F.add("blocks", {"what": "the aqueduct's water channel", "min": [min(p[0], q[0]) - 0.8, min(p[1], q[1]) - 0.8, z - 1.2], "max": [max(p[0], q[0]) + 0.8, max(p[1], q[1]) + 0.8, z]})
    if lvl == 0:
        a, b = next((a, b) for a, b in links if cells[a][0] == cells[b][0] and cells[a][1] in (3, 4))
        aq = ((AX0 + cells[a][0] * S, AY0 + cells[a][1] * S), (AX0 + cells[b][0] * S, AY0 + cells[b][1] * S))
        for t in (0.55, 1.0):
            blue_fire(aq[0][0] - 2.2, aq[0][1] + (aq[1][1] - aq[0][1]) * t, z)
    for (i, j) in cells:
        F.places.append((AX0 + off + i * S, AY0 + off + j * S, z, 2.5, "the Aqueducts", "Aqueducts"))
        if rng.random() < 0.14:
            blue_fire(AX0 + off + i * S + 2.2, AY0 + off + j * S + 2.2, z)
for (i, j) in [(3, 2), (10, 6), (6, 8), (13, 3)]:
    x, y = AX0 + i * S, AY0 + j * S
    F.d["stairs"].append({"what": "a stair between the aqueduct levels", "from": [x, y, FL], "to": [x + 14, y + 14, FL + 9], "width": 3, "height": 4})
F.corridor((-60, CY1, FL + 1.4), (-60, AY0, FL + 1.4), 4.0, 6.0, "the way north from the Cistern")
F.corridor((130, 60, FL + 4.6), (130, AY0 + 2 * S, FL + 4.6), 4.0, 6.0, "the way north from the Colonnade")
F.add("stairs", {"what": "down from the north way", "from": [130, AY0 + 2 * S, FL + 4.6], "to": [AX0 + 15 * S, AY0 + 2 * S, FL], "width": 4, "height": 5})

# ---------------- the Salt Grottos (west) ----------------
G, GR, GC = [], [], []
for x, y in scatter(rng, (-450, -60, -150, 120), 14, 34):
    z = FL + 2 + rng.uniform(-1, 3)
    r = rng.uniform(7, 13)
    F.cave(x, y, z, r, "a salt grotto", "Salt Grottos", rough=0.25, height=r * 1.2)
    G.append((x, y, z))
    GR.append(r)
    F.d["glows"].append([x, y, z + r * 1.25, 0.6, 0.85, 1.0, 160, r * 2.6])   # light from the salt in the roof
    for c in range(rng.randint(2, 4)):
        a = rng.uniform(0, 6.283)
        if c == 0:
            GC.append((x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, z))
        F.d["crystals"].append({"at": [x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, z], "count": 7, "size": rng.uniform(1.6, 2.8), "color": [0.25, 0.6, 0.95]})
    F.d["crystals"].append({"at": [x, y, z + r * 1.15], "count": 8, "size": 2.0, "color": [0.25, 0.6, 0.95], "down": True})
for i, j in maze(rng, G, extra=0.25, max_len=80):
    F.burrow(G[i], G[j], radius=2.8, rough=0.25, wander=5)
F.burrow((CX0, 10, FL + 1.5), max(G, key=lambda p: p[0]), radius=3.0, wander=4)

# ================= the outer floor (a mile across): drawn from a second stream, so the middle stays as it was ======
import random  # noqa: E402
r2 = random.Random(4044)
for k in ("falls", "torches", "bridges"):
    F.d.setdefault(k, [])

# ---------------- the Sluice Works (far west): the old people's flood gates, reservoirs stepping down ----------------
SW = []
for k, (x, y) in enumerate(((-560, -300), (-700, -150), (-860, -280), (-860, 20), (-700, 160), (-560, 300), (-980, 220), (-1000, -120))):
    w, l, h = r2.uniform(50, 80), r2.uniform(40, 70), r2.uniform(18, 30)
    z = FL - (k % 4) * 6.0          # each reservoir a step lower than the one before
    F.add("blocks", {"what": "a reservoir hall", "min": [x - w / 2, y - l / 2, z - 4], "max": [x + w / 2, y + l / 2, z + h]})
    F.add("blocks", {"what": "a reservoir's walkway", "min": [x - w / 2, y - l / 2, z - 5], "max": [x + w / 2, y - l / 2 + 5, z], "fill": True})
    F.d["pools"].append({"what": "a reservoir", "center": [x, y, z - 1.0], "size": [w, l]})
    for px in range(int(x - w / 2 + 10), int(x + w / 2 - 5), 14):
        F.d["pillars"].append({"at": [px, y + 4, z - 3], "radius": 1.4, "height": 0})
    blue_fire(x - w / 2 + 3, y - l / 2 + 2.5, z); blue_fire(x + w / 2 - 3, y - l / 2 + 2.5, z)
    F.d["falls"].append({"top": [x, y + l / 2 - 1, z + h - 3], "bottom": z - 1.0, "width": r2.uniform(4, 9)})   # water pouring from a sluice mouth
    SW.append((x, y - l / 2 + 2.5, z))
for i, j in maze(r2, SW, extra=0.3, max_len=260):
    a, b = SW[i], SW[j]
    F.tunnel(a, b, radius=3.0, carved=True, wander=4)
gs = (-860, -130)
F.add("blocks", {"what": "the Great Sluice's hall", "min": [gs[0] - 40, gs[1] - 30, FL - 30], "max": [gs[0] + 40, gs[1] + 10, FL + 40]})
F.d["pools"].append({"what": "the pool under the Great Sluice", "center": [gs[0], gs[1] - 10, FL - 26], "size": [80, 40]})
for dx in (-24, -8, 8, 24):
    F.d["falls"].append({"top": [gs[0] + dx, gs[1] + 9, FL + 30], "bottom": FL - 26, "width": 6})
F.add("blocks", {"what": "the gallery over the Great Sluice", "min": [gs[0] - 40, gs[1] - 30, FL - 1], "max": [gs[0] + 40, gs[1] - 24, FL], "fill": True})
F.d["mist"].append({"what": "spray from the Great Sluice", "center": [gs[0], gs[1] - 5, FL - 18], "half": [38, 14, 12], "density": 0.02, "color": [0.6, 0.75, 0.85]})
for x in range(gs[0] - 36, gs[0] + 37, 12):
    blue_fire(x, gs[1] - 27, FL)
F.places.append((gs[0], gs[1], FL, 30, "the Great Sluice", "Sluice Works"))
F.places.append((-780, 0, FL, 260, "the Sluice Works", "Sluice Works"))
connect(F, (gs[0], gs[1] - 27, FL), nearest(SW, (gs[0], gs[1] - 60)), carved=True)
connect(F, max(G, key=lambda p: -p[0]), nearest(SW, (-560, 40)), carved=False)
connect(F, (SX0 + 4, -200, FL), nearest(SW, (-560, -260)), carved=True)

# ---------------- the Sunken Library (north): stacks of stone shelves, half flooded ----------------
LBX0, LBY0, LBX1, LBY1 = -700, 470, -120, 820
F.add("blocks", {"what": "the Sunken Library", "min": [LBX0, LBY0, FL - 2], "max": [LBX1, LBY1, FL + 16]})
F.d["pools"].append({"what": "flood water between the stacks", "center": [(LBX0 + LBX1) / 2, (LBY0 + LBY1) / 2, FL - 0.8], "size": [LBX1 - LBX0, LBY1 - LBY0]})
F.add("blocks", {"what": "the library's walks", "min": [LBX0, LBY0, FL - 3], "max": [LBX1, LBY0 + 6, FL], "fill": True})
rows = 0
for y in range(LBY0 + 14, LBY1 - 8, 9):
    gaps = sorted(r2.sample(range(LBX0 + 20, LBX1 - 20, 10), 4))
    x = LBX0 + 6
    for gp in gaps + [LBX1 - 6]:   # a row of stacks, broken by gaps you can wade through
        if gp - 3 > x:
            F.add("blocks", {"what": "a stack of stone shelves", "min": [x, y - 1.2, FL - 3], "max": [gp - 3, y + 1.2, FL + r2.uniform(5, 9)], "fill": True})
        x = gp + 3
    if rows % 3 == 0:
        F.add("blocks", {"what": "a reading walk across the stacks", "min": [LBX0 + 4, y + 2, FL - 3], "max": [LBX1 - 4, y + 5, FL], "fill": True})
        for x in range(LBX0 + 30, LBX1 - 20, 60):
            blue_fire(x, y + 3.5, FL)
    rows += 1
for x in range(LBX0 + 50, LBX1 - 20, 100):   # pale lamps hung from the library's roof
    for y in range(LBY0 + 50, LBY1 - 20, 100):
        F.d["glows"].append([x, y, FL + 14.5, 0.5, 0.75, 0.95, 500, 75])
rr_ = ((LBX0 + LBX1) / 2, LBY1 + 50)
F.add("blocks", {"what": "the Drowned Reading Room", "min": [rr_[0] - 28, rr_[1] - 28, FL - 1], "max": [rr_[0] + 28, rr_[1] + 28, FL + 26]})
F.add("blocks", {"what": "the reading room's floor", "min": [rr_[0] - 28, rr_[1] - 28, FL - 2], "max": [rr_[0] + 28, rr_[1] + 28, FL], "fill": True})
F.corridor((rr_[0], LBY1 - 2, FL), (rr_[0], rr_[1] - 28, FL), 6.0, 8.0, "the way into the reading room")
for a in range(0, 360, 30):
    F.d["pillars"].append({"at": [rr_[0] + math.cos(math.radians(a)) * 20, rr_[1] + math.sin(math.radians(a)) * 20, FL + 1], "radius": 1.3, "height": 0})
F.d["crystals"].append({"at": [rr_[0], rr_[1], FL], "count": 12, "size": 3.0, "color": [0.4, 0.75, 1.0]})
F.d["glows"].append([rr_[0], rr_[1], FL + 22, 0.45, 0.75, 1.0, 900, 60])
F.places.append((rr_[0], rr_[1], FL, 20, "the Drowned Reading Room", "Sunken Library"))
F.places.append(((LBX0 + LBX1) / 2, (LBY0 + LBY1) / 2, FL, 200, "the Sunken Library", "Sunken Library"))
F.corridor((-60, AY0 + 9 * S + 14, FL), (-60, LBY0 + 2, FL), 4.0, 6.0, "the way north from the Aqueducts")
F.corridor((AX0, AY0 + 9 * S, FL), (AX0, LBY0 + 2, FL), 4.0, 6.0, "the way north from the Aqueducts")

# ---------------- the Tidal Caves (north-east): sea caves with pools and drips ----------------
TC = cave_maze(F, r2, (0, 450, 650, 1100), FL, 24, 64, 7, 14, "a tidal cave", "Tidal Caves", zvar=3, height=1.2)
for x, y, z, r in TC:
    if r2.random() < 0.6:
        F.add("blocks", {"what": "a tide pool", "min": [x - r * 0.6, y - r * 0.5, z - 1.4], "max": [x + r * 0.6, y + r * 0.5, z + 0.2], "rough": 0.7})
        F.d["pools"].append({"what": "a tide pool", "center": [x, y, z - 0.4], "size": [r * 1.2, r]})
    F.d["crystals"].append({"at": [x + r * 0.4, y, z], "count": 3, "size": 0.8, "color": [0.5, 0.9, 0.95]})
pg = max(TC, key=lambda c: c[3])
F.add("blocks", {"what": "the Pearl Grotto's pool", "min": [pg[0] - pg[3] * 0.7, pg[1] - pg[3] * 0.7, pg[2] - 2], "max": [pg[0] + pg[3] * 0.7, pg[1] + pg[3] * 0.7, pg[2] + 0.2], "rough": 0.5})
F.d["pools"].append({"what": "the Pearl Grotto's pool", "center": [pg[0], pg[1], pg[2] - 0.3], "size": [pg[3] * 1.4, pg[3] * 1.4]})
for a in range(0, 360, 45):
    F.d["crystals"].append({"at": [pg[0] + math.cos(math.radians(a)) * pg[3] * 0.4, pg[1] + math.sin(math.radians(a)) * pg[3] * 0.4, pg[2] - 1.8], "count": 3, "size": 1.0, "color": [0.95, 0.95, 1.0]})
F.d["glows"].append([pg[0], pg[1], pg[2] - 1.5, 0.85, 0.9, 1.0, 400, 30])
F.places.append((pg[0], pg[1], pg[2], 10, "the Pearl Grotto", "Tidal Caves"))
F.places.append((325, 775, FL, 300, "the Tidal Caves", "Tidal Caves"))
connect(F, (130, AY0 + 2 * S + 40, FL + 4.6), nearest(TC, (130, 450))[:3], carved=False)
connect(F, (rr_[0] + 28, rr_[1], FL), nearest(TC, (rr_[0] + 120, rr_[1]))[:3], carved=True)

# ---------------- the Bathhouse (far south): the old people's baths, pools in pillared halls ----------------
BZ = FL
BH = carved_grid(F, r2, -420, -980, 8, 6, 60, BZ, "a bathhouse passage", "Bathhouse", width=4.0, height=5.0, room=0.0)
for x, y, z in BH:
    if r2.random() < 0.55:
        w = r2.uniform(14, 24)
        F.add("blocks", {"what": "a bath hall", "min": [x - w / 2, y - w / 2, z], "max": [x + w / 2, y + w / 2, z + 9]})
        F.add("blocks", {"what": "a bath", "min": [x - w / 4, y - w / 4, z - 1.6], "max": [x + w / 4, y + w / 4, z]})
        F.d["pools"].append({"what": "a bath", "center": [x, y, z - 0.5], "size": [w / 2, w / 2]})
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            F.d["pillars"].append({"at": [x + dx * (w / 2 - 2.5), y + dy * (w / 2 - 2.5), z + 1], "radius": 0.9, "height": 0})
        blue_fire(x - w / 2 + 1.5, y, z)
        if r2.random() < 0.4:
            F.d["mist"].append({"what": "steam over a warm bath", "center": [x, y, z + 1.5], "half": [w / 4, w / 4, 1.8], "density": 0.05, "color": [0.85, 0.85, 0.85]})
gb = (-30, -770)
F.add("blocks", {"what": "the Great Bath's hall", "min": [gb[0] - 45, gb[1] - 35, BZ], "max": [gb[0] + 45, gb[1] + 35, BZ + 20]})
F.add("blocks", {"what": "the Great Bath", "min": [gb[0] - 30, gb[1] - 20, BZ - 3], "max": [gb[0] + 30, gb[1] + 20, BZ]})
F.d["pools"].append({"what": "the Great Bath", "center": [gb[0], gb[1], BZ - 0.6], "size": [60, 40]})
for t in range(-36, 37, 12):
    for py in (gb[1] - 27, gb[1] + 27):
        F.d["pillars"].append({"at": [gb[0] + t, py, BZ + 1], "radius": 1.6, "height": 0})
F.add("blocks", {"what": "the plinth in the Great Bath", "min": [gb[0] - 4, gb[1] - 4, BZ - 3], "max": [gb[0] + 4, gb[1] + 4, BZ + 1.5], "fill": True})
F.d["crystals"].append({"at": [gb[0], gb[1], BZ + 1.5], "count": 8, "size": 2.4, "color": [0.45, 0.8, 1.0]})
F.d["mist"].append({"what": "steam over the Great Bath", "center": [gb[0], gb[1], BZ + 2], "half": [30, 20, 2.5], "density": 0.035, "color": [0.85, 0.88, 0.9]})
for t in range(-40, 41, 20):
    blue_fire(gb[0] + t, gb[1] - 32, BZ); blue_fire(gb[0] + t, gb[1] + 32, BZ)
F.places.append((gb[0], gb[1], BZ, 30, "the Great Bath", "Bathhouse"))
F.places.append((-210, -830, BZ, 220, "the Bathhouse", "Bathhouse"))
connect(F, (gb[0], gb[1] + 35, BZ), (gb[0], SY0 + 4, FL), carved=True)
connect(F, nearest(BH, (gb[0] - 60, gb[1])), (gb[0] - 45, gb[1], BZ), carved=True)
connect(F, nearest(BH, (-420, -500)), nearest(SW, (-560, -320)), carved=True)

# ---------------- views ----------------
F.d["views"].update({
    "cistern": {"eye": [CX1 - 4, 26.5, FL + 3.5], "look": [-35, 26.5, FL + 4], "float": True},
    "throne": {"eye": [-30.5, 15.5, FL + 3.5], "look": [-35, 40, FL + 4], "float": True},
    "streets": {"eye": [SX1 - 20, SY0 + 33 + 52, WL + 2.9], "look": [sp[0] - 40, sp[1], FL + 10], "float": True},
    "spire": {"eye": [sp[0] - 30, sp[1] + 30, WL + 2.2], "look": [sp[0], sp[1], FL + 17], "float": True},
    "aqueducts": {"eye": [aq[0][0] + 1.6, aq[0][1] + 5, FL + 2], "look": [aq[1][0] + 1.6, aq[1][1] + 30, FL + 1.6]},
    "salt": {"eye": [2 * G[2][0] - GC[2][0], 2 * G[2][1] - GC[2][1], G[2][2] + 1.7], "look": [GC[2][0], GC[2][1], G[2][2] + 1.0]},
})
F.d["views"].update({
    "great-sluice": {"eye": [gs[0] - 20, gs[1] - 27, FL + 1.7], "look": [gs[0] + 6, gs[1] + 6, FL - 8]},
    "library": {"eye": [LBX0 + 52, LBY0 + 3, FL + 4.5], "look": [LBX0 + 100, LBY0 + 90, FL + 1], "float": True},
    "reading-room": {"eye": [rr_[0] - 4, rr_[1] - 13, FL + 1.7], "look": [rr_[0] + 6, rr_[1] + 20, FL + 5]},
    "pearl-grotto": {"eye": [pg[0] + pg[3] * 0.8, pg[1], pg[2] + 1.7], "look": [pg[0], pg[1], pg[2] - 1]},
    "great-bath": {"eye": [gb[0] - 34, gb[1] - 22, BZ + 2.2], "look": [gb[0] + 10, gb[1] + 6, BZ]},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-4.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
