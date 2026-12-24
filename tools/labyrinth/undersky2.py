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
  The Cataract Stair (north): a stair down beside a cascade, the way down to the Bottom of the Sky.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("Undersky, floor 2: the Falling Halls", 0.8, 9002)
F.solid = True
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
F.add("stairs", {"what": "the Cataract Stair, down to the Bottom of the Sky", "from": [CS[0] - 14, CS[1] - 4, FL], "to": [CS[0] - 74, CS[1] - 4, FL - 40], "width": 5, "height": 7})
dig("the cascade's channel", CS[0] - 80, CS[1] + 6, FL - 44, CS[0] - 10, CS[1] + 14, FL - 1)
water("the cascade", CS[0] - 45, CS[1] + 10, FL - 20, 70, 8)
fall("the cascade", CS[0] - 12, CS[1] + 10, FL + 10, FL - 42, 6)
F.places.append((CS[0] - 74, CS[1] - 4, FL - 40, 6, "the Cataract Stair: the way down to the Bottom of the Sky", "Cataract Stair"))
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
# ================= the great works: hand-placed (works.py), set into the rock between the older districts =================
from works import Works, FIRE, BLUE, GREEN, WHITE  # noqa: E402
G = Works(F)
G.kinds = {"monster-folk": ["Sky", "Giantkin"], "elementals": ["Air", "Water"], "sea": ["Swamp", "Current"], "beasts": ["Wing", "Horn", "Night"], "spirits": ["Pack", "Noise", "Light"], "insects": ["Blade", "Horn"], "reptiles": ["Tide", "Serpent", "Scale"], "plants": ["Bloom", "Thorn", "Spore"], "undead": ["Bone", "Hunger"], "ooze": ["Jelly"], "constructs": ["Golem"]}
G.facing_in, G.came_from = 90, "undersky-floor-1"
G.campers = [("apothecary", "human"), ("rope maker", "beastfolk"), ("minstrel", "elf")]
START = G.entry("the Plunge Stair, down from the Sky Wells", (22, -772, FL + 24), (22, -722, FL))
go = G.bend([(-800, -790, -560, -580, 9, 155)])
SKYB, RAINC = [0.6, 0.78, 1.0], [0.75, 0.85, 0.95]; BZ = FL - 40
G.d["bridges"] = [b for b in G.d["bridges"] if "Spray Bridge" not in b.get("what", "")]   # the stone span carries the way; no planks inside it
G.fill(PP[0] + 12, -726, FL - 4, PP[0] + 44, PP[1] - 38, FL, "the pool's ledge, on to the stair", built=True)
G.dig(PP[0] + 8, -722, FL, PP[0] + 46, PP[1] + 44, FL + 9, "the pool's ledge, under the cavern's wall", 0.7)
G.dig(PP[0] - 54, PP[1] - 28, FL, PP[0] - 18, PP[1] + 28, FL + 8, "the pool's far bank, under the cavern's wall", 0.7)
G.fill(PP[0] - 54, PP[1] - 26, FL - 5, PP[0] - 35, PP[1] + 26, FL, "the pool's far bank: its floor")
for e, y in ((1, PP[1] - 16), (1, PP[1] + 22), (-1, PP[1] + 4)):
    x = PP[0] + (12 if e > 0 else -35); G.steps((x + 0.5 * e, y, FL), (x - 6 * e, y, FL - 3), 5, FL - 5, "steps out of the Plunge Pool", landing=2)
# a bank round the Mist Terraces' west, north and south sides, where the ways come in over the drop
for x0, y0, x1, y1 in ((-122, -124, -94, 124), (-122, 102, 24, 126), (-122, -126, 34, -100)):
    G.dig(MT[0] + x0, MT[1] + y0, FL, MT[0] + x1, MT[1] + y1, FL + 8, "the bank above the Mist Terraces", 0.7); G.fill(MT[0] + x0, MT[1] + y0, FL - 42, MT[0] + x1, MT[1] + y1, FL, "the bank above the Mist Terraces: its floor")
G.d["unreached"] += [{"box": [MT[0] - 145, MT[1] - 145, MT[0] + 145, MT[1] + 145], "above": FL + 2, "why": "shelves high in the Terraces' walls"},
                     {"box": [GF[0] - 150, GF[1] - 170, GF[0] + 150, GF[1] + 170], "above": FL + 6, "why": "shelves high in the Great Fall's walls"},
                     {"box": [PP[0] - 60, PP[1] - 60, PP[0] + 60, PP[1] + 60], "above": FL + 3, "why": "the Plunge's shaft and the shelves under it"}]
G.d["unreached"] += [{"box": [GF[0] - GW / 2 - 44, GY - 30, GF[0] + GW / 2 + 44, FY + 50], "below": FL - 2, "why": "the gorge: a deadly drop"},
                     {"box": [GF[0] - GW / 2 - 44, GY - 30, GF[0] + GW / 2 + 44, FY + 50], "above": FL + 20, "why": "the clefts the rivers burst from"}]
G.d["unreached"] += [{"box": [x + r * 0.25 - r * 0.35 - 2, y - r * 0.35 - 2, x + r * 0.25 + r * 0.35 + 2, y + r * 0.35 + 2], "below": z - 2, "why": "a sinkhole: a deadly drop"} for i, (x, y, z, r) in enumerate(SK) if i % 2 == 0]
G.d["unreached"] += [{"box": [CS[0] - 84, CS[1] + 4, CS[0] - 8, CS[1] + 16], "below": FL - 1.5, "why": "the cascade's channel"}]
G.district("the Mist Terraces", "eight pools stepping down a cavern, each spilling into the next", "blue through mist", "the lowest pool", None, ("elementals", "sea", "reptiles"))
G.fill(HR[0] - 2.4, HR[1] - 9, FL - 1.4, HR[0] + 2.4, HR[1] + 9, FL + 0.5, "the footbridge", built=True)
for q in G.d["rocks"]:   # the boulders on the terraces' lips, small enough to pass
    if math.dist(q[:2], MT) < 120 and q[3] > 5: q[3] *= 0.45
# the Windstair: ledges by turns up one wall, a ladder from each to the next
G.d["blocks"] = [b for b in G.d["blocks"] if not (b["what"] == "a ledge" and abs((b["min"][0] + b["max"][0]) / 2 - WS[0]) < 12)]
G.d["ladders"] = [l for l in G.d["ladders"] if math.dist(l["top"][:2], WS) > 60]; G.d["braziers"] = [b for b in G.d["braziers"] if not (math.dist(b[:2], WS) < 60 and b[2] > FL + 5)]
G.dig(WS[0] - 5, WS[1] - 48, FL, WS[0] + 12, WS[1] + 46, FL + 58, "the Windstair's cleft", 0.8); G.dig(WS[0] + 4, WS[1] + 44, FL + 48, WS[0] + 12, WS[1] + 84, FL + 53, "the way on at the Windstair's top", 0.5)
for k in range(4):
    y0, y1 = ((-49, 0), (1, 84 if k == 3 else 46))[k % 2]; G.fill(WS[0] + 4, WS[1] + y0, FL + 12 * (k + 1) - 2, WS[0] + 13, WS[1] + y1, FL + 12 * (k + 1), "a ledge of the Windstair", built=False)
    G.put("ladders", {"what": "a ladder up the Windstair", "top": [WS[0] + (3.2 if k == 0 else 8), WS[1] + (-20 if k == 0 else (0.2 if k % 2 else 0.8)), FL + 12 * (k + 1)], "depth": 12, "toward": [1, 0] if k == 0 else [0, 1 if k % 2 else -1]})
    fire(WS[0] + 11, WS[1] + (-30 if k % 2 == 0 else 20), FL + 12 * (k + 1))
for k in range(7):   # broad steps down beside each spill, so the terraces can be climbed as well as fallen down
    cx, cy, tz, rr = MT[0] - 70 + k * 20, MT[1] + 70 - k * 20, FL - 4 * k, 40 - k * 1.5
    G.steps((cx + rr - 1, cy - 4, tz - 1), (cx + rr + 9, cy - 4, tz - 5), 4, FL - 40, "steps between the terraces", landing=3)

# ---- the Bottom of the Sky (below the Cataract Stair): the last hall
G.district("the Bottom of the Sky", "a cavern 800 ft long round a lake so clear it seems to have clouds in it; it does, and they move", "blue, from under the water", "the Sky Lake", (-20, 760, BZ, 70, "the Bottom of the Sky"), ("reptiles", "elementals"))
G.cavern(BZ, [(66, 740, 46, 28), (-20, 762, 80, 50), (-108, 744, 52, 32)], "the Bottom of the Sky", rough=0.1, label=False)
G.lake(-52, 740, 12, 786, BZ, "the Sky Lake", [0.45, 0.68, 0.95], deep=3.2, rough=1.0)
for k in range(4): G.dig(-54 - 2.4 * k, 755, BZ - 2.4 + 0.8 * k, -50, 767, BZ + 0.6, "the Sky Lake's shallows")
for k in range(5): G.put("glows", [-44 + k * 13, 762 + 8 * math.sin(k * 2), BZ - 1.4, *SKYB, 900, 60, 0]); G.put("mist", {"what": "a cloud on the Sky Lake", "center": [-44 + k * 13, 756 + 10 * math.sin(k * 1.7), BZ + 1.2], "half": [6, 4, 1.4], "density": 0.05, "color": [0.92, 0.95, 1.0]})
G.roof_light(-20, 762, BZ + 40, SKYB, 1600, 140); G.roof_light(66, 740, BZ + 22, DAY, 400, 60); G.roof_light(-108, 744, BZ + 26, DAY, 600, 80)
G.ground(-20, 762, 80, BZ, 7, 12, 8, 9)
G.guardian(-70, 768, BZ, 40, "the Weather, a Monsoon Dragon; it comes down here to be alone, and that's when it's sunny up there", "reptiles", "the shore of the Sky Lake")
G.way([(-150, 744, BZ), (-176, 742, BZ), (-198, 742, BZ)], "a passage with rain in it", r=3.0); G.hall(-210, 742, BZ, 22, 22, 12, "the Rain Door")
for k in range(4): fall("rain in the Rain Door", -216 + k * 4, 748 - (k % 2) * 11, BZ + 11.5, BZ, 0.7)
G.gate(-214, 742, BZ, "the Long Rain", "undersky-floor-2", facing=180, opened_by=("the Hermit's bell in the chapel: ring it once, and whatever is raining behind the door stops to listen", (CH[0] + 5, CH[1] + 21, FL)))
G.dig(96, CS[1] - 7, BZ, CS[0] - 72, CS[1] - 1, BZ + 7, "the Cataract Stair's last step")

# ---- the Hanging Orchard (east of the Fall)
G.district("the Hanging Orchard", "a cavern 500 ft long with an orchard growing down out of its roof, fruit alight, and windfalls all over the floor", "gold and rose, from the fruit", "the Oldest Tree", (260, 90, FL, 50, "the Hanging Orchard"), ("plants", "monster-folk", "insects"))
G.cavern(FL, [(214, 76, 44, 26), (264, 96, 56, 34), (318, 90, 42, 24)], "the Hanging Orchard", rough=0.13, label=False)
for k in range(15):
    c = ((214, 76, 44, 26), (264, 96, 56, 34), (318, 90, 42, 24))[k % 3]; a = k * 2.4; r = c[2] * (0.15 + 0.6 * ((k * 5) % 7) / 7); x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a); top = FL + c[3] * 0.9; t = 8 + (k % 4) * 2.4
    G.put("spires", {"at": [x, y, top + 1], "height": t, "radius": 0.9, "down": True}); G.put("roots", [x, y, top - t * 0.5, 4.5, 9, 0.35, 0.55, 0.3, 4]); col = [[1.0, 0.75, 0.35], [1.0, 0.5, 0.5], [0.9, 0.85, 0.5]][k % 3]
    G.put("crystals", {"at": [x, y, top - t + 0.6], "count": 5, "size": 0.6, "color": col, "down": True}); G.put("glows", [x, y, top - t - 1, *col, 200, 26, 0]); G.put("mushrooms", [x + 2, y + 1, FL + 0.1, 0.4, 0.7, *col])
G.roof_light(264, 96, FL + 28, [1.0, 0.8, 0.5], 700, 90)
G.lair(318, 84, FL, 20, "monster-folk", "Harpy Dancer", "the pickers; they work from above")
q = G.on(200, -130); G.way([(q[0], q[1], q[2]), (206, -80, FL), (200, -20, FL), (206, 40, FL)], "the orchard road, off the way to the Mist Terraces", r=2.8)
q = G.on(480, 190); G.way([(356, 100, FL), (410, 130, FL), (450, 170, FL), (q[0], q[1], q[2])], "the way from the Orchard toward the Sinkholes", r=2.6)
G.nook([(262, 148, FL), (266, 180, FL), (240, 206, FL + 4), (216, 200, FL + 4)], "a basket let down on a rope, and full", [1.0, 0.75, 0.35])

# ---- the Still Air (south-west of the Fall)
G.district("the Still Air", "a black cavern with no wind in it at all; feathers hang where they were let go, and so does everything else", "truly dark", "the hanging feather", (-230, -330, FL, 50, "the Still Air"), ("undead", "spirits", "beasts"))
G.cavern(FL, [(-280, -340, 44, 22), (-224, -320, 56, 30), (-170, -340, 42, 20)], "the Still Air", rough=0.17)
for k in range(24): a = k * 2.4; q = 10 + 34 * ((k * 7) % 11) / 11; G.put("rocks", [-224 + 1.6 * q * math.cos(a), -328 + 0.8 * q * math.sin(a), FL + 3 + (k * 3) % 14, 0.35 + 0.12 * (k % 4), 0.4])   # stones hanging in the air
for k in range(9): a = k * 0.9; G.put("remains", [-224 + 26 * math.cos(a), -324 + 18 * math.sin(a), FL + 0.4])
G.put("glows", [-226, -318, FL + 9, *RAINC, 55, 16, 0])
G.lair(-190, -330, FL, 24, "undead", "Ghoul Stalker", "you hear your own heart, and then you hear it from over there", 7)
G.vista((-306, -346, FL + 1.7), (-226, -318, FL + 9), "one white feather, lit, thirty feet up, not falling")
q = G.on(-330, -400); G.way([(q[0], q[1], q[2]), (-312, -380, FL), (-296, -360, FL)], "the way off the Plunge road into the Still Air", r=2.4)
G.way([(-196, -276, FL), (-170, -220, FL), (-140, -170, FL), (GF[0] - GW / 2 + 12, GF[1] - 80, FL)], "a way out of the Still Air toward the sound of the Fall", r=2.4)
G.nook([(-262, -306, FL), (-280, -280, FL), (-306, -270, FL - 3), (-324, -284, FL - 3)], "a whistle that still has its note in it", RAINC)

# ---- who lives where
G.district("the Hermit's Rest", "a chapel cut beside a stream, its lamps never out", "lamplit", "the chapel", None, ())
G.note_camp(HR[0] + 30, HR[1] - 26, FL, "the Hermit's Rest, a safe camp"); G.folk(CH[0], CH[1] + 14, FL, [("elder", "human")])
G.shortcut([(GF[0] + 60, FY - 14, FL), (70, 160, FL), (60, 300, FL), (10, 400, FL), (HR[0] + 48, HR[1] - 26, FL)], "the hermit's path", "a gate with no lock, only a request, on the hermit's side", r=2.0)
G.district("the Plunge Pool", "a pool of spray under a river's fall", "daylit, a little", "the Plunge", None, ())
G.district("the Great Fall", "a cavern 300 ft tall, a river falling the whole height of it into a gorge", "blue and loud", "the Great Fall", None, ("elementals", "monster-folk"))
G.lair(GF[0] + 60, GF[1] - 80, FL, 26, "elementals", "Thunder Spirit", "the sound of the Fall, walking about")
G.district("the Stone Forest", "limestone pillars standing close as trees", "dim, daylit in places", "the thickest pillar", None, ("insects", "reptiles", "beasts"))
G.lair(SFo[0] - 50, SFo[1] + 40, FL, 28, "beasts", "Giant Bat", "the forest's birds")
G.lair(MT[0] - 60, MT[1] + 60, FL - 1, 14, "sea", "Giant Frog", "the first pool, and the best one")
G.district("the Sinkholes", "caves whose floors fall away into pits", "dim, firelit", "the biggest pit", None, ("insects", "undead"))
G.lair(*SK[3][:3], 14, "insects", "Dragonfly Knight", "it hovers over the pit so you'll look up")
G.district("the Windstair", "a tall cleft with the wind roaring up it", "daylit from the top", "the top ledge", None, ("monster-folk", "elementals"))
G.reward(WS[0], WS[1] + 94, FL + 48, "a glider, patched, with room for one", SKYB)
G.district("the Old Cisterns", "a maze of cut channels, some still running", "mostly dark", "the running channel", None, ("sea", "ooze"))
G.lair(*go(SW[34]), 5, "ooze", "Glow Slime", "it's the only light down here, and it knows")
G.district("the Drip Caves", "caves where the plateau's rain comes through in threads", "dim green", "the threads", None, ("plants", "sea"))
G.lair(*SE[4][:3], 10, "plants", "Thorn Wolf", "moss with teeth")
G.district("the Cataract Stair", "a stair beside a cascade", "firelit", "the cascade", None, ())
G.rename({"Plunge Pool": "the Plunge Pool", "Great Fall": "the Great Fall", "Stone Forest": "the Stone Forest", "Mist Terraces": "the Mist Terraces", "Hermit's Rest": "the Hermit's Rest", "Sinkholes": "the Sinkholes", "Windstair": "the Windstair", "Cataract Stair": "the Cataract Stair", "Old Cisterns": "the Old Cisterns", "Drip Caves": "the Drip Caves"})
G.view("bottom-of-the-sky", (58, 742, BZ + 1.7), (-40, 764, BZ + 4))
G.view("hanging-orchard", (206, 60, FL + 1.7), (276, 98, FL + 14))
G.view("still-air", (-290, -350, FL + 1.7), (-226, -320, FL + 8), "torch")
G.finish("undersky-floor-2", START)
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
