"""The great works: hand-placed districts for the full-size floors, set into the rock between the older ones.

Everything here is placed by its coordinates (metres; x east, y north, z the floor), not scattered: great caverns drawn
as chains of rounds, carved halls, chasms with their bridges, camps, guardians' halls, lairs, hidden stairs, and the
ways that join them. Small dressing (rubble, stalagmites) follows fixed rules from a place's own coordinates, so nothing
here draws on a floor's random numbers and the older parts stay as they are.

What a floor file gains for the game (the engine's viewer passes over fields it doesn't know):
  start, exits, districts, places, camps, guardian, lairs, rewards, shortcuts, vistas   (positions as [x, y, z])
  spawns   [{"at", "radius", "folk": [[name, how many], ...], "what", "lair": true for a den, "guardian": true}], names from monsters.json
  people   [{"at", "trade", "people"}]: who keeps a camp, and Lanternhold's townsfolk
  way_in   [{"at", "facing", "from"}], ways_down [{"at", "facing", "to", "opened_by"}]: facing in degrees, 0 east, 90 north
  chests   [[x, y, z], ...]: what the dead ends and guardians hold
  (these five stand on floor that can be walked to: mend.py finds the exact spot, check_floor.py proves it)
  unreached (seen but not reached on purpose), open_sky (roofs open to the ground above), joins (districts that run together)"""
import json, math, os, re

FIRE, BLUE, GREEN, WHITE = [1.0, 0.58, 0.28], [0.4, 0.7, 1.0], [0.4, 0.95, 0.55], [0.8, 0.86, 1.0]


def h(u, v, s):   # a fixed number in 0..1 from a place
    t = math.sin(u * 12.9898 + v * 78.233 + s * 37.719) * 43758.5453
    return t - math.floor(t)


def clear_rocks(rocks, cuts):
    """Boulders and roots are put in after everything is dug: those standing in a mended way are taken out of it."""
    lines = [([p[0], p[1], p[2] - 1.7], [q[0], q[1], q[2] - 1.7]) for b in cuts.get("burrows", []) for p, q in zip(b["points"], b["points"][1:])]
    lines += [(s["from"], s["to"]) for s in cuts.get("stairs", [])]
    out = []
    for r in rocks:
        hit = False
        for a, b in lines:
            if r[3] > 3.4 or abs(r[0] - a[0]) > 60 or abs(r[1] - a[1]) > 60:
                continue
            L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1
            t = max(0, min(1, ((r[0] - a[0]) * (b[0] - a[0]) + (r[1] - a[1]) * (b[1] - a[1])) / L2))
            z = a[2] + (b[2] - a[2]) * t
            if math.dist(r[:2], (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) < r[3] + 0.9 and z + 0.3 - r[3] < r[2] < z + 2.2 + r[3]:
                hit = True; break
        if not hit:
            out.append(r)
    return out


class Works:
    def __init__(self, F, z=0.0):
        self.F, self.d = F, F.d
        for k in ("districts", "camps", "lairs", "rewards", "shortcuts", "vistas", "unreached", "open_sky", "joins", "exits"):
            self.d.setdefault(k, [])
        self.d["places"] = [{"at": [x, y, z], "r": r, "h": hh, "what": what, "district": dist} for x, y, z, r, hh, what, dist in F.real]
        rooms = {(p["at"][0], p["at"][1]) for p in self.d["places"]}   # and the areas and landmarks named on the map
        named = [q for q in F.places if (q[0], q[1]) not in rooms and not any(w in q[4] for w in ("crossing", "gallery", "an urn hall"))]
        self.d["places"] += [{"at": [x, y, z], "r": r, "what": what, "district": dist, "area": True} for x, y, z, r, what, dist in named]
        self.dist = None
        self.kinds = {}   # of a family, only these lines live on this floor: no fire sprites in the ice
        self.campers = [("trader", "human"), ("apothecary", "dwarf"), ("porter", "beastfolk")]   # who keeps a camp here
        self.depth = 0   # how strong what lives here is, where that isn't what the floor's number says
        self.facing_in, self.came_from = 270, "the surface"   # the way in: which way you look as you come out of it

    def put(self, key, item):
        self.d.setdefault(key, []).append(item)
        return item

    def district(self, name, look, light, landmark, label=None, monsters=()):
        """Names a district. `light`: dark (bring a torch), dim or bright."""
        self.dist = name
        self.put("districts", {"name": name, "look": look, "light": light, "landmark": landmark, "monsters": list(monsters)})
        if label:
            self.place(*label, label=True); self.d["places"][-1]["area"] = True

    def place(self, x, y, z, r, what, h=5.0, label=False):
        p = {"at": [x, y, z], "r": r, "what": what, "district": self.dist, "h": h}
        if label:
            p["label"] = True
        self.put("places", p)

    def fill(self, x0, y0, z0, x1, y1, z1, what, built=None):
        b = {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1], "fill": True}
        if built is not None:
            b["built"] = built
        return self.put("blocks", b)

    def dig(self, x0, y0, z0, x1, y1, z1, what, rough=0.0):
        b = {"what": what, "min": [min(x0, x1), min(y0, y1), z0], "max": [max(x0, x1), max(y0, y1), z1]}
        if rough:
            b["rough"] = rough
        return self.put("blocks", b)

    # ---- natural caverns ----
    def cavern(self, z, rounds, what, rough=0.13, floor=True, label=True):
        """A cavern drawn as a chain of rounds (x, y, radius, height), one level floor under them all. Each round is a
        cluster of balls; its floor is laid in strips that follow the outline, so rock beside the cavern is left alone."""
        reach = []
        for x, y, r, hgt in rounds:
            b = max(hgt * 0.56, 2.2)
            pts = [(x, y, 1.0)]
            if r > b * 1.05:
                ring, k = r - b * 0.82, 0
                rows = max(1, math.ceil(ring / (b * 0.95)))
                for i in range(1, rows + 1):
                    q = ring * i / rows
                    n = max(5, math.ceil(2 * math.pi * q / (b * 0.95)))
                    for j in range(n):
                        a = (j + 0.5 * (i % 2)) / n * 2 * math.pi + h(x, y, i) * 2
                        w = 1.0 if i < rows else 0.82 + 0.36 * h(x + i, y + j, 5)
                        pts.append((x + math.cos(a) * q, y + math.sin(a) * q, w))
            for px, py, w in pts:
                rb = b * w
                rg = round(min(rough, 2.4 / rb), 3)
                self.put("rooms", {"what": what, "at": [px, py, z + hgt - rb], "radius": rb, "rough": rg})
                self.put("rooms", {"what": what, "at": [px, py, z + hgt * 0.26], "radius": hgt * 0.42 * (0.7 + 0.3 * w), "rough": rg})
                reach.append((px, py, max(rb, hgt * 0.42) * (1 + rg)))
        if floor:
            y0, y1 = min(p[1] - p[2] for p in reach), max(p[1] + p[2] for p in reach)
            s, deep = 5.0, max(3.0, 0.3 * max(q[3] for q in rounds) + 1.5)
            for k in range(math.ceil((y1 - y0) / s)):
                a, c = y0 + k * s, y0 + (k + 1) * s
                runs = []
                for px, py, r in reach:
                    dy = max(0.0, a - py, py - c)
                    if dy < r:
                        w = math.sqrt(r * r - dy * dy); runs.append((px - w, px + w))
                runs.sort(); out = []
                for u, v in runs:
                    if out and u <= out[-1][1] + 1:
                        out[-1][1] = max(out[-1][1], v)
                    else:
                        out.append([u, v])
                for u, v in out:
                    self.fill(u, a, z - deep, v, c, z, f"{what}: its floor")
        for i, (x, y, r, hgt) in enumerate(rounds):
            self.place(x, y, z, r, what, hgt, label=label and i == 0)

    def ground(self, x, y, r, z, seed=1, rocks=8, spires=5, tall=6.0):
        """Rubble and stalagmites round a cavern's edge, clear of its middle."""
        for k in range(rocks):
            a, q = 6.283 * h(x, k, seed), r * (0.62 + 0.3 * h(y, k, seed + 1))
            s = 0.6 + 1.7 * h(x + y, k, seed + 2)
            self.put("rocks", [x + math.cos(a) * q, y + math.sin(a) * q, z + s * 0.1, s, 0.3])
        for k in range(spires):
            a, q = 6.283 * h(x, k, seed + 5), r * (0.66 + 0.26 * h(y, k, seed + 6))
            t = tall * (0.4 + 0.6 * h(x - y, k, seed + 7))
            self.put("spires", {"at": [x + math.cos(a) * q, y + math.sin(a) * q, z - 0.3], "height": t, "radius": 0.5 + t * 0.16})

    # ---- carved places ----
    def hall(self, x, y, z, w, l, hgt, what, label=False):
        self.dig(x - w / 2, y - l / 2, z, x + w / 2, y + l / 2, z + hgt, what)
        self.fill(x - w / 2 - 1, y - l / 2 - 1, z - 2.5, x + w / 2 + 1, y + l / 2 + 1, z, f"{what}: its floor")
        self.place(x, y, z, min(w, l) / 2, what, hgt, label)

    def vaulted(self, x, y, z, w, l, hgt, what, along="y", bay=9.0, side=0.24, lamps=FIRE, label=False, every=2):
        """A great carved hall: a tall nave, lower aisles either side, a stepped vault, columns between and fire bowls."""
        ax = along == "x"
        W, L = (l, w) if ax else (w, l)   # W across, L along
        def box(a0, a1, b0, b1, z0, z1, name):   # a across, b along
            return self.dig(*((x + b0, y + a0, z0, x + b1, y + a1, z1) if ax else (x + a0, y + b0, z0, x + a1, y + b1, z1)), name)
        s = W * side
        self.fill(x - w / 2 - 1, y - l / 2 - 1, z - 2.5, x + w / 2 + 1, y + l / 2 + 1, z, f"{what}: its floor")
        box(-W / 2, W / 2, -L / 2, L / 2, z, z + hgt * 0.55, what)
        box(-W / 2 + s, W / 2 - s, -L / 2, L / 2, z, z + hgt * 0.86, what)
        box(-W / 2 + s * 1.6, W / 2 - s * 1.6, -L / 2, L / 2, z, z + hgt, what)
        n = max(2, round((L - 6) / bay))
        for i in range(n + 1):
            b = -L / 2 + 3 + (L - 6) * i / n
            for e in (-1, 1):
                a = e * (W / 2 - s)
                p = (x + b, y + a) if ax else (x + a, y + b)
                self.put("pillars", {"at": [p[0], p[1], z + 1], "radius": max(0.8, hgt * 0.055), "height": 0})
                if lamps and i % every == 0:
                    a = e * (W / 2 - 1.8); q = (x + b, y + a) if ax else (x + a, y + b)
                    self.put("braziers", [q[0], q[1], z, *lamps])
        if lamps:
            for i in range(max(1, round(L / 45))):
                b = -L / 2 + L * (i + 0.5) / max(1, round(L / 45))
                p = (x + b, y) if ax else (x, y + b)
                self.put("glows", [p[0], p[1], z + hgt * 0.7, *lamps, 160 + hgt * 9, 30 + hgt * 2, 0])
        self.place(x, y, z, min(w, l) / 2, what, hgt, label)

    def dais(self, x, y, z, w, l, steps, what):
        """A stepped platform, each step a foot high and 3 ft in."""
        for k in range(steps):
            self.fill(x - w / 2 + k * 0.95, y - l / 2 + k * 0.95, z - 0.5, x + w / 2 - k * 0.95, y + l / 2 - k * 0.95, z + 0.3 * (k + 1), what, built=True)
        return z + 0.3 * steps

    def steps(self, a, b, width, base, what, landing=3.0, rise=0.45):
        """A stair built up in open air (rock put in), from its top a to its foot b, along x or y; a landing at its top."""
        L = math.dist(a[:2], b[:2]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); w = width / 2
        n = max(1, math.ceil((a[2] - b[2]) / rise))   # (a steep one wants low steps: 0.2)
        for k in range(n + 1):
            s, e = ((-landing, 0) if k == 0 else ((k - 1) * L / n, k * L / n)); z = a[2] + (b[2] - a[2]) * k / n
            p, q = [(a[i] + u[i] * s, a[i] + u[i] * e) for i in (0, 1)]
            self.fill(min(p) - w * abs(u[1]), min(q) - w * abs(u[0]), base - 0.5, max(p) + w * abs(u[1]), max(q) + w * abs(u[0]), z, what, built=True)

    # ---- chasms ----
    def chasm(self, x0, y0, x1, y1, z, deep, what, glow=None, fire=False, water=None, roof=9.0, rough=1.6, mist=None):
        """A rift through a cavern's floor: no way down but falling. Fire or black water at the bottom, or only dark."""
        self.dig(x0, y0, z - deep, x1, y1, z + roof, what, rough)
        cx, cy, w, l = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0)
        if fire:
            self.put("lava", {"center": [cx, cy, z - deep + 2.5], "size": [w + 5, l + 5]})
        if water:
            self.put("pools", {"what": f"{what}: the water far below", "center": [cx, cy, z - deep + 3], "size": [w + 4, l + 4], "color": water})
        if glow or fire:
            g = glow or [1.0, 0.42, 0.14]
            n = max(1, round(max(w, l) / 34))
            for i in range(n):
                t = (i + 0.5) / n
                p = (x0 + (x1 - x0) * t, cy) if w > l else (cx, y0 + (y1 - y0) * t)
                self.put("glows", [p[0], p[1], z - deep + 8, *g, 420, 60, 0])
        if mist:
            self.put("mist", {"what": f"haze in {what}", "center": [cx, cy, z - deep * 0.55], "half": [w / 2, l / 2, deep * 0.4], "density": 0.014, "color": mist})
        self.put("unreached", {"box": [min(x0, x1) - 4, min(y0, y1) - 4, max(x0, x1) + 4, max(y0, y1) + 4], "below": z - 2, "why": f"{what}: a deadly drop"})

    def stone_bridge(self, a, b, z, width, what, rail=True, thick=2.2):
        """A bridge of rock left standing (along x or y), low walls either side."""
        w = width / 2
        x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
        along_x = x1 - x0 > y1 - y0
        if along_x: y0 -= w; y1 += w
        else: x0 -= w; x1 += w
        self.fill(x0, y0, z - thick, x1, y1, z, what, built=True)
        if rail:
            for e in (0, 1):
                if along_x: self.fill(x0, (y0, y1 - 0.5)[e], z, x1, (y0 + 0.5, y1)[e], z + 0.9, f"{what}: its wall", built=True)
                else: self.fill((x0, x1 - 0.5)[e], y0, z, (x0 + 0.5, x1)[e], y1, z + 0.9, f"{what}: its wall", built=True)
        self.place((x0 + x1) / 2, (y0 + y1) / 2, z, w, what)

    def rope_bridge(self, a, b, width, what):
        self.put("bridges", {"what": what, "from": list(a), "to": list(b), "width": width})

    # ---- ways ----
    def way(self, pts, what, cut=False, r=2.0, width=3.2, hgt=4.0, lamps=None, gap=26.0):
        """A way through the rock over floor points (x, y, z). `cut`: carved, with steps where it climbs; else a natural
        passage. No steeper than 30 degrees. `lamps`: a fire bowl colour set along it every `gap` metres; none is dark."""
        self.put("ways", {"what": what, "from": list(pts[0]), "to": list(pts[-1]), "next": [list(pts[1]), list(pts[-2])], "width": width if cut else r * 1.6})
        run = 0.0
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a[:2], b[:2])
            assert L > 0.5 and abs(b[2] - a[2]) <= L * 0.62, f"too steep: {what} {a} {b}"
            if cut:
                hi, lo = (a, b) if a[2] >= b[2] else (b, a)
                self.put("stairs", {"what": what, "from": list(hi), "to": list(lo), "width": width, "height": hgt, "way": True})
            t = gap - run
            while lamps and t < L:
                p = [a[i] + (b[i] - a[i]) * t / L for i in range(3)]
                e = (width / 2 - 0.5) if cut else r * 0.55
                self.put("braziers", [p[0] - (b[1] - a[1]) / L * e, p[1] + (b[0] - a[0]) / L * e, p[2], *lamps])
                t += gap
            run = (run + L) % gap
        if not cut:
            # bends kept smooth: the points joined by a curve, so a natural passage winds and doesn't corner
            P = [pts[0]] + list(pts) + [pts[-1]]; out = []
            for i in range(1, len(P) - 2):
                p0, p1, p2, p3 = P[i - 1:i + 3]
                n = max(1, round(math.dist(p1[:2], p2[:2]) / 6))
                for k in range(n):
                    t = k / n
                    q = [0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)]
                    out.append([q[0], q[1], p1[2] + (p2[2] - p1[2]) * t + r - 0.15])
            out.append([pts[-1][0], pts[-1][1], pts[-1][2] + r - 0.15])
            self.put("burrows", {"what": what, "points": out, "radius": r, "rough": 0.1})

    def on(self, x, y, z=None):
        """The nearest point on the floor of any older passage (a burrow or a tunnel): where a new way joins it."""
        best = (1e9, None)
        for b in self.d.get("burrows", []):
            lift = b["radius"] - 0.15 if b.get("rough") == 0.1 else b["radius"] * 0.55
            for p in b["points"]:
                q = (p[0], p[1], p[2] - lift)
                c = math.dist(q[:2], (x, y)) + (abs(q[2] - z) if z is not None else 0)
                if c < best[0]: best = (c, q)
        for l in self.d["halls"]:
            a, b = l["from"], l["to"]; L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1
            t = max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / L2))
            q = tuple(a[i] + (b[i] - a[i]) * t - (l["floor"] if i == 2 else 0) for i in range(3))
            c = math.dist(q[:2], (x, y)) + (abs(q[2] - z) if z is not None else 0)
            if c < best[0]: best = (c, q)
        return best[1]

    def lake(self, x0, y0, x1, y1, z, what, color, deep=1.6, rough=0.8):
        """Water sunk in a cavern's floor: waded at its edge, deep enough to swim in its middle."""
        self.dig(x0, y0, z - deep, x1, y1, z + 0.6, f"{what}'s bed", rough)
        self.put("pools", {"what": what, "center": [(x0 + x1) / 2, (y0 + y1) / 2, z - 0.45], "size": [abs(x1 - x0) + 2, abs(y1 - y0) + 2], "color": color})

    def caps(self, x, y, z, r, n, color, tall=5.0, seed=3):
        """Glowing mushrooms standing about a cavern, their light as strong as their caps are wide."""
        for k in range(n):
            a, q = 6.283 * h(x, k, seed), r * (0.35 + 0.6 * h(y, k, seed + 1)); t = tall * (0.35 + 0.65 * h(x + y, k, seed + 2))
            self.put("mushrooms", [x + math.cos(a) * q, y + math.sin(a) * q, z + 0.2, t, t * 0.55, *color])

    def roof_light(self, x, y, z, color, power=900, reach=120):
        self.put("glows", [x, y, z, *color, power, reach, 0])

    def shortcut(self, pts, what, opens, **k):
        """A way home that opens only from its far side (its last point): a stone door, a bar, a kicked-down ladder."""
        self.way(pts, what, **k)
        self.put("shortcuts", {"what": what, "from": list(pts[-1]), "to": list(pts[0]), "opens": opens})

    # ---- who lives here, and what's worth finding ----
    def camp(self, x, y, z, what, seats=6):
        """A safe camp: a fire, shelters round it, water near."""
        self.put("braziers", [x, y, z, *FIRE]); self.put("glows", [x, y, z + 3.5, 1.0, 0.62, 0.32, 260, 45, 0])
        for k in range(seats):
            a = k / seats * 6.283 + 0.4
            if k % 2:
                self.put("rocks", [x + math.cos(a) * 3.4, y + math.sin(a) * 3.4, z, 0.55, 0.15])
            else:
                self.put("stalls", {"at": [x + math.cos(a) * 7, y + math.sin(a) * 7, z + 1], "facing": [-math.cos(a), -math.sin(a)], "width": 2.8, "color": [[0.5, 0.36, 0.24], [0.36, 0.42, 0.3], [0.46, 0.28, 0.24]][k // 2 % 3]})
        self.put("camps", {"what": what, "at": [x, y, z], "district": self.dist})
        self.folk(x, y, z, self.campers)
        self.place(x, y, z, 6, what, label=True)

    def lair(self, x, y, z, r, family, chief, what, bones=4):
        self.put("lairs", {"what": what, "at": [x, y, z], "r": r, "family": family, "chief": chief, "district": self.dist})
        for k in range(bones):
            a = 6.283 * h(x, k, 9); q = r * (0.25 + 0.4 * h(y, k, 8))
            self.put("remains", [x + math.cos(a) * q, y + math.sin(a) * q, z + 0.5])

    def reward(self, x, y, z, what, light=BLUE):
        """Something worth a dead end: it shows as a small cold light at the end of the dark."""
        self.put("rewards", {"what": what, "at": [x, y, z], "district": self.dist})
        self.put("crystals", {"at": [x, y, z], "count": 5, "size": 0.7, "color": light})
        self.put("glows", [x, y, z + 1.6, *light, 26, 12, 0])

    def nook(self, pts, what, light=BLUE, r=1.9, room=4.5):
        """A dead end that rewards: a passage off the way (from its first point) to a small hidden round."""
        self.way(pts, f"the way to {what}", r=r)
        x, y, z = pts[-1]
        self.cavern(z, [(x, y, room, 5.0)], f"a hidden place: {what}", label=False)
        self.reward(x, y, z, what, light)

    def guardian(self, x, y, z, r, who, family, what):
        self.d["guardian"] = {"who": who, "family": family, "at": [x, y, z], "r": r, "what": what, "district": self.dist}

    def vista(self, eye, look, what):
        """Somewhere you see long before you can reach it."""
        self.put("vistas", {"what": what, "from": list(eye), "to": list(look)})

    def exit(self, x, y, z, what, to, opened_by=None, facing=0):
        e = {"what": what, "at": [x, y, z], "to": to, "facing": facing}
        if opened_by:   # (what, at): shut until this is done elsewhere on the floor
            e["opened_by"] = {"what": opened_by[0], "at": list(opened_by[1])}
        self.put("exits", e)

    def gate(self, x, y, z, way, key, facing=0, opened_by=None, what="", up=True):
        """A deepway's gate (deepways.py names them all): a great arch of worked stone, its keystones lit, and beyond it
        the way under the sea to another labyrinth. `key`: this floor's file name, one of that deepway's two ends."""
        from deepways import WAYS
        a, b = next((w[1], w[2]) for w in WAYS if w[0] == way)
        far = b if a["floor"] == key else a
        assert key in (a["floor"], b["floor"]), f"{way} doesn't end on {key}"
        f = math.radians(facing); u = (math.cos(f), math.sin(f))
        if up:
            self.put("arches", {"what": f"the gate of {way}", "at": [x + u[0] * 2.2, y + u[1] * 2.2, z], "facing": [-u[0], -u[1]], "width": 6, "height": 7.5})
            for e in (-1, 1):
                self.put("crystals", {"at": [x - u[1] * e * 4.4, y + u[0] * e * 4.4, z], "count": 4, "size": 1.1, "color": [0.55, 0.8, 1.0]})
            self.put("glows", [x, y, z + 4.5, 0.5, 0.75, 1.0, 260, 34, 0])
        self.exit(x, y, z, way, far["floor"], opened_by, facing)
        self.d["exits"][-1].update(deepway=True, about=what or next(e["gate"] for e in (a, b) if e["floor"] == key))

    def entry(self, what, top, foot, width=5, hgt=6):
        """The way in moved to where its stair has rock to be cut from. Returns where you stand coming in: its third step."""
        self.d["stairs"] = [q for q in self.d["stairs"] if what not in q.get("what", "")]
        self.put("stairs", {"what": what, "from": list(top), "to": list(foot), "width": width, "height": hgt})
        for p in self.d["places"]:
            if "the way up" in p["what"]: p["at"] = list(top)
        t = 2.6 / math.dist(top[:2], foot[:2])
        return tuple(top[i] + (foot[i] - top[i]) * t for i in range(3))

    def note_camp(self, x, y, z, what):
        """An older place that is a safe camp already."""
        self.put("camps", {"what": what, "at": [x, y, z], "district": self.dist})
        self.folk(x, y, z, self.campers)

    def view(self, name, eye, look, carry=None, float_=False):
        v = {"eye": list(eye), "look": list(look)}
        if carry: v["carry"] = carry
        if float_: v["float"] = True
        self.d["views"][name] = v

    def rename(self, names):
        """The older districts' short names, made the ones people read."""
        for p in self.d["places"]:
            p["district"] = names.get(p["district"], p["district"])

    def folk(self, x, y, z, who):
        """People living somewhere: (trade, people) each, stood round a point."""
        for k, (trade, people) in enumerate(who):
            a = k * 2.4 + 0.7; r = 2.6 + 0.5 * k
            self.put("people", {"at": [x + math.cos(a) * r, y + math.sin(a) * r, z], "trade": trade, "people": people, "place": self.dist})

    def populate(self, key, spots):
        """Turns lairs, camps, dead ends and ways into what the game reads: spawns, people, chests, way_in, ways_down."""
        d, floor = self.d, int(key.rsplit("-", 1)[1])
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data/monsters.json")) as f:
            forms = json.load(f)["forms"]
        by = {f["name"]: f for f in forms}
        lo = self.depth or (floor if key.startswith("neverdeep") else 2 * floor)   # stages that belong this far down
        hi = lo + 2
        settled = {tuple(q[:3]): q[3:] for q in spots.get("settled", [])}
        def stand(p):   # the exact spot mend.py found for it
            q = min(settled, key=lambda k: math.dist(k, p), default=None)
            return settled[q] if q and math.dist(q, p) < 0.03 else [float(v) for v in p]
        def pack(family, n, x, y, chief=None):
            out = [[chief, 1]] if chief else []
            track = by[chief]["track"] if chief else None
            picks = [f for f in forms if f["family"] == family and lo <= f["stage"] <= hi and f["track"] in self.kinds.get(family, [f["track"]])]
            if not picks:   # a line that never grows this strong: its strongest
                line = [f for f in forms if f["family"] == family and f["stage"] <= hi and f["track"] in self.kinds.get(family, [f["track"]])]
                picks = [f for f in line if f["stage"] >= max(q["stage"] for q in line) - 1]
            own = [f for f in picks if f["track"] == track] or picks
            k = int(h(x, y, 21) * len(own)); a = own[k % len(own)]
            b = own[(k + 1 + int(h(y, x, 22) * (len(own) - 1))) % len(own)] if len(own) > 1 else a
            more = max(1, round(n * 0.35)) if n > 2 and b is not a else 0
            for f, c in ((a, n - more), (b, more)):
                if c and f["name"] != chief: out.append([f["name"], c])
            return out
        sp = []
        for l in d["lairs"]:
            fam = by[l["chief"]]["family"]
            sp.append({"at": stand(l["at"]), "radius": round(float(min(l["r"], 30)), 1), "folk": pack(fam, 3 + min(6, int(l["r"] / 7)), *l["at"][:2], l["chief"]), "what": l["what"], "lair": True})
        g = d.get("guardian")
        if g:
            form = max((n for n in by if re.search(r"\b" + re.escape(n) + r"\b", g["who"])), key=len)
            g["form"] = form
            if not g.get("friendly"):   # Lanternhold's Gatewarden guards, and doesn't fight
                sp.append({"at": stand(g["at"]), "radius": round(float(min(g["r"], 30)), 1), "folk": [[form, 1]], "what": g["who"], "guardian": True})
        homes = {q["name"]: q["monsters"] for q in d["districts"]}
        for x, y, z, r, dist in spots.get("roam", []):
            fams = homes.get(dist)
            if fams:
                fam = fams[int(h(x, y, 23) * len(fams)) % len(fams)]
                sp.append({"at": [x, y, z], "radius": r, "folk": pack(fam, 1 + int(r / 4) + int(h(x, y, 24) * 2), x, y), "what": dist})
        d["spawns"] = sp
        for p in d.get("people", []):
            p["at"] = stand(p["at"])
        d["way_in"] = [{"at": stand(d["start"]), "facing": self.facing_in if spots.get("look_in") is None else spots["look_in"], "from": self.came_from}]
        lab, n = key.rsplit("-", 1)
        d["ways_down"] = [{"at": stand(e["at"]), "facing": e["facing"], "to": e["to"] if e.get("deepway") else f"{lab}-{int(n) + 1}", "what": e["what"], **({"deepway": True} if e.get("deepway") else {}), **({"opened_by": {"what": e["opened_by"]["what"], "at": stand(e["opened_by"]["at"])}} if "opened_by" in e else {})}
                          for e in d["exits"]]
        d["chests"] = [stand(q["at"]) for q in d["rewards"]] + ([stand(q) for q in d.get("hoard") or [self.hoard()]] if g else []) + spots.get("tips", [])

    def hoard(self):
        g = self.d["guardian"]
        return [g["at"][0] + 5, g["at"][1] + 4, g["at"][2]]

    def finish(self, key, start):
        """The way in, and the mends found by mend.py (parts/<floor>-mends.json): small cuts where a passage and a room
        didn't meet."""
        self.d["start"] = list(start)
        self.F.compact = True
        self.d["about"] = self.d.get("about", "")
        lab, n = key.rsplit("-floor-", 1); n = int(n)
        rich = n if lab == "neverdeep" else 2 * n
        if "guardian" in self.d and rich >= (7 if lab == "neverdeep" else 4):   # deeper, the guardian keeps more: chests in a half ring behind it
            x, y, z = self.d["guardian"]["at"]
            r = min(self.d["guardian"]["r"] * 0.45, 12)
            self.d["hoard"] = [[x + math.cos(1.1 * k + 0.6) * r, y + math.sin(1.1 * k + 0.6) * r, z] for k in range(1 + rich // 3)]
        m = {}
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"../../data/labyrinths/parts/{key}-mends.json")
        if os.path.exists(path) and not os.environ.get("NO_MENDS"):
            with open(path) as f:
                m = json.load(f)
            for k in ("blocks", "stairs", "burrows", "ladders", "bridges"):
                if m.get(k):
                    self.d.setdefault(k, []).extend(m[k])
            self.d["rocks"] = clear_rocks(self.d.get("rocks", []), m)
            moved = m.get("moved", [])   # ladders that hung over nothing, set on the nearest cliff
            if moved:
                was = {tuple(v["was"]) for v in moved}
                self.d["ladders"] = [l for l in self.d["ladders"] if tuple(round(q, 2) for q in l["top"]) not in was] + [v["now"] for v in moved]
        self.populate(key, m)

    # ---- mazes bent out of their grids ----
    def bend(self, boxes, hold=()):
        """Bends the older maze districts out of their straight grids: inside each box (x0, y0, x1, y1, how far, how
        long a wave) every place slides along a smooth field that fades to nothing at the box's edges, so passages wind,
        the outline is uneven, and everything in and round a passage moves with it. `hold`: (x, y, r) discs that keep
        still (landmarks built of many parts)."""
        def field(x, y):
            dx = dy = 0.0
            for x0, y0, x1, y1, amp, wave in boxes:
                m = 34.0
                e = min(x - x0 + m, x1 + m - x, y - y0 + m, y1 + m - y) / m
                if e <= 0:
                    continue
                w = min(e, 1.0); w = w * w * (3 - 2 * w) * amp
                k = 6.283 / wave
                dx += w * (0.62 * math.sin(k * y + 0.6 * math.sin(k * 0.7 * x) + x0) + 0.38 * math.sin(k * 1.9 * y + 1.3 + y0) * math.cos(k * 0.6 * x))
                dy += w * (0.62 * math.sin(k * 0.93 * x + 0.6 * math.sin(k * 0.8 * y) + y1) + 0.38 * math.cos(k * 1.7 * x + 0.4 + x1) * math.sin(k * 0.55 * y + 1.0))
            for hx, hy, r in hold:
                q = (math.dist((x, y), (hx, hy)) - r) / 30.0
                if q < 1:
                    q = max(q, 0.0); q = q * q * (3 - 2 * q); dx *= q; dy *= q
            return dx, dy

        def go(p):
            dx, dy = field(p[0], p[1])
            return [p[0] + dx, p[1] + dy, *p[2:]]
        d = self.d
        inside = lambda x, y: any(b[0] - 34 < x < b[2] + 34 and b[1] - 34 < y < b[3] + 34 for b in boxes)
        moved = lambda x, y: any(abs(v) > 0.02 for v in field(x, y))
        blocks = []
        for b in d.get("blocks", []):
            x0, y0, z0 = b["min"]; x1, y1, z1 = b["max"]
            cx, cy, w, l = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
            if not (inside(cx, cy) or inside(x0, y0) or inside(x1, y1)):
                blocks.append(b); continue
            if not b.get("fill") and not b.get("rough") and min(w, l) <= 9 and max(w, l) > 2.2 * min(w, l) and max(w, l) > 10:
                t = min(w, l); n = max(1, round((max(w, l) - t) / 11))   # a corridor: pieces along its line, bent
                line = [((x0 + t / 2 + (w - t) * k / n, cy) if w > l else (cx, y0 + t / 2 + (l - t) * k / n)) for k in range(n + 1)]
                if not any(moved(*p) for p in line):
                    blocks.append(b); continue
                line = [go(p) for p in line]
                for p, q in zip(line, line[1:]):
                    e = t * 0.3 / max(math.dist(p, q), 0.1)
                    self.put("stairs", {"what": b.get("what", "a passage"), "from": [p[0] - (q[0] - p[0]) * e, p[1] - (q[1] - p[1]) * e, z0],
                                        "to": [q[0] + (q[0] - p[0]) * e, q[1] + (q[1] - p[1]) * e, z0], "width": t, "height": z1 - z0, "way": True})
                continue
            dx, dy = field(cx, cy)
            b = dict(b); b["min"] = [x0 + dx, y0 + dy, z0]; b["max"] = [x1 + dx, y1 + dy, z1]
            blocks.append(b)
        d["blocks"] = blocks
        pools = []
        for p in d.get("pools", []):
            (x, y, z), (w, l) = p["center"], p["size"]
            if not inside(x, y):
                pools.append(p); continue
            t = min(w, l)
            n = max(1, round(max(w, l) / 9)) if max(w, l) > 3 * t else 1
            for k in range(n):
                s = ((k + 0.5) / n - 0.5) * max(w, l) if n > 1 else 0
                c = go([x + (s if w > l else 0), y + (0 if w > l else s), z])
                q = dict(p); q["center"] = c
                if n > 1:
                    q["size"] = [max(w, l) / n + 3, t + 2.5] if w > l else [t + 2.5, max(w, l) / n + 3]
                pools.append(q)
        d["pools"] = pools
        for k in ("halls", "stairs", "bridges", "garlands"):
            for v in d.get(k, []):
                if not v.get("way"):
                    v["from"], v["to"] = go(v["from"]), go(v["to"])
        for k in ("rooms", "crystals", "spires", "pillars", "arches", "door_stones", "stalls", "houses", "places"):
            for v in d.get(k, []):
                v["at"] = go(v["at"])
        for k in ("torches", "glows", "rocks", "dropped", "remains", "coffins", "braziers", "mushrooms", "lichen", "roots"):
            d[k] = [go(v) for v in d.get(k, [])] if k in d else d.get(k)
            if d[k] is None: del d[k]
        for k in ("lava", "mist"):
            for v in d.get(k, []):
                v["center"] = go(v["center"])
        for v in d.get("ladders", []) + d.get("ropes", []) + d.get("falls", []):
            v["top"] = go(v["top"])
        for v in d.get("burrows", []) + d.get("trunks", []):
            v["points"] = [go(p) for p in v["points"]]
        for v in d["views"].values():
            v["eye"], v["look"] = go(v["eye"]), go(v["look"])
        return go
