#!/usr/bin/env python3
"""Checks Neverdeep's world plan (data/world: great-roads, road-places, wilds, landmarks) against the world map's own
coastlines, and prints the totals.

    python3 tools/check_world.py                    check everything (about a minute the first time)
    python3 tools/check_world.py --map plan.jpg     also draw the roads, places and landmarks over the world map

Land and sea come from hearth-workspace's world_map.py itself (its code up to "4) paint the land" is run for the
world and for each continent's own closer view), so the test is the map's. WORLD_MAP=path says where world_map.py is;
the results are kept in CACHE (default /dev/shm/neverdeep-world) until world_map.py changes.
Needs numpy, opencv-python and pillow."""
import ast, collections, glob, hashlib, json, math, os, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "world")
MAP = os.environ.get("WORLD_MAP", os.path.join(os.path.dirname(HERE), "hearth-workspace/anime-game/notes/world-map/world_map.py"))
CACHE = os.environ.get("CACHE", "/dev/shm/neverdeep-world")
R = 3959.0
MPD = math.pi * R / 180
ANIMALS = set("horse,deer,stag,elk,moose,fox,rabbit,hare,boar,brown bear,gray wolf,mountain goat,snow leopard,white bear,reindeer,camel,cow,sheep,goat,crow,owl,hawk,eagle,songbirds,swan,frog,fish".split(","))
KINDS = set("town,village,inn,bridge,ferry,shrine,watchtower,ruin,toll,market,fort,monastery,labyrinth-mouth,camp,landmark".split(","))
# the views and widths the map's README gives for each continent's own map: lon0, lon1, lat0, lat1; width; stretch
VIEWS = {"world": ("-180,180,-90,90", 3840, 1), "valdmere": ("-72,50,-22,70", 3840, 1), "mordessa": ("-180,-90,-36,52", 3000, 1),
         "sahrun": ("20,100,-50,26", 3000, 1), "elunwyr": ("90,180,15,70", 3840, 1), "kaelthos": ("90,180,-46,20", 3000, 1),
         "hrimgard": ("-150,120,62,88", 3840, 3.2), "aurelan": ("-122,-18,-80,-18", 3000, 1)}
problems, notes = [], []


def bad(s):
    problems.append(s)


def build(name, out):
    """Run the map's own code for one view, as far as the land and its heights."""
    view, w, stretch = VIEWS[name]
    src = open(MAP, encoding="utf8").read().split("# 4) paint the land")[0]
    sys.argv = ["world_map.py", "unused.png", str(w)]
    os.environ["VIEW"], os.environ["STRETCH"] = view, str(stretch)
    g = {"__name__": "world_map"}
    exec(compile(src, MAP, "exec"), g)
    np.savez(out, land=g["land"], h=np.clip(g["height"] * 16400, 0, 65535).astype(np.uint16), ext=np.array([g["LON0"], g["LON1"], g["LAT0"], g["LAT1"], g["PPD"], g["PPDY"]]))


if len(sys.argv) == 4 and sys.argv[1] == "--build":
    build(sys.argv[2], sys.argv[3])
    sys.exit()
os.makedirs(CACHE, exist_ok=True)
stamp = hashlib.sha1(open(MAP, "rb").read()).hexdigest()[:10]
LAND = {}
for n in VIEWS:
    f = os.path.join(CACHE, f"{n}-{stamp}.npz")
    if not os.path.exists(f):
        subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__), "--build", n, f], check=True)
    z = np.load(f)
    LAND[n] = {k: z[k] for k in z.files}


def look(view, la, lo, what="land"):
    v = LAND[view]
    L0, L1, A0, A1, P, Q = v["ext"]
    x, y = int((lo - L0) * P), int((A1 - la) * Q)
    a = v[what]
    return a[y, x] if 0 <= y < a.shape[0] and 0 <= x < a.shape[1] else None


def is_land(c, la, lo):
    """The continent's own view decides; the world view where that doesn't reach (far islands)."""
    a = look(c, la, lo)
    return bool(look("world", la, lo) if a is None else a)


def is_sea(la, lo):
    """The closer views decide wherever one reaches, as for land."""
    a = [x for x in (look(v, la, lo) for v in VIEWS if v != "world") if x is not None]
    return not any(a) if a else not look("world", la, lo)


def dist(a, b):
    p, q, d = math.radians(a[0]), math.radians(b[0]), math.radians(b[1] - a[1])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(d / 2) ** 2
    return 2 * R * math.asin(min(1, math.sqrt(h)))


def steps(a, b, mi=1.5):
    dlo = (b[1] - a[1] + 180) % 360 - 180  # the short way round, over the date line too
    n = max(1, int(dist(a, b) / mi) + 1)
    return [(a[0] + (b[0] - a[0]) * i / n, (a[1] + dlo * i / n + 180) % 360 - 180) for i in range(n + 1)]


def off_line(p, line):
    """Miles from a point to a line of points."""
    k, best = math.cos(math.radians(p[0])), 1e9
    for a, b in zip(line, line[1:]):
        ax, ay, bx, by = ((a[1] - p[1] + 180) % 360 - 180) * k, a[0] - p[0], ((b[1] - p[1] + 180) % 360 - 180) * k, b[0] - p[0]
        if abs(ax - bx) > 90:
            continue
        L = (bx - ax) ** 2 + (by - ay) ** 2
        t = min(1, max(0, -(ax * (bx - ax) + ay * (by - ay)) / L)) if L else 0
        best = min(best, math.hypot(ax + (bx - ax) * t, ay + (by - ay) * t))
    return best * MPD


def at_mile(line, m):
    for a, b in zip(line, line[1:]):
        L = dist(a, b)
        if m <= L + 1e-6 or b is line[-1]:
            t = min(1, m / L) if L else 0
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        m -= L


def map_lists(*names):
    out = {}
    for node in ast.parse(open(MAP, encoding="utf8").read()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out


def rounded(p, closed=False, n=4):
    """The map's own corner rounding (its smooth)."""
    for _ in range(n):
        out = [] if closed else [p[0]]
        for i in range(len(p) if closed else len(p) - 1):
            a, b = p[i], p[(i + 1) % len(p)]
            out += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        p = out if closed else out + [p[-1]]
    return p


def cross(a, b, c, d):
    r, s = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
    k = r[0] * s[1] - r[1] * s[0]
    if abs(k) < 1e-12:
        return None
    t, u = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / k, ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / k
    return t if 0 <= t <= 1 and 0 <= u <= 1 else None


roads = json.load(open(f"{DATA}/great-roads.json"))
places = json.load(open(f"{DATA}/road-places.json"))
wilds = json.load(open(f"{DATA}/wilds.json"))
marks = json.load(open(f"{DATA}/landmarks.json"))
regions = {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(f"{DATA}/regions/*.json"))}
monsters = json.load(open(f"{HERE}/data/monsters.json"))
city = {c["name"]: c for c in roads["cities"]}
harbor = {h["name"]: h for h in roads["harbors"]}
road = {r["name"]: r for r in roads["roads"]}
lands = [r for r in roads["roads"] if r["kind"] != "sea"]
seas = [r for r in roads["roads"] if r["kind"] == "sea"]
sounds = {s["name"]: s for s in roads["sounds"]}


def feet_to_place(c, feet):
    la, lo = c["at"]
    return la + feet[1] / 5280 / MPD, lo + feet[0] / 5280 / MPD / math.cos(math.radians(la))


# 1) cities and harbors
for c in roads["cities"]:
    if not is_land(c["continent"], *c["at"]):
        bad(f"city in the sea: {c['name']}")
    if c["built"]:
        if c["region"] not in regions:
            bad(f"no region file {c['region']}")
        else:
            lo, la = regions[c["region"]]["place"]  # the region files say longitude first
            if [la, lo] != c["at"]:
                notes.append(f"{c['name']}: its region file says {la}, {lo}; the approved map (and this plan) says {c['at'][0]}, {c['at'][1]}")
if {c["region"] for c in roads["cities"] if c["built"]} != set(regions) - {"valdmere-everwake.json"}:  # (a wood with a tomb in it, no city)
    bad("cities and region files don't match")
for h in roads["harbors"]:
    if not is_land(h["continent"], *h["at"]) or not is_sea(*h["water"]) or dist(h["at"], h["water"]) > 2:
        bad(f"harbor not on its shore: {h['name']}")

# 2) roads: on land, joined up, right length, off the ice sheet
if len(road) != len(roads["roads"]):
    bad("two roads share a name")
for r in lands:
    p, n, c = r["points"], r["name"], r["continent"]
    wet = [q for a, b in zip(p, p[1:]) for q in steps(a, b) if not is_land(c, *q)]
    if wet:
        bad(f"{n}: {len(wet)} steps in the sea, first at {wet[0]}")
    if any(q[0] > 80 for q in p):
        bad(f"{n}: on the Endless Ice")
    if abs(sum(dist(a, b) for a, b in zip(p, p[1:])) - r["miles"]) > .2:
        bad(f"{n}: miles are wrong")
    for s in roads["sounds"]:
        if s["continent"] == c:
            for a, b in zip(p, p[1:]):
                if any(cross(a, b, u, v) is not None for u, v in zip(s["points"], s["points"][1:])):
                    bad(f"{n} crosses {s['name']}")
    for end, i, region_road, joins in ((r["from"], 0, "from_region_road", "joins_at_start"), (r["to"], -1, "to_region_road", "joins_at_end")):
        if region_road in r:
            q = r[region_road]
            reg = regions[city[end]["region"]]
            if dist(feet_to_place(city[end], q["feet"]), p[i]) > .1:
                bad(f"{n}: doesn't start where {q['road']} leaves {end}")
            line = [x["points"] for x in reg["roads"] if x["name"] == q["road"]]
            k = min((math.dist(q["feet"], (a[0] + (b[0] - a[0]) * t / 200, a[1] + (b[1] - a[1]) * t / 200)) for l in line for a, b in zip(l, l[1:]) for t in range(201)), default=1e9)
            if k > 60:
                bad(f"{n}: {q['road']} in {end}'s region doesn't pass there ({k:.0f} ft off)")
        elif joins in r:
            if r[joins] not in road or min(dist(p[i], q) for q in road[r[joins]]["points"]) > .5:
                bad(f"{n}: doesn't meet {r[joins]}")
        elif end in harbor:
            if dist(harbor[end]["at"], p[i]) > .5:
                bad(f"{n}: doesn't reach {end}")
        elif end not in city or dist(city[end]["at"], p[i]) > .5:
            bad(f"{n}: doesn't reach {end}")
for c in {c["continent"] for c in roads["cities"]} - {"kaelthos"}:  # Kaelthos is islands: its roads end at harbors
    net = {x["name"]: {x["name"]} for x in roads["cities"] if x["continent"] == c}
    for _ in range(9):
        for r in lands:
            ends = [road[r[k]][e] if k in r else r[e] for k, e in (("joins_at_start", "from"), ("joins_at_end", "to"))]
            got = [net[e] for e in ends if e in net]
            if len(got) == 2:
                u = got[0] | got[1]
                for x in u:
                    net[x] = u
    if len({frozenset(v) for v in net.values()}) > 1:
        bad(f"{c}: not every great city can be reached by road: {[sorted(v) for v in {frozenset(v) for v in net.values()}]}")

# 3) sea routes
for r in seas:
    p, n = r["points"], r["name"]
    ok = [sounds[s] for s in r.get("sounds", [])]
    dry = [q for a, b in zip(p, p[1:]) for q in steps(a, b) if not is_sea(*q) and not any(off_line(q, s["points"]) < s["width_miles"] / 2 for s in ok)]
    if dry:
        bad(f"{n}: {len(dry)} steps on land, first at {dry[0]}")
    if abs(sum(dist(a, b) for a, b in zip(p, p[1:])) - r["miles"]) > .2:
        bad(f"{n}: miles are wrong")
    for end, i, key in ((r["from"], 0, "from_harbor"), (r["to"], -1, "to_harbor")):
        if key in r:
            if dist(harbor[r[key]]["water"], p[i]) > .5:
                bad(f"{n}: doesn't reach {r[key]}")
        elif end not in city or dist(city[end]["at"], p[i]) > 5:
            bad(f"{n}: doesn't reach {end}")
for s in roads["sounds"]:
    if dist(city[s["harbor"]]["at"], s["points"][0]) > 5 or not is_sea(*s["points"][-1]):
        bad(f"{s['name']}: doesn't join its harbor to the sea")

# 4) every river and lava flow the map draws has a named crossing where a road meets it
m = map_lists("LAVA")
g = {}
for node in ast.parse(open(MAP, encoding="utf8").read()).body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("CONTINENTS", "FORESTS", "MARSHES", "FIELDS", "LAVA_LAKES", "LAVA_FIELDS"):
        g[node.targets[0].id] = eval(compile(ast.Expression(node.value), MAP, "eval"), {})
rivers = [[(q[1], q[0]) for q in rounded(l)] for c in g["CONTINENTS"] for l in c[5]]
flows = rivers + [[(q[1], q[0]) for q in rounded(l)] for l in m["LAVA"]]
crossed = 0
boxes = [(f, (min(q[0] for q in f), max(q[0] for q in f), min(q[1] for q in f), max(q[1] for q in f))) for f in flows]
for r in lands:
    mile, spots = 0, [x["mile"] for x in r.get("crossings", []) if x["what"] in ("bridge", "ferry", "causeway")]
    for a, b in zip(r["points"], r["points"][1:]):
        L = dist(a, b)
        for f, (y0, y1, x0, x1) in boxes:
            if max(a[0], b[0]) < y0 or min(a[0], b[0]) > y1 or max(a[1], b[1]) < x0 or min(a[1], b[1]) > x1:
                continue
            for u, v in zip(f, f[1:]):
                t = cross(a, b, u, v)
                if t is not None:
                    crossed += 1
                    if not any(abs(mile + t * L - s) < 12 for s in spots):
                        bad(f"{r['name']}: no bridge or ferry named at the river it meets at mile {mile + t * L:.0f}")
        mile += L

# 5) places
old_names = set()
for f, d in regions.items():
    for k in ("towns", "castles", "ridges", "hills", "rivers", "lakes", "woods", "lairs", "eggs", "things", "floating"):
        v = d.get(k) or []
        old_names |= {x["name"].lower() for x in (v if isinstance(v, list) else [v]) if isinstance(x, dict) and x.get("name")}
ids, names = collections.Counter(), collections.Counter()
hand = places["places"]
for x in hand + marks["landmarks"]:
    ids[x["id"]] += 1
    names[x["name"].lower()] += 1
for k, v in list(ids.items()) + list(names.items()):
    if v > 1:
        bad(f"used {v} times: {k}")
for k in names:
    if k in old_names:
        bad(f"a region already has this name: {k}")
by = collections.defaultdict(list)
for x in hand:
    if x["kind"] not in KINDS:
        bad(f"{x['id']}: kind {x['kind']}")
    if x["road"] not in road:
        bad(f"{x['id']}: no road {x['road']}")
        continue
    r = road[x["road"]]
    by[x["road"]].append(x)
    if not 0 <= x["mile"] <= r["miles"] or dist(at_mile(r["points"], x["mile"]), x["at"]) > .3:
        bad(f"{x['id']}: not at mile {x['mile']}")
    if not is_land(r["continent"], *x["at"]):
        bad(f"{x['id']}: in the sea")
    if not (x["about"] and x["look"] and x["people"] >= 0):
        bad(f"{x['id']}: something is empty")
rows = places["rows"]
made = 0
for w in rows:
    r = road.get(w["road"])
    if not w.get("row") or r is None or not 0 <= w["from_mile"] <= w["to_mile"] <= r["miles"]:
        bad(f"{w['id']}: row out of its road")
    if w["names_from"] not in places["names"] or not set(w["kinds"]) <= KINDS:
        bad(f"{w['id']}: names or kinds unknown")
    if w["count"] != int((w["to_mile"] - w["from_mile"]) / w["every_miles"]) + 1:
        bad(f"{w['id']}: count is wrong")
    made += w["count"]
need = collections.Counter()
for w in rows:
    need[w["names_from"]] += w["count"]
for k, n in need.items():
    v = places["names"][k]
    if len(v["first"]) * (len(v["village"]) + len(v["town"])) < n * 1.3 or len(set(v["first"])) != len(v["first"]):
        bad(f"names: not enough for {k} ({n} needed) or one listed twice")
beds = {"town", "village", "inn", "market", "camp", "monastery", "toll", "fort", "watchtower"}
longest = collections.defaultdict(lambda: (0, ""))
for r in lands:
    stops = [0, r["miles"]] + [x["mile"] for x in by[r["name"]] if x["kind"] in beds or (x["kind"] in ("bridge", "ferry", "ruin") and x["people"] >= 40)]
    for w in rows:
        if w["road"] == r["name"]:
            stops += [w["from_mile"] + i * w["every_miles"] for i in range(w["count"])]
    stops.sort()
    gap = max((b - a, a) for a, b in zip(stops, stops[1:]))
    longest[r["continent"]] = max(longest[r["continent"]], (gap[0], f"{r['name']} from mile {gap[1]:.0f}"))
LIMIT = {"valdmere": 48, "elunwyr": 48, "kaelthos": 45, "sahrun": 60, "aurelan": 58, "hrimgard": 75, "mordessa": 82}
for c, (gap, where) in longest.items():
    if gap > LIMIT[c]:
        bad(f"{c}: {gap:.0f} miles with nowhere to sleep on {where}")

# 6) landmarks
per = collections.Counter(x["continent"] for x in marks["landmarks"])
if set(per.values()) != {20} or len(per) != 7:
    bad(f"landmarks a continent: {dict(per)}")
for x in marks["landmarks"]:
    if not is_land(x["continent"], *x["at"]):
        bad(f"landmark in the sea: {x['name']}")
    if not (x["look"] and x["secret"] and x["size"]["across_ft"] > 0):
        bad(f"{x['id']}: something is empty")

# 7) the wilds: animals, monsters, colors, and every bit of land in exactly one band
fams = {(f["family"], f["track"]) for f in monsters["forms"]}
top = collections.Counter()
for f in monsters["forms"]:
    top[f["family"], f["track"]] = max(top[f["family"], f["track"]], f["stage"])
areas = {a[0]: a[1] for k in ("FORESTS", "MARSHES", "FIELDS") for a in g[k]}
for b in wilds["bands"]:
    n = f"{b['continent']}: {b['band']}"
    for a in b["herds"]:
        if a not in ANIMALS:
            bad(f"{n}: no such animal {a}")
    for q in b["monsters"]:
        if (q["family"], q["track"]) not in fams:
            bad(f"{n}: no such monsters {q['family']}/{q['track']}")
        elif not 1 <= q["levels"][0] < q["levels"][1] <= top[q["family"], q["track"]] * 5 + 10:
            bad(f"{n}: {q['family']}/{q['track']} doesn't reach level {q['levels'][1]}")
    if abs(sum(s["share"] for s in b["ground"]) - 1) > .001 or sum(b["weather"].values()) != 100:
        bad(f"{n}: ground or weather doesn't add up to a whole")
    for a in b["where"].get("areas", []):
        if a not in areas and a not in ("LAVA_LAKES", "LAVA_FIELDS"):
            bad(f"{n}: the map has no {a}")
import cv2  # noqa: E402

share = {}
for c in per:
    v = LAND[c]
    L0, L1, A0, A1, P, Q = v["ext"]
    st = 6
    land, h = v["land"][::st, ::st], v["h"][::st, ::st]
    lat = (A1 - (np.arange(land.shape[0]) * st + .5) / Q)[:, None] * np.ones(land.shape)
    if c:  # only this continent's own land in the view
        own = np.zeros(land.shape, np.uint8)
        for cc in g["CONTINENTS"]:
            if cc[1] == c:
                pts = np.array([[(x - L0) * P / st, (A1 - y) * Q / st] for x, y in rounded(cc[2], True)], np.float32)
                cv2.fillPoly(own, [pts.round().astype(np.int32)], 1)
        land = land & (cv2.dilate(own, np.ones((15, 15), np.uint8)) > 0)
    # miles to the sea and to a river, measured on a grid squashed to equal miles at the land's middle latitude
    k = math.cos(math.radians(float(lat[land].mean())))
    W, H = int(land.shape[1] * k * Q / P) + 1, land.shape[0]
    mi = MPD * st / Q
    sea = cv2.resize(cv2.distanceTransform(cv2.resize(land.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST), cv2.DIST_L2, 5), land.shape[::-1]) * mi
    riv = np.ones((H, W), np.uint8)
    for f in rivers:
        cv2.polylines(riv, [np.array([[(lo - L0) * P / st * W / land.shape[1], (A1 - la) * Q / st] for la, lo in f], np.float32).round().astype(np.int32)], False, 0)
    riv = cv2.resize(cv2.distanceTransform(riv, cv2.DIST_L2, 5), land.shape[::-1]) * mi

    def inside(names_):
        o = np.zeros(land.shape, np.uint8)
        for a in names_:
            for poly in (g[a] if a in ("LAVA_LAKES", "LAVA_FIELDS") else [areas[a]] if a in areas else []):
                cv2.fillPoly(o, [np.array([[(x - L0) * P / st, (A1 - y) * Q / st] for x, y in rounded(poly, True)], np.float32).round().astype(np.int32)], 1)
        return o > 0

    def holds(w):
        if "any" in w:
            return np.logical_or.reduce([holds(x) for x in w["any"]])
        o = np.ones(land.shape, bool)
        for key, a in (("lat", lat), ("height_ft", h), ("sea_miles", sea)):
            if key in w:
                o &= (a >= w[key][0]) & (a <= w[key][1])
        if "areas" in w or "river_miles" in w:
            o &= (inside(w.get("areas", []))) | (riv <= w.get("river_miles", -1))
        return o

    left, area = land.copy(), np.cos(np.radians(lat))
    bands = [b for b in wilds["bands"] if b["continent"] == c]
    if [bool(b["where"].get("default")) for b in bands] != [False] * (len(bands) - 1) + [True]:
        bad(f"{c}: exactly one default band must come last")
    for b in bands:
        t = left & holds(b["where"])
        share[c, b["band"]] = float((area * t).sum() / (area * land).sum())
        if share[c, b["band"]] < .001:
            bad(f"{c}: {b['band']} is nowhere")
        left &= ~t
    if left.any():
        bad(f"{c}: some land is in no band")

# the picture
if "--map" in sys.argv:
    out = sys.argv[sys.argv.index("--map") + 1]
    base = os.path.join(CACHE, f"map-{stamp}.png")
    if not os.path.exists(base):
        subprocess.run([sys.executable, "-W", "ignore", MAP, base, "3600"], check=True, env={k: v for k, v in os.environ.items() if k not in ("VIEW", "STRETCH")})
    img = cv2.imread(base)
    P = img.shape[1] / 360
    at = lambda q: (int((q[1] + 180) * P * 8), int((90 - q[0]) * P * 8))
    img = (img * .82 + 18).astype(np.uint8)

    def line(p, colour, w):
        for a, b in zip(p, p[1:]):
            if abs(a[1] - b[1]) < 180:
                cv2.line(img, at(a), at(b), colour, w, cv2.LINE_AA, 3)
    for s in roads["sounds"]:
        line(s["points"], (205, 170, 90), 5)
    for r in seas:
        line(r["points"], (255, 236, 190), 2)
    COL = {"paved": (110, 220, 255), "dirt": (80, 150, 225), "mountain": (225, 120, 235), "sand": (60, 120, 250), "ice": (250, 120, 50)}
    for r in lands:
        line(r["points"], (24, 22, 30), 6)
        line(r["points"], COL[r["kind"]], 3)
    for w in rows:
        for i in range(w["count"]):
            q = at_mile(road[w["road"]]["points"], w["from_mile"] + i * w["every_miles"])
            cv2.circle(img, at(q), 11, (120, 120, 120), -1, cv2.LINE_AA, 3)
    for x in hand:
        big = {"town": 30, "landmark": 34}.get(x["kind"], 17)
        cv2.circle(img, at(x["at"]), big + 9, (20, 20, 26), -1, cv2.LINE_AA, 3)
        cv2.circle(img, at(x["at"]), big, (90, 235, 120) if x["kind"] in ("town", "village", "inn", "market") else (255, 255, 255) if x["kind"] not in ("bridge", "ferry") else (255, 200, 60), -1, cv2.LINE_AA, 3)
    for x in marks["landmarks"]:
        a, b = (v / 8 for v in at(x["at"]))
        t = np.array([[a, b - 8], [a + 7, b + 5], [a - 7, b + 5]], np.float32)
        cv2.fillPoly(img, [(t * 8).astype(np.int32)], (200, 60, 255), cv2.LINE_AA, 3)
        cv2.polylines(img, [(t * 8).astype(np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA, 3)
    for h in roads["harbors"]:
        cv2.circle(img, at(h["at"]), 44, (0, 230, 255), 2, cv2.LINE_AA, 3)
    y = 1330 * img.shape[1] // 3600
    for text, colour in (("placed by hand: towns, villages, inns", (90, 235, 120)), ("bridges and ferries", (255, 200, 60)), ("other places by hand", (255, 255, 255)), ("places from rows", (150, 150, 150)), ("great landmarks", (200, 60, 255)), ("arms of the sea to add to the map", (205, 170, 90)), ("sea routes", (255, 236, 190))):
        cv2.circle(img, (60, y), 9, colour, -1, cv2.LINE_AA)
        cv2.putText(img, text, (80, y + 7), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2, cv2.LINE_AA)
        y += 32
    cv2.imwrite(out, img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("drew", out)

# totals
print(f"{'continent':10} {'roads':>5} {'miles':>8} {'by hand':>8} {'in rows':>8} {'landmarks':>9}  longest without a bed")
for c in sorted(per):
    rs = [r for r in lands if r["continent"] == c]
    print(f"{c:10} {len(rs):5} {sum(r['miles'] for r in rs):8,.0f} {sum(len(by[r['name']]) for r in rs):8} {sum(w['count'] for w in rows if road[w['road']]['continent'] == c):8} {per[c]:9}  {longest[c][0]:.0f} miles, {longest[c][1]}")
print(f"{'all':10} {len(lands):5} {sum(r['miles'] for r in lands):8,.0f} {len(hand):8} {made:8} {sum(per.values()):9}")
print(f"sea routes {len(seas)}, {sum(r['miles'] for r in seas):,.0f} miles; road points {sum(len(r['points']) for r in lands):,}; river and lava crossings {crossed}; rows {len(rows)}; bands {len(wilds['bands'])}")
print("by hand:", ", ".join(f"{k} {n}" for k, n in collections.Counter(x["kind"] for x in hand).most_common()))
print("wilds:", "; ".join(f"{c} {b} {s:.0%}" for (c, b), s in share.items()))
size = sum(os.path.getsize(f) for f in glob.glob(f"{DATA}/*.*"))
print(f"files {size / 1e6:.2f} MB")
if size > 6e6:
    bad("more than 6 MB")
for n in notes:
    print("note:", n)
for p in problems:
    print("PROBLEM:", p)
print("PASS" if not problems else f"{len(problems)} problems")
sys.exit(1 if problems else 0)
