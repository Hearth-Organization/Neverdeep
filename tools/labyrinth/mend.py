"""Mends a floor so it can be walked: finds the places check_floor.py can't walk to and cuts the smallest way in to each.

python3 mend.py <maker.py> [neverdeep repo dir] [--settle]      e.g. python3 mend.py floor1.py

--settle keeps the mends and only works out again where people, monsters, chests and the ways in and down stand (after a
change to those alone).

Runs the maker without its old mends, then, round by round, joins each cut-off place to the nearest place that can be
walked to: a short ramp cut through the rock (or built up over a drop), carved where the place is carved and rough where
it is natural, or a ladder up a cliff. Writes data/labyrinths/parts/<floor>-mends.json, which the maker adds at its end."""
import json, math, os, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_floor as cf  # noqa: E402
from works import clear_rocks  # noqa: E402


def patches(g):
    """Walkable patches (numbers per span), and which spans share open air with a place that can be walked to."""
    a = np.repeat(np.arange(g.n), 4); b = g.link.reshape(-1); k = b >= 0
    w = [(x, y) for x, y, _ in g.ways]
    a2 = np.concatenate([a[k], np.array([x for x, _ in w], np.int64)]); b2 = np.concatenate([b[k], np.array([y for _, y in w], np.int64)])
    return connected_components(coo_matrix((np.ones(len(a2), np.int8), (a2, b2)), (g.n, g.n)), directed=False)[1]


def column(g, x, y):
    i, j = round((x - g.x0) / g.cell), round((y - g.y0) / g.cell)
    if not (0 <= i < g.nx and 0 <= j < g.ny):
        return range(0)
    return range(g.col[j * g.nx + i], g.col[j * g.nx + i + 1])


class Mender:
    def __init__(self, d):
        self.d = d
        self.out = {"blocks": [], "stairs": [], "burrows": [], "ladders": [], "bridges": [], "moved": []}
        self.made, self.failed = [], {}
        self.tried = []   # ways cut already: where one didn't do, the next goes somewhere else

    def ramp(self, g, A, B, carved):
        """A way 6 ft wide from A to B: rock put in under it where it crosses a drop, then cut clear. None if it would
        cross molten rock, a deep drop, or need the ground above."""
        L = math.dist(A[:2], B[:2]); n = max(1, math.ceil(L / 0.9)); fills = []
        for k in range(n + 1):
            t = k / n
            x, y, z = (A[i] + (B[i] - A[i]) * t for i in range(3))
            if z > -5.5:
                return None
            for s in column(g, x, y):
                if g.L[s] < z - 0.25 and g.H[s] > z - 0.2:
                    if g.hot[s] or z - g.L[s] > 7:
                        return None
                    fills.append((x, y, max(g.L[s] - 0.6, z - 7.5), z))
                elif g.L[s] >= z - 0.25 and g.L[s] < z + 2 and g.hot[s]:
                    return None
        cost = sum(q[3] - q[2] for q in fills) * 0.4
        return cost, fills, L

    def join(self, g, mine, theirs, carved, what):
        """The cheapest way between two sets of spans; adds it. Returns whether it could."""
        P = lambda s: np.stack([g.X[s], g.Y[s], g.L[s]], 1).astype(np.float64)
        a, b = P(mine), P(theirs)
        tree = cKDTree(b)
        dist, _ = tree.query(a, k=1)
        near = dist.min()
        a = a[dist < near + 34]; dist = dist[dist < near + 34]
        if len(a) > 900:
            q = np.argsort(dist); a = a[np.unique(np.concatenate([q[:450], np.linspace(0, len(a) - 1, 450).astype(int)]))]
        idx = np.unique(np.concatenate(tree.query_ball_point(a[:: max(1, len(a) // 80)], near + 30)).astype(int))
        if not len(idx):
            return False
        b = b[idx]
        if len(b) > 2600:
            b = b[:: len(b) // 2600 + 1]
        h = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1]); dz = np.abs(a[:, None, 2] - b[None, :, 2])
        cost = h + dz * 0.8 + np.where(dz > h * 0.58, 1e6, 0)
        for q in self.tried:
            cost += np.where(np.hypot(a[:, 0] - q[0], a[:, 1] - q[1]) + np.abs(a[:, 2] - q[2]) < 5, 40, 0)[:, None]
        order = np.argsort(cost, axis=None)[:4000]
        best = None
        for o in order[:: 1]:
            i, j = divmod(int(o), len(b)); c = cost[i, j]
            if c > 1e5 or (best and c > best[0]):
                break
            r = self.ramp(g, b[j], a[i], carved)
            if r and (best is None or c + r[0] < best[0]):
                best = (c + r[0], b[j], a[i], r[1])
        # or a ladder: a cliff in open air, its top and foot within a step of each other across
        lad = None
        cliff = np.nonzero((h < 2.0) & (dz > 2.2) & (dz < 26))
        for i, j in list(zip(*cliff))[:: max(1, len(cliff[0]) // 300)]:
            c = 6 + dz[i, j] * 1.0
            if any(math.dist(a[i], q) < 5 for q in self.tried):
                continue
            if (lad is None or c < lad[0]) and (best is None or c < best[0]):
                hi, lo = (a[i], b[j]) if a[i][2] > b[j][2] else (b[j], a[i])
                if any(g.L[s] <= lo[2] + 0.1 and g.H[s] >= hi[2] + 1.5 for s in column(g, lo[0], lo[1])):
                    lad = (c, hi, lo)
        # or a rope bridge: a drop between them, and open air all the way
        rope = None
        flat = np.where((dz < h * 0.3) & (h > 3) & (h < 46), h + 9 + dz, 1e9)
        for o in np.argsort(flat, axis=None)[:1500:3]:
            i, j = divmod(int(o), len(b)); c = flat[i, j]
            if c > 1e8 or (best and c >= best[0]) or (lad and c >= lad[0]):
                break
            if any(math.dist(a[i], q) < 5 for q in self.tried):
                continue
            n = int(h[i, j] / 0.7); clear = True
            for k in range(2, n - 1):
                t = k / n; x, y, z = (a[i][q] + (b[j][q] - a[i][q]) * t for q in range(3))
                z -= 0.06 * h[i, j] * math.sin(math.pi * t)
                if not any(g.L[s] < z + 0.1 and g.H[s] > z + 2.1 for s in column(g, x, y)):
                    clear = False; break
            if clear:
                rope = (c, a[i], b[j]); break
        if rope:
            _, A, B = rope
            self.tried += [tuple(map(float, A)), tuple(map(float, B))]
            self.out["bridges"].append({"what": f"a rope bridge to {what}", "from": [float(v) for v in A], "to": [float(v) for v in B], "width": 1.9})
            return True
        if lad:
            _, hi, lo = lad
            self.tried += [tuple(map(float, hi)), tuple(map(float, lo))]
            u = (hi[0] - lo[0], hi[1] - lo[1]); m = math.hypot(*u) or 1
            self.out["ladders"].append({"what": f"a ladder up to {what}", "top": [float(lo[0]), float(lo[1]), float(hi[2])], "depth": float(hi[2] - lo[2]), "toward": [float(u[0] / m), float(u[1] / m)]})
            return True
        if best is None:
            return False
        _, A, B, fills = best
        self.tried.append(tuple(map(float, B)))
        L = math.dist(A[:2], B[:2]) or 1; u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
        for x, y, z0, z1 in fills:
            self.out["blocks"].append({"what": "a mended way: its floor", "min": [float(v) for v in (x - 1.5, y - 1.5, z0)], "max": [float(v) for v in (x + 1.5, y + 1.5, z1)], "fill": True})
        A2 = [A[0] - u[0] * 0.8, A[1] - u[1] * 0.8, A[2]]; B2 = [B[0] + u[0] * 0.8, B[1] + u[1] * 0.8, B[2]]
        name = f"a way through to {what}"
        if carved:
            hi, lo = (A2, B2) if A[2] > B[2] else (B2, A2)
            self.out["stairs"].append({"what": name, "from": [float(v) for v in hi], "to": [float(v) for v in lo], "width": 2.8, "height": 3.2, "way": True})
        else:
            self.out["burrows"].append({"what": name, "points": [[float(p[0]), float(p[1]), float(p[2]) + 1.7] for p in (A2, B2)], "radius": 1.8, "rough": 0.06})
        return True


def rehang(m, d):
    """Ladders whose top or foot meets nothing, moved to the nearest place where one floor stands over another."""
    g = cf.Dug(d)
    for kind, l, _ in g.loose:
        if kind != "a ladder":
            continue
        x, y, z = l["top"]; best = None
        lows = g.around(x, y, 9)
        lows = lows[g.ok[lows] & (np.abs(g.L[lows] - (z - l["depth"])) < 3)]
        for s in lows:
            for t in g.around(float(g.X[s]), float(g.Y[s]), 1.7):
                if g.ok[t] and abs(g.L[t] - z) < 2.5 and g.H[s] > g.L[t] + 1.5:
                    c = math.hypot(g.X[s] - x, g.Y[s] - y)
                    if best is None or c < best[0]:
                        best = (c, s, t)
        if best:
            _, s, t = best; u = (float(g.X[t] - g.X[s]), float(g.Y[t] - g.Y[s])); q = math.hypot(*u) or 1
            m.out["moved"].append({"was": [round(float(v), 2) for v in l["top"]], "now": {**l, "top": [float(g.X[s]), float(g.Y[s]), float(g.L[t])], "depth": float(g.L[t] - g.L[s]), "toward": [u[0] / q, u[1] / q]}})
        else:
            print("    a ladder with nowhere to stand:", cf.spot(l["top"]))


def tidy(v):
    """To the centimetre, as the file keeps them: what's checked is exactly what's written."""
    if isinstance(v, (float, np.floating)): return round(float(v), 2)
    if isinstance(v, (list, tuple)): return [tidy(q) for q in v]
    return {a: tidy(b) for a, b in v.items()} if isinstance(v, dict) else v


def with_mends(base, out):
    out = {k: tidy(v) for k, v in out.items()}
    d = dict(base)
    for key, v in out.items():
        if key not in ("moved", "settled", "roam", "tips", "look_in"):
            d[key] = base.get(key, []) + v
    d["rocks"] = clear_rocks(base.get("rocks", []), out)
    was = {tuple(v["was"]) for v in out["moved"]}
    d["ladders"] = [l for l in d["ladders"] if tuple(round(float(q), 2) for q in l["top"]) not in was] + [v["now"] for v in out["moved"]]
    return d


def round_(m, d, log, self_round=1):
    g = cf.Dug(d)
    comp = patches(g)
    got = g.dist < 1e29
    A = g.cell ** 2
    sizes = np.bincount(comp[g.ok], minlength=comp.max() + 1) * A
    info = cf.lost_places(g, d, got, comp)
    edge = g.ok & (g.link < 0).any(1)
    order = np.argsort(comp, kind="stable"); starts = np.searchsorted(comp[order], np.arange(comp.max() + 2))
    spans = lambda c: (lambda s: s[edge[s]])(order[starts[c]:starts[c + 1]])
    if g.start is None:
        raise SystemExit("no floor at the way in")
    home = comp[g.start]
    joined, todo = [spans(home)], {}
    for s, v in sorted(info.items(), key=lambda q: q[1][0]):
        todo[int(comp[s])] = v   # of patches joined by a bridge or ladder, the biggest speaks for all
    made = 0
    # stairs whose top or foot stops at bare rock: on from there to the nearest floor that isn't the stair itself
    for st in d.get("stairs", []):
        if st.get("way") or self_round > 3:
            continue
        a, c = st["from"], st["to"]; L = math.hypot(c[0] - a[0], c[1] - a[1]) or 1; u = ((c[0] - a[0]) / L, (c[1] - a[1]) / L)
        for p, e in ((a, -1), (c, 1)):
            if p[2] > -3 or math.dist(p, d["start"]) < 9 or any(math.dist(p, x["at"]) < 8 for x in d.get("exits", [])):
                continue
            if cf.onward(g, p, (u[0] * e, u[1] * e), st["width"]):
                continue
            mine = g.around(p[0], p[1], 1.6); mine = mine[g.ok[mine] & (np.abs(g.L[mine] - p[2]) < 1.2)]
            far = g.around(p[0], p[1], 40); far = far[got[far] & (np.abs(g.L[far] - p[2]) < 9)]
            t = (g.X[far] - a[0]) * u[0] + (g.Y[far] - a[1]) * u[1]; off = np.abs((g.X[far] - a[0]) * u[1] - (g.Y[far] - a[1]) * u[0])
            far = far[(off > st["width"] / 2 + 1.2) | (t < -2) | (t > L + 2)]
            if len(mine) and len(far):
                made += m.join(g, mine, far, True, st.get("what", "a stair"))
    while todo:
        R = np.concatenate(joined); tree = cKDTree(np.stack([g.X[R], g.Y[R], g.L[R]], 1))
        far = {}
        for c in todo:
            s = spans(c)
            if len(s) == 0:
                s = order[starts[c]:starts[c + 1]]
            q = s[:: max(1, len(s) // 1500)]
            far[c] = float(tree.query(np.stack([g.X[q], g.Y[q], g.L[q]], 1), k=1)[0].min())
        near = min(far.values()); now = [c for c in todo if far[c] <= near * 1.25 + 2]
        for c in now:
            m2, sealed, p = todo.pop(c)
            what = g.what_is((p[0], p[1], p[2] + 1))
            carved = not any(w in what for w in ("cave", "burrow", "natural", "grotto", "hollow", "tube", "Warren", "root", "Dunes", "Garden", "Forest", "way through"))
            s = spans(c)
            spot = next((q for q in m.failed if math.dist(q, p) < 15), p)
            for q in [q for q in m.made if math.dist(q[0], p) < 9 and m.failed.get(spot, 0) < 2]:   # a way cut here before that didn't do: taken out again
                for key, item in q[1]:
                    m.out[key] = [v for v in m.out[key] if v is not item]
                m.made.remove(q)
            if any(math.dist(q[0], p) < 15 for q in m.made) or spot in m.failed:
                m.failed[spot] = m.failed.get(spot, 0) + 1
            if m.failed.get(spot, 0) > 4:
                log.append(f"given up on: {what} at {cf.spot(p)}, {m2 * cf.FT ** 2:,.0f} sq ft"); joined.append(s); continue
            before = {k: len(v) for k, v in m.out.items()}
            ok = m.join(g, s, R, carved, what)
            m.made.append((p, [(k, i) for k, v in m.out.items() for i in v[before[k]:]]))
            made += ok
            if len(now) + len(todo) < 6 and self_round > 1:
                log.append(f"still cut off: {what} at {cf.spot(p)}, {m2 * cf.FT ** 2:,.0f} sq ft")
            if not ok:
                log.append(f"could not mend: {what} at {cf.spot(p)}, {m2 * cf.FT ** 2:,.0f} sq ft, {far[c]:.0f} m away")
            joined.append(s)
    return made, g


def way_on(g, d):
    """Which way to look as you come in (degrees, 0 east, 90 north): along the shortest walk to the way down, at the last
    point of its first 80 ft that can be seen in a straight line from where you stand."""
    s0 = g.start
    end = next((k for k in (g.near(e["at"], 4, 3, True) for e in d["exits"] if "opened_by" not in e or len(d["exits"]) == 1) if k is not None), None)
    if end is None:
        return None
    hop = {}
    for a, b, w in g.ways:
        hop.setdefault(a, []).append((b, w)); hop.setdefault(b, []).append((a, w))
    path, s = [end], end
    while s != s0 and len(path) < 200000:   # back down the slope of the walk to the start
        near = [int(t) for t in g.link[s] if t >= 0]
        near += [int(g.link[t][k]) for t in near for k in range(4) if g.link[t][k] >= 0] + [t for t, _ in hop.get(s, [])]
        t = min(near, key=lambda t: g.dist[t])
        if g.dist[t] >= g.dist[s]:
            break
        s = t; path.append(s)
    path.reverse()
    x0, y0, z0 = float(g.X[s0]), float(g.Y[s0]), float(g.L[s0]) + 1.6
    best = None
    for s in path:
        if g.dist[s] > 25:
            break
        x1, y1, z1 = float(g.X[s]), float(g.Y[s]), float(g.L[s]) + 1.6
        r = math.hypot(x1 - x0, y1 - y0)
        if r < 3:
            continue
        n = int(r / 0.6)
        if all(any(g.bed[q] < z0 + (z1 - z0) * k / n < g.H[q] for q in column(g, x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n)) for k in range(n + 1)):
            best = (x1, y1)
    return round(math.degrees(math.atan2(best[1] - y0, best[0] - x0)) % 360) if best else None


def settle(d):
    """Where everything in the floor stands, on floor that can be walked to: the exact spots for what the maker placed
    (lairs, people, chests, the ways in and down), then places for ordinary monsters all over the floor, spaced apart and
    away from camps and the way in, and the far ends of passages, where a chest is worth the walk."""
    g = cf.Dug(d)
    got = g.dist < 1e29
    inner = got & (g.link >= 0).all(1) & (g.wet < 0.9)
    inner1 = got & (g.link >= 0).all(1) & (g.wet < 1.45)                               # a step from any wall, or (inner) two
    inner = inner & inner[np.maximum(g.link, 0)].all(1)
    for q in d.get("houses", []):
        (x, y, z), (w, l, _) = q["at"], q["size"]
        inside = (np.abs(g.X - x) < w / 2 + 0.8) & (np.abs(g.Y - y) < l / 2 + 0.8) & (np.abs(g.L - z) < 4)
        inner &= ~inside; inner1 &= ~inside
    for q, r in [(p["at"], p["radius"] + 0.5) for p in d.get("pillars", [])] + [(p["at"], 2.0) for p in d.get("stalls", [])] + [(p[:3], 0.8) for p in d.get("braziers", [])]:
        s = g.around(q[0], q[1], r); s = s[np.abs(g.L[s] - q[2]) < 3]
        inner[s] = False; inner1[s] = False
    I = np.nonzero(inner)[0]; I1 = np.nonzero(inner1)[0]
    P = lambda s: np.stack([g.X[s], g.Y[s], g.L[s]], 1).astype(np.float64)
    T, T1 = cKDTree(P(I)), cKDTree(P(I1))
    fix = lambda v: [round(float(q), 2) for q in v]
    raw = [x["at"] for k in ("lairs", "people", "rewards", "exits") for x in d.get(k, [])] + [d["start"]]
    raw += [e["opened_by"]["at"] for e in d["exits"] if "opened_by" in e]
    if "guardian" in d:
        a = d["guardian"]["at"]; raw += [a, *(d.get("hoard") or [[a[0] + 5, a[1] + 4, a[2]]])]
    out, lost, used = [], [], []
    for p in raw:
        best = None
        for tree, idx in ((T, I), (T1, I1)):
            for j in tree.query(p, k=60, distance_upper_bound=9)[1]:
                if j < len(idx):
                    v = P(idx[j:j + 1])[0]
                    if all(math.dist(v, u) > 0.9 for u in used):
                        best = v; break
            if best is not None:
                break
        if best is None:
            lost.append(p); continue
        used.append(best); out.append(fix(p) + fix(best))
    for p in lost:
        print("    nowhere to stand:", cf.spot(p))
    calm = [c["at"] for c in d.get("camps", [])]
    dens = [l["at"] for l in d.get("lairs", [])] + ([d["guardian"]["at"]] if "guardian" in d else [])
    rooms = [(p["at"], p["r"], p["district"]) for p in d["places"] if p.get("district")]
    def district(v):
        return min(rooms, key=lambda q: max(0.0, math.dist(v[:2], q[0][:2]) - q[1]) + 2.5 * max(0.0, abs(v[2] - q[0][2]) - 4) + q[1] * 0.02)[2]
    roam = []
    order = np.argsort(np.sin(g.X[I] * 12.9898 + g.Y[I] * 78.233) * 43758.5453 % 1.0)
    for v in P(I[order[: 60000]]):
        if any(math.dist(v, q[:3]) < 72 for q in roam) or any(math.dist(v, q) < 48 for q in calm + dens) or math.dist(v, d["start"]) < 55:
            continue
        s = g.around(v[0], v[1], 14); s = s[got[s] & (np.abs(g.L[s] - v[2]) < 2.5)]
        roam.append([*fix(v), round(min(14.0, max(2.5, math.sqrt(len(s) * g.cell ** 2 / math.pi) * 0.9)), 1), district(v)])
    tips = []
    S = I1[:: max(1, len(I1) // 60000)]; Q = P(S); far = g.dist[S]; tree = cKDTree(Q)
    for j in np.argsort(-far):
        v = Q[j]
        if len(tips) >= 14 + 2 * len(d.get("hoard", [])):   # deeper is richer
            break
        if any(math.dist(v, q) < 90 for q in tips) or any(math.dist(v, q[3:]) < 30 for q in out) or any(math.dist(v, q) < 40 for q in calm):
            continue
        near = tree.query_ball_point(v, 26)
        s = g.around(v[0], v[1], 9); s = s[got[s] & (np.abs(g.L[s] - v[2]) < 2)]
        if far[j] >= far[near].max() and len(s) * g.cell ** 2 < 130:   # the end of a way, and a small one
            tips.append(fix(v))
    return {"settled": out, "roam": roam, "tips": tips, "look_in": way_on(g, d)}


def main(maker, repo):
    tmp = f"{cf.SCRATCH}/mend"; os.makedirs(f"{tmp}/data/labyrinths", exist_ok=True)
    for name in ("parts",):
        if not os.path.exists(f"{tmp}/data/labyrinths/{name}"):
            os.symlink(os.path.abspath(f"{repo}/data/labyrinths/{name}"), f"{tmp}/data/labyrinths/{name}")
    before = set(os.listdir(f"{tmp}/data/labyrinths"))
    for f in before - {"parts"}:
        os.remove(f"{tmp}/data/labyrinths/{f}")
    subprocess.run([sys.executable, "-B", f"{HERE}/{maker}", tmp], env={**os.environ, "NO_MENDS": "1"}, check=True, stdout=subprocess.DEVNULL)
    file = [f for f in os.listdir(f"{tmp}/data/labyrinths") if f.endswith(".json")][0]
    base = json.load(open(f"{tmp}/data/labyrinths/{file}"))
    m = Mender(base)
    if "--settle" in sys.argv:   # the old mends kept; only where things stand worked out again
        old = json.load(open(f"{repo}/data/labyrinths/parts/{file[:-5]}-mends.json"))
        m.out.update({k: old.get(k, []) for k in m.out})
        write(m, repo, file, base); return
    rehang(m, base)
    for k in range(7):
        d = with_mends(base, m.out)
        log = []
        made, g = round_(m, d, log, k + 1)
        print(f"{file} round {k + 1}: {made} ways cut", *log[:12], sep="\n    ", flush=True)
        if not made:
            break
    write(m, repo, file, base)


def write(m, repo, file, base):
    found = settle(with_mends(base, m.out))
    print(f"    {len(found['settled'])} things stood on the floor, {len(found['roam'])} places for monsters, {len(found['tips'])} dead ends with a chest, looking in at {found['look_in']} degrees")
    m.out.update(found)
    rows = [f"{json.dumps(k)}: [\n" + ",\n".join(json.dumps(tidy(q), separators=(",", ":")) for q in v) + "]" if isinstance(v, list) and v else f"{json.dumps(k)}: {json.dumps(v)}" for k, v in m.out.items()]
    with open(f"{repo}/data/labyrinths/parts/{file[:-5]}-mends.json", "w") as f:
        f.write("{\n" + ",\n".join(rows) + "\n}\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else f"{HERE}/../..")
