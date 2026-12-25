"""Writes Everwake's floor 2, the Evergarden (data/labyrinths/everwake-floor-2.json): a garden under a painted sky, kept in
flower for nine hundred years so that it would be the first thing the king saw.

python3 everwake2.py [neverdeep repo dir]

  The Potting Hall (north): the Lamplighter's stair comes down among rakes, pots and one very old hat.
  The Evergarden (middle): a cavern 700 ft across, grass and hedges and trees in blossom, a lake, a sky of pale lamps.
  The Queen's Cherry (its middle): one tree 90 ft high on an island. The gardener sleeps under it. She isn't asleep.
  The Hedge Rooms (west of it): a maze clipped every morning into the same shape.
  The Standing Feast (east): a hall 400 ft long laid for four hundred, the soup still hot, every chair but one taken.
  The Kitchens (north-east): where the soup comes from. The cooks would like some company.
  The Library of Promises (west): everything the king ever swore to do, bound in white.
  The Orrery (south): a dome with the sun hung in it and nine worlds going round, and behind it the way down.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from everwake import *  # noqa: E402,F403

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = floor("Everwake, floor 2: the Evergarden", 9002, __doc__, [0.16, 0.18, 0.22], [0.34, 0.42, 0.52, 0.0008], 290)
FL = -160.0
rnd = random.Random(90021)
from works import Works  # noqa: E402
G = Works(F)
G.depth = 7
G.kinds = {}
G.facing_in, G.came_from = 270, "everwake-floor-1"
G.campers = [("cook", "human"), ("cook", "halfling"), ("scullion", "human")]
SKY = [0.72, 0.86, 1.0]

# ---- the Potting Hall
G.district("the Potting Hall", "a low hall of pots, rakes and one very old hat", "gold", "the old hat", None, ())
START = G.entry("the Lamplighter's stair, up to the Procession", (0, 252, FL + 26), (0, 204.9, FL), width=5, hgt=6)
G.place(0, 252, FL + 26, 6, "the Lamplighter's stair: the way up to the Procession")
G.vaulted(0, 192, FL, 24, 26, 10, "the Potting Hall", along="y", bay=8, lamps=CANDLE)
for k in range(4): G.fill(-11, 184 + k * 5, FL, -9, 187 + k * 5, FL + 0.9, "a potting bench", built=True)
door(G, (0, 181), (0, 150), FL, 7, 7, "the garden door")
G.put("arches", {"what": "the garden door", "at": [0, 178, FL], "facing": [0, -1], "width": 6.6, "height": 7})
for e in (-1, 1): G.put("braziers", [e * 2.9, 172, FL, *GOLD]); G.put("braziers", [e * 2.9, 164, FL, *GOLD])

# ---- the Evergarden
G.district("the Evergarden", "grass, clipped hedges and trees in blossom under a sky of pale lamps, 700 ft across", "a spring morning, always the same one", "the Queen's Cherry", (0, 60, FL, 90, "the Evergarden"), ("plants", "insects"))
G.cavern(FL, [(0, 60, 98, 56), (-72, 30, 62, 46), (72, 30, 62, 46), (0, -30, 60, 44)], "the Evergarden", rough=0.08)
for k in range(9):
    a = k / 9 * math.tau
    G.put("glows", [math.cos(a) * 62, 48 + math.sin(a) * 62, FL + 36, *SKY, 1000, 130, 0])
G.put("glows", [0, 50, FL + 44, 1.0, 0.95, 0.85, 1700, 170, 0])
G.put("glows", [-78, 26, FL + 30, *SKY, 600, 90, 0]); G.put("glows", [78, 26, FL + 30, *SKY, 600, 90, 0]); G.put("glows", [0, -40, FL + 30, *SKY, 600, 90, 0])
G.put("paving", {"min": [-138, -92], "max": [138, 164], "lawn": True})
for cx, cy, r in ((0, 104, 52), (0, -28, 46), (-84, 6, 40), (84, 22, 48), (-56, 62, 42), (46, 74, 42)):
    G.put("cover", {"what": "the Evergarden's lawns", "center": [cx, cy, FL], "radius": r, "kind": "grass,grass,grass,grass,ferns", "density": 1.5})
G.lake(-34, 32, 34, 88, FL, "the Evergarden's lake", [0.05, 0.16, 0.20], deep=2.0, rough=1.5)
G.fill(-15, 46, FL - 3, 15, 74, FL + 0.25, "the Queen's island")
G.fill(-2.2, 72, FL - 1.2, 2.2, 92, FL + 0.35, "the white bridge", built=True); G.fill(-2.2, 28, FL - 1.2, 2.2, 48, FL + 0.35, "the white bridge", built=True)
def road(x0, y0, x1, y1): G.fill(x0, y0, FL - 0.5, x1, y1, FL + 0.08, "a white path", built=False), G.put("paving", {"min": [min(x0, x1), min(y0, y1)], "max": [max(x0, x1), max(y0, y1)]})
road(-2, 90, 2, 154); road(-2, -80, 2, 30); road(-128, 24, -36, 28); road(36, 24, 130, 28); road(-40, 24, 40, 28)
# the Queen's Cherry
G.put("trunks", {"what": "the Queen's Cherry", "points": [[1.5, 61, FL + 21, 1.0], [-1.2, 59.5, FL + 11, 1.7], [0, 60, FL - 0.4, 2.4]], "bark": [0.36, 0.27, 0.24], "flare": 0.9})
clumps = [(1.5, 61, 25, 8.5)] + [(1 + math.cos(k * 0.785) * 10.5, 60 + math.sin(k * 0.785) * 10.5, 20.5 + (k % 3) * 1.6, 5.6 + (k % 2)) for k in range(8)]
G.put("sculpts", {"what": "the Queen's Cherry, in flower", "color": BLOSSOM[0], "step": 0.42, "parts": [{"points": [[x, y, FL + z, r], [x + 0.2, y, FL + z + 1.0, r * 0.94]], "blend": 1.0} for x, y, z, r in clumps]})
for k in range(8):
    x, y, z, r = clumps[k + 1]
    G.put("trunks", {"what": "a bough of the Queen's Cherry", "points": [[x, y, FL + z, 0.25], [x * 0.55, 60 + (y - 60) * 0.55, FL + 15.5, 0.55], [0, 60, FL + 10.5, 0.9]], "bark": [0.36, 0.27, 0.24]})
G.put("glows", [0, 60, FL + 9, *ROSE, 500, 34, 0])
# trees in rows, some in flower
spots = [(-56, 100), (-40, 122), (-22, 136), (22, 136), (40, 122), (56, 100), (66, 74), (-66, 74), (-60, 6), (60, 6), (-24, -20), (24, -20), (-30, -52), (30, -52), (-96, 52), (-112, 6), (-88, -4), (96, 52), (112, 6), (88, -4), (-16, 108), (16, 108), (-12, 4), (12, 4)]
for k, (x, y) in enumerate(spots):
    tree(G, x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2), FL, rnd.uniform(5.5, 9), rnd.uniform(3.0, 4.6), rnd, BLOSSOM if k % 3 == 0 else LEAF)
# the Hedge Rooms, west: rings with their doors on different sides
G.district("the Hedge Rooms", "a maze clipped every morning into the same shape", "a spring morning", "the sundial, always at ten", None, ("plants", "insects"))
hx, hy = -78, 56
for s, gap in ((15, "e"), (10, "w"), (5, "s")):
    for side in "nesw":
        a, b = {"n": ((hx - s, hy + s), (hx + s, hy + s)), "s": ((hx - s, hy - s), (hx + s, hy - s)), "e": ((hx + s, hy - s), (hx + s, hy + s)), "w": ((hx - s, hy - s), (hx - s, hy + s))}[side]
        if side == gap:
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = ((b[0] - a[0]) / (2 * s), (b[1] - a[1]) / (2 * s))
            hedge(G, [a, (m[0] - u[0] * 1.9, m[1] - u[1] * 1.9)], FL); hedge(G, [(m[0] + u[0] * 1.9, m[1] + u[1] * 1.9), b], FL)
        else: hedge(G, [a, b], FL)
G.put("pillars", {"at": [hx, hy, FL], "radius": 0.5, "height": 1.3})
G.reward(hx + 1.8, hy + 1.6, FL, "a sundial's shadow, folded small", GOLD)
for a, b in (((-20, 96), (-20, 118)), ((20, 96), (20, 118)), ((-50, 34), (-38, 34)), ((38, 34), (50, 34)), ((-6, -10), (-6, -40)), ((6, -10), (6, -40))): hedge(G, [a, b], FL, h=1.4, r=0.6, color=LEAF[0])
for e in (-1, 1): plinth(G, e * 8, 146, FL, 2.6, 0.8); giant(G, e * 8.2, 146, FL + 0.8, 0.8, 270, "a stone knight with a bird's nest in his helm")
G.lair(-88, 24, FL, 14, "plants", "Rose Alraune", "she was a rose bush. She was a very good one", 0)
G.lair(84, 40, FL, 14, "insects", "Moon Moth", "they drink the light out of the lamps", 0)
G.lair(16, -34, FL, 13, "plants", "Thorn Warden", "the hedges' older brother", 0)
G.guardian(0, 51, FL + 0.25, 13, "the Gardener, a Grove Mother who has pruned the same nine hundred springs", "plants", "you've trodden on something")
G.vista((0, 150, FL + 1.7), (0, 60, FL + 20), "blossom, a great way off, over the hedges")

# ---- the Standing Feast (east)
G.district("the Standing Feast", "a hall 400 ft long laid for four hundred, the soup still hot", "candles, down three tables", "the empty chair", (192, 26, FL, 50, "the Standing Feast"), ("spirits", "undead"))
dress(G, "the Standing Feast", 196, 26, FL, 124, 38, 22, (1, 0), "temple", 95, door=4.5, grand=1.7)
door(G, (118, 26), (137, 26), FL, 8, 9, "the feast's doors")
for y in (17.5, 26, 34.5): table(G, 146, y - 1.3, 240, y + 1.3, FL, "the feast's long table")
G.lair(170, 21.7, FL, 5, "spirits", "Haunt Lord", "the toastmaster; he has been on his feet for nine hundred years", 0)
G.lair(224, 30.3, FL, 5, "undead", "Vampire Count", "a guest who came late and stayed", 0)

# ---- the Kitchens (north-east): the safe camp
G.district("the Kitchens", "copper pots, a fire you could roast an ox in, and people glad to see you", "firelit", "the great hearth", None, ())
G.vaulted(180, 72, FL, 40, 22, 11, "the Kitchens", along="x", bay=10, lamps=CANDLE); FIRE_ = [1.0, 0.62, 0.32]
door(G, (180, 43), (180, 62), FL, 4, 5, "the servers' door")
G.fill(172, 80.5, FL, 188, 83.5, FL + 1.0, "the great hearth", built=True)
for k in range(3): G.put("braziers", [175 + k * 5, 82, FL + 1.0, *FIRE_])
table(G, 166, 66, 176, 67.8, FL, "a kitchen table")
G.camp(188, 70, FL, "the Kitchens, a safe camp", seats=4)

# ---- the Library of Promises (west)
G.district("the Library of Promises", "everything the king ever swore to do, bound in white, none of it done", "gold", "the last book", (-176, 26, FL, 40, "the Library of Promises"), ("oddities",))
dress(G, "the Library of Promises", -180, 26, FL, 92, 34, 18, (-1, 0), "hall", 92, door=4.0, grand=1.4)
door(G, (-118, 26), (-136, 26), FL, 7, 8, "the library's door")
for k in range(5):
    for e in (-1, 1): G.fill(-154 - k * 11, 26 + e * 9.5, FL, -152.6 - k * 11, 26 + e * 15.5, FL + 5.2, "a case of books", built=True)
G.d["unreached"].append({"box": [-230, 8, -136, 44], "above": FL + 2.5, "why": "the tops of the bookcases"})
G.lair(-186, 26, FL, 9, "oddities", "Archive Keeper", "he will read you all of it", 0)
G.nook([(-200, 43, FL), (-204, 52, FL), (-212, 58, FL), (-220, 56, FL)], "the one promise he kept, on a card", PALE)

# ---- the Orrery (south)
G.district("the Orrery", "a dome with the sun hung in it and nine worlds going round", "the sun's", "the sun", (0, -132, FL, 34, "the Orrery"), ("elementals", "spirits"))
G.put("rooms", {"what": "the Orrery", "at": [0, -132, FL + 8], "radius": 36})
G.fill(-38, -170, FL - 34, 38, -94, FL, "the Orrery: its floor", built=True); G.place(0, -132, FL, 34, "the Orrery", 40)
door(G, (0, -76), (0, -101), FL, 8, 9, "the Orrery's door")
G.put("sculpts", {"what": "the sun", "color": [1.0, 0.86, 0.45], "step": 0.2, "parts": [{"points": [[0, -132, FL + 21, 4.2], [0.1, -132, FL + 21, 4.2]], "blend": 0.1}]})
G.put("glows", [0, -132, FL + 15.5, 1.0, 0.86, 0.55, 900, 80, 0]); G.put("glows", [6, -127, FL + 24, 1.0, 0.86, 0.55, 300, 40, 0])
WORLDS = [(9, 0.7, [0.72, 0.62, 0.52]), (12.5, 1.1, [0.95, 0.82, 0.55]), (16, 1.25, [0.36, 0.60, 0.86]), (19, 0.9, [0.86, 0.42, 0.30]), (22.5, 2.2, [0.86, 0.72, 0.56]), (26, 1.8, [0.92, 0.86, 0.66]), (28.5, 1.4, [0.60, 0.84, 0.86]), (30.5, 1.3, [0.36, 0.44, 0.86])]
for k, (r, s, c) in enumerate(WORLDS):
    a = k * 2.4 + 0.4; z = FL + 21 + math.sin(k * 1.9) * 1.8
    G.put("sculpts", {"what": "one of the worlds", "color": c, "step": 0.12, "parts": [{"points": [[math.cos(a) * r, -132 + math.sin(a) * r, z, s], [math.cos(a) * r + 0.05, -132 + math.sin(a) * r, z, s]], "blend": 0.05}]})
    n = 40
    ring = [[round(math.cos(j / n * math.tau) * r, 2), round(-132 + math.sin(j / n * math.tau) * r, 2), round(FL + 21 + (z - FL - 21) * math.cos(j / n * math.tau - a), 2), 0.07] for j in range(n + 1)]
    G.put("sculpts", {"what": "a world's road", "color": [0.95, 0.76, 0.36], "step": 0.09, "parts": [{"points": ring, "blend": 0.0}]})
for k in range(10):
    a = (k + 0.5) / 10 * math.tau
    G.put("pillars", {"at": [math.cos(a) * 31, -132 + math.sin(a) * 31, FL], "radius": 1.2, "height": 0}); G.put("braziers", [math.cos(a) * 27, -132 + math.sin(a) * 27, FL, *GOLD])
G.lair(0, -132, FL, 16, "elementals", "Sylph", "she turns the handle", 0)
G.d["unreached"].append({"box": [-40, -172, 40, -92], "above": FL + 5, "why": "the Orrery's dome"})
door(G, (0, -160), (0, -181), FL, 5, 6, "the way behind the sun")
G.way([(0, -180.2, FL), (0, -204.8, FL - 15)], "the stair under the sky", cut=True, width=5, hgt=6, lamps=GOLD, gap=8)
G.hall(0, -211, FL - 15, 16, 14, 7, "the landing under the sky"); G.put("braziers", [-5, -214, FL - 15, *GOLD]); G.put("braziers", [5, -214, FL - 15, *GOLD])
G.exit(0, -214, FL - 15, "the stair under the sky, down to the Waking Throne", "floor 3", ("the Orrery's handle: turn it till the tenth world comes round", (12, -118, FL + 0.5)), facing=270)
G.shortcut([(-132, 40, FL), (-122, 60, FL), (-104, 78, FL), (-84, 86, FL)], "the reading path", "a hedge gate, latched on the library's side", r=2.2)

G.d["unreached"].append({"box": [-170, -100, 170, 170], "above": FL + 1.6, "why": "hedges, trees and rocks in the Evergarden"})
G.view("garden", (0, 148, FL + 1.8), (0, 60, FL + 12)); G.view("cherry", (0, 96, FL + 2), (0, 60, FL + 12)); G.view("hedge-rooms", (-56, 76, FL + 9), (-80, 54, FL), float_=True)
G.view("feast", (140, 22, FL + 1.8), (240, 27, FL + 4)); G.view("kitchens", (166, 72, FL + 1.8), (186, 76, FL + 2)); G.view("library", (-140, 26, FL + 1.8), (-220, 26, FL + 5)); G.view("orrery", (0, -102, FL + 1.8), (0, -136, FL + 15))
G.finish("everwake-floor-2", START)
out = f"{REPO}/data/labyrinths/everwake-floor-2.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list) and v})
