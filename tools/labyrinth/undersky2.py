"""Writes Undersky's floor 2, the Falling Halls (data/labyrinths/undersky-floor-2.json): about a mile across, where the
rivers that fell through the Sky Wells gather and fall again, further, into the deep.

python3 undersky2.py [neverdeep repo dir]

  The Plunge Pool (south): the river from the Plunge lands here in a pool of spray, the stair from floor 1 beside it.
  The Great Fall (middle): a cavern 300 ft tall where a river bursts from a cleft high in the far wall and falls the
      whole height into a gorge; one stone bridge crosses the gorge in front of it. The floor's landmark.
  The Stone Forest (west): a cavern of limestone pillars standing close as trees, paths winding between them.
  The Mist Terraces (east): pools stepping down the cavern floor one below the other, each spilling into the next.
  The Hermit's Rest (north): a chapel cut beside an underground stream, a footbridge and lamps that never go out.
  The Sinkholes (north-east): caves whose floors fall away into pits, ropes hanging down into them.
  The Windstair (north-west): a tall cleft climbed by ladders and ledges, the wind roaring up it.
  The Cataract Stair (north): a stair down beside a cascade, the way down to floor 3.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Undersky, floor 2: the Falling Halls", 0.8, 9002)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms", "stalls", "garlands"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.16, 0.17, 0.18]
F.d["bounce"] = 0.9
F.d["haze"] = [0.4, 0.45, 0.5, 0.0012]
F.d["rock_tint"] = [0.74, 0.7, 0.64]
F.d["stone_tint"] = [0.84, 0.8, 0.74]
F.d["stone_scale"] = 1.2
r2 = random.Random(90022)
FL = -130.0
DAY = [0.9, 0.96, 1.0]
LAMP = [1.0, 0.76, 0.45]
MOSS = [0.5, 1.0, 0.55]
SPRAY = [0.85, 0.92, 1.0]
WATER = [0.4, 0.75, 1.0]


def fire(x, y, z, col=LAMP):
    F.d["braziers"].append([x, y, z, *col])


def glow(x, y, z, col, inten, reach):
    F.d["glows"].append([x, y, z, *col, inten, reach])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]})


def water(what, x, y, z, sx, sy):
    F.d["pools"].append({"what": what, "center": [x, y, z], "size": [sx, sy]})


def fall(what, x, y, top, bottom, width):
    F.add("falls", {"what": what, "top": [x, y, top], "bottom": bottom, "width": width})
    F.d["mist"].append({"what": "spray", "center": [x, y, bottom + 4], "half": [width * 1.4, width * 1.4, 5], "density": 0.015, "color": SPRAY})


# ---------------- the Plunge Pool (south) ----------------
PP = (-10.0, -680.0)
F.cave(PP[0], PP[1], FL, 40, "the Plunge Pool", "Plunge Pool", rough=0.25, height=40, level=False)
F.add("rooms", {"what": "the Plunge Pool's shaft", "at": [PP[0] - 6, PP[1] + 4, FL + 60], "radius": 9, "rough": 0.2})
F.add("rooms", {"what": "the Plunge Pool's shaft", "at": [PP[0] - 6, PP[1] + 4, FL + 76], "radius": 7, "rough": 0.2})
solid("the pool's floor", PP[0] - 60, PP[1] - 60, FL - 60, PP[0] + 60, PP[1] + 60, FL - 4)
water("the Plunge Pool", PP[0] - 6, PP[1] + 4, FL - 2, 60, 60)
fall("the river from the Plunge", PP[0] - 6, PP[1] + 4, FL + 82, FL - 2, 5)
solid("the pool's ledge", PP[0] + 12, PP[1] - 40, FL - 4, PP[0] + 44, PP[1] + 40, FL)
F.add("stairs", {"what": "the Plunge Stair, down from the Sky Wells", "from": [22.0, -630.0, FL + 4], "to": [22.0, -654.0, FL], "width": 5, "height": 7})
F.places.append((22.0, -630.0, FL + 4, 6, "the Plunge Stair: the way up to floor 1", "Plunge Pool"))
fire(PP[0] + 30, PP[1] - 10, FL)
fire(PP[0] + 30, PP[1] + 20, FL)
glow(PP[0] - 6, PP[1] + 4, FL + 2, WATER, 600, 40)
glow(PP[0] + 10, PP[1], FL + 30, DAY, 700, 50)
F.places.append((PP[0], PP[1], FL, 40, "the Plunge Pool", "Plunge Pool"))

# ---------------- the Great Fall (middle) ----------------
GF = (0.0, -60.0)
GW, GL, GZ = 220.0, 260.0, 92.0                 # the cavern: 220 by 260 m, 92 m (300 ft) to the roof
for i in range(-2, 3):                          # dug as stacked balls so the walls are rough rock, not cut stone
    for j in range(-2, 3):
        for z in (FL + 18, FL + 52, FL + 76):
            F.add("rooms", {"what": "the Great Fall's cavern", "at": [GF[0] + i * 40 + r2.uniform(-6, 6), GF[1] + j * 46 + r2.uniform(-6, 6), z], "radius": 34 if z < FL + 70 else 26, "rough": 0.22})
solid("the Great Fall's floor", GF[0] - GW / 2 - 20, GF[1] - GL / 2 - 20, FL - 40, GF[0] + GW / 2 + 20, GF[1] + GL / 2 + 20, FL)
GY = GF[1] + 40                                 # the gorge runs east to west across the cavern
dig("the gorge", GF[0] - GW / 2 - 30, GY - 18, FL - 120, GF[0] + GW / 2 + 30, GY + 18, FL + 1)
for k in range(12):                             # its walls broken up with boulders so they aren't flat
    F.d["rocks"].append([GF[0] - GW / 2 + k * 20, GY + r2.choice((-19, 19)), FL - r2.uniform(5, 60), r2.uniform(4, 8), 0.4])
water("the river at the gorge's foot", GF[0], GY, FL - 110, GW + 60, 36)
FX, FY = GF[0], GF[1] + GL / 2 - 4              # the cleft high in the north wall the river bursts from
dig("the cleft", FX - 8, FY - 6, FL + 70, FX + 8, FY + 40, FL + 84)
water("the river in the cleft", FX, FY + 18, FL + 70.4, 16, 44)
fall("the Great Fall", FX, FY - 4, FL + 71, FL - 110, 20)
for side in (-1, 1):                            # two lesser falls from cracks either side
    dig("a crack", FX + side * 50 - 4, FY - 8, FL + 50, FX + side * 50 + 4, FY + 20, FL + 58)
    fall("a lesser fall", FX + side * 50, FY - 8, FL + 51, FL - 110, 6)
F.d["rocks"].append([FX, FY - 2, FL + 40, 9, 0.35])       # a ledge the water breaks on half-way down
dig("the fall's channel to the gorge", FX - 10, GY, FL - 110, FX + 10, FY, FL + 1)
F.d["mist"].append({"what": "spray from the Great Fall", "center": [FX, GY + 10, FL + 10], "half": [40, 30, 30], "density": 0.012, "color": SPRAY})
F.add("bridges", {"what": "the Spray Bridge, the one way across the gorge", "from": [GF[0] - 30, GY - 22, FL], "to": [GF[0] - 30, GY + 22, FL], "width": 4.0})
solid("the Spray Bridge's span", GF[0] - 33, GY - 22, FL - 2.5, GF[0] - 27, GY + 22, FL)
for k in range(4):
    fire(GF[0] - 34 + (k % 2) * 8, GY - 24 + (k // 2) * 48, FL)
for k in range(8):                              # the cavern is lit by the water itself, and by lamps on the rims
    glow(GF[0] - GW / 2 + 20 + k * 26, GY, FL - 60, WATER, 1200, 60)
    glow(GF[0] - GW / 2 + 20 + k * 26, GF[1] - GL / 2 + 30, FL + 50, DAY, 1800, 90)
    glow(GF[0] - GW / 2 + 20 + k * 26, FY - 30, FL + 40, SPRAY, 1500, 80)
    fire(GF[0] - GW / 2 + 20 + k * 26, GY - 26, FL)
glow(FX, FY - 20, FL + 70, DAY, 2600, 110)
glow(FX, GY, FL - 20, SPRAY, 2000, 90)
F.places.append((GF[0], GF[1], FL, 140, "the Great Fall", "Great Fall"))

# ---------------- the Stone Forest (west) ----------------
SFo = (-540.0, -100.0)
F.cave(SFo[0], SFo[1], FL, 150, "the Stone Forest", "Stone Forest", rough=0.22, height=40)
rs = random.Random(9031)
for x, y in scatter(rs, (SFo[0] - 135, SFo[1] - 135, SFo[0] + 135, SFo[1] + 135), 140, 15):
    if math.hypot(x - SFo[0], y - SFo[1]) > 128:
        continue
    h = rs.uniform(14, 34)                      # limestone columns: a spire up from the floor meeting one down from the roof
    rad = rs.uniform(2.2, 4.5)
    F.d["spires"].append({"at": [x, y, FL], "height": h, "radius": rad})
    F.d["spires"].append({"at": [x + rs.uniform(-0.6, 0.6), y + rs.uniform(-0.6, 0.6), FL + 42], "height": 42 - h * 0.8, "radius": rad * 0.9, "down": True})
for k in range(16):
    a = k / 16 * math.tau
    d = 40 + (k % 3) * 30
    fire(SFo[0] + math.cos(a) * d, SFo[1] + math.sin(a) * d, FL)
    glow(SFo[0] + math.cos(a) * d, SFo[1] + math.sin(a) * d, FL + 30, MOSS if k % 4 == 0 else DAY, 500, 50)
F.places.append((SFo[0], SFo[1], FL, 140, "the Stone Forest", "Stone Forest"))

# ---------------- the Mist Terraces (east) ----------------
MT = (520.0, -150.0)
F.cave(MT[0], MT[1], FL, 120, "the Mist Terraces", "Mist Terraces", rough=0.22, height=60, level=False)
dig("the Terraces' hollow", MT[0] - 105, MT[1] - 105, FL - 34, MT[0] + 105, MT[1] + 105, FL + 1)
solid("the Terraces' bed", MT[0] - 105, MT[1] - 105, FL - 60, MT[0] + 105, MT[1] + 105, FL - 32)
water("the lowest pool", MT[0] + 80, MT[1] - 80, FL - 31.5, 60, 60)
for k in range(8):                              # terraces stepping down from north-west to south-east
    tz = FL - 4 * k
    cx, cy = MT[0] - 70 + k * 20, MT[1] + 70 - k * 20
    rr = 40 - k * 1.5
    solid("a terrace", cx - rr, cy - rr, FL - 40, cx + rr, cy + rr, tz - 1)
    water("a terrace pool", cx, cy, tz - 1.5, rr * 1.7, rr * 1.7)
    F.d["rocks"].append([cx + rr * 0.7, cy - rr * 0.7, tz - 1.2, rr * 0.25, 0.3])
    if k < 7:
        fall("water spilling to the next terrace", cx + rr * 0.6, cy - rr * 0.6, tz - 1.4, tz - 5.4, 6)
    glow(cx, cy, tz + 2, WATER, 400, 30)
for k in range(10):
    glow(MT[0] + r2.uniform(-90, 90), MT[1] + r2.uniform(-90, 90), FL + 40, DAY, 600, 60)
F.d["mist"].append({"what": "mist over the terraces", "center": [MT[0], MT[1], FL - 10], "half": [90, 90, 8], "density": 0.01, "color": SPRAY})
F.places.append((MT[0], MT[1], FL, 110, "the Mist Terraces", "Mist Terraces"))

# ---------------- the Hermit's Rest (north) ----------------
HR = (-80.0, 470.0)
F.cave(HR[0], HR[1], FL, 60, "the Hermit's Rest", "Hermit's Rest", rough=0.22, height=30)
dig("the stream's bed", HR[0] - 70, HR[1] - 6, FL - 3, HR[0] + 70, HR[1] + 6, FL + 0.5)
water("the stream", HR[0], HR[1], FL - 1.2, 150, 12)
solid("the footbridge", HR[0] - 2, HR[1] - 8, FL, HR[0] + 2, HR[1] + 8, FL + 0.6)
CH = (HR[0], HR[1] + 30)                         # the chapel cut into the north wall
F.hall(CH[0], CH[1] + 14, FL, 18, 24, 12, "the Hermit's chapel", "Hermit's Rest")
F.d["arches"].append({"at": [CH[0], CH[1] + 2, FL], "facing": [0, -1], "width": 6, "height": 7})
solid("the altar", CH[0] - 3, CH[1] + 22, FL, CH[0] + 3, CH[1] + 24, FL + 1.2)
for k in range(6):
    fire(CH[0] - 7 + (k % 2) * 14, CH[1] + 8 + (k // 2) * 7, FL)
glow(CH[0], CH[1] + 22, FL + 3, LAMP, 400, 20)
for k in range(8):
    fire(HR[0] - 45 + k * 13, HR[1] - 10, FL)
    glow(HR[0] - 45 + k * 13, HR[1], FL + 1, WATER, 120, 12)
glow(HR[0], HR[1], FL + 26, DAY, 800, 60)
F.places.append((HR[0], HR[1], FL, 55, "the Hermit's Rest", "Hermit's Rest"))

# ---------------- the Sinkholes (north-east) ----------------
SK = cave_maze(F, random.Random(9041), (280, 260, 790, 760), FL, 13, 92, 12, 20, "a sinkhole cave", "Sinkholes", rough=0.25, zvar=2, tunnel=3.2, height=1.2)
for i, (x, y, z, r) in enumerate(SK):
    if i % 2 == 0:                              # the floor falls away into a pit, a rope hanging down into it
        px, py = x + r * 0.25, y
        dig("a sinkhole", px - r * 0.35, py - r * 0.35, z - 40, px + r * 0.35, py + r * 0.35, z + 1)
        F.d["ropes"].append({"top": [px, py, z + r * 1.1], "length": r * 1.1 + 36})
        glow(px, py, z - 30, WATER, 300, 25)
    glow(x, y, z + r * 0.8, DAY, 220, r * 1.8)
    fire(x - r * 0.5, y + r * 0.3, z)
F.places.append((535, 510, FL, 160, "the Sinkholes", "Sinkholes"))

# ---------------- the Windstair (north-west) ----------------
WS = (-560.0, 520.0)
for k in range(5):                              # a tall narrow cleft
    F.add("rooms", {"what": "the Windstair's cleft", "at": [WS[0], WS[1] - 40 + k * 20, FL + 6], "radius": 12, "rough": 0.2})
    F.add("rooms", {"what": "the Windstair's cleft", "at": [WS[0], WS[1] - 40 + k * 20, FL + 28], "radius": 11, "rough": 0.2})
    F.add("rooms", {"what": "the Windstair's cleft", "at": [WS[0], WS[1] - 40 + k * 20, FL + 50], "radius": 10, "rough": 0.2})
solid("the cleft's floor", WS[0] - 20, WS[1] - 60, FL - 20, WS[0] + 20, WS[1] + 50, FL)
for k in range(4):                              # ledges up the walls, ladders between them
    side = -1 if k % 2 == 0 else 1
    lz = FL + 12 + k * 12
    solid("a ledge", WS[0] + side * 9 - 3, WS[1] - 50, lz - 1, WS[0] + side * 9 + 3, WS[1] + 40, lz)
    F.d["ladders"].append({"top": [WS[0] + side * 5, WS[1] - 30 + k * 18, lz], "depth": 12, "toward": [side, 0]})
    fire(WS[0] + side * 9, WS[1] - 40 + k * 20, lz)
F.d["mist"].append({"what": "the wind's dust", "center": [WS[0], WS[1], FL + 30], "half": [10, 40, 30], "density": 0.008, "color": [0.9, 0.9, 0.85]})
glow(WS[0], WS[1], FL + 58, DAY, 1200, 60)
F.cave(WS[0], WS[1] + 90, FL + 48, 18, "the Windstair's top", "Windstair", rough=0.25, height=14)
F.places.append((WS[0], WS[1], FL, 40, "the Windstair", "Windstair"))

# ---------------- the Cataract Stair (north) ----------------
CS = (200.0, 740.0)
F.cave(CS[0], CS[1], FL, 26, "the Cataract Stair's cave", "Cataract Stair", rough=0.25, height=22)
F.add("stairs", {"what": "the Cataract Stair, down to floor 3", "from": [CS[0] - 14, CS[1] - 4, FL], "to": [CS[0] - 74, CS[1] - 4, FL - 40], "width": 5, "height": 7})
dig("the cascade's channel", CS[0] - 80, CS[1] + 6, FL - 44, CS[0] - 10, CS[1] + 14, FL - 1)
water("the cascade", CS[0] - 45, CS[1] + 10, FL - 20, 70, 8)
fall("the cascade", CS[0] - 12, CS[1] + 10, FL + 10, FL - 42, 6)
F.places.append((CS[0] - 74, CS[1] - 4, FL - 40, 6, "the Cataract Stair: the way down to floor 3", "Cataract Stair"))
fire(CS[0] + 6, CS[1] - 10, FL)

# ---------------- the ways between ----------------
def link(a, b, radius=3.6):
    F.burrow(a, b, radius=radius, rough=0.22, wander=8)


link((PP[0] + 30, PP[1] + 38, FL), (GF[0] + 20, GF[1] - GL / 2 + 10, FL), 4.2)
link((GF[0] - GW / 2 + 8, GF[1] - 60, FL), (SFo[0] + 145, SFo[1] - 10, FL), 3.8)
link((GF[0] + GW / 2 - 8, GF[1] - 60, FL), (MT[0] - 115, MT[1] - 40, FL), 3.8)
link((GF[0] - 60, GF[1] + GL / 2 - 10, FL), (HR[0] - 10, HR[1] - 58, FL), 3.8)
link((HR[0] + 58, HR[1] - 10, FL), nearest(SK, (280, 450))[:3], 3.6)
link(nearest(SK, (400, 760))[:3], (CS[0] + 20, CS[1] - 10, FL), 3.4)
link((HR[0] - 58, HR[1] + 10, FL), (WS[0] + 10, WS[1] - 55, FL), 3.4)
link((SFo[0], SFo[1] + 145, FL), (WS[0], WS[1] - 62, FL), 3.4)
link((MT[0], MT[1] + 118, FL), nearest(SK, (520, 260))[:3], 3.4)
link((SFo[0] + 40, SFo[1] - 140, FL), (PP[0] - 36, PP[1], FL), 3.4)
link((MT[0] - 10, MT[1] - 118, FL), (PP[0] + 38, PP[1] - 20, FL), 3.4)
SW = carved_grid(F, random.Random(9051), -800, -790, 9, 8, 30, FL, "the Old Cisterns", "Old Cisterns", width=3.4, height=6.0, room=0.3)
for i, (x, y, z) in enumerate(SW):              # a maze of cut channels, some still running with water
    glow(x, y, z + 5, LAMP if i % 3 else WATER, 50, 12)
    if i % 4 == 0:
        water("a cistern channel", x, y, z + 0.25, 4, 4)
    if i % 3 == 1:
        fire(x + 1.3, y + 1.3, z)
F.places.append((-680, -685, FL, 130, "the Old Cisterns", "Old Cisterns"))
link(nearest(SW, (-560, -580))[:3], (SFo[0] - 40, SFo[1] - 140, FL), 3.2)
link(nearest(SW, (-560, -790))[:3], (PP[0] - 38, PP[1] - 10, FL), 3.2)
SE = cave_maze(F, random.Random(9061), (250, -780, 790, -420), FL, 11, 90, 9, 15, "a drip cave", "Drip Caves", rough=0.28, zvar=2, tunnel=3.0)
for x, y, z, r in SE:                           # the plateau's rain dripping through in threads, moss under it
    for k in range(4):
        fall("rain dripping through", x + r2.uniform(-r * 0.5, r * 0.5), y + r2.uniform(-r * 0.5, r * 0.5), z + r * 1.1, z, 0.6)
    F.d["mushrooms"].append([x, y, z, 0.6, 1.2, *MOSS])
    glow(x, y, z + r * 0.7, MOSS, 200, r * 1.8)
F.places.append((520, -600, FL, 140, "the Drip Caves", "Drip Caves"))
link(nearest(SE, (250, -620))[:3], (PP[0] + 40, PP[1] + 10, FL), 3.2)
link(nearest(SE, (520, -420))[:3], (MT[0] + 10, MT[1] - 118, FL), 3.2)

# ---------------- views for pictures ----------------
F.d["views"].update({
    "plunge-pool": {"eye": [PP[0] + 20, PP[1] - 10, FL + 3], "look": [PP[0] - 6, PP[1] + 4, FL + 20], "float": True},
    "great-fall": {"eye": [GF[0] - 20, GF[1] - GL / 2 + 50, FL + 24], "look": [FX, FY, FL + 30], "float": True},
    "spray-bridge": {"eye": [GF[0] - 30, GY - 40, FL + 2], "look": [GF[0] - 30, GY + 20, FL + 1], "float": True},
    "stone-forest": {"eye": [SFo[0] + 40, SFo[1] - 10, FL + 2.5], "look": [SFo[0] - 60, SFo[1] + 10, FL + 14], "float": True},
    "mist-terraces": {"eye": [MT[0] - 60, MT[1] + 60, FL + 8], "look": [MT[0] + 40, MT[1] - 40, FL - 20], "float": True},
    "hermits-rest": {"eye": [HR[0] + 30, HR[1] - 30, FL + 3], "look": [CH[0], CH[1] + 4, FL + 4], "float": True},
    "sinkholes": {"eye": [SK[0][0] - SK[0][3] * 0.4, SK[0][1], SK[0][2] + 3], "look": [SK[0][0] + SK[0][3] * 0.25, SK[0][1], SK[0][2] - 20], "float": True},
    "windstair": {"eye": [WS[0], WS[1] - 30, FL + 2], "look": [WS[0], WS[1], FL + 40], "float": True},
})
out = f"{REPO}/data/labyrinths/undersky-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
