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
F.solid = True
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
RX, RW, RL = 0.0, 46.0, 820.0           # the Rift runs north-south along x = RX, RW wide between its upper walls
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
            for k, ys in enumerate((-RL / 2 + 60, 0 + side * 40, RL / 2 - 100)):
                y0 = ys + side * 10
                F.add("stairs", {"what": "a stair down the wall of the Hanging City", "from": [RX + side * (RW / 2 + 5), y0, z], "to": [RX + side * (RW / 2 + 5), y0 + 46, LEVELS[li + 1]], "width": 3, "height": 4})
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

# ---------------- the Old Quarter (north-west): the first houses, cut into a hill of rock ----------------
OQ = cave_maze(F, r2, (-760, 260, -180, 760), FL, 16, 100, 18, 30, "a court of the Old Quarter", "Old Quarter", rough=0.12, zvar=1.5, height=0.8)
for x, y, z, r in OQ:
    for k in range(r2.randint(3, 5)):                       # houses cut into the court's walls, doors toward its middle
        a = r2.uniform(0, 2 * math.pi)
        hx, hy = x + math.cos(a) * (r + 4), y + math.sin(a) * (r + 4)
        dig("a house of the Old Quarter", hx - 4, hy - 4, z, hx + 4, hy + 4, z + 5)
        dig("its door", x + math.cos(a) * (r - 2) - 1, y + math.sin(a) * (r - 2) - 1, z, hx + 1, hy + 1, z + 3)
        if r2.random() < 0.5:
            fire(hx, hy, z)
    fire(x, y, z)
    F.d["glows"].append([x, y, z + r * 0.6, *WARM, 300, r * 1.4])
F.places.append((-470, 510, FL, 260, "the Old Quarter", "Old Quarter"))
connect(F, nearest(OQ, (-180, 300))[:3], (RX - RW / 2 - 9, 300, FL), carved=True, radius=3.0, wander=4)
connect(F, nearest(OQ, (-460, 260))[:3], (TG[0], 15, FL), carved=True, radius=3.0, wander=4)

# ---------------- the Pulley Works (north-east): the great wheels that raised the city's cages ----------------
PW = (420.0, 560.0)
F.hall(PW[0], PW[1], FL, 120, 90, 40, "the Pulley Works", "Pulley Works")
for k, (dx, dy) in enumerate([(-30, -20), (30, -20), (-30, 20), (30, 20)]):
    cx, cy = PW[0] + dx, PW[1] + dy
    for j in range(32):                                     # a wheel standing in the x-z plane
        a = j * 2 * math.pi / 32
        F.add("blocks", {"what": "a pulley wheel's rim", "min": [cx + math.cos(a) * 11 - 1.1, cy - 1.2, FL + 14 + math.sin(a) * 11 - 1.1], "max": [cx + math.cos(a) * 11 + 1.1, cy + 1.2, FL + 14 + math.sin(a) * 11 + 1.1], "fill": True})
    solid("a pulley wheel's hub", cx - 2, cy - 2, FL + 12, cx + 2, cy + 2, FL + 16)
    for sy in (-1, 1):
        solid("a pulley wheel's post", cx - 1.5, cy + sy * 3 - 1, FL - 1, cx + 1.5, cy + sy * 3 + 1, FL + 16)
    F.d["ropes"].append({"top": [cx + 11, cy, FL + 14], "length": 14})
    fire(cx - 12, cy + 4, FL)
for k in range(3):
    F.d["glows"].append([PW[0] - 40 + k * 40, PW[1], FL + 34, *WARM, 1200, 90])
F.places.append((PW[0], PW[1], FL, 60, "the Pulley Works", "Pulley Works"))
connect(F, (RX + RW / 2 + 9, 380, FL), (PW[0] - 60, PW[1] - 20, FL), carved=True, radius=3.4, wander=4)
connect(F, (LS[2][0], LS[2][1] - 14, FL), (PW[0], PW[1] - 45, FL), carved=True, radius=3.0, wander=4)

# ---------------- the Ash Gardens (south-east): where the city grew its food ----------------
AG = (440.0, -560.0)
F.cave(AG[0], AG[1], FL, 170, "the Ash Gardens", "Ash Gardens", rough=0.2, height=50)
for i in range(-6, 7):                                       # terraced beds in rows, walls between
    y = AG[1] + i * 22
    hw = math.sqrt(max(150 ** 2 - (i * 22) ** 2, 0))
    solid("a garden bed's wall", AG[0] - hw, y - 0.6, FL - 1, AG[0] + hw, y + 0.6, FL + 1.0)
    for x in range(int(AG[0] - hw + 6), int(AG[0] + hw - 6), 5):
        if r2.random() < 0.7:
            h = r2.uniform(1.0, 2.2)
            F.d["mushrooms"].append([x + r2.uniform(-1, 1), y + 11 + r2.uniform(-3, 3), FL, round(h, 2), round(h * 0.5, 2), 0.95, 0.6, 0.3])
    fire(AG[0] - hw + 4, y + 11, FL)
    fire(AG[0] + hw - 4, y + 11, FL)
for k in range(5):
    a = k * 2 * math.pi / 5
    F.d["glows"].append([AG[0] + math.cos(a) * 80, AG[1] + math.sin(a) * 80, FL + 40, *WARM, 1300, 150])
F.places.append((AG[0], AG[1], FL, 170, "the Ash Gardens", "Ash Gardens"))
connect(F, (LS[0][0], LS[0][1] - 14, FL), (AG[0], AG[1] + 165, FL), carved=False, radius=3.4)
connect(F, (RX + RW / 2 + 9, -360, FL), (AG[0] - 165, AG[1] + 40, FL), carved=True, radius=3.0, wander=4)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "toll-gate": {"eye": [TG[0] - 20, 0, FL + 1.7], "look": [TG[0] + 30, 0, FL + 4]},
    "hanging-city": {"eye": [RX - RW / 2 + 2, -170, FL - 42], "look": [RX + RW / 2 + 6, -100, FL - 52], "float": True},
    "bell-bridge": {"eye": [RX - RW / 2 - 6, -60, FL + 2], "look": [RX, 0, FL + 14], "float": True},
    "rift-deep": {"eye": [RX, -120, FL - 30], "look": [RX, 60, FL - 120], "float": True},
    "undercroft": {"eye": [VC[0] - 13, VC[1] - 4, FL + 1.7], "look": [VC[0] + 6, VC[1] + 4, FL + 3]},
    "lift-shaft": {"eye": [LS[1][0] + 2, LS[1][1] - 9, FL + 5], "look": [LS[1][0], LS[1][1] + 3, FL - 40], "float": True},
    "old-quarter": {"eye": [OQ[3][0] - OQ[3][3] * 0.6, OQ[3][1], FL + 2], "look": [OQ[3][0] + 10, OQ[3][1], FL + 3], "float": True},
    "pulley-works": {"eye": [PW[0] - 55, PW[1] - 38, FL + 1.7], "look": [PW[0], PW[1], FL + 12]},
    "ash-gardens": {"eye": [AG[0] - 30, AG[1] - 140, FL + 6], "look": [AG[0], AG[1], FL + 2], "float": True},
    "last-ledge": {"eye": [RX + 6, LL[1] - 22, LEVELS[-1] + 2], "look": [RX, LL[1] + 120, LEVELS[-1] + 45], "float": True},
})
out = f"{REPO}/data/labyrinths/neverdeep-floor-12.json"
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"undead": ["Blood", "Gravemage", "Bone", "Rot"], "spirits": ["Noise", "Haunt", "Fallen", "Pact"], "oddities": ["Glass", "Dark"], "crawlers": ["Weaver", "Hunter"], "constructs": ["Strings", "Hoard", "Gears"], "monster-folk": ["Underdark"], "goblin-kin": ["Knife", "Hex"], "plants": ["Spore", "Maw"], "beasts": ["Ratkin", "Wing"]}
G.facing_in, G.came_from = 0, "neverdeep-floor-11"
G.campers = [("innkeeper", "elf"), ("tailor", "human"), ("trader", "demon")]
START = (-557, 0, FL + 28.5)
go = G.bend([(-460, -440, -220, -260, 11, 150)], hold=[(VC[0], VC[1], 24)])
for q in [q for q in G.d["stairs"] if q["what"] == "a stair down the wall of the Hanging City"]:   # where each comes out through the street's roof, built on down to the street
    a_, c_ = q["from"], q["to"]; t_ = 1 - 10.2 / (a_[2] - c_[2]); top_ = [a_[i] + (c_[i] - a_[i]) * t_ for i in range(3)]
    G.steps(top_, c_, 3, c_[2], "a stair down the wall of the Hanging City, its last flight", landing=0.5)
PLUM, LAMP = [0.75, 0.4, 0.95], [1.0, 0.74, 0.42]

# ---- the Playhouse (south-west): the city's theatre, still between acts; the guardian's hall
G.district("the Playhouse", "a round theatre 430 ft across cut in the rock, nine rows of stone seats stepping down to a lit stage", "dark in the seats, bright on the stage", "the Stage", (-560, -700, FL, 60, "the Playhouse"), ("constructs", "spirits"))
PH_ = (-560, -700)
G.cavern(FL, [(PH_[0], PH_[1], 64, 46)], "the Playhouse", rough=0.06, label=False)
G.dig(PH_[0] - 44, PH_[1] - 30, FL - 7.2, PH_[0] + 44, PH_[1] + 34, FL + 2, "the Playhouse's pit")
G.fill(PH_[0] - 46, PH_[1] - 32, FL - 11, PH_[0] + 46, PH_[1] + 36, FL - 7.2, "the Playhouse's pit: its floor")
for k in range(9):   # the rows, stepping down to the pit from the north, curved by their ends coming forward
    y = PH_[1] + 34 - k * 4.0; w = 44
    G.fill(PH_[0] - w, y - 4.0, FL - 9, PH_[0] + w, y, FL - 0.8 * k, "a row of the Playhouse's seats", built=True)
    for e in (-1, 1): G.fill(PH_[0] + e * 44, y - 4.0, FL - 9, PH_[0] + e * (30 - k), y - 6.0, FL - 0.8 * k, "a row of the Playhouse's seats", built=True)
G.fill(PH_[0] - 26, PH_[1] - 32, FL - 8, PH_[0] + 26, PH_[1] - 12, FL - 5.8, "the Stage", built=True)
G.fill(PH_[0] - 7, PH_[1] - 12, FL - 8, PH_[0] + 7, PH_[1] - 10.4, FL - 6.5, "the Stage's step", built=True)
for e in (-1, 1): G.put("pillars", {"at": [PH_[0] + e * 28, PH_[1] - 14, FL - 7], "radius": 2.0, "height": 26}); G.put("glows", [PH_[0] + e * 18, PH_[1] - 14, FL + 6, *LAMP, 900, 50, 0])
G.fill(PH_[0] - 30, PH_[1] - 16, FL + 14, PH_[0] + 30, PH_[1] - 13, FL + 20, "the Stage's arch", built=True)
for k in range(9): G.put("braziers", [PH_[0] - 24 + k * 6, PH_[1] - 12.8, FL - 5.8, *LAMP])
G.roof_light(PH_[0], PH_[1] + 10, FL + 38, PLUM, 200, 90)
G.guardian(PH_[0], PH_[1] - 23, FL - 5.8, 24, "the Leading Role, a Grand Puppeteer with a part for everyone who comes in", "constructs", "the Stage of the Playhouse")
G.way([(-560, -612, FL), (-558, -640, FL), (-560, -664, FL)], "the Playhouse's foyer passage", cut=True, width=6, hgt=7, lamps=LAMP, gap=16)
G.vaulted(-560, -590, FL, 60, 44, 16, "the Foyer", along="x", bay=12)
q = go(nearest(UC, (-460, -440))); G.way([(-540, -568, FL), (-530, -530, FL), (-500, -480, FL), q], "the theatregoers' stairless short cut, up into the Undercroft", cut=True, width=4, hgt=5, lamps=LAMP, gap=30)
G.way([(-534, -596, FL), (-440, -600, FL), (-300, -560, FL), (-140, -470, FL), (-34, -372, FL)], "Curtain Street, from the Rift to the Playhouse", cut=True, width=5, hgt=6.5, lamps=LAMP, gap=30)
G.nook([(PH_[0] - 50, PH_[1] + 30, FL), (-640, -664, FL), (-664, -690, FL + 2), (-660, -716, FL + 2)], "the prompter's copy, with your name in it", PLUM)

# ---- the Under-Ledges (east, below): where the lift shafts went; the dark half of the city
Z2 = LEVELS[3]   # 236 ft down the Rift's east wall
G.district("the Under-Ledges", "a black street 900 ft long cut behind the east wall, 240 ft down, doors on one side and no lamps", "truly dark", "the Shut Market", (200, -20, Z2, 50, "the Under-Ledges"), ("undead", "monster-folk", "crawlers"))
G.way([(RX + RW / 2 + 6, 120, Z2), (60, 118, Z2), (110, 100, Z2), (150, 60, Z2)], "a crack in the wall of the Hanging City", cut=True, width=3, hgt=4.5)
G.way([(150, 60, Z2), (156, 0, Z2), (150, -80, Z2), (160, -170, Z2), (150, -210, Z2)], "the Under-Street", cut=True, width=6, hgt=7)
for k in range(9):
    y = 40 - k * 28; G.dig(156, y - 5, Z2, 172, y + 5, Z2 + 5, "a house of the Under-Ledges"); G.dig(150, y - 0.9, Z2, 157, y + 0.9, Z2 + 2.8, "a door on the Under-Street")
    if k % 3 == 1: G.put("remains", [165, y + 2, Z2 + 0.4]); G.put("remains", [167, y - 2, Z2 + 0.4])
G.vaulted(110, -160, Z2, 60, 76, 20, "the Shut Market", along="y", bay=14, lamps=None); G.way([(158, -160, Z2), (138, -160, Z2)], "the Shut Market's gate", cut=True, width=6, hgt=7)
for k in range(8): G.put("stalls", {"at": [94 + (k % 2) * 30, -186 + (k // 2) * 16, Z2], "facing": [1 if k % 2 == 0 else -1, 0], "width": 3.2, "color": [[0.3, 0.2, 0.34], [0.22, 0.2, 0.26], [0.34, 0.18, 0.2]][k % 3]})
G.lair(110, -150, Z2, 26, "undead", "Vampire Prince", "the market opens when it wakes, and nobody sells anything", 7)
G.way([(150, -210, Z2), (120, -260, Z2), (70, -290, Z2), (RX + RW / 2 + 6, -300, Z2)], "the Under-Street's far end", cut=True, width=3, hgt=4.5)
G.nook([(164, -176, Z2), (200, -190, Z2), (224, -170, Z2 - 3), (244, -176, Z2 - 3)], "the Night Market's strongbox: coins for a country that drowned", PLUM)

# ---- the Chapel of the Long Fall (north): built out over the drop
G.district("the Chapel of the Long Fall", "a narrow vaulted chapel 330 ft long at the Rift's north end, no far wall, only the drop", "violet and gold", "the Open Window", (0, 500, FL, 40, "the Chapel of the Long Fall"), ("spirits", "undead"))
CF = (0, 484)
G.vaulted(CF[0], CF[1], FL, 40, 96, 34, "the Chapel of the Long Fall", along="y", bay=14, lamps=[0.85, 0.5, 1.0], every=1)
G.dig(-9, 404, FL, 9, 440, FL + 20, "the Open Window"); G.fill(-10, 424, FL - 4, 10, 442, FL, "the chapel's last step", built=True)
G.dais(CF[0], CF[1] + 36, FL, 20, 12, 3, "the Chapel's altar step"); G.fill(-3, CF[1] + 36, FL, 3, CF[1] + 38.4, FL + 2.1, "the altar", built=True)
G.put("crystals", {"at": [0, CF[1] + 41, FL + 1], "count": 9, "size": 2.4, "color": PLUM}); G.roof_light(0, CF[1] + 20, FL + 26, PLUM, 700, 80)
G.lair(0, CF[1] + 10, FL, 16, "spirits", "Black Wing", "a congregation of those who jumped, and flew", 2)
G.way([(18, 470, FL), (60, 460, FL), (74, 420, FL), (60, 380, FL), (RX + RW / 2 + 7, 366, FL)], "the bride's passage, from the east ledge to the Chapel", cut=True, width=3.4, lamps=[0.85, 0.5, 1.0], gap=24)
G.way([(-18, 500, FL), (-70, 520, FL), (-120, 600, FL), tuple(nearest(OQ, (-180, 700))[:3])], "the mourners' passage, from the Old Quarter to the Chapel", cut=True, width=3.4, lamps=LAMP, gap=30)

# ---- a place to sleep: the last inn
G.district("the Last Inn", "a carved common room with its fire lit and its beds made", "firelit", "the hearth", None, ())
G.vaulted(-160, 110, FL, 34, 26, 10, "the Last Inn", along="x", bay=9); G.way([(-160, 98, FL), (-160, 60, FL), (-162, 3, FL)], "the Last Inn's lane", cut=True, width=3.4, lamps=LAMP, gap=16)
G.camp(-164, 112, FL, "the Last Inn, a safe camp", seats=4)
G.shortcut([(-34, 210, FL), (-80, 200, FL), (-130, 160, FL), (-150, 120, FL)], "the inn's cellar door", "bolted on the inn's side", cut=True, width=2.8)

G.exit(RX, LL[1] - 78, LEVELS[-1] - 40, "the Rift Stair, at the Last Ledge", "floor 13", ("the stage-winch behind the Playhouse's curtain, that lifts the gate at the Last Ledge", (PH_[0] + 22, PH_[1] - 28, FL - 5.8)), facing=270)
G.d["unreached"] += [{"box": [RX - RW / 2 - 8, -RL / 2 - 6, RX + RW / 2 + 8, RL / 2 + 6], "above": FL + 12, "why": "pockets high in the Rift's broken walls"}]
G.d["unreached"] += [{"box": [RX - RW / 2 - 6, -RL / 2 - 4, RX + RW / 2 + 6, RL / 2 + 4], "below": LEVELS[-1] - 3, "why": "the Rift: a deadly drop"}]
for x, y in LS: G.d["unreached"].append({"box": [x - 9, y - 9, x + 9, y + 9], "below": FL - 3, "why": "a lift shaft: a deadly drop"})

# ---- who lives where
G.district("the Toll Gate", "a gate hall with nobody to pay", "firelit", "the arch", None, ())
G.district("the Hanging City", "five streets cut one under another into both walls of a rift, houses behind them", "lamplit", "the Rift", None, ("monster-folk", "undead", "goblin-kin"))
G.lair(RX - RW / 2 - 5, -120, LEVELS[2], 6, "goblin-kin", "Oni Assassin", "a street that pays rent to one door")
G.lair(RX + RW / 2 + 5, 180, LEVELS[4], 6, "monster-folk", "Sovereign of the Underdark", "the lowest street has a queen")
G.district("the Bell Bridge", "an arched bridge over the Rift with a tower in its middle", "lamplit", "the Bell", None, ())
G.district("the Undercroft", "a maze of cellars, some still stocked", "mostly dark", "the Vaulted Cellar", None, ("beasts", "crawlers"))
G.lair(VC[0], VC[1], FL, 11, "beasts", "Undercity Boss", "it owns the casks and the air")
G.district("the Lift Shafts", "four shafts into the dark, one cage still on its chains", "dim", "the hung cage", None, ("constructs", "beasts"))
G.lair(LS[3][0], LS[3][1] - 16, FL, 6, "constructs", "String Lord", "it holds up the cage, for now")
G.district("the Old Quarter", "courts of the first houses, cut into a hill of rock", "lamplit", "the biggest court", None, ("undead", "oddities"))
G.lair(*OQ[5][:3], 18, "oddities", "Mirror Sovereign", "every window has the same face in it")
G.lair(*OQ[11][:3], 18, "undead", "Elder Lich", "the oldest householder, still paying his taxes")
G.district("the Pulley Works", "a hall of standing wheels that raised the city's cages", "firelit", "the four wheels", None, ("constructs",))
G.lair(PW[0], PW[1], FL, 24, "constructs", "Machine Herald", "it will take you up, or down, but not back")
G.district("the Ash Gardens", "terraced beds under a black roof, mushrooms gone wild in them", "orange, from the caps", "the beds", None, ("plants",))
G.lair(AG[0] + 20, AG[1] - 60, FL, 28, "plants", "Mycelium Mind", "the garden, all of it")
G.district("the Last Ledge", "the lowest platform of the city, and the stair at its edge", "firelit", "the stair", None, ())
G.rename({"Rift": "the Hanging City", "Hanging City": "the Hanging City", "Bell Bridge": "the Bell Bridge", "Toll Gate": "the Toll Gate", "Undercroft": "the Undercroft", "Lift Shafts": "the Lift Shafts", "Last Ledge": "the Last Ledge", "Old Quarter": "the Old Quarter", "Pulley Works": "the Pulley Works", "Ash Gardens": "the Ash Gardens"})
G.view("playhouse", (PH_[0] + 6, PH_[1] + 28, FL + 1.7), (PH_[0], PH_[1] - 22, FL - 2))
G.view("under-street", (150, 40, Z2 + 1.7), (156, -40, Z2 + 1.6), "torch")
G.view("chapel-long-fall", (0, CF[1] + 26, FL + 2.6), (0, 380, FL + 3))
G.finish("neverdeep-floor-12", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
