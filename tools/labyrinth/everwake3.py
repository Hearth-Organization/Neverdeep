"""Writes Everwake's floor 3, the Waking Throne (data/labyrinths/everwake-floor-3.json): what the rest of it was built to guard.

python3 everwake3.py [neverdeep repo dir]

  The Stair Hall (north): the stair under the sky comes down to a door with no handle on this side.
  The Long Fall (north): a chasm 700 ft across with a white bridge over it, two rivers going down into the dark on either
      hand, and a stone knight at every pier.
  The Gatehouse (middle): what the bridge ends at. It has been closed once.
  The Sworn (east): the king's own guard, sixty beds, sixty swords, nobody asleep.
  The Tally Rooms (west): his gold, counted every night. The counting never comes out the same.
  The Waking Throne (south): a hall 500 ft long and as high as a cathedral, and somebody keeping the chair warm.
  The King's Bedroom (behind it): the reason for all of it. The bed has been slept in.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from everwake import *  # noqa: E402,F403

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = floor("Everwake, floor 3: the Waking Throne", 9003, __doc__, [0.080, 0.085, 0.13], [0.09, 0.10, 0.17, 0.0010], 290)
FL = -260.0
rnd = random.Random(90031)
from works import Works  # noqa: E402
G = Works(F)
G.depth = 9
G.kinds = {}
G.facing_in, G.came_from = 270, "everwake-floor-2"
G.campers = [("captain", "elf"), ("smith", "dwarf"), ("trader", "beastfolk")]

# ---- the Stair Hall
G.district("the Stair Hall", "a white hall with one door, and no handle on this side of it", "gold", "the door", None, ())
START = G.entry("the stair under the sky, up to the Evergarden", (0, 328, FL + 30), (0, 270.9, FL), width=6, hgt=7)
G.place(0, 328, FL + 30, 6, "the stair under the sky: the way up to the Evergarden")
dress(G, "the Stair Hall", 0, 258, FL, 26, 26, 14, (0, -1), "temple", 96, open=True, door=3.6)
door(G, (0, 246), (0, 228), FL, 8, 10, "the door with no handle")
G.put("arches", {"what": "the door with no handle", "at": [0, 243, FL], "facing": [0, -1], "width": 7.6, "height": 10})

# ---- the Long Fall
G.district("the Long Fall", "a chasm 700 ft across, a white bridge, two rivers going down into the dark", "moonlight from nowhere, and lamps on the bridge", "the bridge", (0, 130, FL, 90, "the Long Fall"), ("spirits", "undead"))
for y in range(38, 230, 24):
    for z, r in ((FL + 18, 58), (FL - 30, 56), (FL - 78, 54)):
        G.put("rooms", {"what": "the Long Fall", "at": [rnd.uniform(-5, 5), y, z], "radius": r + rnd.uniform(-3, 3), "rough": 0.10})
G.fill(-26, 222, FL - 14, 26, 250, FL, "the north landing", built=True); G.fill(-34, 4, FL - 14, 34, 34, FL, "the south landing", built=True)
G.stone_bridge((0, 224), (0, 32), FL, 11, "the white bridge over the Long Fall", thick=3.0)
for k in range(5):
    y = 204 - k * 37
    G.fill(-9.5, y - 5.5, FL - 130, 9.5, y + 5.5, FL - 1.0, "a pier of the white bridge", built=True)
    for e in (-1, 1):
        G.fill(e * 5.4, y - 5, FL - 3, e * 12.6, y + 5, FL + 0.6, "a bastion of the white bridge", built=True)
        giant(G, e * 9.2, y, FL + 0.6, 1.25, 180 if e > 0 else 0, "a stone knight of the bridge")
        G.put("braziers", [e * 6.3, y - 4, FL + 0.7, *GOLD]); G.put("braziers", [e * 6.3, y + 4, FL + 0.7, *GOLD])
for x, y in ((-46, 150), (46, 104)):
    G.put("falls", {"what": "a river going down into the Long Fall", "top": [x, y, FL + 46], "bottom": FL - 118, "width": 12})
    G.put("glows", [x * 0.85, y, FL + 26, *MOON, 700, 70, 0]); G.put("glows", [x * 0.85, y, FL - 40, *MOON, 700, 80, 0])
G.put("pools", {"what": "the water at the bottom of the Long Fall", "center": [0, 130, FL - 120], "size": [120, 220], "color": [0.02, 0.06, 0.12]})
for k in range(5): G.put("glows", [(-1) ** k * 20, 210 - k * 40, FL + 52, *MOON, 900, 95, 0]); G.put("glows", [(-1) ** k * 24, 200 - k * 40, FL - 104, 0.35, 0.55, 1.0, 900, 80, 0])
G.put("mist", {"what": "spray, far down", "center": [0, 130, FL - 80], "half": [54, 105, 34], "density": 0.012, "color": [0.55, 0.68, 1.0]})
G.d["unreached"] += [{"box": [-80, -30, 80, 260], "below": FL - 1.2, "why": "the Long Fall: a deadly drop"}, {"box": [-80, 34, 80, 226], "above": FL + 0.8, "why": "ledges and the knights' laps"}]
G.lair(0, 178, FL, 5, "undead", "Bone Wyvern", "it lands behind you", 0)
G.lair(0, 86, FL, 5, "spirits", "Soul Reaper", "the toll", 0)
G.vista((0, 236, FL + 1.7), (0, 0, FL + 14), "the Gatehouse, at the far end of the bridge, every window lit")

# ---- the Gatehouse
G.district("the Gatehouse", "a square white hall where three roads meet", "gold", "the closed gate", (0, -22, FL, 24, "the Gatehouse"), ("undead", "constructs"))
dress(G, "the Gatehouse", 0, -18, FL, 40, 44, 22, (0, -1), "temple", 97, open=True, door=5.0, grand=1.6)
door(G, (0, 12), (0, 2), FL, 11, 13, "the gate, open")
G.put("arches", {"what": "the gate, open", "at": [0, 5.6, FL], "facing": [0, -1], "width": 10.4, "height": 13})
G.lair(-9, -26, FL, 9, "undead", "Death Knight", "the gate captain; he closed it once, and has thought about it since", 0)

# ---- the Sworn (east)
G.district("the Sworn", "sixty beds, sixty swords, nobody asleep", "low lamps", "the bed that's made badly", (92, -18, FL, 30, "the Sworn"), ("undead", "constructs"))
door(G, (18, -18), (52, -18), FL, 6, 7, "the guard's passage")
dress(G, "the Sworn", 92, -18, FL, 84, 30, 14, (1, 0), "hall", 98, door=3.4)
for k in range(9):
    for e in (-1, 1): G.fill(56 + k * 7.6, -18 + e * 10.6, FL, 58.2 + k * 7.6, -18 + e * 14.2, FL + 0.7, "a guard's bed, made", built=True)
G.lair(80, -18, FL, 11, "undead", "Black Bone Knight", "first watch", 0)
G.lair(112, -18, FL, 11, "constructs", "Armor of the Fallen", "second watch", 0)
G.nook([(100, -2, FL), (102, 8, FL), (110, 16, FL), (120, 16, FL)], "a letter home, sixty times over, never sent", PALE)

# ---- the Tally Rooms (west)
G.district("the Tally Rooms", "gold to the knee, counted every night", "gold, off gold", "the scale", (-88, -18, FL, 34, "the Tally Rooms"), ("constructs", "oddities"))
door(G, (-18, -18), (-50, -18), FL, 5, 6, "the counting-house door")
dress(G, "the Tally Rooms", -86, -18, FL, 74, 44, 17, (-1, 0), "hall", 99, door=3.0)
for k in range(26):
    x, y = rnd.uniform(-116, -56), -18 + rnd.choice((-1, 1)) * rnd.uniform(5.5, 18.5)
    heap(G, x, y, FL, rnd.uniform(1.0, 2.9), rnd, (1.0, 0.74 + rnd.uniform(-0.05, 0.05), 0.26))
G.lair(-92, -18, FL, 9, "constructs", "Treasure Hoarder", "one of the chests has been counting too", 0)
G.reward(-114, -8, FL, "one coin with your face on it", GOLD)

# ---- the Waiting Room: the safe camp
G.district("the Waiting Room", "benches, a fire, and three people with appointments", "firelit", "the clock", None, ())
door(G, (12, -38), (12, -52), FL, 3.4, 4, "the side door to the Waiting Room")
G.hall(30, -58, FL, 44, 16, 7, "the Waiting Room")
G.camp(38, -58, FL, "the Waiting Room, a safe camp", seats=4)
for k in range(4): G.fill(13 + k * 4.6, -65.4, FL, 16 + k * 4.6, -64.2, FL + 0.55, "a bench", built=True)

# ---- the Waking Throne
G.district("the Waking Throne", "a hall 500 ft long and as high as a cathedral, and somebody keeping the chair warm", "ten thousand lamps and one tall window", "the Throne", (0, -130, FL, 60, "the Waking Throne"), ("undead",))
door(G, (0, -38), (0, -70), FL, 12, 16, "the last door"); G.put("arches", {"what": "the last door", "at": [0, -66, FL], "facing": [0, -1], "width": 11.4, "height": 15})
TY = -144
dress(G, "the Waking Throne", 0, TY, FL, 60, 154, 46, (0, -1), "temple", 100, open=True, door=6.0, grand=2.9)
for k in range(5):
    for e in (-1, 1): plinth(G, e * 9.4, -88 - k * 21, FL, 2.8, 0.8, "a kneeling knight's plinth"); giant(G, e * 9.6, -88 - k * 21, FL + 0.8, 1.05, 180 if e > 0 else 0, "one of the king's own")
ZT = G.dais(0, -205, FL, 40, 28, 9, "the steps of the Waking Throne")
for q, (w, d, h0, h1) in enumerate(((7.0, 5.0, 0, 1.0), (5.4, 4.2, 1.0, 1.9))): G.fill(-w / 2, -211 - d / 2, ZT + h0, w / 2, -211 + d / 2, ZT + h1, "the Waking Throne", built=True)
G.fill(-2.9, -213.4, ZT + 1.9, 2.9, -212.2, ZT + 9.5, "the Waking Throne's back", built=True)
for e in (-1, 1): G.fill(e * 2.0, -212.2, ZT + 1.9, e * 2.9, -209.4, ZT + 3.0, "the Waking Throne's arm", built=True)
rays = []
for k in range(11):   # a sunrise of gilt blades behind it
    a = math.radians(12 + k * 15.6); L = 11 if k % 2 == 0 else 8
    rays.append({"points": [[math.cos(a) * 2.2, -213.0, ZT + 7.0 + math.sin(a) * 2.2, 0.42], [math.cos(a) * L, -213.0, ZT + 7.0 + math.sin(a) * L, 0.07]], "blend": 0.1, "flat": 0.55, "flat_axis": [0, 1, 0]})
rays.append({"points": [[0, -213.0, ZT + 8.4, 1.7], [0, -213.0, ZT + 8.6, 1.7]], "blend": 0.2, "flat": 0.7, "flat_axis": [0, 1, 0]})
G.put("sculpts", {"what": "the Waking Throne's sunrise", "color": [1.0, 0.78, 0.32], "step": 0.12, "parts": rays})
G.put("glows", [0, -207, ZT + 13, *GOLD, 520, 40, 0]); G.put("glows", [0, -200, ZT + 6, 1.0, 0.86, 0.62, 160, 24, 0])
for e in (-1, 1):
    for k in range(3): G.put("braziers", [e * (9 + k * 3.6), -199 - k * 4, ZT if k else ZT, *GOLD])
G.guardian(0, -186, FL, 24, "the Regent, an Elder Lich who has kept the chair warm so long he's forgotten it isn't his", "undead", "\"His Majesty is not receiving.\"")
G.d["unreached"].append({"box": [-22, -222, 22, -190], "above": ZT + 0.8, "why": "the Throne itself"})

# ---- the King's Bedroom
G.district("the King's Bedroom", "a quiet room with a window painted on the wall", "one candle", "the bed", (0, -246, FL, 12, "the King's Bedroom"), ())
G.way([(24, -214, FL), (32, -222, FL), (30, -238, FL), (15, -244, FL)], "the little door behind the arras", cut=True, width=2.6, hgt=3.6, lamps=CANDLE, gap=14)
dress(G, "the King's Bedroom", 0, -244, FL, 30, 24, 10, (-1, 0), "hall", 101, open=True, door=1.6)
G.fill(-9, -249, FL, -3, -241.5, FL + 0.95, "the king's bed", built=True); G.fill(-9.8, -249.4, FL, -9, -241.1, FL + 3.2, "the king's bed's head", built=True)
G.put("braziers", [-7.4, -239.4, FL, *CANDLE]); G.put("glows", [-6, -245, FL + 4, *CANDLE, 60, 16, 0])
G.reward(-1.2, -250, FL, "the crown of Everwake, left on the pillow, and the bed still warm", GOLD)
G.shortcut([(8, -256, FL), (8, -266, FL), (30, -276, FL), (60, -250, FL), (76, -200, FL), (74, -120, FL), (62, -76, FL), (50, -62, FL)], "the king's own way out", "a latch on the bedroom's side, still swinging", r=2.0)

G.cavern(FL, [(60, -250, 7, 7)], "the king's own way out: the turn", label=False)
G.exit(62, -252, FL, "the king's own way out, up to the Foregate", "everwake-floor-1", facing=0)
G.d["exits"][-1].update(deepway=True, about="a stair he had built for himself, and used")

G.d["unreached"].append({"box": [-126, -42, 136, 4], "above": FL + 0.6, "why": "beds, heaps and tables"})
G.view("bridge", (0, 232, FL + 1.8), (0, 60, FL + 9)); G.view("long-fall", (4.6, 168, FL + 2), (-46, 150, FL - 8), float_=True); G.view("gatehouse", (0, 26, FL + 1.8), (0, -40, FL + 7))
G.view("tally-rooms", (-52, -18, FL + 1.8), (-110, -20, FL + 2)); G.view("sworn", (54, -18, FL + 1.8), (130, -18, FL + 3)); G.view("throne", (0, -74, FL + 1.8), (0, -212, FL + 12)); G.view("bedroom", (12, -240, FL + 1.8), (-8, -246, FL + 1.5))
G.finish("everwake-floor-3", START)
out = f"{REPO}/data/labyrinths/everwake-floor-3.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list) and v})
