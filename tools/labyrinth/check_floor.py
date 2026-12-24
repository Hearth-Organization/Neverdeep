"""Checks that a labyrinth floor can be walked: digs it exactly as Hearth Engine does (carve.c), then walks it from the way in.

python3 check_floor.py <floor.json>... [--map <folder>] [--all]

What it proves, floor by floor (exit code 1 if any fails):
  loads      the engine can read the file: every field it needs is there, with the right count of numbers
  reach      every room, hall, tunnel and cave has floor you can walk to from the way in, with the engine's walker (steps and
             slopes up to 48 degrees, jumps up to 3 ft, 6 ft of headroom; ladders and bridges count, water is waded or swum,
             molten rock is not crossed), and nothing walkable is sealed off in the rock
  ends       both ends of every stair, bridge and ladder and both sides of every doorway meet floor you can walk to
  exits      the ways on (the floor's "exits") can be reached
  game       everything the game reads (spawns, people, chests, the ways in and down) stands on such floor, monsters' names real
  sky        nothing breaks through to the ground above, except where the floor says it should ("open_sky")
  crowded    no more than 3,000 lamps and props within 170 m of any spot
  overlap    no two districts' rooms run into each other by mistake (rooms of one name may; doorways and "joins" may)
and prints its size, floor area, miles of passage, the longest walk and the walk to each way on. US units.
--map draws the floor from above, coloured by height, with whatever can't be reached in red."""
import ctypes, json, math, os, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = "/dev/shm/laby/tmp" if os.path.isdir("/dev/shm") else "/tmp"
FT = 1 / 0.3048
DIG, TUNNEL, DIGBOX, FILLBOX, CAVE, RIFT, BOULDER = range(7)
STEP, HEAD, TALL = 0.95, 1.7, 1.85   # metres: up a step, slope or jump between columns; clear height between them; to stand


def library():
    os.makedirs(SCRATCH, exist_ok=True)
    so, src = f"{SCRATCH}/carve.so", f"{HERE}/carve.c"
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", so, src, "-lm"], check=True)
    lib = ctypes.CDLL(so)
    lib.carve.restype = ctypes.c_long
    return lib


M64 = (1 << 64) - 1


def rhash(x, y, k):   # the viewer's own hash (a spire's lean and wobble)
    h = ((x * 0x9E3779B97F4A7C15) & M64) ^ ((y * 0xC2B2AE3D27D4EB4F) & M64) ^ ((k * 0x165667B19E3779F9) & M64)
    h ^= h >> 31
    h = (h * 0xD6E8FEB86659FD93) & M64
    h ^= h >> 32
    return (h & 0xFFFFFF) / 0xFFFFFF


def cuts_of(d):
    """The floor's cuts in the viewer's order: (kind, a, b, r, q), and what each is."""
    out, names = [], []

    def add(kind, a, b=(0, 0, 0), r=0.0, q=0.0, what=""):
        out.append((kind, a, b, r, q)); names.append(what)
    for h in d["halls"]:
        add(TUNNEL, h["from"], h["to"], h["radius"], h["floor"], h.get("what", "a tunnel"))
    for r in d["rooms"]:
        k = r.get("rough", 0)
        add(CAVE if k > 0 else DIG, r["at"], r=r["radius"], q=k, what=r.get("what", "a room"))
    for b in d.get("blocks", []):
        k = b.get("rough", 0)
        add(FILLBOX if b.get("fill") else RIFT if k > 0 else DIGBOX, b["min"], b["max"], 0, k, b.get("what", "a block"))
    for s in d.get("stairs", []):
        a, c, w = s["from"], s["to"], s["width"] / 2
        run = (c[0] - a[0], c[1] - a[1]); L = math.hypot(*run)
        n = max(1, math.ceil(L / 0.9)); u = (run[0] / L, run[1] / L) if L else (0, 0); sd = (-u[1], u[0])
        for k in range(n):
            t = [(a[0] + run[0] * q, a[1] + run[1] * q) for q in (k / n, (k + 1) / n)]
            z = a[2] + (c[2] - a[2]) * k / n
            xs = [p[0] + sd[0] * w * e for p in t for e in (1, -1)]; ys = [p[1] + sd[1] * w * e for p in t for e in (1, -1)]
            add(DIGBOX, (min(xs), min(ys), z), (max(xs), max(ys), z + s["height"]), what=s.get("what", "a stair"))
    for b in d.get("burrows", []):
        P, r, q = b["points"], b["radius"], b.get("rough", 0)
        for a, c in zip(P, P[1:]):
            n = max(1, math.ceil(math.dist(a, c) / (r * 0.6)))
            for k in range(n):
                add(CAVE if q > 0 else DIG, [a[i] + (c[i] - a[i]) * k / n for i in range(3)], r=r, q=q, what=b.get("what", "a burrow"))
        if P:
            add(CAVE, P[-1], r=r, q=q, what=b.get("what", "a burrow"))
    for r in d.get("rocks", []):
        add(BOULDER, r[:3], r=r[3], q=r[4] if len(r) > 4 else 0.35, what="a rock")
    for s in d.get("spires", []):
        x, y, z = s["at"]; R = s["radius"]; ix, iy = int(x), int(y)
        lean = ((rhash(ix, iy, 3) - 0.5) * R * 0.5, (rhash(iy, ix, 5) - 0.5) * R * 0.5)
        h, k = 0.0, 0
        while h <= s["height"]:
            t = h / max(s["height"], 0.01); r = R * (1 - t * 0.88)
            add(BOULDER, (x + lean[0] * t * t + (rhash(k, 1, 3) - 0.5) * r * 0.25, y + lean[1] * t * t + (rhash(k, 2, 3) - 0.5) * r * 0.25,
                          z + (-h if s.get("down") else h)), r=r, q=0.2, what="a spire")
            h += max(r * 0.45, 0.25); k += 1
    return out, names


def helix_ends(h):
    r, a = h["radius"] + h.get("width", 2.6) / 2, h["turns"] * 2 * math.pi
    cx, cy = h["center"]
    return (cx + r, cy, h["from_z"]), (cx + math.cos(a) * r, cy + math.sin(a) * r, h["to_z"])


class Dug:
    """A floor dug out: its columns' air spans, which of them join, and the walk from the way in."""

    def __init__(self, d, cell=0.8):
        self.d, self.cell = d, cell
        lib = library()
        cuts, self.names = cuts_of(d)
        lo, hi = [1e9] * 3, [-1e9] * 3
        for k, a, b, r, q in cuts:
            if k in (FILLBOX, BOULDER):
                continue
            e = r * (1 + q) if k == CAVE else q if k == RIFT else r
            for i in range(3):
                v = (a[i], b[i]) if k in (TUNNEL, DIGBOX, RIFT) else (a[i],)
                lo[i] = min(lo[i], min(v) - e); hi[i] = max(hi[i], max(v) + e)
        self.lo, self.hi = lo, hi
        self.x0, self.y0, z0 = lo[0] - 2 * cell, lo[1] - 2 * cell, lo[2] - 2 * cell
        nx, ny = int((hi[0] - self.x0) / cell) + 4, int((hi[1] - self.y0) / cell) + 4
        nz = int((-0.95 - z0) / cell) + 1        # up to 3 ft under the ground above
        self.nx, self.ny, self.top = nx, ny, z0 + (nz - 1) * cell
        blob = b"".join(struct.pack("i8f", k, *map(float, a), *map(float, b), float(r), float(q)) for k, a, b, r, q in cuts)
        self.col = np.zeros(nx * ny + 1, np.int64)
        cap = 12_000_000
        L, H = np.zeros(cap, np.float32), np.zeros(cap, np.float32)
        P, F, C = (lambda a: a.ctypes.data_as(ctypes.c_void_p)), ctypes.c_float, ctypes.c_long
        n = lib.carve(blob, C(len(cuts)), F(self.x0), F(self.y0), F(z0), C(nx), C(ny), C(nz), F(cell), P(self.col), P(L), P(H), C(cap))
        assert n >= 0, "too many spans"
        self.L, self.H = L[:n].copy(), H[:n].copy()
        self.n = n
        self.cid = np.repeat(np.arange(nx * ny), np.diff(self.col))
        self.X = self.x0 + (self.cid % nx) * cell; self.Y = self.y0 + (self.cid // nx) * cell
        self.ok = (self.H - self.L >= TALL)
        # molten rock over the floor: can't be stood in
        self.hot = np.zeros(n, bool); self.wet = np.zeros(n, np.float32)
        for key in ("lava", "pools"):
            for w in d.get(key, []):
                c, s = w["center"], w["size"]
                x0, x1 = (int(np.ceil((c[0] + e * s[0] / 2 - self.x0) / cell - (e > 0))) for e in (-1, 1))
                y0, y1 = (int(np.ceil((c[1] + e * s[1] / 2 - self.y0) / cell - (e > 0))) for e in (-1, 1))
                for y in range(max(y0, 0), min(y1, ny - 1) + 1):
                    a, b = self.col[y * nx + max(x0, 0)], self.col[y * nx + min(x1, nx - 1) + 1]
                    under = (self.L[a:b] < c[2] - 0.05) & (self.H[a:b] > c[2])
                    if key == "lava":
                        self.hot[a:b] |= under
                    else:
                        self.wet[a:b] = np.where(under, np.maximum(self.wet[a:b], c[2] - self.L[a:b]), self.wet[a:b])
        self.ok &= ~self.hot
        deep = self.wet > 1.3    # over the chest: she swims, and can pull herself out onto a bank just over the water
        self.bed = self.L.copy()
        self.L[deep] += self.wet[deep] - 0.4
        self.ok &= (self.H - self.L >= 1.2)
        self.link = np.zeros((n, 4), np.int64)
        lib.links(C(nx), C(ny), P(self.col), P(self.L), P(self.H), P(self.ok.astype(np.uint8)), F(STEP), F(HEAD), P(self.link))
        # the ways that aren't rock: bridges, ladders, wooden stairs
        self.ways, self.loose = [], []
        for b in d.get("bridges", []):
            if b.get("silk") and b["width"] < 1:
                continue   # a web's thread: to look at, not to walk on
            self.way("a bridge", b, b["from"], b["to"], 2.4, 1.2)
        for l in d.get("ladders", []):
            if l.get("from_above"):
                continue   # comes down out of the floor above
            x, y, z = l["top"]; t = l["toward"]
            self.way("a ladder", l, (x, y, z), (x, y, z - l["depth"]), 3.2, 1.6)
        for h in d.get("helices", []):
            self.way("a winding stair", h, *helix_ends(h), 2.6, 1.2)
        E = np.array([(a, b) for a, b, _ in self.ways], np.int64).reshape(-1, 2)
        W = np.array([w for *_, w in self.ways], np.float32)
        self.dist = np.full(n, 1e30, np.float32)
        self.walk_from = lambda s: self._walk(lib, s, E, W)
        self.start = None
        if "start" in d:
            self.start = self.near(d["start"], 4, 3)
            if self.start is not None:
                self.dist = self.walk_from(self.start)

    def _walk(self, lib, s, E, W):
        P, C = (lambda a: a.ctypes.data_as(ctypes.c_void_p)), ctypes.c_long
        out = np.zeros(self.n, np.float32); a, b = E[:, 0].copy(), E[:, 1].copy()
        lib.walk(C(self.n), P(self.link), P(self.L), ctypes.c_float(self.cell), ctypes.c_int64(s), C(len(W)), P(a), P(b), P(W), P(out))
        return out

    def around(self, x, y, r):
        """The spans in the columns within r of a point."""
        c = self.cell; out = []
        for j in range(max(0, int((y - r - self.y0) / c)), min(self.ny - 1, int((y + r - self.y0) / c) + 1) + 1):
            i0, i1 = max(0, int((x - r - self.x0) / c)), min(self.nx - 1, int((x + r - self.x0) / c) + 1)
            if i1 >= i0:
                out.append(np.arange(self.col[j * self.nx + i0], self.col[j * self.nx + i1 + 1]))
        s = np.concatenate(out) if out else np.zeros(0, np.int64)
        return s[np.hypot(self.X[s] - x, self.Y[s] - y) <= r + 0.01]

    def near(self, p, r=2.0, dz=1.2, reached=False):
        """The nearest floor to stand on, within r across and dz up or down (None if there isn't one)."""
        s = self.around(p[0], p[1], r)
        s = s[self.ok[s] & (np.abs(self.L[s] - p[2]) <= dz)]
        if reached:
            s = s[self.dist[s] < 1e29]
        if not len(s):
            return None
        k = np.hypot(self.X[s] - p[0], self.Y[s] - p[1]) + np.abs(self.L[s] - p[2])
        return int(s[np.argmin(k)])

    def way(self, kind, item, a, b, r, dz):
        # every patch of floor within reach of an end is joined to it (a ladder's foot, a bridge's landing)
        ea, eb = self.near(a, r, dz), self.near(b, r, dz)
        if ea is None or eb is None:
            self.loose.append((kind, item, a if ea is None else b)); return
        self.ways.append((ea, eb, math.dist(a, b)))

    def what_is(self, p):
        """What a place is: the smallest dug thing that holds it."""
        best = (1e18, "bare rock")
        for (k, a, b, r, q), w in zip(self.cuts(), self.names):
            if k in (FILLBOX, BOULDER):
                continue
            if k in (DIG, CAVE):
                if math.dist(a, p) < r * (1 + q) + 0.5:
                    best = min(best, (r ** 3 * 4.2, w))
            else:
                e = r + q if k != TUNNEL else r
                if all(min(a[i], b[i]) - e - 0.5 <= p[i] <= max(a[i], b[i]) + e + 0.5 for i in range(3)):
                    v = 1
                    for i in range(3):
                        v *= abs(a[i] - b[i]) + 2 * e
                    best = min(best, (v, w))
        return best[1]

    def cuts(self):
        if not hasattr(self, "_cuts"):
            self._cuts = cuts_of(self.d)[0]
        return self._cuts


def onward(g, p, u, width):
    """Whether there's floor to walk to from the end p of a stair or way running out along u: ahead of it or beside it."""
    if any(math.dist(p, b[k]) < 3.6 for b in g.d.get("bridges", []) for k in ("from", "to")) or any(
            math.dist(p, (*l["top"][:2], l["top"][2] - e * l["depth"])) < 3.6 for l in g.d.get("ladders", []) for e in (0, 1)):
        return True   # on over a bridge, or by a ladder
    s = g.around(p[0], p[1], 3.4)
    s = s[(g.dist[s] < 1e29) & (np.abs(g.L[s] - p[2]) < 1.7)]
    x, y = g.X[s] - p[0], g.Y[s] - p[1]
    return bool(((x * u[0] + y * u[1] > 0.9) | (np.abs(x * u[1] - y * u[0]) > width / 2 + 0.5)).any())


def ft(m):
    return f"{m * FT:,.0f} ft"


def spot(p):
    return "(" + ", ".join(f"{v:.0f}" for v in p) + ")"


def passages(d):
    """Metres of passage: tunnels, burrows, stairs, bridges and carved corridors (boxes over three times as long as wide)."""
    m = sum(math.dist(h["from"], h["to"]) for h in d["halls"])
    m += sum(math.dist(a, b) for w in d.get("burrows", []) for a, b in zip(w["points"], w["points"][1:]))
    m += sum(math.dist(s["from"], s["to"]) for k in ("stairs", "bridges") for s in d.get(k, []))
    for b in d.get("blocks", []):
        if not b.get("fill"):
            w, l = sorted(b["max"][i] - b["min"][i] for i in (0, 1))
            if 1.8 <= w < 9 and l > 3 * w and b["max"][2] - b["min"][2] >= 2.2:
                m += l
    return m


MEANT = ("floor", "walk", "ground", "terrace", "landing", "path", "bank", "lane", "causeway", "platform", "gallery", "dock")   # rock put back to be walked on


def lost_places(g, d, got, comp):
    """The places nobody can walk to: {a span: (square metres, sealed in rock?, where)}. Ledges and roofs too small or too
    plainly the top of something to be a place are left out, and so are the floor's "unreached" places (seen, not reached)."""
    A = g.cell ** 2
    s = np.nonzero(g.ok)[0]
    # which patches share open air with places you can walk to (a ledge, a tomb's roof, a pit's bottom), and which don't
    pair = []
    for dx, dy in ((1, 0), (0, 1)):
        nb = g.cid + dx + dy * g.nx
        good = (nb < g.nx * g.ny) & ((dx == 0) | ((g.cid % g.nx) < g.nx - 1))
        i = np.nonzero(good)[0]
        for t in range(6):
            j = g.col[nb[i]] + t; m = j < g.col[nb[i] + 1]; i2, j2 = i[m], j[m]
            o = np.minimum(g.H[i2], g.H[j2]) - np.maximum(g.L[i2], g.L[j2]) > 0.6
            pair.append((i2[o], j2[o]))
    I, J = (np.concatenate([p[q] for p in pair]) for q in (0, 1))
    air = connected_components(coo_matrix((np.ones(len(I), np.int8), (I, J)), (g.n, g.n)), directed=False)[1]
    open_air = np.zeros(air.max() + 1, bool); open_air[air[got]] = True
    open_air |= np.bincount(air[s], minlength=air.max() + 1) * A > 900   # or the open air of any big place, reached yet or not
    lip = np.zeros(g.n, bool)   # spans at the edge of a drop
    lip[I[g.L[I] - g.L[J] > STEP]] = True; lip[J[g.L[J] - g.L[I] > STEP]] = True
    skip = d.get("unreached", [])
    lost = s[~got[s]]
    lost = lost[np.argsort(comp[lost], kind="stable")]
    left = {}
    for patch in np.split(lost, np.nonzero(np.diff(comp[lost]))[0] + 1) if len(lost) else []:
        m2 = len(patch) * A
        sealed = not open_air[air[patch[0]]]
        # sealed pockets count from 100 sq ft, walled-in passages and rooms from 200, ledges and roofs (open to a drop along
        # much of their length) from 1,000: a tomb's roof or a shelf of rock up a cave's wall is not a room
        walled = float(lip[patch].mean()) < 0.12
        if m2 < (9 if sealed else 18 if walled else 93):
            continue
        mid = patch[np.argmin(np.hypot(g.X[patch] - g.X[patch].mean(), g.Y[patch] - g.Y[patch].mean()))]
        p = (float(g.X[mid]), float(g.Y[mid]), float(g.L[mid]))
        if any(w["box"][0] <= p[0] <= w["box"][2] and w["box"][1] <= p[1] <= w["box"][3] and w.get("above", -1e9) <= p[2] <= w.get("below", 1e9) for w in skip):
            continue
        # a flat top of rock put back (a house's roof, a pillar) isn't a place to reach
        if not sealed and any(f.get("fill") and min(f["max"][0] - f["min"][0], f["max"][1] - f["min"][1]) < 36 and abs(f["max"][2] - p[2]) < 0.7
                              and f["min"][0] - 1 <= p[0] <= f["max"][0] + 1 and f["min"][1] - 1 <= p[1] <= f["max"][1] + 1
                              and m2 < 1.7 * (f["max"][0] - f["min"][0] + 1) * (f["max"][1] - f["min"][1] + 1)
                              and not any(w in str(f.get("what", "")) for w in MEANT) for f in d.get("blocks", [])):
            continue
        # nor is a low hollow left in the rock with no room to walk about: under 7 ft high all over
        if sealed and float((g.H[patch] - g.L[patch]).max()) < 2.2:
            continue
        left[int(patch[0])] = (m2, sealed, p)
    return left


# what the engine's viewer must find in each thing (hearth-game examples/labyrinth_view.rs), and how many numbers in a plain list
NEEDS = {"halls": "from:3 to:3 radius floor", "rooms": "at:3 radius", "blocks": "min:3 max:3", "stairs": "from:3 to:3 width height", "burrows": "points radius",
         "bridges": "from:3 to:3 width", "ladders": "top:3 depth toward:2", "ropes": "top:3 length", "spires": "at:3 height radius", "crystals": "at:3 count size color:3",
         "pools": "center:3 size:2", "lava": "center:3 size:2", "mist": "center:3 half:3 density color:3", "arches": "at:3 facing:2 width height", "pillars": "at:3 radius",
         "falls": "top:3 bottom width", "door_stones": "at:3 facing:2 radius", "stalls": "at:3 facing:2 width color:3", "garlands": "from:3 to:3 count", "trunks": "points", "paving": "min:2 max:2"}
LISTS = {"torches": 3, "dropped": 3, "remains": 3, "coffins": 4, "braziers": 6, "mushrooms": 8, "lichen": 8}


def loads(d):
    """Whether the engine can read the file: every field it can't do without, of the right shape."""
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    out = [f'no "{k}"' for k in ("name", "cell", "halls", "rooms", "torches", "views") if k not in d]
    for key, need in NEEDS.items():
        for x in d.get(key, []):
            for n in need.split():
                n, _, k = n.partition(":")
                v = x.get(n)
                if n == "points":
                    ok = isinstance(v, list) and all(len(p) == (4 if key == "trunks" else 3) and all(map(num, p)) for p in v)
                else:
                    ok = isinstance(v, list) and len(v) == int(k) and all(map(num, v)) if k else num(v)
                if not ok or n == "count" and not isinstance(v, int):
                    out.append(f"{key}: a bad {n} ({v}) in {x.get('what', '?')}")
    for key, k in LISTS.items():
        out += [f"{key}: {x}" for x in d.get(key, []) if len(x) != k or not all(map(num, x))]
    out += [f"glows: {x}" for x in d.get("glows", []) if len(x) < 6 or not all(map(num, x))] + [f"rocks: {x}" for x in d.get("rocks", []) if len(x) < 4 or not all(map(num, x))]
    out += [f"view {n}" for n, v in d["views"].items() if len(v["eye"]) != 3 or len(v["look"]) != 3]
    return out


def check(path, show_all=False, maps=None):
    d = json.load(open(path))
    g = Dug(d)
    bad = []
    say = lambda kind, text: bad.append((kind, text))
    for t in loads(d):
        say("loads", t)
    if g.start is None:
        say("reach", "no floor at the way in" if "start" in d else 'the file names no "start"')
        g.dist[:] = 1e30
    got = g.dist < 1e29
    A = g.cell ** 2
    # ---- floor nobody can walk to, patch by patch ----
    a = np.repeat(np.arange(g.n), 4); b = g.link.reshape(-1); k = b >= 0
    comp = connected_components(coo_matrix((np.ones(k.sum(), np.int8), (a[k], b[k])), (g.n, g.n)), directed=False)[1]
    left = lost_places(g, d, got, comp)
    for m2, sealed, p in sorted(left.values(), key=lambda t: -t[0]):
        say("reach", f"{'sealed off' if sealed else 'no way to'}: {g.what_is((p[0], p[1], p[2] + 1))} at {spot(p)}, {m2 * FT * FT:,.0f} sq ft")
    # ---- stairs, bridges, ladders, doorways ----
    for kind, item, p in g.loose:
        say("ends", f"{kind} ({item.get('what', 'no name')}) ends in the air or in rock at {spot(p)}")
    for st in d.get("stairs", []):
        if st.get("way"):
            continue   # a bent passage or a way, not a stair: its ends are checked with the ways
        a, c = st["from"], st["to"]; L = math.hypot(c[0] - a[0], c[1] - a[1]) or 1
        u = ((c[0] - a[0]) / L, (c[1] - a[1]) / L)
        for p, e in ((a, -1), (c, 1)):
            if p[2] > -3 or ("start" in d and math.dist(p, d["start"]) < 9):
                continue   # the ground above, or the floor above
            at_exit = any(math.dist(p, x["at"]) < 8 for x in d.get("exits", []))   # the next floor takes over from its last step
            if g.near(p, 2.2, 1.4, True) is None if at_exit else not onward(g, p, (u[0] * e, u[1] * e), st["width"]):
                say("ends", f"a stair ({st.get('what', 'no name')}) has no floor to walk to past its {'top' if (p[2] >= max(a[2], c[2])) else 'foot'} at {spot(p)}")
    for wy in d.get("ways", []):
        for p, q in ((wy["from"], wy["next"][0]), (wy["to"], wy["next"][1])):
            L = math.dist(p[:2], q[:2]) or 1
            if not onward(g, p, ((p[0] - q[0]) / L, (p[1] - q[1]) / L), wy["width"]):
                say("ends", f"a way ({wy['what']}) meets no floor at {spot(p)}")
    for key, name, w in (("arches", "a doorway", 2.2), ("door_stones", "a stone door", 2.2)):
        for ar in d.get(key, []):
            if ar.get("rolled"):
                continue   # a stone door standing rolled aside in its niche
            f = ar["facing"]; L = math.hypot(*f) or 1
            for e in (-1, 1):
                q = (ar["at"][0] + f[0] / L * w * e, ar["at"][1] + f[1] / L * w * e, ar["at"][2])
                if g.near(q, 1.8, 6.0, True) is None:
                    say("ends", f"{name} ({ar.get('what', 'no name')}) at {spot(ar['at'])} has no floor on one side")
    # rock put back to be walked over (a bridge, a causeway, steps): there, and not dug away again by something cut later
    gone, all_ = {}, {}
    for f in d.get("blocks", []):
        w = str(f.get("what", ""))
        if not f.get("fill") or ": its floor" in w or not any(q in w.lower() for q in ("bridge", "span", "arch", "aqueduct", "causeway", "walk", "ford", "step", "stair", "floe", "pier", "ledge", "path", "shelf over", "toppled")) or any(q in w for q in ("wall", "body", "side")):
            continue
        x, y, z = (f["min"][0] + f["max"][0]) / 2, (f["min"][1] + f["max"][1]) / 2, f["max"][2]
        if z > -2:
            continue
        all_[w] = all_.get(w, 0) + 1
        s2 = g.around(x, y, 1.3)
        if not (np.abs(g.L[s2] - z) < 0.75).any() and ((g.bed[s2] < z - 0.75) & (g.H[s2] > z + 0.5)).mean() > 0.7:   # open air where its top was
            gone.setdefault(w, []).append((x, y, z))
    for w, ps in gone.items():
        if len(ps) < 0.25 * all_[w] and "bridge" not in w.lower():
            continue   # a piece or two under a neighbour, or into the wall
        say("ends", f"{w} isn't there: dug away by something cut later, {len(ps)} of {all_[w]} pieces, the first at {spot(ps[0])}")
    exits = []
    for x in d.get("exits", []):
        k = g.near(x["at"], 4, 3, True)
        if k is None:
            say("exits", f"{x['what']} at {spot(x['at'])} can't be reached")
        else:
            exits.append((x["what"], float(g.dist[k])))
        o = x.get("opened_by")
        if o:
            k = g.near(o["at"], 4, 3, True)
            if k is None:
                say("exits", f"what opens {x['what']} ({o['what']}) at {spot(o['at'])} can't be reached")
            else:
                exits.append((f"what opens it, {o['what']}", float(g.dist[k])))
    # camps, lairs, the guardian, what the dead ends hold: each has to stand somewhere you can walk to
    for key, name in (("camps", "a camp"), ("lairs", "a lair"), ("rewards", "a reward")):
        for x in d.get(key, []):
            if g.near(x["at"], 4, 2.5, True) is None:
                say("reach", f"{name} ({x['what']}) at {spot(x['at'])} can't be reached")
    if "guardian" in d and g.near(d["guardian"]["at"], 4, 2.5, True) is None:
        say("reach", f"the guardian at {spot(d['guardian']['at'])} can't be reached")
    if not d.get("exits"):
        say("exits", 'the file names no "exits"')
    # ---- what the game reads: all of it on floor that can be walked to, the names real ----
    names = {f["name"] for f in json.load(open(f"{HERE}/../../data/monsters.json"))["forms"]}
    for key in ("spawns", "people", "way_in", "ways_down", "chests"):
        if key not in d:
            say("game", f'the file has no "{key}"'); continue
        for x in d[key]:
            p = x if isinstance(x, list) else x["at"]
            k = g.near(p, 0.8, 0.3, True)
            if k is None or (key not in ("way_in", "ways_down") and g.wet[k] > 1.5):
                say("game", f"one of the {key} doesn't stand on floor that can be walked to, at {spot(p)}")
            for name, n in x.get("folk", []) if isinstance(x, dict) else []:
                if name not in names or n < 1:
                    say("game", f"no monster called {name}")
    # ---- the sky ----
    sky = np.nonzero(g.H > 1e5)[0]
    sky = [(float(g.X[k]), float(g.Y[k])) for k in sky if not any(math.dist((g.X[k], g.Y[k]), o[:2]) < o[2] for o in d.get("open_sky", []))]
    while sky:
        x, y = sky[0]
        near = [p for p in sky if math.dist(p, (x, y)) < 40]; sky = [p for p in sky if math.dist(p, (x, y)) >= 40]
        if len(near) > 2:
            say("sky", f"the roof breaks through at {spot((x, y))} ({len(near)} places): {g.what_is((x, y, -1.0))}")
    # ---- districts running into each other ----
    P = [p for p in d.get("places", []) if not p.get("area")]   # rooms; an area's name is only a label
    joins = {frozenset(j) for j in d.get("joins", [])}
    for i, a in enumerate(P):
        for b in P[i + 1:]:
            if a["district"] == b["district"] or frozenset((a["district"], b["district"])) in joins:
                continue
            over = a["r"] + b["r"] - math.dist(a["at"][:2], b["at"][:2])
            if over > 3 and a["at"][2] < b["at"][2] + b.get("h", 5) and b["at"][2] < a["at"][2] + a.get("h", 5):
                say("overlap", f"{a['what']} ({a['district']}) and {b['what']} ({b['district']}) run {ft(over)} into each other at {spot(b['at'])}")
    # ---- too much in one place: the game builds what's near you as you walk ----
    Q = [p["at"] if isinstance(p, dict) else p for k in ("torches", "braziers", "glows", "pillars", "arches", "stalls", "houses", "mushrooms", "lichen", "roots", "remains", "dropped", "coffins", "door_stones") for p in d.get(k, [])]
    Q += [p["at"] for p in d.get("crystals", []) for _ in range(max(1, int(p.get("count", 1)) // 4))]
    if Q:
        q = np.array([v[:2] for v in Q], np.float64); t = cKDTree(q)
        full = max(((len(t.query_ball_point(v, 170)), tuple(v)) for v in q[:: max(1, len(q) // 400)]), default=(0, None))
        if full[0] > 3000:
            say("crowded", f"{full[0]:,} lamps and props within 170 m of {spot(full[1])}")
    # ---- its size ----
    R = np.nonzero(got)[0]
    info = {}
    if len(R):
        far = R[np.argmax(g.dist[R])]
        dry = got & (g.wet < 1.3)
        info = {"wide": float(np.ptp(g.X[R])), "long": float(np.ptp(g.Y[R])), "high": float(np.ptp(g.L[R])), "area": len(R) * A, "passages": passages(d),
                "farthest": float(g.dist[far]), "far_at": [float(g.X[far]), float(g.Y[far]), float(g.L[far])], "exits": exits, "deep_water": float((got & (g.wet >= 1.3)).sum() * A)}
    kinds = [k for k, _ in bad]
    print(f"\n{d['name']}  [{os.path.basename(path)}]: {'PASSES' if not bad else 'FAILS (' + ', '.join(f'{k} {kinds.count(k)}' for k in dict.fromkeys(kinds)) + ')'}")
    if info:
        print(f"  {ft(info['wide'])} by {ft(info['long'])}, {ft(info['high'])} from lowest to highest floor; {info['area'] * FT * FT / 43560:,.0f} acres to walk; "
              f"{info['passages'] / 1609.34:.1f} miles of passage; farthest place {info['farthest'] / 1609.34:.2f} miles' walk at {spot(info['far_at'])}"
              + "".join(f"; {w}: {m / 1609.34:.2f} miles" for w, m in exits))
    print(f"  {len(d.get('spawns', []))} spawns ({sum(n for s in d.get('spawns', []) for _, n in s['folk'])} monsters), {len(d.get('people', []))} people, {len(d.get('chests', []))} chests")
    for k, t in bad if show_all else bad[:14]:
        print(f"    {k}: {t}")
    if len(bad) > 14 and not show_all:
        print(f"    ... and {len(bad) - 14} more (--all shows them)")
    if maps:
        draw(g, d, got, comp, f"{maps}/{os.path.splitext(os.path.basename(path))[0]}.png")
    return bad, info, g


def draw(g, d, got, comp, out):
    from PIL import Image, ImageDraw
    img = np.zeros((g.ny, g.nx, 3), np.float32) + 0.07
    z = g.L[got]; lo, hi = (np.percentile(z, 2), np.percentile(z, 98)) if len(z) else (0, 1)
    ramp = np.array([[0.25, 0.2, 0.5], [0.2, 0.5, 0.65], [0.55, 0.72, 0.5], [0.98, 0.9, 0.65]], np.float32)
    R = np.nonzero(g.ok | g.hot)[0]          # higher spans last, so they're the ones seen
    t = np.clip((g.L[R] - lo) / max(hi - lo, 1), 0, 1) * 3; i = np.minimum(t.astype(int), 2); f = (t - i)[:, None]
    c = ramp[i] * (1 - f) + ramp[i + 1] * f
    c[g.wet[R] > 0.1] = c[g.wet[R] > 0.1] * 0.35 + np.array([0.1, 0.35, 0.75]) * 0.65
    c[~got[R]] = [0.75, 0.1, 0.12]
    c[g.hot[R]] = [1.0, 0.45, 0.05]
    img[g.cid[R] // g.nx, g.cid[R] % g.nx] = c
    im = Image.fromarray((img[::-1] * 255).astype(np.uint8))
    k = 1800 / max(im.size); im = im.resize((int(im.width * k), int(im.height * k)), Image.BOX)
    q = ImageDraw.Draw(im)
    at = lambda p: ((p[0] - g.x0) / g.cell * k, (g.ny - (p[1] - g.y0) / g.cell) * k)
    for b in d.get("bridges", []):
        q.line([at(b["from"]), at(b["to"])], fill=(255, 120, 230), width=3)
    for l in d.get("ladders", []):
        x, y = at(l["top"]); q.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(255, 120, 230))
    named = set()
    for p in d.get("places", []):
        if p.get("label") and p["what"] not in named:
            named.add(p["what"]); x, y = at(p["at"]); q.text((x, y), p["what"][:34], fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0), anchor="mm")
    if "start" in d:
        x, y = at(d["start"]); q.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(80, 255, 120), outline=(0, 0, 0))
    for e in d.get("exits", []):
        x, y = at(e["at"]); q.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 60, 60), outline=(255, 255, 255))
    w = 1000 * 0.3048 / g.cell * k
    q.line([(20, im.height - 20), (20 + w, im.height - 20)], fill=(255, 255, 255), width=3); q.text((20, im.height - 38), "1,000 ft", fill=(255, 255, 255))
    im.save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    maps = args.pop(args.index("--map") + 1) if "--map" in args else None
    if maps:
        os.makedirs(maps, exist_ok=True)
    files = [a for a in args if not a.startswith("--")]
    fails = sum(bool(check(f, "--all" in args, maps)[0]) for f in files)
    print(f"\n{len(files) - fails} of {len(files)} floors pass")
    sys.exit(1 if fails else 0)
