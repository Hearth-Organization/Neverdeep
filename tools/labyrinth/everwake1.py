"""Writes Everwake's floor 1, the Procession (data/labyrinths/everwake-floor-1.json): the way a dead king was carried in, a
quarter of a mile of white stone, and every lamp along it still lit.

python3 everwake1.py [neverdeep repo dir]

  The Foregate (north): the Long Stair comes down from the clearing under a gate made for giants.
  The Procession (middle): a nave 600 ft long between twelve stone knights, each of them kneeling, each 22 ft high.
  The Rotunda (south of it): a dome 220 ft across over a ring of black water, one candle burning in the middle.
  The Household (west): the tombs of everyone who chose to be buried with him, from the marshal to the boot boy.
  The Drill Hall (east): suits of armor in ranks. They turn their heads.
  The Unlit Rows (south-west): the poor dead in the dark, shelf over shelf.
  The Diggers' Cut (north-east): the hole grave robbers made, and the camp of those who stayed to look.
  The Lamplighter's Chapel (south): the warden of the floor, and behind the altar the stair down.
Everything comes from a fixed seed: the floor is the same every time, so it can be learned."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from everwake import *  # noqa: E402,F403
from labyrinth import carved_grid, nearest  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
F = floor("Everwake, floor 1: the Procession", 9001, __doc__, [0.085, 0.085, 0.11], [0.10, 0.085, 0.08, 0.0012])
FL = -60.0
r2 = random.Random(90011)
UR = carved_grid(F, random.Random(90012), -190, -190, 7, 6, 21, FL - 6, "an unlit row", "the Unlit Rows", width=3.0, height=4.2, room=0.35)
from works import Works  # noqa: E402
G = Works(F)
G.depth = 5
G.kinds = {"undead": ["Bone", "Restless"], "constructs": ["Armor", "Blade"], "spirits": ["Haunt"]}
G.kinds = {}
G.facing_in, G.came_from = 270, "the surface"
G.campers = [("grave robber", "human"), ("scholar", "elf"), ("cook", "halfling")]

# ---- the Foregate
G.district("the Foregate", "a hall behind a gate made for giants, its floor worn by nobody", "gold, by lamps nobody is seen to fill", "the Long Stair", None, ())
START = G.entry("the Long Stair, down from the clearing", (0, 292, FL + 30), (0, 236.9, FL), width=9, hgt=9)
G.place(0, 292, FL + 30, 6, "the Long Stair: the way up to the Hush Wood")
G.vaulted(0, 216, FL, 34, 42, 18, "the Foregate", along="y", bay=11, lamps=GOLD)
for e in (-1, 1):
    plinth(G, e * 6.5, 233, FL, 1.8, 1.2)
    G.put("braziers", [e * 6.5, 233, FL + 1.2, *GOLD])

# ---- the Procession
G.district("the Procession", "a nave 600 ft long between twelve kneeling knights of white stone, 22 ft high", "gold, lamp after lamp", "the Twelve", (0, 100, FL, 60, "the Procession"), ("undead", "constructs"))
dress(G, "the Procession", 0, 100, FL, 46, 188, 34, (0, -1), "temple", 90, open=True, door=11.0, grand=2.2)
for k in range(6):
    y = 178 - k * 31.2
    for e in (-1, 1):
        plinth(G, e * 7.6, y - 5.4, FL, 2.7, 0.9, "a kneeling knight's plinth")
        giant(G, e * 7.9, y - 5.4, FL + 0.9, 1.0, 180 if e > 0 else 0, "one of the Twelve")
G.lair(0, 118, FL, 20, "undead", "Bone Knight", "the honor guard, still in step", 0)
G.lair(0, 34, FL, 20, "undead", "Skeleton Knight", "the rear guard: nobody told them it was over", 0)
G.vista((0, 192, FL + 1.7), (0, -40, FL + 12), "one candle, a long way off, at the end of all that gold")

door(G, (0, 197), (0, 191), FL, 12, 11, "the way into the Procession")
G.put("arches", {"what": "the way into the Procession", "at": [0, 194.4, FL], "facing": [0, -1], "width": 11, "height": 11})

# ---- the Rotunda
G.district("the Rotunda", "a dome 220 ft across over a ring of black water", "one candle and its reflection", "the First Candle", (0, -44, FL, 34, "the Rotunda"), ("spirits",))
G.put("rooms", {"what": "the Rotunda", "at": [0, -44, FL + 6], "radius": 34})
G.fill(-36, -80, FL - 32, 36, -8, FL, "the Rotunda: its floor", built=True)
G.place(0, -44, FL, 33, "the Rotunda", 40)
door(G, (0, 7), (0, -17), FL, 18, 14, "the Procession's end")
G.put("arches", {"what": "the Procession's end", "at": [0, 4.5, FL], "facing": [0, -1], "width": 16, "height": 13.5})
for x0, y0, x1, y1 in ((-20, -64, 20, -56), (-20, -32, 20, -24), (-20, -64, -12, -24), (12, -64, 20, -24)):
    G.dig(x0, y0, FL - 1.7, x1, y1, FL + 0.6, "the ring of black water")
G.put("pools", {"what": "the ring of black water", "center": [0, -44, FL - 0.35], "size": [40, 40], "color": [0.01, 0.015, 0.03]})
G.fill(-12, -56, FL - 3, 12, -32, FL + 0.05, "the candle's island", built=True)
for a, b in (((0, -22), (0, -33)), ((0, -66), (0, -55)), ((-22, -44), (-11, -44)), ((22, -44), (11, -44))):
    G.fill(min(a[0], b[0]) - (3 if a[0] == b[0] else 0), min(a[1], b[1]) - (3 if a[1] == b[1] else 0), FL - 2.5, max(a[0], b[0]) + (3 if a[0] == b[0] else 0), max(a[1], b[1]) + (3 if a[1] == b[1] else 0), FL + 0.05, "a causeway over the black water", built=True)
G.dais(0, -44, FL + 0.05, 9, 9, 4, "the First Candle's steps")
G.put("pillars", {"at": [0, -44, FL + 1.3], "radius": 0.9, "height": 7})
G.put("braziers", [0, -44, FL + 8.4, *GOLD]); G.put("glows", [0, -44, FL + 12, *GOLD, 620, 70, 0])
for k in range(12):
    a = k / 12 * math.tau + 0.13
    G.put("pillars", {"at": [math.cos(a) * 28, -44 + math.sin(a) * 28, FL], "radius": 1.3, "height": 0})
G.lair(0, -30, FL, 12, "spirits", "Grave Banshee", "she sings to the candle; it leans away from her", 0)
G.d["unreached"].append({"box": [-6, -50, 6, -38], "above": FL + 1.4, "why": "the First Candle's pillar"})

# ---- the Household (west)
G.district("the Household", "a gallery of tombs with names over the doors, every one of them swept", "gold and pale", "the Boot Boy's door", (-92, -44, FL, 40, "the Household"), ("undead", "spirits"))
dress(G, "the Household's gallery", -92, -44, FL, 120, 20, 12, (-1, 0), "hall", 93, door=4.0)
G.dig(-34, -48, FL, -30, -40, FL + 8, "the Household's door"); G.fill(-36, -48, FL - 2, -28, -40, FL, "the Household's door: its floor", built=True)
WHO = ["the Marshal's tomb", "the Cupbearer's tomb", "the Two Cooks' tomb", "the Falconer's tomb", "the Liar's tomb", "the Boot Boy's tomb", "the Astronomer's tomb", "the Nurse's tomb", "the Executioner's tomb", "the Fool's tomb"]
spots = [tomb(G, -46 - (k // 2) * 23, -44 + (10 if k % 2 else -10), FL, "+y" if k % 2 else "-y", w, k) for k, w in enumerate(WHO)]
G.lair(*spots[0], FL, 5, "undead", "Ghoul Hunter", "the marshal kept his hounds' keeper close", 2)
G.lair(*spots[8], FL, 5, "undead", "Bone Raptor", "what the executioner kept on a chain", 2)
G.reward(spots[5][0], spots[5][1] + 7, FL, "a pair of boots, polished this morning", GOLD)
G.reward(spots[9][0], spots[9][1] + 7, FL, "the Fool's bell; it only rings for liars", ROSE)

# ---- the Drill Hall (east)
G.district("the Drill Hall", "suits of armor in ranks, facing the door", "gold, and it moves in their visors", "the Empty Rank", (96, -44, FL, 40, "the Drill Hall"), ("constructs",))
dress(G, "the Drill Hall", 96, -44, FL, 76, 46, 20, (1, 0), "hall", 94, door=4.0, grand=1.6)
G.dig(30, -48, FL, 60, -40, FL + 9, "the Drill Hall's passage"); G.fill(28, -48, FL - 2, 62, -40, FL, "the Drill Hall's passage: its floor", built=True)
for k in range(4): G.put("braziers", [36 + k * 7, -41 - 6 * (k % 2), FL, *GOLD])
G.lair(86, -44, FL, 16, "constructs", "Dullahan", "the drill sergeant; he has misplaced something", 0)
G.lair(118, -44, FL, 13, "constructs", "Iron Golem", "the wall behind the ranks", 0)
G.nook([(134, -30, FL), (142, -24, FL), (152, -26, FL), (160, -34, FL - 2)], "a sword with the king's own notch in it", GOLD)

# ---- the Unlit Rows (south-west): dark
G.district("the Unlit Rows", "shelves of the poor dead, four high, in the dark", "truly dark", "the shelf with the flowers", (-130, -138, FL - 6, 60, "the Unlit Rows"), ("undead",))
go = G.bend([(-190, -190, -64, -85, 5, 90)])
for k, (x, y, z) in enumerate(UR):
    if k % 2 == 0: G.put("coffins", [*go((x, y, z))[:2], z + 0.6, 90 * (k // 2 % 2)])
q = go(nearest(UR, (-85, -85))); G.way([(-80, -54, FL), (-79, -66, FL - 2), (-80, -76, FL - 5), q], "the servants' stair to the Unlit Rows", cut=True, width=3.0, hgt=4.0)
G.lair(*go(UR[10]), 6, "undead", "Bone Necromancer", "someone down here has been waking them early")
G.lair(*go(UR[25]), 6, "undead", "Plague Carrier", "the row they stopped visiting")
q = go(UR[2]); G.reward(q[0] + 1, q[1], q[2], "fresh flowers on one shelf, and a ring under them", PALE)

# ---- the Diggers' Cut (north-east): the way the robbers came, and their camp
G.district("the Diggers' Cut", "a raw hole through the king's fine stone, and a fire", "firelit", "the sign that says KNOCK", None, ())
G.cavern(FL + 2, [(74, 128, 17, 9), (92, 140, 13, 8)], "the Diggers' Cut", label=False)
G.way([(23, 100, FL), (36, 104, FL), (48, 114, FL + 1), (60, 124, FL + 2)], "the hole in the king's wall", r=2.2)
G.camp(80, 130, FL + 2, "the Diggers' Cut, a safe camp", seats=5)
G.way([(86, 118, FL + 2), (96, 90, FL + 2), (104, 50, FL + 1), (110, 10, FL), (112, -14, FL), (112, -22, FL)], "the diggers' second try, into the Drill Hall", r=2.2)

# ---- the Lamplighter's Chapel (south): the guardian
G.district("the Lamplighter's Chapel", "a chapel of white marble with an altar to a king who isn't dead yet", "ten thousand candles", "the altar", (0, -142, FL, 26, "the Lamplighter's Chapel"), ("undead",))
dress(G, "the Lamplighter's Chapel", 0, -140, FL, 44, 92, 26, (0, -1), "temple", 91, door=5.0, grand=1.5)
G.dig(-5, -96, FL, 5, -74, FL + 11, "the way from the Rotunda to the chapel"); G.fill(-6, -98, FL - 2, 6, -72, FL, "the way from the Rotunda to the chapel: its floor", built=True)
for k in range(3):
    for e in (-1, 1): G.put("braziers", [e * 4.2, -79 - k * 6, FL, *GOLD])
G.guardian(0, -128, FL, 24, "the Lamplighter, a Grave Warden who has filled every lamp in Everwake each night for nine hundred years", "spirits", "she will not let you wake him before he's ready")
G.way([(19, -164, FL), (28, -166, FL), (36, -172, FL - 2), (38, -188, FL - 9), (30, -200, FL - 15), (14, -204, FL - 21)], "the stair behind the altar", cut=True, width=4.5, hgt=5.5, lamps=GOLD, gap=14)
G.hall(4, -204, FL - 21, 22, 12, 8, "the landing behind the altar")
G.put("braziers", [-4, -200, FL - 21, *GOLD]); G.put("braziers", [-4, -208, FL - 21, *GOLD])
G.exit(-3, -204, FL - 21, "the Lamplighter's own stair, down to the Evergarden", "floor 2", ("the First Candle: carry its flame to the altar", (0, -34, FL + 0.6)), facing=180)
G.shortcut([(-14, -100, FL), (-30, -104, FL), (-40, -90, FL), (-46, -64, FL), (-46, -55, FL)], "the choir's door", "a bar on the chapel's side", r=2.0)

G.d["unreached"] += [{"box": [-40, -84, 40, -4], "above": FL + 9, "why": "the Rotunda's dome"}, {"box": [-40, -84, 40, -4], "below": FL - 0.4, "why": "the bottom of the black water"}]
G.view("long-stair", (0, 270, FL + 20), (0, 200, FL + 3))
G.view("procession", (0, 190, FL + 1.8), (0, 60, FL + 9))
G.view("the-twelve", (-4, 160, FL + 1.7), (18, 132, FL + 5))
G.view("rotunda", (0, -2, FL + 2.2), (0, -60, FL + 7))
G.view("household", (-40, -44, FL + 1.8), (-120, -44, FL + 3))
G.view("drill-hall", (62, -44, FL + 1.8), (120, -44, FL + 5))
G.view("chapel", (0, -98, FL + 1.8), (0, -180, FL + 8))
a, b = go(UR[8]), go(UR[14]); G.view("unlit-rows", (a[0], a[1], FL - 4.3), (b[0], b[1], FL - 4.5), "torch")
G.finish("everwake-floor-1", START)
out = f"{REPO}/data/labyrinths/everwake-floor-1.json"
F.save(out)
print(out, {k: len(v) for k, v in F.d.items() if isinstance(v, list)})
