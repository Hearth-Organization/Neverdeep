#!/usr/bin/env python3
"""The second lot of hidden things (Hearth Engine's `lairs/eggs/winks.rs`): each named and given its land by hand; where in the
square is found once, on free ground, and kept from then on (one already in its file is left as it is).
    python3 tools/more_eggs.py"""
import json, math, random

from make_lairs import ROOT, folk, written

# feet across
WIDE = {"black-notebook": 12, "swirl-fruit": 20, "moon-cat": 22, "glass-train": 100, "whistle-pit": 46, "burned-house": 56, "iron-hand": 40,
    "mask-tree": 28, "last-key": 20, "quiet-farm": 58, "star-wand": 12, "carry-box": 36, "petal-bench": 36, "little-stage": 40,
    "unfinished-game": 48, "high-net": 56, "steady-cart": 22, "round-table": 58}
PUT = [
    ("valdmere-varenhold", "the Quiet Farm", "quiet-farm", "Bone Knight 1"), ("valdmere-varenhold", "the Lost Box", "star-wand", ""),
    ("valdmere-silvermere", "the Steady Cart", "steady-cart", ""), ("valdmere-silvermere", "the Cherry Bench", "petal-bench", ""),
    ("valdmere-port-meridia", "the Swirled Fruit", "swirl-fruit", ""), ("valdmere-port-meridia", "the High Net", "high-net", ""),
    ("valdmere-ashford", "the House They Burned", "burned-house", ""), ("valdmere-ashford", "the Listening Cat", "moon-cat", ""),
    ("valdmere-corvane", "the Black Book", "black-notebook", ""), ("valdmere-corvane", "the Unfinished Game", "unfinished-game", ""),
    ("valdmere-highmarch", "the Table of Eleven", "round-table", ""), ("valdmere-highmarch", "the Hilltop Cart", "steady-cart", ""),
    ("valdmere-kessarion", "the After-Lessons Stage", "little-stage", ""), ("valdmere-kessarion", "the Moon Cat", "moon-cat", ""),
    ("valdmere-lumen-sancta", "the Key-Keeper", "last-key", ""), ("valdmere-lumen-sancta", "the Pit of the Whistle", "whistle-pit", ""),
    ("valdmere-saltgate", "the Beach Net", "high-net", ""), ("valdmere-saltgate", "the Chest Under the Palm", "swirl-fruit", ""),
    ("valdmere-thornbridge", "the Hand in the Hill", "iron-hand", ""), ("valdmere-thornbridge", "the Lost and Found", "star-wand", ""),
    ("valdmere-everwake", "the Tree of Faces", "mask-tree", "Wandering Ghost 1"), ("valdmere-everwake", "the One Who Sat Down", "last-key", ""),
    ("elunwyr-sylvarith", "the Petal Bench", "petal-bench", ""), ("elunwyr-sylvarith", "the Box in the Bamboo", "carry-box", ""),
    ("elunwyr-aelindor", "the Drowned Rail", "glass-train", ""), ("elunwyr-moonwell", "the Cat Who Knew", "moon-cat", ""),
    ("elunwyr-moonwell", "the Two Under the Tree", "petal-bench", ""), ("elunwyr-thornwood", "the Masks That Watch", "mask-tree", ""),
    ("elunwyr-thornwood", "the Sister's Box", "carry-box", ""), ("elunwyr-khazrun", "the Sleeping Hand", "iron-hand", ""),
    ("hrimgard-frostgate", "the House in the Ash", "burned-house", ""), ("hrimgard-skarnheim", "the Frozen Key-Keeper", "last-key", ""),
    ("hrimgard-skarnheim", "the Eleven Chairs", "round-table", ""), ("hrimgard-dragonspire", "the Hand Under the Ice", "iron-hand", ""),
    ("kaelthos-corallis", "the Halt by the Water", "glass-train", ""), ("kaelthos-corallis", "the Sour Fruit", "swirl-fruit", ""),
    ("kaelthos-saltreach", "the Sand Court", "high-net", ""), ("kaelthos-verdant-ruins", "the Hand of the Old Kings", "iron-hand", ""),
    ("kaelthos-verdant-ruins", "the Calling Pit", "whistle-pit", ""), ("sahrun-qasira", "the King's Last Move", "unfinished-game", ""),
    ("sahrun-sunspire", "the Hand in the Sand", "iron-hand", ""), ("sahrun-zahrat", "the Bottomless Well", "whistle-pit", ""),
    ("sahrun-port-ombrel", "the Night Halt", "glass-train", ""), ("sahrun-port-ombrel", "the Late Delivery", "steady-cart", ""),
    ("aurelan-ruhnkar", "the Steppe Stage", "little-stage", ""), ("aurelan-aerith", "the Sky Board", "unfinished-game", ""),
    ("aurelan-old-windholt", "the Cherry on the Plain", "petal-bench", ""), ("aurelan-old-windholt", "the Torn Book", "black-notebook", ""),
    ("mordessa-cinderhold", "the Demon's Garden", "quiet-farm", "Skeleton 1"), ("mordessa-nyxmoor", "the Dropped Book", "black-notebook", ""),
    ("mordessa-azharoth", "the Thousand Faces", "mask-tree", ""), ("mordessa-gorgrath", "the Demon Lords' Table", "round-table", ""),
    ("mordessa-vel-morrah", "the Loud Little Stage", "little-stage", ""), ("mordessa-marrowfen", "the Carried Box", "carry-box", ""),
]


def near_line(p, pts):
    best = 1e9
    for a, b in zip(pts, pts[1:]):
        d = (b[0] - a[0], b[1] - a[1]); n = d[0] ** 2 + d[1] ** 2 or 1
        t = min(1, max(0, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / n))
        best = min(best, math.dist(p, (a[0] + d[0] * t, a[1] + d[1] * t)))
    return best


def inside(p, o):
    c = False
    for a, b in zip(o, o[1:] + o[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c


def free(d, p, wide):
    """How good a spot is (less is better), or None where something else is."""
    if any(math.dist(p, t["at"]) < t["radius"] * 1.3 + 600 for t in d.get("towns", [])) or any(math.dist(p, c["at"]) < 1300 for c in d.get("castles", [])): return None
    for k in ("things", "lairs", "eggs"):
        if any(math.dist(p, o["at"]) < 900 for o in d.get(k, [])): return None
    if any(near_line(p, r["points"]) < max(r["width"]) + 260 + wide for r in d.get("rivers", [])): return None
    if any(inside(p, l["outline"]) or near_line(p, l["outline"] + l["outline"][:1]) < 300 + wide for l in d.get("lakes", [])): return None
    land = [d["coast"]["outline"]] if isinstance(d.get("coast"), dict) and d["coast"].get("outline") else []
    if land and not any(inside(p, o) and near_line(p, o + o[:1]) > 250 for o in land + [i["outline"] for i in d.get("islands", [])]): return None
    if any(inside(p, m["outline"]) for k in ("marshes", "dunes", "farmland") for m in d.get(k, []) if isinstance(m, dict) and "outline" in m): return None
    up = sum(r["height"] / 900 for r in d.get("ridges", []) if near_line(p, r["points"]) < r["width"] * 0.7)
    roads = min((near_line(p, r["points"]) for r in d.get("roads", [])), default=2500)
    if roads < 160 + wide: return None
    # (a walk off a road: far enough to be found, near enough that somebody will)
    return up + abs(roads - 700) / 700


if __name__ == "__main__":
    n = 0
    for region in dict.fromkeys(p[0] for p in PUT):
        f = ROOT / f"data/world/regions/{region}.json"
        d = json.loads(f.read_text())
        d.setdefault("eggs", [])
        for _, name, kind, who in (p for p in PUT if p[0] == region):
            if any(e["name"] == name for e in d["eggs"]): continue
            r = random.Random(f"{region} {name}")
            tries = [((r.uniform(-12500, 12500), r.uniform(-12500, 12500))) for _ in range(900)]
            scored = [(s, t) for t in tries if (s := free(d, t, WIDE[kind])) is not None]
            if not scored:
                print(f"{region}: no room for {name}"); continue
            at = min(scored)[1]
            d["eggs"].append({"name": name, "kind": f"egg:{kind}", "at": [round(at[0] / 50) * 50, round(at[1] / 50) * 50], "size": round((WIDE[kind] / 85) ** 2, 3), "facing": 0, "seed": r.randrange(1, 90), "folk": folk(who) if who else []})
            n += 1
        f.write_text(written(d))
    print(f"{n} more hidden things; {len(PUT)} in all of {len(WIDE)} kinds")
