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
    F.d["glows"].append([x, y, FL - 1, *LAVA_GLOW, 950, 110])                    # light off the river onto the walls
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


def spine_z(t):                                              # lying across, its ends resting on the banks
    return FL + 0.2 - max(0.0, (abs(t) - 22) / 12) * 0.6


# the spine: short vertebrae one after another, each with wings out to the sides and a spike on top (the spikes broken
# off to stubs where the delvers laid planks along its back to walk on, and standing tall where it lies on the banks)
WOOD = [0.42, 0.29, 0.18]
bone("the Bone Bridge's spine", [[spine_x(t), bb[1] + t, spine_z(t) - 0.5, 1.1] for t in range(-38, 39, 4)], 0.2)
for t in range(-36, 37, 3):
    end = max(0.0, (abs(t) - 26) / 10)                       # 0 across the river, up to 1 on the banks
    r = 1.55 - max(0.0, abs(t) - 26) / 18 + rb.uniform(-0.08, 0.08)
    x0, y0, z0 = spine_x(t), bb[1] + t, spine_z(t)
    bone("a vertebra of the Bone Bridge", [[x0, y0 - 0.95, z0, r * 0.8], [x0, y0, z0, r], [x0, y0 + 0.95, z0, r * 0.8]], 0.2)
    sh = 0.35 + end * rb.uniform(1.6, 2.6)                   # its spike: a stub, or tall on the banks
    bone("a vertebra's spike", [[x0, y0, z0 + r * 0.7, 0.42], [x0, y0 - 0.15 * sh, z0 + r * 0.8 + sh * 0.6, 0.28],
                                [x0, y0 - 0.35 * sh, z0 + r * 0.8 + sh, 0.04 + 0.12 * (1 - end)]], 0.5, [1.0, 0.0, 0.0])
    for sx in (-1, 1):
        L = rb.uniform(1.2, 1.9)
        bone("a wing of a vertebra", [[x0 + sx * r * 0.8, y0, z0 + 0.1, 0.45], [x0 + sx * (r + L * 0.6), y0 + 0.15, z0 + 0.25, 0.3],
                                     [x0 + sx * (r + L), y0 + 0.3, z0 + 0.1, 0.05]], 0.55)
    if end == 0:
        solid("the Bone Bridge's walkway", x0 - 0.9, y0 - 1.5, FL - 1.8, x0 + 0.9, y0 + 1.5, z0 + 0.4)
# the planks the delvers laid along its back, lashed between the stubs: the way across
for k in range(int(52 / 0.62)):
    t = -26 + k * 0.62
    x0, z = spine_x(t), spine_z(t) + 1.55 * 0.92 + 0.12
    w = 1.05 + 0.08 * math.sin(k * 2.3)
    F.d["trunks"].append({"what": "a plank laid on the Bone Bridge", "smooth": True, "bark": WOOD, "flat": 0.72, "flat_axis": [0.0, 0.0, 1.0],
                          "points": [[round(x0 - w, 3), round(bb[1] + t, 3), round(z + 0.03 * math.sin(k), 3), 0.24],
                                     [round(x0 + w, 3), round(bb[1] + t + 0.05 * math.sin(k * 1.7), 3), round(z, 3), 0.24]]})
# its ribs: each leaves the spine, rises a little, curves out and down round where the body was and thins to a point
# in the molten rock or the bank; longest over the river, shorter toward the neck and tail
for t in range(-27, 28, 3):
    x0, z0 = spine_x(t), spine_z(t)
    span = max(0.2, 1.0 - (abs(t) / 32) ** 2)
    for sx in (-1, 1):
        k = span * rb.uniform(0.85, 1.12)
        w = (0.35 + 0.3 * span) * rb.uniform(0.9, 1.1)
        sweep = rb.uniform(0.6, 1.6)                         # ribs sweep back toward the tail
        bone("a rib of the Bone Bridge", [[x0 + sx * 1.3, bb[1] + t, z0 + 0.5, w],
                                          [x0 + sx * (1.3 + 2.6 * k), bb[1] + t - 0.3 * sweep, z0 + 0.9 + 1.4 * k, w * 0.95],
                                          [x0 + sx * (1.3 + 5.6 * k), bb[1] + t - 0.8 * sweep, z0 + 0.2 + 1.0 * k, w * 0.8],
                                          [x0 + sx * (1.3 + 7.6 * k), bb[1] + t - 1.3 * sweep, z0 - 2.5 * k, w * 0.55],
                                          [x0 + sx * (1.3 + 8.3 * k), bb[1] + t - 1.6 * sweep, FL - 13.0 * k, 0.04]],
             0.6, [0.0, 1.0, 0.0])
# its skull, fallen off the north end and resting on its jaw on the bank beside the path, horns sweeping back
SK, ang = (bb[0] + 9.0, bb[1] + 44.0), -1.0              # its snout turned west, toward the path


def sk(lx, ly, lz):
    c, s_ = math.cos(ang), math.sin(ang)
    return [SK[0] + lx * c + ly * s_, SK[1] - lx * s_ + ly * c, FL + lz]


def skp(lx, ly, lz, r, up=0.55):
    """A point of the skull and its radius; all but the lower jaw sit a little up, so its mouth hangs open."""
    return sk(lx, ly, lz + up) + [r]


SIDE = [math.cos(ang), -math.sin(ang), 0.0]                  # the skull's own left-right
# the braincase behind, the top of the snout running forward from it
bone("the skull's braincase", [skp(0, -6.0, 3.0, 1.7), skp(0, -3.5, 3.5, 2.5), skp(0, -0.8, 3.4, 2.3), skp(0, 1.5, 3.0, 1.7)], 0.28)
# the snout: one long wedge of bone, deep at the root and narrowing to the tip (not a bundle of tubes)
bone("the skull's snout", [skp(0, 0.5, 2.65, 1.55), skp(0, 3.5, 2.45, 1.35), skp(0, 7.0, 2.2, 1.05), skp(0, 10.5, 1.95, 0.8),
                           skp(0, 12.6, 1.8, 0.55), skp(0, 13.4, 1.75, 0.3)], 0.3, SIDE)
for sx in (-1, 1):
    # the snout's sides and the upper jaw's edge
    bone("the skull's upper jaw", [skp(sx * 1.45, 0.5, 1.15, 0.42), skp(sx * 1.25, 4.5, 1.05, 0.38), skp(sx * 0.85, 8.5, 0.98, 0.32),
                                   skp(sx * 0.35, 12.4, 0.95, 0.24)], 0.4, SIDE)
    # the eye: a rim of bone round a deep, dark hollow; the brow heavier above it
    ring = [skp(sx * (2.15 + 0.12 * math.sin(a)), 0.9 + 1.05 * math.cos(a), 3.0 + 0.9 * math.sin(a), 0.3)
            for a in [k * math.pi / 6 for k in range(13)]]
    bone("the rim of the skull's eye", ring)
    bone("the hollow of the skull's eye", [skp(sx * 1.55, 0.1, 3.0, 0.55), skp(sx * 1.55, 0.9, 3.0, 0.9), skp(sx * 1.55, 1.7, 3.0, 0.55)],
         0.4, SIDE, SOCKET)
    bone("the skull's brow", [skp(sx * 1.2, -1.0, 3.85, 0.55), skp(sx * 2.15, 0.6, 4.0, 0.45), skp(sx * 2.2, 2.0, 3.75, 0.3)], 0.3)
    bone("the skull's cheekbone", [skp(sx * 2.2, 0.2, 2.2, 0.38), skp(sx * 2.4, -1.8, 2.2, 0.45), skp(sx * 2.3, -3.8, 2.3, 0.38)],
         0.45, [0.0, 0.0, 1.0])
    # the nostril: a small rim round a dark hole at the snout's tip
    nring = [skp(sx * 0.5, 12.25 + 0.38 * math.cos(a), 2.05 + 0.2 * math.sin(a), 0.1) for a in [k * math.pi / 5 for k in range(11)]]
    bone("the rim of the skull's nostril", nring)
    bone("the skull's nostril", [skp(sx * 0.36, 12.0, 2.03, 0.18), skp(sx * 0.36, 12.25, 2.03, 0.28), skp(sx * 0.36, 12.55, 2.03, 0.16)],
         0.4, SIDE, SOCKET)
    # the lower jaw, a little open, its hinge rising behind the cheek; it carries the skull's weight on the ground
    bone("the skull's lower jaw", [skp(sx * 2.4, -3.9, 2.85, 0.45), skp(sx * 2.25, -4.0, 1.2, 0.5, 0), skp(sx * 2.0, -1.5, 0.45, 0.5, 0),
                                   skp(sx * 1.5, 3.0, 0.4, 0.45, 0), skp(sx * 0.9, 8.0, 0.42, 0.38, 0), skp(sx * 0.35, 11.6, 0.48, 0.3, 0)],
         0.5, SIDE)
    for k in range(7):                                       # teeth: down from the upper jaw, up from the lower, between
        ly = 1.6 + k * 1.45
        lat = 1.4 - k * 0.15
        tl = 0.55 + 0.06 * (6 - k) + (0.25 if k == 5 else 0.0)
        bone("a tooth of the skull", [skp(sx * lat, ly, 0.95, 0.2), skp(sx * (lat - 0.04), ly + 0.08, 0.95 - tl * 0.5, 0.12),
                                      skp(sx * (lat - 0.08), ly + 0.12, 0.95 - tl * 0.8, 0.02)])
        ly2 = ly + 0.7
        lat2 = 1.5 - k * 0.17
        bone("a tooth of the skull's lower jaw", [skp(sx * lat2, ly2, 0.6, 0.17, 0), skp(sx * (lat2 - 0.03), ly2 + 0.06, 0.6 + tl * 0.45, 0.1, 0),
                                                  skp(sx * (lat2 - 0.06), ly2 + 0.1, 0.6 + tl * 0.75, 0.02, 0)])
    bone("the skull's horn", [skp(sx * 1.6, -4.5, 4.4, 0.85), skp(sx * 3.2, -7.5, 5.4, 0.65), skp(sx * 3.8, -11.0, 5.0, 0.4),
                              skp(sx * 3.2, -13.5, 3.9, 0.14), skp(sx * 2.6, -14.3, 3.1, 0.03)], 0.2)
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
    "bone-skull": {"eye": [bb[0] - 14, bb[1] + 30, FL + 5], "look": [SK[0], SK[1] + 2, FL + 1.5], "float": True},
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
