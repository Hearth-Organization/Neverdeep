"""Helpers for writing Neverdeep's labyrinth floors: a floor is a list of cuts (halls, rooms, blocks, burrows...) and
props, in the format Hearth Engine's labyrinth_view reads (metres; x east, y north, z up, 0 the ground far above).

A big floor is made of districts, each a maze of places (nodes) joined by passages, around hand-placed key rooms.
Everything comes from a fixed seed, so a floor is the same every time: it can be learned."""
import json, math, random


class Floor:
    def __init__(self, name, cell, seed, base=None):
        self.d = {"name": name, "cell": cell}
        for k in ("halls", "rooms", "blocks", "torches", "views"):
            self.d[k] = {} if k == "views" else []
        if base:
            for k, v in base.items():
                if k not in ("name", "cell"):
                    self.d[k] = v
        self.rng = random.Random(seed)
        self.real = []     # the rooms themselves (x, y, floor z, radius, height, label, district); places also names whole areas
        self.solid = False     # full-size floors: no hollows left in the rock under a cave's floor
        self.compact = False   # full-size floors: one item a line, to the millimetre, so the files stay small
        self.places = []   # (x, y, floor z, radius, label, district) for the map and for links

    def add(self, kind, item):
        self.d.setdefault(kind, []).append(item)
        return item

    # ---- passages ----
    def tunnel(self, a, b, radius=2.6, what=None, carved=False, wander=0.0, steps=None):
        """A passage from floor point a to floor point b (x, y, floor z): straight bores with flat floors, bent
        sideways `wander` metres here and there so it doesn't run dead straight."""
        pts = [a]
        L = math.dist(a[:2], b[:2])
        n = steps or (max(1, int(L / 14)) if wander else 1)
        dx, dy = (b[0] - a[0]) / max(L, 1e-6), (b[1] - a[1]) / max(L, 1e-6)
        for i in range(1, n):
            t = i / n
            off = self.rng.uniform(-wander, wander)
            pts.append((a[0] + (b[0] - a[0]) * t - dy * off, a[1] + (b[1] - a[1]) * t + dx * off, a[2] + (b[2] - a[2]) * t))
        pts.append(b)
        f = radius * 0.75
        for p, q in zip(pts, pts[1:]):
            h = {"from": [p[0], p[1], p[2] + f], "to": [q[0], q[1], q[2] + f], "radius": radius, "floor": f}
            if what: h["what"] = what
            if carved: h["carved"] = True
            self.add("halls", h)
        return pts

    def burrow(self, a, b, radius=2.6, rough=0.25, what=None, wander=4.0):
        """A natural winding tunnel: rough balls dug along a wandering line (floor points a to b)."""
        L = math.dist(a[:2], b[:2])
        n = max(2, int(L / 9))
        dx, dy = (b[0] - a[0]) / max(L, 1e-6), (b[1] - a[1]) / max(L, 1e-6)
        pts = []
        for i in range(n + 1):
            t = i / n
            off = 0 if i in (0, n) else self.rng.uniform(-wander, wander)
            z = a[2] + (b[2] - a[2]) * t + radius * 0.55
            pts.append([round(a[0] + (b[0] - a[0]) * t - dy * off, 2), round(a[1] + (b[1] - a[1]) * t + dx * off, 2), round(z, 2)])
        item = {"points": pts, "radius": radius, "rough": rough}
        if what: item["what"] = what
        self.add("burrows", item)
        return pts

    def corridor(self, a, b, width=3.0, height=4.0, what=None):
        """A carved corridor with flat walls along x or y (catacombs), floor at a's z (b's z ignored)."""
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1]))
        w = width / 2
        blk = {"min": [x0 - w, y0 - w, a[2]], "max": [x1 + w, y1 + w, a[2] + height]}
        if what: blk["what"] = what
        return self.add("blocks", blk)

    # ---- places ----
    def cave(self, x, y, z, r, what, district, rough=0.25, level=True, height=None, jostle=0.55):
        """A natural cave with its floor at z: a rough ball dug out, its floor made level."""
        hgt = height or r * 1.1
        b = max(hgt * 0.55, 2.0)
        if r <= b * 1.2:
            self.add("rooms", {"what": what, "at": [x, y, z + hgt * 0.45], "radius": max(r, b), "rough": rough})
        else:
            # wider than tall: a cluster of balls (a cave is dug as balls; one this wide would reach the sky)
            step = b * 0.9
            k = int((r - b * 0.5) / step) + 1
            def h(u, v, s):   # a fixed pseudo-random number in 0..1 from a place (no draw from the seed)
                t = math.sin(u * 12.9898 + v * 78.233 + s * 37.719) * 43758.5453
                return t - math.floor(t)
            for i in range(-k, k + 1):
                for j in range(-k, k + 1):
                    px, py = x + i * step + (j % 2) * step / 2, y + j * step * 0.87
                    # jostled out of the grid and of different sizes, the edge ragged, so the cave isn't a neat hexagon
                    edge = r - b * 0.45 + (h(px, py, 3) - 0.5) * b * 1.2
                    if math.dist((px, py), (x, y)) > edge:
                        continue
                    qx, qy = px + (h(px, py, 1) - 0.5) * step * jostle, py + (h(px, py, 2) - 0.5) * step * jostle
                    rb = b * (0.9 + 0.25 * h(px, py, 4))
                    # the roughness kept to a few metres however big the ball: each ball's bumps are its own, and
                    # where two big rough balls met they left thin fins of rock standing along the walls
                    self.add("rooms", {"what": what, "at": [qx, qy, z + hgt * 0.45 - (b - rb) * 0.6], "radius": rb, "rough": round(min(rough, 3.0 / rb), 3)})
                    # a lower, smaller ball under each: the big ones are narrow where they meet the floor, and between
                    # three of them a thin column of rock was left standing from floor to roof like a needle
                    self.add("rooms", {"what": what, "at": [qx, qy, z + hgt * 0.2], "radius": hgt * 0.45, "rough": round(min(rough * 0.6, 2.0 / (hgt * 0.45)), 3)})
        if level:
            # rock put back under the floor, as deep as the bowl the balls dug (no deeper: a passage may run below)
            deep = max(2.0, (max(r, b) if r <= b * 1.2 else b) - hgt * 0.45 + 1.0)
            if self.solid:   # deeper: under a wide cave's floor the balls' bottoms were left as hollows nobody could reach
                deep = max(deep, hgt * 0.3 + 1.5)
            self.add("blocks", {"what": f"{what}: its floor", "min": [x - r * 1.3, y - r * 1.3, z - deep], "max": [x + r * 1.3, y + r * 1.3, z], "fill": True})
        self.places.append((x, y, z, r, what, district)); self.real.append((x, y, z, r, hgt, what, district))

    def hall(self, x, y, z, w, l, h, what, district):
        """A carved room with flat walls, w across x, l across y, h tall, floor at z."""
        self.add("blocks", {"what": what, "min": [x - w / 2, y - l / 2, z], "max": [x + w / 2, y + l / 2, z + h]})
        self.places.append((x, y, z, max(w, l) / 2, what, district)); self.real.append((x, y, z, min(w, l) / 2, h, what, district))

    def save(self, path):
        with open(path, "w") as f:
            if self.compact:
                def neat(v):
                    if isinstance(v, float): return round(v, 3)
                    if isinstance(v, (list, tuple)): return [neat(q) for q in v]
                    return {k: neat(q) for k, q in v.items()} if isinstance(v, dict) else v
                rows = []
                for k, v in self.d.items():
                    v = neat(v)
                    if isinstance(v, list) and v and isinstance(v[0], (list, dict)):
                        rows.append(f"{json.dumps(k)}: [\n" + ",\n".join(json.dumps(q, separators=(",", ":")) for q in v) + "]")
                    else:
                        rows.append(f"{json.dumps(k)}: {json.dumps(v)}")
                f.write("{\n" + ",\n".join(rows) + "\n}\n")
                return
            json.dump(self.d, f, indent=1)
            f.write("\n")


def maze(rng, nodes, extra=0.25, max_len=80.0):
    """Joins places into a maze: a tree through near neighbours (every place reachable, few ways), then some extra
    links for loops. Returns pairs of indexes."""
    n = len(nodes)
    cand = []
    for i in range(n):
        near = sorted(range(n), key=lambda j: math.dist(nodes[i][:2], nodes[j][:2]))[1:6]
        for j in near:
            d = math.dist(nodes[i][:2], nodes[j][:2])
            if d <= max_len and i < j:
                cand.append((d * rng.uniform(0.85, 1.25), i, j))
    cand.sort()
    parent = list(range(n))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    links, rest = [], []
    for _, i, j in cand:
        ri, rj = root(i), root(j)
        if ri != rj:
            parent[ri] = rj; links.append((i, j))
        else:
            rest.append((i, j))
    # join any places still cut off: each lone group to its nearest neighbour outside it
    while True:
        groups = {}
        for i in range(n):
            groups.setdefault(root(i), []).append(i)
        if len(groups) <= 1:
            break
        g = min(groups.values(), key=len)
        others = [j for j in range(n) if root(j) != root(g[0])]
        i, j = min(((a, b) for a in g for b in others), key=lambda ab: math.dist(nodes[ab[0]][:2], nodes[ab[1]][:2]))
        parent[root(i)] = root(j)
        links.append((i, j))
    rng.shuffle(rest)
    links += rest[: int(len(rest) * extra)]
    return links


def scatter(rng, box, count, spacing):
    """Places spread over a box (x0, y0, x1, y1), no two closer than spacing."""
    pts, tries = [], 0
    while len(pts) < count and tries < count * 200:
        tries += 1
        p = (rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]))
        if all(math.dist(p, q) >= spacing for q in pts):
            pts.append(p)
    return pts


# ---- whole districts (each takes the floor, its own random stream and a box: x0, y0, x1, y1) ----
def cave_maze(F, rng, box, z, count, spacing, rmin, rmax, what, district, rough=0.25, zvar=2.0, tunnel=2.8, extra=0.25,
              max_len=90, height=1.15):
    """Natural caves scattered over the box, joined by winding burrows into a maze. Returns the caves (x, y, z, r)."""
    caves = []
    for x, y in scatter(rng, box, count, spacing):
        cz = z + rng.uniform(-zvar, zvar)
        r = rng.uniform(rmin, rmax)
        F.cave(x, y, cz, r, what, district, rough=rough, height=r * height)
        caves.append((x, y, cz, r))
    for i, j in maze(rng, caves, extra=extra, max_len=max_len):
        F.burrow(caves[i][:3], caves[j][:3], radius=tunnel, rough=rough, wander=5)
    return caves


def carved_grid(F, rng, x0, y0, nx, ny, step, z, what, district, width=3.0, height=4.0, room=0.2, extra=0.12, skip=None):
    """Carved passages on a grid, joined as a maze, some crossings widened into small rooms. Returns the crossings."""
    nodes = [(x0 + i * step, y0 + j * step, z) for i in range(nx) for j in range(ny)
             if not (skip and skip(x0 + i * step, y0 + j * step))]
    for a, b in maze(rng, nodes, extra=extra, max_len=step * 1.05):
        F.corridor(nodes[a], nodes[b], width, height, what)
    for p in nodes:
        if rng.random() < room:
            s = rng.uniform(4, 7)
            F.add("blocks", {"what": f"{what}: a room", "min": [p[0] - s, p[1] - s, z], "max": [p[0] + s, p[1] + s, z + height + 1]})
    return nodes


def nearest(nodes, p):
    return min(nodes, key=lambda q: math.dist(q[:2], p[:2]))


def connect(F, a, b, carved=False, radius=2.8, wander=6):
    """A long way between two places (x, y, floor z): a carved tunnel or a natural burrow."""
    a, b = tuple(a[:3]), tuple(b[:3])
    if carved:
        F.tunnel(a, b, radius=radius, carved=True, wander=wander)
    else:
        F.burrow(a, b, radius=radius, wander=wander)
