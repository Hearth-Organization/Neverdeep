#!/usr/bin/env python3
"""Puts finished regions into the plan: a city's `built` and `region`, and where each great road meets the region's own road.

    python3 tools/add_cities.py NOTES_FOLDER continent-city [continent-city ...]

NOTES_FOLDER/<continent-city>.roads.json: {"<great road>": {"end": "from" or "to", "road": <the region's road>, "feet": [x, y]}}.
Only the lines that change are written again; everything is checked first."""
import json, math, pathlib, re, sys

HALF = 15840.0
W = pathlib.Path(__file__).resolve().parent.parent / 'data/world'

R = 3959.0
MPD = math.radians(1) * R

def dist(a, b):
    p, q, d = math.radians(a[0]), math.radians(b[0]), math.radians(b[1] - a[1])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(d / 2) ** 2
    return 2 * R * math.asin(min(1, math.sqrt(h)))

def from_the_edge(line, city, end, feet):
    """A great road's line, with its first (or last) point moved from the city's middle to where the region's own road ends."""
    at = city['at']
    edge = [round(at[0] + feet[1] / 5280 / MPD, 4), round(at[1] + feet[0] / 5280 / MPD / math.cos(math.radians(at[0])), 4)]
    r = json.loads(line.strip().rstrip(','))
    pts, miles = r['points'], r['miles']
    if end == 'to':
        pts = pts[::-1]
    pts = [edge] + [p for i, p in enumerate(pts) if i and (i > 5 or dist(p, at) > dist(edge, at) + 1)]
    if end == 'to':
        pts = pts[::-1]
    new = round(sum(dist(a, b) for a, b in zip(pts, pts[1:])), 1)
    line = re.sub(r'"points": \[\[.*?\]\]', lambda _: '"points": ' + json.dumps(pts), line, count=1)
    line = re.sub(r'"miles": [0-9.]+', f'"miles": {new}', line, count=1)
    if end == 'from':
        line = re.sub(r'"mile": ([0-9.]+)', lambda m: f'"mile": {round(float(m[1]) + new - miles, 1)}', line)
    return line

def main(notes, names):
    f = W / 'great-roads.json'
    text = f.read_text()
    g2 = W / 'road-places.json'
    places = g2.read_text()
    for n in names:
        plan = json.loads(text)
        d = json.loads((W / 'regions' / f'{n}.json').read_text())
        lon, lat = d['place']
        c = min((c for c in plan['cities'] if n.startswith(c['continent'])), key=lambda c: abs(c['at'][0] - lat) + abs((c['at'][1] - lon + 180) % 360 - 180))
        assert abs(c['at'][0] - lat) + abs(c['at'][1] - lon) < 0.01, f"{n}: its place isn't the plan's ({c['name']} {c['at']}, not {[lat, lon]})"
        roads = json.loads((pathlib.Path(notes) / f'{n}.roads.json').read_text())
        own = {r['name']: r for r in d['roads']}
        for g, r in roads.items():
            pts = own[r['road']]['points']
            near = min(max(abs(p[0] - r['feet'][0]), abs(p[1] - r['feet'][1])) for p in (pts[0], pts[-1]))
            assert max(map(abs, r['feet'])) >= HALF - 1 and near < 3000, f"{n}: {r['road']} doesn't reach the edge at {r['feet']} ({near:.0f} ft off)"
            gr = next(q for q in plan['roads'] if q['name'] == g and c['name'] in (q['from'], q['to']) and q['kind'] != 'sea')
            assert gr[r['end']] == c['name'], f"{n}: {g} has its {r['end']} at {gr[r['end']]}"
        want = {q['name'] for q in plan['roads'] if q['kind'] != 'sea' and (q['from'] == c['name'] and 'joins_at_start' not in q or q['to'] == c['name'] and 'joins_at_end' not in q)}
        assert want == set(roads), f"{n}: roads {want ^ set(roads)} not matched"
        lines = text.split('\n')
        def line(name, key):
            hits = [i for i, l in enumerate(lines) if f'"name": {json.dumps(name, ensure_ascii=False)}' in l and key in l]
            assert len(hits) == 1, (name, hits)
            return hits[0]
        i = line(c['name'], '"built"')
        lines[i] = lines[i].replace('"built": false', f'"built": true, "region": "{n}.json"')
        for g, r in roads.items():
            i = line(g, '"points"')
            k = f'{r["end"]}_region_road'
            if f'"{k}"' not in lines[i]:
                lines[i] = lines[i].replace('"points"', f'"{k}": {json.dumps(dict(road=r["road"], feet=r["feet"]), ensure_ascii=False)}, "points"', 1)
                was = json.loads(lines[i].strip().rstrip(','))['miles']
                lines[i] = from_the_edge(lines[i], c, r['end'], r['feet'])
                by = json.loads(lines[i].strip().rstrip(','))['miles'] - was
                if r['end'] == 'from':  # the places along it are counted from its start
                    places = '\n'.join(re.sub(r'"mile": ([0-9.]+)', lambda m: f'"mile": {round(float(m[1]) + by, 1)}', l) if f'"road": {json.dumps(g, ensure_ascii=False)}, "mile"' in l else l for l in places.split('\n'))
        text = '\n'.join(lines)
        json.loads(text)
        print(n, c['name'], sorted(roads))
    json.loads(places)
    f.write_text(text)
    g2.write_text(places)

main(sys.argv[1], sys.argv[2:])
