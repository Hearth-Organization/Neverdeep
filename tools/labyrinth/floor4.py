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
F.solid = True   # full size: no hollows left in the rock under the caves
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

# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G_SALT = list(G)   # the salt grottos (this maker called them G)
G = Works(F)
G.kinds = {"elementals": ["Water", "Earth"], "sea": ["Shell", "Current", "Drift", "Reef"], "undead": ["Rot", "Bone", "Gravemage"], "oddities": ["Page"], "constructs": ["Steel", "Gears"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-3"
START = (92, 35, -138.0)
G.d["unreached"] += [{"box": [sq[0] - 12, sq[1] - 12, sq[0] + 12, sq[1] + 12], "below": FL - 3, "why": "the Whirlpool: a drain to floor 5"}]
for k, y in enumerate(range(LBY0 + 14, LBY1 - 8, 9)):   # the library's reading walks stood 6 ft over the flood with no way up: steps at both ends
    if k % 3 == 0:
        for e, x in ((1, LBX0 + 4), (-1, LBX1 - 4)):
            for t in range(3):
                G.fill(x - e * 1.0 * (t + 1) - 0.6, y + 2, FL - 3, x - e * 1.0 * t + 0.1, y + 5, FL - 0.5 * (t + 1), "steps up to a reading walk", built=True)
go = G.bend([(AX0 - 8, AY0 + 30, AX0 + 15 * S + 20, AY0 + 9 * S + 4, 9, 125), (-430, -990, 10, -660, 17, 200)], hold=[(gb[0], gb[1], 56), (127, 196, 22), (-60, AY0 + 9 * S, 10)])
G.fill(127.4, 189, FL + 3.4, 133, 198, FL + 4.6, "a slab over the old channel where it passes under the north way: its floor", built=True)
DEEP, PALE = [0.06, 0.32, 0.42], [0.5, 0.8, 1.0]

# ---- the Hundred Weirs (east): water coming down a cavern in steps, wall to wall, and the noise of it
G.district("the Hundred Weirs", "a cavern 850 ft long where water comes down in broad steps, pale lamps behind the falls", "pale blue", "the Weir Stair",
           (440, 60, -140, 50, "the Hundred Weirs"), ("sea", "elementals"))
HW = FL
G.cavern(HW, [(330, 96, 58, 34), (404, 58, 76, 46), (494, 66, 84, 50), (578, 104, 60, 38)], "the Hundred Weirs", rough=0.12)
for k in range(7):   # the weirs: broad steps of stone rising north under the falls, a pool behind each lip
    y0 = 74 + k * 7.5; t = HW + 0.6 * (k + 1); a, b = 402 + k * 5, 560 - k * 6
    G.fill(a, y0, HW - 3, b, y0 + 7.5 if k < 6 else 140, t, "a weir", built=True)
    G.dig(a + 8, y0 + 1.6, t - 0.5, b - 8, y0 + 6.4, t + 3, "a weir's pool")
    G.put("pools", {"what": "water standing behind a weir", "center": [(a + b) / 2, y0 + 4, t - 0.12], "size": [b - a - 16, 4.8], "color": DEEP, "flow": [0.0, -0.4]})
for x, w in ((432, 7), (458, 9), (486, 12), (514, 8), (536, 6)):
    G.put("falls", {"top": [x, 128, HW + 36], "bottom": HW + 4.4, "width": w}); G.put("glows", [x, 131, HW + 12, *PALE, 260, 40, 0])
G.lake(404, 22, 556, 66, HW, "the Weirs' pool", DEEP, deep=1.2)
G.put("mist", {"what": "spray off the Hundred Weirs", "center": [486, 100, HW + 6], "half": [70, 34, 5], "density": 0.012, "color": [0.6, 0.78, 0.88]})
for x in (330, 404, 494, 578): G.roof_light(x, 60, HW + 34, PALE, 900, 120)
for x in range(410, 560, 24): blue_fire(x, 18, HW)
G.ground(330, 96, 58, HW, 3, 9, 6, 8); G.ground(578, 104, 60, HW, 4, 9, 6, 8)
G.lair(578, 96, HW, 36, "elementals", "Tide Spirit", "what comes up when somebody drinks from the Weirs")

# ---- the Spillway (south of the Weirs): where all of it goes. Two bridges; one of them holds
G.district("the Spillway", "a chasm the Weirs' water falls into, two aqueducts over it, the near one broken", "dim, light far below", "the two aqueducts", None, ("sea", "constructs"))
G.cavern(HW, [(404, -34, 48, 30), (486, -30, 54, 33), (566, -26, 46, 28), (420, -128, 50, 30), (506, -132, 56, 32), (584, -126, 44, 28)], "the Spillway", rough=0.14)
G.chasm(356, -102, 632, -62, HW, 66, "the Spillway's deep", glow=PALE, water=[0.05, 0.3, 0.4], roof=14, mist=[0.55, 0.75, 0.85])
G.stone_bridge((428, -112), (428, -90), HW, 5, "the broken aqueduct, south end"); G.stone_bridge((428, -74), (428, -52), HW, 5, "the broken aqueduct, north end")
G.stone_bridge((572, -112), (572, -52), HW, 3.6, "the whole aqueduct", thick=3)
for x in (450, 486, 520): G.put("falls", {"top": [x, -61, HW + 0.5], "bottom": HW - 62, "width": 8})
G.way([(486, 8, HW), (486, -4, HW), (486, -14, HW)], "the way beside the overflow", cut=True, width=6, hgt=8)
G.vista((428, -54, HW + 1.7), (428, -120, HW + 2), "the far half of the aqueduct, and a door in the rock behind it")
G.lair(584, -132, HW, 30, "constructs", "Iron Sentinel", "the bridge's keepers, still taking tolls nobody carries")

# ---- the Court of Tides (south of the Spillway): the guardian, and the stair behind the water
G.district("the Court of Tides", "a carved hall 480 ft long, flooded to the ankle, a wall of water at its end", "pale blue", "the wall of water", None, ("sea",))
CT4 = (470, -300, FL)
G.vaulted(CT4[0], CT4[1], FL, 50, 146, 30, "the Court of Tides", bay=12, lamps=PALE, label=True)
G.dig(CT4[0] - 10, CT4[1] - 60, FL - 0.7, CT4[0] + 10, CT4[1] + 66, FL + 1, "the Court's channel")
G.put("pools", {"what": "water down the middle of the Court of Tides", "center": [CT4[0], CT4[1] + 3, FL - 0.25], "size": [20, 126], "color": DEEP, "flow": [0.0, -0.5]})
G.way([(452, -170, HW), (456, -200, FL), (460, -226, FL), (464, -236, FL)], "the way from the Spillway to the Court of Tides", cut=True, width=5, hgt=7, lamps=PALE, gap=24)
for x in (-14, -5, 5, 14): G.put("falls", {"top": [CT4[0] + x, CT4[1] - 70, FL + 24], "bottom": FL - 0.2, "width": 8})
G.guardian(CT4[0], CT4[1] - 40, FL, 24, "the Tidewarden, a Coral Guardian grown into its own armor", "sea", "the Court of Tides, before the wall of water")
G.way([(CT4[0] + 16, -371, FL), (CT4[0] + 17, -380, FL), (CT4[0] + 17, -386, FL)], "a gap behind the wall of water", cut=True, width=2.4, hgt=3.2)
G.way([(CT4[0] + 17, -386, FL), (CT4[0] + 17, -392, FL), (CT4[0] + 17, -446, FL - 28), (CT4[0] + 17, -454, FL - 28)], "the hidden stair down to floor 5", cut=True, width=3.6)
G.hall(CT4[0] + 17, -462, FL - 28, 16, 16, 7, "the landing under the hidden stair")
G.exit(CT4[0] + 17, -462, FL - 28, "the hidden stair behind the wall of water, the way to floor 5", "floor 5, the Cinder Forge", facing=270)
F.d["ladders"][0]["from_above"] = True   # down out of floor 3, to the rope
G.exit(153, 35, FL + 2, "the Colonnade's east door, straight on to floor 5's forge", "floor 5, the Cinder Forge", ("the wheel in the Court of Tides that lifts its bar", (CT4[0] - 20, CT4[1] - 58, FL)))
G.fill(CT4[0] - 22, CT4[1] - 60, FL - 0.5, CT4[0] - 18, CT4[1] - 56, FL + 0.6, "the wheel's plinth", built=True)

# ---- the Moot of the Drowned (south-east): a ring of stone seats round a black pool; and a dry shelf to sleep on
G.district("the Moot of the Drowned", "a round cavern of drowned seats, ring in ring, round a pool with no bottom", "dark but for the pool", "the Moot", (330, -720, -140, 60, "the Moot of the Drowned"), ("undead", "spirits"))
MT_ = (330, -730)
G.cavern(FL, [(MT_[0], MT_[1], 92, 42), (424, -690, 46, 28), (246, -690, 40, 25)], "the Moot of the Drowned", rough=0.1, label=False)
for ring, (rr, up) in enumerate(((30, 0.45), (40, 0.9), (50, 1.35), (60, 1.8))):
    n = int(rr * 1.05)
    for k in range(n):
        a = 6.283 * k / n
        if min(abs(a - q) for q in (0.4, 2.2, 4.3)) < 3.0 / rr: continue   # three aisles down through the seats
        x, y = MT_[0] + math.cos(a) * rr, MT_[1] + math.sin(a) * rr
        G.fill(x - 5.1, y - 5.1, FL - 1, x + 5.1, y + 5.1, FL + up, "a drowned seat", built=True)
G.dig(MT_[0] - 13, MT_[1] - 13, FL - 24, MT_[0] + 13, MT_[1] + 13, FL + 0.4, "the Moot's pool", 1.4)
G.put("pools", {"what": "the pool with no bottom", "center": [*MT_, FL - 0.5], "size": [30, 30], "color": [0.1, 0.5, 0.6]})
G.put("glows", [*MT_, FL - 5, 0.3, 0.85, 0.95, 900, 80, 0]); G.roof_light(*MT_, FL + 40, [0.35, 0.7, 0.8], 700, 110)
G.d["unreached"].append({"box": [MT_[0] - 18, MT_[1] - 18, MT_[0] + 18, MT_[1] + 18], "below": FL - 3, "why": "the bottomless pool"})
G.lair(MT_[0], MT_[1] + 46, FL, 40, "undead", "Elder Lich", "the drowned, in their seats, waiting for the vote", 8)
G.camp(436, -688, FL, "the Dry Shelf, a safe camp")
G.way([(gb[0] + 44, gb[1], FL), (60, -762, FL), (130, -720, FL), (190, -700, FL), (222, -694, FL)], "the bathers' way from the Great Bath to the Moot", cut=True, width=4, hgt=5, lamps=PALE, gap=36)
G.shortcut([(446, -650, FL), (440, -600, FL), (392, -500, FL), (380, -400, FL), (388, -330, FL), (446, -318, FL)], "the tide-wardens' passage", "its door opens from the Court of Tides", r=2.1)

# ---- ways in to all of it
q = go((AX0 + 15 * S, AY0 + 2 * S, FL)); G.way([(q[0] - 1, q[1], FL), (180, 180, FL), (236, 150, FL), (284, 118, FL)], "the old channel from the Aqueducts to the Hundred Weirs", cut=True, width=4, hgt=3.3, lamps=PALE, gap=40)
q = nearest(TC, (620, 500)); G.way([(596, 146, HW), (612, 190, FL), (640, 300, -139), ((q[0] + 640) / 2, (q[1] + 300) / 2, -139), q[:3]], "the long way down from the Tidal Caves", r=2.5)
G.way([(368, -138, HW), (330, -160, FL), (240, -180, FL), (180, -188, FL), (144, -190, FL)], "the drowned road from the Flooded Streets to the Spillway", cut=True, width=5, hgt=6, lamps=PALE, gap=38)
G.nook([(620, -138, HW), (646, -150, -141), (664, -132, -142), (686, -138, -142)], "a diver's bell, and in it the diver's dry journal", PALE)
q = max(TC); G.dist = "the Tidal Caves"; G.reward(q[0], q[1], q[2], "a shell that holds the sound of the sea above")

# ---- who lives where
G.district("the Colonnade", "a hall of columns the river falls into", "dim", "the falls", (120, 35, -138, 20, "the Colonnade"), ("sea",))
G.district("the Cistern", "a forest of columns in knee-deep water", "dim blue", "the Drowned Throne", (-35, 0, FL, 30, "the Cistern"), ("sea", "undead"))
G.lair(-35, 60, FL, 30, "sea", "Giant Octopus", "arms among the columns")
G.district("the Flooded Streets", "a drowned town, its lanes canals", "blue fires along the causeways", "the Sunken Spire", (-190, -200, FL, 50, "the Flooded Streets"), ("sea", "undead"))
G.lair(-250, -260, FL, 30, "undead", "Rotting Corpse", "the town's people, still going about their errands", 6)
G.district("the Aqueducts", "channels of running water on two levels", "mostly dark", "the upper crossing", (-90, 270, FL, 40, "the Aqueducts"), ("ooze", "crawlers"))
G.lair(*go((AX0 + 6 * S, AY0 + 5 * S, FL)), 6, "ooze", "Mist Ooze", "something that has learned to look like the water")
G.district("the Salt Grottos", "caves crusted white, salt crystals alight", "blue", "the crystal roof", (-300, 30, FL, 30, "the Salt Grottos"), ("elementals",))
G.lair(*G_SALT[4], 7, "elementals", "Gem Elemental", "crystals that turn to face you")
G.district("the Sluice Works", "flood gates and reservoirs, each a step lower than the last", "blue fires", "the Great Sluice", None, ("constructs", "sea"))
G.lair(*SW[3], 14, "constructs", "Brass Hound", "the gate-dogs")
G.district("the Sunken Library", "stacks of stone shelves standing in black water", "pale lamps", "the Drowned Reading Room", None, ("oddities",))
G.lair(LBX0 + 120, (LBY0 + LBY1) / 2, FL - 1, 30, "oddities", "Forbidden Grimoire", "books that hunt by smell")
G.district("the Bathhouse", "pools in pillared halls, some still warm", "blue fires in steam", "the Great Bath", None, ("sea", "spirits"))
G.lair(*go(BH[7]), 10, "spirits", "Siren", "a voice in the steam")
G.district("the Tidal Caves", "sea caves with pools and drips", "dark", "the Pearl Grotto", None, ("sea",))
G.lair(pg[0], pg[1], pg[2], 10, "sea", "Spider Crab", "crabs with pearls for eyes")
G.rename({"Cistern": "the Cistern", "Streets": "the Flooded Streets", "Salt Grottos": "the Salt Grottos", "Sluice Works": "the Sluice Works", "Sunken Library": "the Sunken Library", "Tidal Caves": "the Tidal Caves", "Bathhouse": "the Bathhouse"})
G.d["joins"] += [["the Hundred Weirs", "the Spillway"]]
G.view("hundred-weirs", (486, 10, HW + 1.7), (486, 130, HW + 14))
G.view("spillway", (439.8, -50.1, HW + 1.9), (572, -90, HW))
G.view("court-of-tides", (CT4[0], -232, FL + 1.7), (CT4[0], -372, FL + 8))
G.view("moot", (330, -642, FL + 1.7), (330, -735, FL + 1))
G.finish("neverdeep-floor-4", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
