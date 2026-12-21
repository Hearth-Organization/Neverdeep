"""Writes Neverdeep's floor 12, the Hanging City (data/labyrinths/neverdeep-floor-12.json): about a mile across, a city
its people built on both walls of a rift too deep to see the bottom of, joined by bridges. Its people are long gone;
its lamps are not all out.

python3 floor12.py [neverdeep repo dir]

  The Toll Gate (west): the Jaw Stair from the Fossil Sea comes down to a gatehouse on the rift's west rim.
  The Rift (middle): a crack a third of a mile long and hundreds of feet deep, running north to south.
  The Hanging City (middle): houses built on ledges stepping down both walls of the Rift, joined along each wall by
      stairs and across it by rope bridges at every level, lamps in the windows. You can lose a whole day finding
      which bridge goes where.
  The Bell Bridge (middle): the one stone bridge across the Rift, a bell tower standing on it. The floor's landmark.
  The Undercroft (west): the city's cellars, a maze of carved rooms behind the west rim.
  The Lift Shafts (east): old shafts where cages once carried people down; one still has its chains.
  The Last Ledge (south): the lowest ledge of the city, where the Rift narrows; the Rift Stair goes down from it to
      floor 13.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Neverdeep, floor 12: the Hanging City", 0.8, 1212)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.12, 0.11, 0.12]
F.d["bounce"] = 0.7
F.d["haze"] = [0.07, 0.065, 0.08, 0.0018]
F.d["rock_tint"] = [0.55, 0.53, 0.58]
F.d["stone_tint"] = [0.86, 0.8, 0.72]
F.d["stone_scale"] = 1.2
rng = F.rng
r2 = random.Random(12121)
FL = -600.0
WARM = [1.0, 0.66, 0.36]


def fire(x, y, z, col=WARM):
    F.d["braziers"].append([x, y, z, *col])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


# ---------------- the Rift and the Hanging City (middle) ----------------
RX, RW, RL = 0.0, 46.0, 560.0           # the Rift runs north-south along x = RX, RW wide between its upper walls
TOPZ, DEEP = FL + 60, FL - 260
dig("the Rift", RX - RW / 2, -RL / 2, DEEP, RX + RW / 2, RL / 2, TOPZ)
F.add("blocks", {"what": "the Rift's walls, broken", "min": [RX - RW / 2 - 2, -RL / 2, DEEP], "max": [RX + RW / 2 + 2, RL / 2, TOPZ], "rough": 2.0})
LEVELS = [FL, FL - 24, FL - 48, FL - 72, FL - 96]
HOUSES = []
for li, z in enumerate(LEVELS):
    for side in (-1, 1):
        # a ledge cut back into the wall on this side: a street, houses behind it
        x0 = RX + side * (RW / 2 - 1)
        x1 = RX + side * (RW / 2 + 9)
        dig("a ledge street of the Hanging City", x0, -RL / 2 + 30, z, x1, RL / 2 - 30, z + 9)
        solid("a ledge street's floor", x0 - side * 5, -RL / 2 + 30, z - 2, x1, RL / 2 - 30, z)
        for y in range(int(-RL / 2 + 46), int(RL / 2 - 40), 22):
            yy = y + r2.uniform(-3, 3)
            w = r2.uniform(7, 10)
            hx0, hx1 = RX + side * (RW / 2 + 9), RX + side * (RW / 2 + 9 + r2.uniform(9, 14))
            dig("a house of the Hanging City", hx0, yy - w / 2, z, hx1, yy + w / 2, z + 6)
            dig("its door", hx0 - side * 0.5, yy - 0.9, z, hx0 + side * 1.2, yy + 0.9, z + 3)
            HOUSES.append((hx0, yy, z, side))
            if r2.random() < 0.6:
                fire((hx0 + hx1) / 2, yy, z)               # a lamp still burning inside
            if r2.random() < 0.3:
                F.d["torches"].append([x0 + side * 0.4, yy, z + 3.2])
        for y in range(int(-RL / 2 + 40), int(RL / 2 - 30), 40):
            fire(RX + side * (RW / 2 + 2), y + 10, z)        # lamps along the ledge's edge
        if li < len(LEVELS) - 1:                              # stairs down the wall to the next ledge
            for k, ys in enumerate((-RL / 2 + 60, 0 + side * 40, RL / 2 - 70)):
                y0 = ys + side * 10
                F.add("stairs", {"what": "a stair down the wall of the Hanging City", "from": [RX + side * (RW / 2 + 5), y0, z], "to": [RX + side * (RW / 2 + 5), y0 + 30, LEVELS[li + 1]], "width": 3, "height": 4})
    # rope bridges across the Rift at this level
    for y in r2.sample(range(int(-RL / 2 + 50), int(RL / 2 - 50), 20), 3):
        F.d["bridges"].append({"from": [RX - RW / 2 - 2, y, z], "to": [RX + RW / 2 + 2, y + r2.uniform(-8, 8), z], "width": 2.0})
F.places.append((RX, 0, FL - 48, 280, "the Hanging City", "Hanging City"))
F.places.append((RX, 0, DEEP, 20, "the Rift", "Rift"))
# what lights the Rift: a glow far down, the lamps of the city, glows along the top
F.d["glows"].append([RX, 0, DEEP + 40, 0.6, 0.7, 1.0, 3000, 260])
for y in range(int(-RL / 2 + 40), int(RL / 2), 80):
    F.d["glows"].append([RX, y, TOPZ - 10, *WARM, 900, 120])
F.d["mist"].append({"what": "haze rising out of the Rift", "center": [RX, 0, DEEP + 80], "half": [RW / 2, RL / 2, 60], "density": 0.008, "color": [0.6, 0.65, 0.8]})
F.d["ropes"] += [{"top": [RX + r2.uniform(-15, 15), y, TOPZ - 2], "length": r2.uniform(60, 180)} for y in range(-240, 241, 30)]

# ---------------- the Bell Bridge ----------------
BB = (RX, 0.0)
solid("the Bell Bridge", RX - RW / 2 - 4, -6, FL - 6, RX + RW / 2 + 4, 6, FL)
for k in range(9):                                         # the arch under it
    t = k / 8
    zz = FL - 6 - math.sin(math.pi * t) * -1 - 16 * (1 - math.sin(math.pi * t))
    solid("the Bell Bridge's arch", RX - RW / 2 + t * RW - 3, -6, zz, RX - RW / 2 + t * RW + 3, 6, FL - 5)
solid("the bell tower", BB[0] - 5, BB[1] - 5, FL, BB[0] + 5, BB[1] + 5, FL + 32)
dig("the bell tower's belfry", BB[0] - 4, BB[1] - 6, FL + 22, BB[0] + 4, BB[1] + 6, FL + 30)
dig("the bell tower's belfry", BB[0] - 6, BB[1] - 4, FL + 22, BB[0] + 6, BB[1] + 4, FL + 30)
dig("the bell tower's door", BB[0] - 1.5, BB[1] - 6, FL, BB[0] + 1.5, BB[1] + 6, FL + 4)
F.d["rocks"].append([BB[0], BB[1], FL + 26.5, 2.6, 0.02])   # the bell
for k in range(4):
    fire(BB[0] + (-1) ** k * 14, BB[1] + (2 if k < 2 else -2) * 2.5, FL)
F.d["glows"].append([BB[0], BB[1], FL + 26, *WARM, 500, 50])
F.places.append((BB[0], BB[1], FL, 20, "the Bell Bridge", "Bell Bridge"))

# ---------------- the Toll Gate and the Undercroft (west) ----------------
F.add("stairs", {"what": "the Jaw Stair, down from the Fossil Sea", "from": [-560, 0, FL + 30], "to": [-500, 0, FL], "width": 5, "height": 6})
TG = (-470.0, 0.0)
F.hall(TG[0], TG[1], FL, 50, 30, 14, "the Toll Gate", "Toll Gate")
F.d["arches"].append({"what": "the Toll Gate's arch", "at": [TG[0] + 24, 0, FL], "facing": [1, 0], "width": 6, "height": 9})
for dx in (-16, 0, 16):
    for sy in (-1, 1):
        fire(TG[0] + dx, sy * 11, FL)
F.places.append((TG[0], TG[1], FL, 25, "the Toll Gate", "Toll Gate"))
F.corridor((TG[0] + 25, 0, FL), (RX - RW / 2 - 9, 0, FL), 7.0, 10.0, "the High Street, from the Toll Gate to the Rift")
for x in range(int(TG[0] + 40), int(RX - RW / 2 - 10), 24):
    F.d["torches"] += [[x, 3.3, FL + 3.4], [x + 12, -3.3, FL + 3.4]]
UC = carved_grid(F, r2, -460, -440, 9, 7, 30, FL, "a cellar of the Undercroft", "Undercroft", width=4.0, height=5.0, room=0.35)
for x, y, z in UC:
    if r2.random() < 0.4:
        fire(x + 1.5, y + 1.5, z)
F.places.append((-340, -350, FL, 140, "the Undercroft", "Undercroft"))
VC = UC[31]                                                  # the Vaulted Cellar, the Undercroft's one big room
F.hall(VC[0], VC[1], FL, 30, 30, 9, "the Vaulted Cellar", "Undercroft")
for dx in (-8, 8):
    for dy in (-8, 8):
        F.d["pillars"].append({"at": [VC[0] + dx, VC[1] + dy, FL], "radius": 1.0, "height": 9})
for dx in (-12, 0, 12):
    for dy in (-12, 12):
        fire(VC[0] + dx, VC[1] + dy, FL)
F.d["rocks"] += [[VC[0] + r2.uniform(-10, 10), VC[1] + r2.uniform(-10, 10), FL + 0.6, r2.uniform(0.6, 1.0), 0.05] for _ in range(10)]   # old casks
connect(F, nearest(UC, (-340, -260)), (TG[0], -15, FL), carved=True, radius=2.6, wander=0)
connect(F, nearest(UC, (-220, -300)), (RX - RW / 2 - 9, -240, FL), carved=True, radius=2.6, wander=0)

# ---------------- the Lift Shafts (east) ----------------
LS = []
for k, (x, y) in enumerate([(260, -160), (300, 40), (250, 220), (380, -40)]):
    LS.append((x, y))
    dig("a lift shaft", x - 7, y - 7, FL - 140, x + 7, y + 7, FL + 30)
    F.add("rooms", {"what": "a lift shaft's landing", "at": [x, y - 12, FL + 5], "radius": 9, "rough": 0.1})
    solid("a lift landing's floor", x - 9, y - 22, FL - 6, x + 9, y - 7, FL)
    fire(x - 5, y - 10, FL)
    if k == 1:                                              # the one with its chains and cage still hanging
        F.d["ropes"] += [{"top": [x + dx, y + dy, FL + 29], "length": 60} for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3))]
        solid("the lift cage's floor", x - 4, y - 4, FL - 32, x + 4, y + 4, FL - 31)
        solid("the lift cage's roof", x - 4, y - 4, FL - 25, x + 4, y + 4, FL - 24)
        F.d["glows"].append([x, y, FL - 28, *WARM, 200, 20])
    F.d["glows"].append([x, y, FL - 120, 0.6, 0.7, 1.0, 400, 60])
for i, j in maze(r2, [(x, y, FL) for x, y in LS], extra=0.3, max_len=260):
    F.tunnel((LS[i][0], LS[i][1] - 14, FL), (LS[j][0], LS[j][1] - 14, FL), radius=3.0, carved=True, wander=6)
F.places.append((310, 20, FL, 150, "the Lift Shafts", "Lift Shafts"))
F.corridor((RX + RW / 2 + 9, 30, FL), (LS[1][0], LS[1][1] - 14, FL), 6.0, 9.0, "the Lift Road")

# ---------------- the Last Ledge (south), and the Rift Stair down ----------------
LL = (RX, -RL / 2 + 20)
dig("the Last Ledge", RX - 30, LL[1] - 30, LEVELS[-1], RX + 30, LL[1] + 10, LEVELS[-1] + 14)
solid("the Last Ledge's floor", RX - 30, LL[1] - 30, LEVELS[-1] - 4, RX + 30, LL[1] + 10, LEVELS[-1])
for a in range(0, 360, 45):
    fire(LL[0] + math.cos(math.radians(a)) * 18, LL[1] - 10 + math.sin(math.radians(a)) * 12, LEVELS[-1])
F.add("stairs", {"what": "the Rift Stair, down to floor 13", "from": [RX, LL[1] - 26, LEVELS[-1]], "to": [RX, LL[1] - 80, LEVELS[-1] - 40], "width": 4, "height": 5})
F.places.append((LL[0], LL[1] - 10, LEVELS[-1], 25, "the Last Ledge", "Last Ledge"))
F.places.append((RX, LL[1] - 80, LEVELS[-1] - 40, 6, "the Rift Stair: the way down to floor 13", "Last Ledge"))

# ---------------- views for pictures ----------------
F.d["views"].update({
    "toll-gate": {"eye": [TG[0] - 20, 0, FL + 1.7], "look": [TG[0] + 30, 0, FL + 4]},
    "hanging-city": {"eye": [RX - RW / 2 + 2, -170, FL - 42], "look": [RX + RW / 2 + 6, -100, FL - 52], "float": True},
    "bell-bridge": {"eye": [RX - RW / 2 - 6, -60, FL + 2], "look": [RX, 0, FL + 14], "float": True},
    "rift-deep": {"eye": [RX, -120, FL - 30], "look": [RX, 60, FL - 120], "float": True},
    "undercroft": {"eye": [VC[0] - 13, VC[1] - 4, FL + 1.7], "look": [VC[0] + 6, VC[1] + 4, FL + 3]},
    "lift-shaft": {"eye": [LS[1][0] + 2, LS[1][1] - 9, FL + 5], "look": [LS[1][0], LS[1][1] + 3, FL - 40], "float": True},
    "last-ledge": {"eye": [RX + 6, LL[1] - 22, LEVELS[-1] + 2], "look": [RX, LL[1] + 120, LEVELS[-1] + 45], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-12.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
