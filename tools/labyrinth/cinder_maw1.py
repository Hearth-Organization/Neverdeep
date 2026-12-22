"""Writes the Cinder Maw's floor 1, the Ash Throat (data/labyrinths/cinder-maw-floor-1.json): about a mile across, the
first floor of the labyrinth under the demon continent. Hot, red and loud; the rock itself breathes smoke.

python3 cinder_maw1.py [neverdeep repo dir]

  The Maw (north): the way in from the surface, a vast sloping throat of black rock, the daylight far behind.
  The Ash Dunes (west): a cavern floored with grey ash in drifts, the wind moving it, half-buried bones of things that
      walked here; paths change from visit to visit, so you steer by the red glow of the Ember River.
  The Ember River (middle): a river of molten rock running through the floor from west to east, crossed by three
      bridges: the Iron Bridge, the Bone Bridge (the spine of something huge) and the Chain Ford.
  The Glass Halls (south-east): a maze of narrow passages of black volcanic glass, every wall a dark mirror, so you
      cannot tell the way you came from the way you are going.
  The Furnace Gate (east): a great gate carved in the rock with two horned guardians either side, red light behind it.
  The Smoke Chimneys (south-west): tall shafts where smoke rises out of the deeper floors, ledges spiralling round.
  The Ember Shrine (south): a round hall where travellers leave offerings by a fire that has never gone out; behind
      it the Cinder Stair goes down to floor 2.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labyrinth import Floor, maze, scatter, cave_maze, carved_grid, nearest, connect  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = Floor("The Cinder Maw, floor 1: the Ash Throat", 0.8, 6601)
F.d["about"] = __doc__.split("\n\n", 1)[1].strip().replace("\n", " ").replace("  ", " ")
for k in ("burrows", "pools", "glows", "crystals", "rocks", "spires", "mist", "arches", "pillars", "braziers", "stairs",
          "bridges", "ropes", "ladders", "roots", "falls", "torches", "lava", "door_stones", "mushrooms"):
    F.d.setdefault(k, [])
F.d["ambient"] = [0.15, 0.12, 0.13]        # cool shadow, so the molten rock's orange stands out against it
F.d["bounce"] = 0.8
F.d["haze"] = [0.08, 0.07, 0.09, 0.0010]   # far rock sinks into a dark, cool smoke
F.d["rock_style"] = "basalt"               # flat dark plates with deep cracks
F.d["fog_lamps"] = False                   # lit by the river's broad glow: lamps lighting the smoke hung pale balls in it
F.d["rock_tint"] = [0.44, 0.4, 0.42]       # dark basalt, cool where the fire's light doesn't reach
F.d["stone_tint"] = [0.6, 0.44, 0.38]
F.d["stone_scale"] = 1.4
rng = F.rng
r2 = random.Random(66011)
FL = -70.0                                   # deep enough that the great caverns keep a roof of rock over them
RED = [1.0, 0.36, 0.12]
EMBER = [1.0, 0.5, 0.2]
LAVA_GLOW = [1.0, 0.42, 0.12]


def fire(x, y, z, col=EMBER):
    F.d["braziers"].append([x, y, z, *col])


def solid(what, x0, y0, z0, x1, y1, z1):
    F.add("blocks", {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True})


def dig(what, x0, y0, z0, x1, y1, z1, rough=None):
    b = {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]}
    if rough:
        b["rough"] = rough
    F.add("blocks", b)


# ---------------- the Maw (north): the way in ----------------
MW = (0.0, 640.0)
for k in range(12):                                         # the throat, sloping down from the surface
    t = k / 11
    x, y, z = MW[0], MW[1] + 160 - t * 240, 6 - t * (6 - FL)
    F.add("rooms", {"what": "the Maw", "at": [x, y, z + 18], "radius": 40 - t * 8, "rough": 0.3})
solid("the Maw's floor", MW[0] - 50, MW[1] - 90, -100, MW[0] + 50, MW[1] + 190, FL - 6)
F.add("stairs", {"what": "the way down into the Maw", "from": [MW[0], MW[1] + 170, 6], "to": [MW[0], MW[1] - 70, FL], "width": 10, "height": 10})
for k in range(8):
    y = MW[1] + 150 - k * 28
    z = 6 - (150 - (y - MW[1])) / 240 * (6 - FL)
    fire(MW[0] - 8, y, z)
    fire(MW[0] + 8, y + 14, z - 2)
for k in range(1, 4):
    F.d["glows"].append([MW[0], MW[1] + 110 - k * 55, 6 - (50 + 55 * k) / 240 * (6 - FL) + 16, *EMBER, 900, 70])
F.places.append((MW[0], MW[1] + 160, 0, 30, "the way in from the surface", "Maw"))
F.places.append((MW[0], MW[1], FL, 40, "the Maw", "Maw"))

# ---------------- the Ember River (middle) ----------------
RV = []                                                      # the river's course, west to east
for k in range(41):
    x = -620 + k * 31
    y = 40 * math.sin(k / 5.0) + 18 * math.sin(k / 2.1)
    RV.append((x, y))
for (x0, y0), (x1, y1) in zip(RV, RV[1:]):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    F.d["lava"].append({"what": "the Ember River", "center": [cx, cy, FL - 5.2], "size": [40, 34]})
    F.d["glows"].append([cx, cy, FL - 6, *LAVA_GLOW, 260, 40])   # under the molten rock's face: no glow in the smoke
F.d["mist"].append({"what": "smoke over the Ember River", "center": [0, 0, FL + 20], "half": [640, 60, 14], "density": 0.004, "color": [0.34, 0.2, 0.17]})
# the cavern the river runs through
r5 = random.Random(66019)
for x in range(-560, 581, 140):
    n0 = len(F.d["rooms"])
    F.cave(x, 0, FL, 120, "the Ember River's cavern", "Ember River", rough=0.3, height=50)
    # lumps round the big balls, so the cavern's side openings aren't clean round holes
    for rm in F.d["rooms"][n0:]:
        (cx, cy, cz), rr = rm["at"], rm["radius"]
        if rr < 20:
            continue
        for _ in range(3):
            a = r5.uniform(0, 6.28)
            lr = rr * r5.uniform(0.28, 0.42)
            F.add("rooms", {"what": "the Ember River's cavern", "at": [round(cx + math.cos(a) * rr * 0.62, 2), round(cy + math.sin(a) * rr * 0.62, 2),
                                                                       round(max(FL + lr * 0.6, cz + r5.uniform(-0.35, 0.3) * rr), 2)],
                            "radius": round(lr, 2), "rough": round(min(0.15, 1.2 / lr), 3)})
    F.d["glows"].append([x, 50, FL + 38, *EMBER, 1150, 150])
    F.d["glows"].append([x + 70, -50, FL + 38, *EMBER, 1150, 150])
# the river's bed dug again (the caverns' floors filled it): a smooth winding channel, its banks sloping down to the
# molten rock, not a box
F.add("burrows", {"what": "the Ember River's bed", "points": [[round(x, 2), round(y, 2), FL - 1.5] for x, y in RV], "radius": 10.5, "rough": 0.12})
# its banks sloping down to it, not a cut edge
F.add("burrows", {"what": "the Ember River's banks", "points": [[round(x, 2), round(y, 2), FL + 22] for x, y in RV], "radius": 30, "rough": 0.06})
for x, y in scatter(r2, (-600, -100, 600, 100), 50, 40):
    if min(math.dist((x, y), p) for p in RV) > 26:
        fire(x, y, FL)
# the cavern dressed (its own random stream, so nothing else on the floor moves): the river's light thrown up on
# the banks and the roof, great teeth of rock hanging from the roof, a few thick stumps and fallen boulders on the floor,
# and cracks where molten rock shows through the floor away from the river
r3 = random.Random(66013)
for k, (x, y) in enumerate(RV[1:-1]):
    if k + 1 in (10, 20, 31):                                # not among a bridge's bones and rails: it burned them white
        continue
    F.d["glows"].append([x, y, FL + 2.5, *LAVA_GLOW, 950, 110])                  # light off the river onto the banks and walls
# a faint warm light from all the fires along the far walls, so the rock's shapes can just be read in the dark
for x in range(-600, 601, 100):
    for y in (-85, 85):
        F.d["glows"].append([x, y, FL + 18, 1.0, 0.55, 0.32, 520, 140, 0])
    F.d["glows"].append([x + 50, 0, FL + 44, 1.0, 0.5, 0.3, 380, 120, 0])     # and up into the roof
# fallen rock heaped in the cavern's side openings (the big balls at its edge), their floors level with the cavern's
for rm in [q for q in F.d["rooms"] if q.get("what") == "the Ember River's cavern" and q["radius"] >= 20 and abs(q["at"][1]) > 55]:
    (cx, cy, cz), rr = rm["at"], rm["radius"]
    out = 1 if cy > 0 else -1
    for _ in range(r5.randint(2, 4)):
        r = r5.uniform(1.5, 4.0)
        x, y = cx + r5.uniform(-0.5, 0.5) * rr, cy + out * r5.uniform(0.2, 0.6) * rr
        F.d["rocks"].append([round(x, 2), round(y, 2), FL - r * 0.35, round(r, 2), 0.3])
    # its rim broken: bites out of the arch, so the opening isn't a clean round hole
    for _ in range(r5.randint(4, 6)):
        a_ = r5.uniform(0.25, 2.9)
        br = rr * r5.uniform(0.16, 0.3)
        x, y, z = cx + math.cos(a_) * rr * 0.85, cy - out * rr * r5.uniform(0.45, 0.65), cz + math.sin(a_) * rr * 0.85
        if z - br < FL + 1.5:
            continue
        F.add("rooms", {"what": "the Ember River's cavern", "at": [round(x, 2), round(y, 2), round(z, 2)], "radius": round(br, 2), "rough": 0.12})
off_river = lambda x, y, d: min(math.dist((x, y), p) for p in RV) > d
def roof_at(x, y):
    """The cavern's roof over (x, y): lowest and highest it can be, its rock's roughness allowed for."""
    lo = hi = None
    for rm in F.d["rooms"]:
        if rm.get("what") != "the Ember River's cavern":
            continue
        (cx, cy, cz), r, ro = rm["at"], rm["radius"], rm.get("rough", 0)
        for rr, keep in ((r * (1 - ro), "lo"), (r * (1 + ro), "hi")):
            d = math.dist((x, y), (cx, cy))
            if d < rr:
                z = cz + math.sqrt(rr * rr - d * d)
                if keep == "lo":
                    lo = z if lo is None else max(lo, z)
                else:
                    hi = z if hi is None else max(hi, z)
    return lo, hi


for x, y in scatter(r3, (-600, -75, 600, 75), 80, 26):      # great teeth of rock, rooted in the roof's rock
    if off_river(x, y, 16):
        lo, hi = roof_at(x, y)
        if lo is None:
            continue
        top, show = hi + 3, r3.uniform(10, 26)
        F.d["spires"].append({"at": [x, y, top], "height": top - lo + show, "radius": r3.uniform(3.2, 6.5), "down": True})
for x, y in scatter(r3, (-600, -95, 600, 95), 40, 40):     # heaps of fallen rock, a big block and the bits round it
    if off_river(x, y, 24):
        big = r3.uniform(2.2, 4.2)
        F.d["rocks"].append([x, y, FL - big * 0.35, big, 0.25])
        for _ in range(r3.randint(3, 6)):
            a, d = r3.uniform(0, 6.28), r3.uniform(big * 0.8, big * 2.2)
            r = r3.uniform(0.5, 1.6)
            F.d["rocks"].append([x + math.cos(a) * d, y + math.sin(a) * d, FL - r * 0.4, r, 0.3])
for x, y in scatter(r3, (-610, -100, 610, 100), 60, 22):
    if off_river(x, y, 22):
        r = r3.uniform(1.2, 4.5)
        F.d["rocks"].append([x, y, FL - r * 0.45, r, 0.12])
for x, y in scatter(r3, (-560, -90, 560, 90), 9, 120):
    if off_river(x, y, 40):
        w, l = r3.uniform(5, 9), r3.uniform(3, 5)
        dig("a crack of molten rock in the floor", x - w / 2, y - l / 2, FL - 3, x + w / 2, y + l / 2, FL + 0.5, rough=0.3)
        F.d["lava"].append({"what": "molten rock in a crack", "center": [x, y, FL - 1.6], "size": [w, l]})
        F.d["glows"].append([x, y, FL + 1, *LAVA_GLOW, 380, 28])
F.places.append((0, 0, FL, 600, "the Ember River", "Ember River"))
# the three bridges
ib = RV[10]
# the Iron Bridge: a deck of stone on two arched iron girders, an iron rail either side (drawn as plain shapes in
# iron's colour, not a rope bridge, which showed as a dark smudge down in the glow)
IRON = [0.15, 0.13, 0.13]
F.add("blocks", {"what": "the Iron Bridge's deck", "min": [ib[0] - 2.6, ib[1] - 27, FL - 1.0], "max": [ib[0] + 2.6, ib[1] + 27, FL],
                 "fill": True, "built": True})
F.d.setdefault("trunks", [])
for sx in (-1, 1):
    F.d["trunks"].append({"what": "a girder of the Iron Bridge", "smooth": True, "bark": IRON, "flat": 0.65, "flat_axis": [1.0, 0.0, 0.0],
                          "points": [[ib[0] + sx * 2.0, ib[1] + t, FL - 1.1 - 2.6 * (t / 30) ** 2, 0.85] for t in range(-32, 33, 4)]})
    F.d["trunks"].append({"what": "a rail of the Iron Bridge", "smooth": True, "bark": IRON,
                          "points": [[ib[0] + sx * 2.45, ib[1] + t, FL + 3.1, 0.11] for t in range(-26, 27, 4)]})
    for t in range(-26, 27, 4):
        F.d["trunks"].append({"what": "a post of the Iron Bridge's rail", "smooth": True, "bark": IRON,
                              "points": [[ib[0] + sx * 2.45, ib[1] + t, FL - 0.2, 0.14], [ib[0] + sx * 2.45, ib[1] + t, FL + 1.5, 0.11],
                                         [ib[0] + sx * 2.45, ib[1] + t, FL + 3.2, 0.12]]})
for sy in (-1, 1):
    fire(ib[0] - 4, ib[1] + sy * 32, FL)
    fire(ib[0] + 4, ib[1] + sy * 32, FL)
bb = RV[20]
# the Bone Bridge: the spine of something huge lying across the river, its back worn flat to walk on, its ribs arching
# up either side and down into the molten rock, as if it sank there long ago
BONE = [0.86, 0.8, 0.66]
SOCKET = [0.05, 0.04, 0.04]
F.d.setdefault("trunks", [])
rb = random.Random(66017)                                    # the bones' own stream, so nothing else moves


def bone(what, pts, flat=0.0, axis=None, col=BONE):
    t = {"what": what, "smooth": True, "bark": col, "points": [[round(v, 3) for v in q] for q in pts]}
    if flat:
        t["flat"] = flat
        t["flat_axis"] = axis or [0.0, 0.0, 1.0]
    F.d["trunks"].append(t)


def spine_x(t):
    return bb[0] + math.sin(t / 9) * 1.5


def spine_z(t):                                              # across the river level; the tail sinks into the south
    if t < -22:                                              # bank, the neck rises off the north bank to the skull
        return FL + 0.2 + (t + 22) / 12 * 0.8
    return FL + 0.2 + max(0.0, t - 26) / 12 * 1.8


def P(x, y, z, r):
    return [round(x, 3), round(y, 3), round(z, 3), round(r, 3)]


def part(pts, flat=0.0, axis=None, blend=0.4, cut=False):
    q = {"points": pts, "blend": blend}
    if flat:
        q["flat"] = flat
        q["flat_axis"] = axis or [0.0, 0.0, 1.0]
    if cut:
        q["cut"] = True
    return q


# the skeleton as one sculpted piece of bone, each vertebra's body, spike and wings and each rib melted into the next,
# so it reads as bone grown together, not blocks and rods; planks the delvers laid along its back are the way across
WOOD = [0.42, 0.29, 0.18]
F.d.setdefault("sculpts", [])
spine = []
spine.append(part([P(spine_x(t), bb[1] + t, spine_z(t) - 0.3, 0.75) for t in range(-38, 39, 2)], 0.15, blend=0.5))
for t in range(-36, 38, 3):
    end = max(0.0, (-t - 26) / 10) if t < 0 else 0.0           # tall spikes on the tail, stubs under the planks
    neck = max(0.0, (t - 26) / 12)
    r = 1.35 - max(0.0, -t - 26) / 16 - neck * 0.35 + rb.uniform(-0.06, 0.06)
    x0, y0, z0 = spine_x(t), bb[1] + t, spine_z(t)
    spine.append(part([P(x0, y0 - 0.75, z0, r * 0.82), P(x0, y0, z0 + 0.05, r), P(x0, y0 + 0.75, z0, r * 0.82)], 0.12, blend=0.45))
    sh = 0.3 + end * rb.uniform(1.6, 2.6) + neck * 0.5
    spine.append(part([P(x0, y0 + 0.1, z0 + r * 0.6, 0.42), P(x0, y0 - 0.2 * sh, z0 + r * 0.75 + sh * 0.6, 0.26),
                       P(x0, y0 - 0.4 * sh, z0 + r * 0.75 + sh, 0.05)], 0.45, [1.0, 0.0, 0.0], blend=0.35))
    for sx in (-1, 1):
        L = rb.uniform(1.1, 1.7) * (1 - neck * 0.4)
        spine.append(part([P(x0 + sx * r * 0.6, y0, z0 + 0.05, 0.5), P(x0 + sx * (r + L * 0.55), y0 + 0.2, z0 + 0.18, 0.3),
                           P(x0 + sx * (r + L), y0 + 0.4, z0 + 0.02, 0.08)], 0.5, blend=0.4))
    if -26 <= t <= 26:
        solid("the Bone Bridge's walkway", x0 - 0.8, y0 - 1.5, FL - 1.8, x0 + 0.8, y0 + 1.5, z0 + 0.35)
# its ribs: each leaves the spine, rises a little, curves out and down round where the body was and thins to a point
# in the molten rock or the bank; longest over the river, shorter toward the neck and tail
for t in range(-27, 25, 3):
    x0, z0 = spine_x(t), spine_z(t)
    span = max(0.25, 1.0 - (abs(t) / 32) ** 2)
    for sx in (-1, 1):
        k = span * rb.uniform(0.85, 1.12)
        w = (0.24 + 0.2 * span) * rb.uniform(0.9, 1.1)          # round bars, a little flattened, not blades
        sweep = rb.uniform(0.6, 1.6)                         # ribs sweep back toward the tail
        spine.append(part([P(x0 + sx * 0.9, bb[1] + t, z0 + 0.4, w * 1.1),
                           P(x0 + sx * (1.3 + 2.6 * k), bb[1] + t - 0.3 * sweep, z0 + 0.9 + 1.4 * k, w * 0.95),
                           P(x0 + sx * (1.3 + 5.6 * k), bb[1] + t - 0.8 * sweep, z0 + 0.2 + 1.0 * k, w * 0.8),
                           P(x0 + sx * (1.3 + 7.6 * k), bb[1] + t - 1.3 * sweep, z0 - 2.5 * k, w * 0.55),
                           P(x0 + sx * (1.3 + 8.3 * k), bb[1] + t - 1.6 * sweep, min(FL - 13.0 * k, FL - 2.0), 0.05)],
                          0.3, [0.0, 1.0, 0.0], blend=0.35))
F.d["sculpts"].append({"what": "the Bone Bridge", "color": BONE, "step": 0.14, "parts": spine})
for k in range(int(52 / 0.62)):                              # the planks laid along its back
    t = -26 + k * 0.62
    x0, z = spine_x(t), spine_z(t) + 1.35 * 0.95 + 0.18
    w = 1.0 + 0.08 * math.sin(k * 2.3)
    F.d["trunks"].append({"what": "a plank laid on the Bone Bridge", "smooth": True, "bark": WOOD, "flat": 0.72, "flat_axis": [0.0, 0.0, 1.0],
                          "points": [[round(x0 - w, 3), round(bb[1] + t, 3), round(z + 0.03 * math.sin(k), 3), 0.24],
                                     [round(x0 + w, 3), round(bb[1] + t + 0.05 * math.sin(k * 1.7), 3), round(z, 3), 0.24]]})
# its skull, still on the end of its neck on the north bank, resting on its lower jaw, the snout turned a little east
ang = 0.35
NE = (spine_x(38), bb[1] + 38)
SK = (NE[0] + 6.3 * math.sin(ang), NE[1] + 6.3 * math.cos(ang))
SIDE = [math.cos(ang), -math.sin(ang), 0.0]                  # the skull's own left-right


def S(lx, ly, lz, r):
    c, s_ = math.cos(ang), math.sin(ang)
    return P(SK[0] + lx * c + ly * s_, SK[1] - lx * s_ + ly * c, FL - 0.15 + lz, r)


def lerp_at(tab, y):                                         # a value eased along the skull from a few known stations
    for (y0, v0), (y1, v1) in zip(tab, tab[1:]):
        if y <= y1:
            return v0 + (v1 - v0) * max(0.0, (y - y0) / (y1 - y0))
    return tab[-1][1]


SNOUT = [(0.5, 2.5, 1.7), (3.5, 2.3, 1.45), (6.5, 2.05, 1.15), (9.0, 1.85, 0.9), (10.6, 1.7, 0.62), (11.3, 1.65, 0.38)]
JAW = [(-1.0, 1.95), (3.0, 1.15), (6.8, 0.6), (9.6, 0.22)]   # the jaw blade's distance out to the side along the skull
sk = [part([S(0, -6.2, 2.7, 1.7), S(0, -3.5, 3.2, 2.5), S(0, -0.8, 3.15, 2.3), S(0, 1.5, 2.8, 1.8)], 0.25, blend=0.6),
      part([S(0, y, z, r) for y, z, r in SNOUT], 0.1, SIDE, blend=0.7)]
for sx in (-1, 1):
    sk.append(part([S(sx * 1.2, -0.8, 3.85, 0.6), S(sx * 2.15, 0.8, 3.9, 0.5), S(sx * 2.05, 2.2, 3.55, 0.3)], blend=0.5))
    # the cheek: an upright plate of bone from under the eye back to the jaw's hinge, melted into both
    sk.append(part([S(sx * 1.9, 2.6, 1.75, 0.5), S(sx * 2.35, 0.5, 1.75, 0.7), S(sx * 2.4, -2.3, 1.95, 0.72), S(sx * 2.25, -3.9, 2.3, 0.62)],
                   0.5, SIDE, blend=0.75))
    # the jaw: a deep blade each side from the hinge behind the cheek, tapering to the chin, carrying the skull's weight
    sk.append(part([S(sx * 2.25, -4.1, 2.4, 0.6), S(sx * 2.2, -3.4, 1.2, 0.75), S(sx * 1.95, -1.0, 0.55, 0.6), S(sx * 1.15, 3.0, 0.45, 0.46),
                    S(sx * 0.6, 6.8, 0.45, 0.36), S(sx * 0.22, 9.6, 0.47, 0.27), S(0, 10.2, 0.47, 0.22)], 0.6, SIDE, blend=0.55))
    for k in range(8):                                       # teeth rooted along the snout's edge, outside the jaw like a
        ly = 2.6 + k * 1.0                                   # crocodile's, the lower ones rising inside them; all sizes
        jl = lerp_at(JAW, ly)
        zc = lerp_at([(y, z) for y, z, r in SNOUT], ly)
        sr = lerp_at([(y, r) for y, z, r in SNOUT], ly)
        bot = zc - sr
        ul = min(jl + 0.35, sr * 0.9 - 0.05)                 # just outside the lower jaw, still under the snout's edge
        tl = rb.uniform(0.45, 0.75) + (0.3 if k == 3 else 0.0)
        tr = rb.uniform(0.17, 0.24) + (0.05 if k == 3 else 0.0)
        sk.append(part([S(sx * ul, ly, bot + 0.25, tr * 1.05), S(sx * (ul + 0.04), ly + 0.06, bot - tl * 0.45, tr * 0.55),
                        S(sx * (ul + 0.03), ly + 0.12, bot - tl, 0.015)], blend=0.12))
        ly2 = ly + 0.55
        jl2 = lerp_at(JAW, ly2)
        tl2 = rb.uniform(0.35, 0.6)
        top = 0.45 + lerp_at([(-1.0, 0.6), (3.0, 0.46), (6.8, 0.36), (9.6, 0.27)], ly2) * 0.9
        sk.append(part([S(sx * (jl2 - 0.05), ly2, top - 0.15, tr * 0.8), S(sx * (jl2 - 0.06), ly2 + 0.04, top + tl2 * 0.5, tr * 0.45),
                        S(sx * (jl2 - 0.07), ly2 + 0.07, top + tl2, 0.015)], blend=0.1))
    sk.append(part([S(sx * 1.4, -4.2, 4.0, 0.95), S(sx * 3.0, -7.2, 5.0, 0.72), S(sx * 3.6, -10.6, 4.8, 0.45),
                    S(sx * 3.15, -13.0, 3.8, 0.18), S(sx * 2.7, -14.0, 3.0, 0.05)], 0.15, blend=0.55))
    # hollows: the eye sunk into the bone under the brow, the nostril at the snout's tip
    sk.append(part([S(sx * 1.85, 0.6, 2.85, 0.95), S(sx * 1.95, 1.5, 2.85, 0.82)], cut=True, blend=0.2))
    F.d["trunks"].append({"what": "the dark at the back of the skull's eye", "smooth": True, "bark": SOCKET,
                          "points": [S(sx * 0.95, 0.4, 2.85, 0.55), S(sx * 1.0, 1.0, 2.85, 0.7), S(sx * 0.95, 1.6, 2.85, 0.5)]})
    sk.append(part([S(sx * 0.4, 10.4, 2.0, 0.28)], cut=True, blend=0.1))
F.d["sculpts"].append({"what": "the Bone Bridge's skull", "color": BONE, "step": 0.09, "parts": sk})
F.places.append((SK[0], SK[1], FL, 10, "the Bone Bridge's skull", "Ember River"))
for sy in (-1, 1):
    fire(bb[0] - 4, bb[1] + sy * 33, FL)
cf = RV[31]
for t in range(-22, 23, 4):                                  # the Chain Ford: stepping stones, chains to hold
    solid("a stone of the Chain Ford", cf[0] - 1.8, cf[1] + t - 1.8, FL - 12, cf[0] + 1.8, cf[1] + t + 1.8, FL - 0.2)
F.d["ropes"] += [{"top": [cf[0] + 2.5, cf[1] + t, FL + 22], "length": 21} for t in range(-20, 21, 8)]
F.places.append((ib[0], ib[1], FL, 8, "the Iron Bridge", "Ember River"))
F.places.append((bb[0], bb[1], FL, 8, "the Bone Bridge", "Ember River"))
F.places.append((cf[0], cf[1], FL, 8, "the Chain Ford", "Ember River"))
connect(F, (MW[0], MW[1] - 80, FL), (MW[0] + 40, 110, FL), carved=False, radius=6.0, wander=10)

# ---------------- the Ash Dunes (west) ----------------
AD = (-700.0, 380.0)
F.cave(AD[0], AD[1], FL, 210, "the Ash Dunes", "Ash Dunes", rough=0.25, height=54)
for x, y in scatter(r2, (AD[0] - 190, AD[1] - 190, AD[0] + 190, AD[1] + 190), 60, 30):
    if math.dist((x, y), AD) < 185:
        r = r2.uniform(10, 26)
        F.d["rocks"].append([x, y, FL - r * 0.8, r, 0.08])            # a drift of ash
for x, y in scatter(r2, (AD[0] - 170, AD[1] - 170, AD[0] + 170, AD[1] + 170), 8, 90):
    if math.dist((x, y), AD) < 170:
        for j in range(8):                                     # half-buried ribs of something that walked here
            a = j * math.pi / 7
            F.d["spires"].append({"at": [x + j * 3.2, y + math.cos(a) * 2, FL], "height": 6 + 4 * math.sin(a), "radius": 0.7})
for x, y in scatter(r2, (AD[0] - 180, AD[1] - 180, AD[0] + 180, AD[1] + 180), 18, 70):
    if math.dist((x, y), AD) < 175:
        fire(x, y, FL + 2)
for k in range(9):
    a = k * 2 * math.pi / 8
    rr = 0 if k == 8 else 120
    F.d["glows"].append([AD[0] + math.cos(a) * rr, AD[1] + math.sin(a) * rr, FL + 40, *EMBER, 1500, 160])
F.d["mist"].append({"what": "ash blowing over the dunes", "center": [AD[0], AD[1], FL + 6], "half": [190, 190, 6], "density": 0.012, "color": [0.55, 0.5, 0.48]})
F.places.append((AD[0], AD[1], FL, 210, "the Ash Dunes", "Ash Dunes"))
connect(F, (AD[0] + 200, AD[1] - 40, FL), (-520, 90, FL), carved=False, radius=5.0, wander=10)
connect(F, (AD[0] + 150, AD[1] + 130, FL), (MW[0] - 40, MW[1] - 40, FL), carved=False, radius=5.0, wander=10)

# ---------------- the Smoke Chimneys (south-west) ----------------
SC = []
for x, y in scatter(r2, (-900, -700, -420, -260), 7, 110):
    SC.append((x, y))
    F.cave(x, y, FL, 36, "a smoke chimney's floor", "Smoke Chimneys", rough=0.25, height=40)
    dig("a smoke chimney", x - 10, y - 10, FL - 120, x + 10, y + 10, -14, rough=0.9)   # its top lost in the rock
    F.d["mist"].append({"what": "smoke rising in a chimney", "center": [x, y, FL + 30], "half": [9, 9, 80], "density": 0.01, "color": [0.6, 0.45, 0.4]})
    F.d["glows"].append([x, y, FL - 100, *LAVA_GLOW, 1200, 120])
    for k in range(10):                                        # a ledge spiralling round the shaft
        a = k * 0.8
        lx, ly = x + math.cos(a) * 11.5, y + math.sin(a) * 11.5
        solid("a chimney ledge", lx - 2.2, ly - 2.2, FL - 1.5 + k * 3.2 - 1, lx + 2.2, ly + 2.2, FL - 1.5 + k * 3.2)
        if k % 3 == 2:
            fire(lx, ly, FL - 1.5 + k * 3.2)
    fire(x + 22, y, FL)
    fire(x - 22, y, FL)
for i, j in maze(r2, [(x, y, FL) for x, y in SC], extra=0.25, max_len=260):
    F.burrow((SC[i][0], SC[i][1], FL), (SC[j][0], SC[j][1], FL), radius=3.6, rough=0.3, wander=8)
F.places.append((-660, -480, FL, 220, "the Smoke Chimneys", "Smoke Chimneys"))
connect(F, nearest([(x, y, FL) for x, y in SC], (-560, -100))[:3], (-560, -60, FL), carved=False, radius=4.0)

# ---------------- the Glass Halls (south-east) ----------------
GH = carved_grid(F, r2, 220, -820, 10, 12, 30, FL, "a hall of black glass", "Glass Halls", width=3.6, height=10.0, room=0.15)
for x, y, z in GH:
    if r2.random() < 0.3:
        F.d["crystals"].append({"at": [x + r2.uniform(-1, 1), y + r2.uniform(-1, 1), FL], "count": 3, "size": 1.0, "color": [0.9, 0.3, 0.12]})
    if r2.random() < 0.6:
        fire(x + 1.4, y + 1.4, FL, RED)
F.places.append((355, -655, FL, 180, "the Glass Halls", "Glass Halls"))
connect(F, nearest(GH, (300, -480)), (300, -70, FL), carved=False, radius=4.0)

# ---------------- the Furnace Gate (east) ----------------
FG = (820.0, 120.0)
F.hall(FG[0] - 40, FG[1], FL, 90, 70, 50, "the court of the Furnace Gate", "Furnace Gate")
solid("the Furnace Gate's wall", FG[0] + 4, FG[1] - 35, FL - 1, FG[0] + 10, FG[1] + 35, FL + 50)
dig("the Furnace Gate", FG[0] + 3, FG[1] - 8, FL, FG[0] + 11, FG[1] + 8, FL + 26)
F.d["arches"].append({"what": "the Furnace Gate", "at": [FG[0] + 4, FG[1], FL], "facing": [1, 0], "width": 16, "height": 26})
for sy in (-1, 1):                                            # its two horned guardians, standing
    gx, gy = FG[0] - 4, FG[1] + sy * 20
    solid("a guardian's plinth", gx - 5, gy - 5, FL - 1, gx + 5, gy + 5, FL + 4)
    solid("a guardian's body", gx - 3, gy - 3.4, FL + 4, gx + 3, gy + 3.4, FL + 22)
    solid("a guardian's shoulders", gx - 3.4, gy - 5.5, FL + 18, gx + 3.4, gy + 5.5, FL + 22)
    F.d["rocks"].append([gx, gy, FL + 25, 3.0, 0.06])
    for hs in (-1, 1):                                        # its horns, sweeping up
        for t in range(6):
            F.d["rocks"].append([gx, gy + hs * (2.4 + t * 0.9), FL + 26.5 + t * 1.3 - (t * t) * 0.05, 1.1 - t * 0.12, 0.05])
    for hs in (-1, 1):
        solid("a guardian's spear", gx + 3.8, gy + hs * 4.6 - 0.4, FL + 4, gx + 4.6, gy + hs * 4.6 + 0.4, FL + 30)
dig("the glow beyond the Furnace Gate", FG[0] + 11, FG[1] - 20, FL, FG[0] + 60, FG[1] + 20, FL + 30)
F.d["lava"].append({"what": "molten rock beyond the Furnace Gate", "center": [FG[0] + 36, FG[1], FL - 0.6], "size": [48, 38]})
F.d["glows"].append([FG[0] + 30, FG[1], FL + 6, *LAVA_GLOW, 2400, 80])
for dx in range(-80, 1, 20):
    for sy in (-1, 1):
        fire(FG[0] + dx, FG[1] + sy * 30, FL)
F.d["glows"].append([FG[0] - 40, FG[1], FL + 34, *RED, 1600, 100])
F.places.append((FG[0], FG[1], FL, 30, "the Furnace Gate", "Furnace Gate"))
connect(F, (RV[-1][0] - 20, RV[-1][1] + 40, FL), (FG[0] - 84, FG[1] - 20, FL), carved=False, radius=5.0)

# ---------------- the Ember Shrine (south), and the Cinder Stair down ----------------
ES = (-80.0, -560.0)
F.add("rooms", {"what": "the Ember Shrine", "at": [ES[0], ES[1], FL + 2], "radius": 28, "rough": 0.08})
solid("the Ember Shrine's floor", ES[0] - 34, ES[1] - 34, FL - 24, ES[0] + 34, ES[1] + 34, FL)
solid("the undying fire's hearth", ES[0] - 4, ES[1] - 4, FL - 1, ES[0] + 4, ES[1] + 4, FL + 1.2)
fire(ES[0], ES[1], FL + 1.2, [1.0, 0.6, 0.25])
F.d["glows"].append([ES[0], ES[1], FL + 4, 1.0, 0.55, 0.22, 900, 50])
for k in range(10):                                           # offerings left round the fire
    a = k * 2 * math.pi / 10
    F.d["rocks"].append([ES[0] + math.cos(a) * 7, ES[1] + math.sin(a) * 7, FL + 0.4, r2.uniform(0.4, 0.8), 0.1])
for k in range(8):
    a = k * math.pi / 4
    F.d["pillars"].append({"at": [ES[0] + math.cos(a) * 22, ES[1] + math.sin(a) * 22, FL], "radius": 1.2, "height": 14})
    fire(ES[0] + math.cos(a + 0.4) * 18, ES[1] + math.sin(a + 0.4) * 18, FL)
F.add("stairs", {"what": "the Cinder Stair, down to floor 2", "from": [ES[0], ES[1] - 28, FL], "to": [ES[0], ES[1] - 90, FL - 40], "width": 5, "height": 6})
fire(ES[0] + 3, ES[1] - 88, FL - 40)
F.places.append((ES[0], ES[1], FL, 30, "the Ember Shrine", "Ember Shrine"))
F.places.append((ES[0], ES[1] - 90, FL - 40, 6, "the Cinder Stair: the way down to floor 2", "Ember Shrine"))
connect(F, (RV[16][0], RV[16][1] - 40, FL), (ES[0], ES[1] + 30, FL), carved=False, radius=4.6, wander=10)
connect(F, nearest(GH, (220, -560)), (ES[0] + 30, ES[1], FL), carved=True, radius=3.0)
connect(F, nearest([(x, y, FL) for x, y in SC], (-420, -560))[:3], (ES[0] - 30, ES[1], FL), carved=False, radius=3.6)

# the light is in the rock it falls on, not in floating balls of light
F.d["glows"] = [g[:8] + [0] for g in F.d["glows"]]

# ---------------- views for pictures ----------------
F.d["views"].update({
    "maw": {"eye": [MW[0] + 4, MW[1] + 150, 4], "look": [MW[0], MW[1] - 60, FL + 4], "float": True},
    "ember-river": {"eye": [RV[12][0], RV[12][1] - 30, FL + 16], "look": [RV[19][0], RV[19][1], FL - 6], "float": True},
    "bone-bridge": {"eye": [bb[0] - 16, bb[1] - 34, FL + 6], "look": [bb[0], bb[1], FL - 2], "float": True},
    "bone-skull": {"eye": S(-14, 15, 4.2, 0)[:3], "look": S(0, 1.5, 1.8, 0)[:3], "float": True},
    "bone-skull-close": {"eye": S(-4.6, 7.8, 2.5, 0)[:3], "look": S(0, 2.2, 2.2, 0)[:3], "float": True},
    "bone-walk": {"eye": [spine_x(-24), bb[1] - 24, spine_z(-24) + 1.5 + 1.7], "look": [spine_x(12), bb[1] + 12, spine_z(12) + 1.4], "float": True},
    "iron-bridge": {"eye": [ib[0] - 30, ib[1] - 40, FL + 6], "look": [ib[0], ib[1], FL - 2], "float": True},
    "river-roof": {"eye": [RV[5][0], RV[5][1] - 40, FL + 4], "look": [RV[9][0], RV[9][1] + 10, FL + 26], "float": True},
    "ash-dunes": {"eye": [AD[0] + 150, AD[1] - 60, FL + 4], "look": [AD[0], AD[1], FL + 6], "float": True},
    "glass-halls": {"eye": [GH[25][0], GH[25][1], FL + 1.7], "look": [GH[25][0], GH[25][1] + 30, FL + 3], "float": True},
    "furnace-gate": {"eye": [FG[0] - 70, FG[1] - 6, FL + 1.7], "look": [FG[0], FG[1], FL + 14]},
    "smoke-chimney": {"eye": [SC[0][0] - 24, SC[0][1] - 6, FL + 2], "look": [SC[0][0], SC[0][1], FL + 12], "float": True},
    "ember-shrine": {"eye": [ES[0] - 8, ES[1] + 16, FL + 1.7], "look": [ES[0], ES[1], FL + 2]},
})
out = f"{REPO}/data/labyrinths/cinder-maw-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
