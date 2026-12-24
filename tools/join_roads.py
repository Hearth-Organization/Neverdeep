"""Carries a region's own road on to the edge of its square where a great road goes on from it.

A great road (data/world/great-roads.json) leaves a region from a road of the region's own. Some of those stop at a
village inside the square: this adds the last stretch, so the country beside it carries straight on.
    python3 tools/join_roads.py [--write]"""
import json, math, pathlib, sys

HALF = 15840.0
W = pathlib.Path(__file__).resolve().parent.parent / 'data/world'
# (the islands' roads end at the water: a ferry goes on from there)
# (where straight on would climb a range or run along a shore: the way it takes instead)
WAYS = {('hrimgard-skarnheim.json', 'the Fjord Head Road'): (-16800, -9800), ('valdmere-silvermere.json', 'the Vine Road'): (-17000, -3380)}
ISLES = {'kaelthos-corallis.json', 'kaelthos-saltreach.json'}


def cross(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def main(write):
    plan = json.loads((W / 'great-roads.json').read_text())
    cities = {c['name']: c for c in plan['cities']}
    for r in plan['roads']:
        for key, who, line in (('from_region_road', 'from', r['points']), ('to_region_road', 'to', r['points'][::-1])):
            q, c = r.get(key), cities.get(r[who])
            if not q or not c or not c.get('region') or c['region'] in ISLES:
                continue
            x, y = q['feet']
            if max(abs(x), abs(y)) > HALF - 5:
                continue
            f = W / 'regions' / c['region']
            d = json.loads(f.read_text())
            road = next(o for o in d['roads'] if o['name'] == q['road'])
            pts = road['points']
            at_end = math.dist(pts[-1][:2], (x, y)) < math.dist(pts[0][:2], (x, y))
            if max(abs(v) for v in pts[-1 if at_end else 0][:2]) >= HALF:
                continue
            lat0, lon0 = c['at']
            feet = lambda p: (((p[1] - lon0 + 180) % 360 - 180) * math.cos(math.radians(lat0)) * 69.1 * 5280, (p[0] - lat0) * 69.1 * 5280)
            way_out = WAYS.get((c['region'], q['road']))
            on = way_out or next((p for p in map(feet, line) if math.hypot(*p) > 12 * 5280), feet(line[-1]))
            a = pts[-1 if at_end else 0][:2]
            v = (on[0] - a[0], on[1] - a[1])
            n = math.hypot(*v)
            v = (v[0] / n, v[1] / n)
            t = min((HALF * (1 if v[k] > 0 else -1) - a[k]) / v[k] for k in (0, 1) if abs(v[k]) > 1e-6)
            # easy bends, square to the way, dying out at both ends; over the edge by a little
            new = []
            steps = max(2, round(t / 1500))
            for i in range(1, steps + 1):
                s = i / steps
                off = math.sin(s * math.pi) * min(420.0, t * 0.05) * math.sin(s * 7.0 + t)
                new.append([round(a[0] + v[0] * t * s - v[1] * off), round(a[1] + v[1] * t * s + v[0] * off)])
            new[-1] = [round(a[0] + v[0] * (t + 1200)), round(a[1] + v[1] * (t + 1200))]
            way = [a] + new
            hits = [w.get('name', k) for k in ('rivers', 'lakes', 'marshes', 'walls') for w in d.get(k, []) if isinstance(w, dict) for p in [w.get('points') or w.get('shore') or w.get('outline') or []] for i in range(len(p) - 1) for j in range(len(way) - 1) if cross(p[i][:2], p[i + 1][:2], way[j], way[j + 1])]
            print(f"{c['region']}: {q['road']} on {t / 5280:.1f} miles from {a} to {new[-1]}; crosses {hits or 'nothing'}")
            if write:
                like = len(pts[0])
                new = [p + pts[-1][2:] for p in new] if like > 2 else new
                # (only this road's points change: the rest of the file stays as it was written)
                text, was = f.read_text(), json.dumps(pts)
                at = text.index(was, text.index(f'"name": "{q["road"]}"'))
                g = (W / 'great-roads.json').read_text()
                k = g.index(key, g.index(f'"name": "{r["name"]}"'))
                old = json.dumps(q['feet'])
                k = g.index(old, k)
                edge = [round(a[0] + v[0] * t, 1), round(a[1] + v[1] * t, 1)]
                q['feet'] = edge
                (W / 'great-roads.json').write_text(g[:k] + json.dumps(edge) + g[k + len(old):])
                f.write_text(text[:at] + json.dumps(pts + new if at_end else new[::-1] + pts) + text[at + len(was):])


main('--write' in sys.argv)
