#!/usr/bin/env python3
"""Turns each region's great city into a hill city of its own order (palace, walls, gate, colours), once.

    python3 tools/make_cities.py            every region but Varenhold's (already one)

Run it again after changing CITIES: what it made before is made again (the city's old roads are kept in "roads_before").
"""
import json, math, os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'world', 'regions')
# region: order, radius, crown (feet from foot to top), lean of the top (feet), harbor?, palace's name, stone, roofs, more
CITIES = {
 'valdmere-port-meridia': dict(order='meridia', r=1500, crown=340, lean=[120, 360], harbor=True, palace='the Admiralty', stone=[1.00, 1.00, 1.05], roof=[0.42, 1.75, 1.70]),
 'valdmere-silvermere': dict(order='silver', r=1400, crown=270, lean=[-150, 250], palace='the Silver Court', stone=[0.95, 0.98, 1.06], roof=[1.10, 1.20, 2.60]),
 'aurelan-aerith': dict(order='wind', r=1350, crown=470, lean=[180, 120], palace='the Wind Court', stone=[1.05, 1.02, 0.95], roof=[0.45, 1.70, 1.00]),
 'aurelan-ruhnkar': dict(order='khan', r=1700, crown=180, lean=[0, 160], palace="the Khan's Court", stone=[1.00, 0.90, 0.72], roof=[3.00, 1.60, 0.42]),
 'elunwyr-aelindor': dict(order='moon', r=1400, crown=230, lean=[0, 250], palace=None, stone=[1.00, 0.98, 1.08], roof=[1.60, 1.50, 2.50]),
 'elunwyr-khazrun': dict(order='khaz', r=1400, crown=420, lean=[0, 380], palace='the Throne Under Stone', stone=[0.62, 0.60, 0.62], roof=[1.00, 0.90, 0.90]),
 'elunwyr-sylvarith': dict(order='star', r=1750, crown=250, lean=[-100, 200], palace='the Starwood Palace', stone=[1.00, 1.02, 0.98], roof=[0.42, 1.45, 0.80]),
 'hrimgard-frostgate': dict(order='frost', r=1400, crown=380, lean=[60, 330], palace='the Gate Hold', stone=[0.80, 0.90, 1.08], roof=[0.80, 1.10, 1.60]),
 'hrimgard-skarnheim': dict(order='jarl', r=1500, crown=240, lean=[100, 300], palace="the Jarl's Hall", stone=[0.72, 0.72, 0.76], roof=[1.90, 0.75, 0.48]),
 'kaelthos-corallis': dict(order='coral', r=1500, crown=300, lean=[180, 330], harbor=True, palace='the Coral Keep', stone=[1.08, 0.92, 0.84], roof=[0.42, 2.20, 2.30]),
 'kaelthos-saltreach': dict(order='salt', r=1300, crown=210, lean=[-160, 260], harbor=True, palace='the Salt Throne', stone=[0.80, 0.76, 0.70], roof=[1.20, 1.00, 0.90]),
 'mordessa-cinderhold': dict(order='ember', r=1700, crown=430, lean=[0, 250], palace='the Ember Throne', stone=[0.24, 0.20, 0.22], roof=[1.30, 0.26, 0.20]),
 'mordessa-marrowfen': dict(order='mire', r=1250, crown=210, lean=[-60, 210], palace='the Marrow Court', stone=[0.92, 0.86, 0.70], roof=[0.42, 0.85, 0.62]),
 'mordessa-nyxmoor': dict(order='nyx', r=2000, crown=520, lean=[-250, 200], palace='the Throne of Nyxmoor', stone=[0.30, 0.27, 0.40], roof=[0.60, 0.42, 1.10]),
 'sahrun-qasira': dict(order='sun', r=1850, crown=310, lean=[200, 250], palace='the Sun Palace', stone=[1.10, 0.95, 0.72], roof=[3.40, 2.10, 0.55]),
 'sahrun-sunspire': dict(order='dune', r=1300, crown=230, lean=[0, 160], palace="the Warden's Fort", stone=[1.00, 0.80, 0.56], roof=[1.60, 0.90, 0.50]),
 'sahrun-zahrat': dict(order='crown', r=1050, crown=330, lean=[0, 160], palace='the Crown Palace', stone=[1.00, 0.72, 0.52], roof=[0.45, 2.00, 2.05]),
}
H0, H1 = -132, -48          # the harbours' arc (degrees)
QUAY = 1.10

def written(d):
    """One thing to a line, as the regions are kept."""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    each = lambda v: '[\n' + ',\n'.join('  ' + j(i) for i in v) + '\n ]' if isinstance(v, list) and v and isinstance(v[0], dict) else j(v)
    return '{\n' + ',\n'.join(f' {j(k)}: {each(v)}' for k, v in d.items()) + '\n}\n'

def cut(points, c, r):
    """The parts of a road outside `r` of the city's middle, each ending on that circle."""
    out, now = [], []
    ins = lambda p: math.dist(p, c) < r
    for a, b in zip(points, points[1:]):
        n = 200
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            p, q = [[a[i] + (b[i] - a[i]) * t for i in (0, 1)] for t in (t0, t1)]
            if k == 0 and not ins(p) and not now: now = [p]
            if not ins(p) and ins(q): now.append(q); out.append(now); now = []
            elif ins(p) and not ins(q): now = [p, q][:1]
        if not ins(b) and (not now or now[-1] != b): now.append(b)
    if len(now) > 1: out.append(now)
    return [[[round(v, 1) for v in p] for p in l] for l in out if len(l) > 1]

for region, m in CITIES.items():
    path = os.path.join(HERE, region + '.json')
    d = json.load(open(path))
    t = next(t for t in d['towns'] if t['kind'] != 'village')
    if 'roads_before' not in d: d['roads_before'] = d['roads']; d['views_before'] = [v['name'] for v in d['views']]
    if 'castles_before' not in d: d['castles_before'] = d.get('castles', [])
    x, y = t['at']; r = m['r']
    old = [w for w in d['roads_before']]
    t.update(radius=r, rings=5, walls=True, crown=m['crown'], lean=m['lean'], order=m['order'])
    t['markets'] = [dict(at=[x, round(y - 0.958 * r)], size=[212, 100])]
    t.pop('foot', None); t.pop('harbor', None)
    d['tints'] = dict(PaleStone=m['stone'], Slate=m['roof'])
    # the palace on top; what else was a castle stays, but for one of the same name
    top = [round(x + m['lean'][0]), round(y + m['lean'][1])]
    d['castles'] = [c for c in d['castles_before'] if c['name'] != m['palace']]
    if m['palace']: d['castles'].insert(0, dict(name=m['palace'], at=top, size=round(0.00082 * r, 2), facing=0, order=m['order'], seed=t.get('seed', 1) + 3))
    if region == 'elunwyr-aelindor':
        for c in d['castles']: c.update(order='moon', size=1.35, facing=0)
    # roads: broken at the walls' inside; the most southern one comes straight in at the south gate
    roads, ends = [], []
    for w in old:
        parts = cut(w['points'], [x, y], 0.85 * r)
        near = min(math.dist(p, [x, y]) for p in w['points']) < 1.2 * r
        for k, p in enumerate(parts):
            q = dict(w, points=p, name=w['name'] + (' (beyond)' if k else ''))
            for end in (0, -1):
                if abs(math.dist(p[end], [x, y]) - 0.85 * r) < 30: ends.append((q, end, math.atan2(p[end][1] - y, p[end][0] - x)))
            roads.append(q)
    sea = m.get('harbor')
    if sea:
        roads.append(dict(name='the Sea Gate', points=[[x, round(y - 0.85 * r)], [x, round(y - 1.0 * r)], [x, round(y - 1.085 * r)]], width=24, kind='paved'))
        # (nothing else comes in through the harbour)
        for q, end, a in ends:
            if H0 - 12 < math.degrees(a) < H1 + 12:
                side = -1 if q['points'][-1 if end == 0 else 0][0] < x else 1
                a2 = math.radians(H0 - 16 if side < 0 else H1 + 16)
                q['points'] = [p for p in q['points'] if math.dist(p, [x, y]) > 1.25 * r]
                new = [[round(x + math.cos(a2) * k * r), round(y + math.sin(a2) * k * r)] for k in (0.85, 1.2)]
                q['points'] = (new + q['points']) if end == 0 else (q['points'] + new[::-1])
        lv = d['coast']['level']
        t['foot'] = lv + 15; t['harbor'] = [H0, H1]
        # the coast's outline drawn along the quay
        o = d['coast'].setdefault('outline_before', d['coast']['outline'])
        ang = lambda p: math.degrees(math.atan2(p[1] - y, p[0] - x))
        gone = [i for i, p in enumerate(o) if H0 - 14 < ang(p) < H1 + 14 and math.dist(p, [x, y]) < 2.6 * r]
        arc = [[round(x + math.cos(math.radians(a)) * QUAY * r), round(y + math.sin(math.radians(a)) * QUAY * r)] for a in range(H0 - 3, H1 + 4, 3)]
        i0, i1 = min(gone), max(gone)
        if math.dist(o[i0 - 1], arc[0]) > math.dist(o[i0 - 1], arc[-1]): arc.reverse()
        d['coast']['outline'] = o[:i0] + arc + o[i1 + 1:]
        d['things'] = [h for h in d.get('things', []) if not (h['kind'] in ('pier', 'boat', 'wreck') and math.dist(h['at'], [x, y]) < 2.4 * r)]
    else:
        # the road leaving nearest to south
        if ends:
            q, end, a = min(ends, key=lambda e: abs(math.remainder(e[2] + math.pi / 2, math.tau)))
            pts = [p for p in q['points'] if math.dist(p, [x, y]) > 1.5 * r]
            new = [[x, round(y - 0.85 * r)], [x, round(y - 1.0 * r)], [x, round(y - 1.32 * r)]]
            q['points'] = (new + pts) if end == 0 else (pts + new[::-1])
            q['kind'] = 'paved'; q['width'] = max(q['width'], 24)
    for q, end, a in ends: q['kind'] = 'paved'
    d['roads'] = roads
    # where to look from
    lx, ly, cr = m['lean'][0], m['lean'][1], m['crown']
    keep = [v for v in d['views'] if v['name'] not in ('city', 'town', 'palace', 'street', 'gate', 'harbor', 'quay', 'walls', 'square', 'court', 'throne', 'hold', 'hall') and not v['name'].startswith('new-')]
    new = [dict(name='new-vista', eye=[x - 0.75 * r, y - 3.0 * r, 90], look=[x + lx * 0.6, y, cr * 0.75], fov=36),
           dict(name='new-gate', eye=[x - 70, y - 1.33 * r, 9], look=[x + 10, y - 0.9 * r, 60], fov=62),
           dict(name='new-market', eye=[x - 6, y - 0.958 * r - 44, 6.4], look=[x + 10, y - 0.958 * r + 40, 14], fov=62),
           dict(name='new-street', ring=[3, -100], eye=[0, 0, 7], look=[1, 0, 12], fov=68),
           dict(name='new-palace', eye=[x + lx - 0.13 * r, y + ly - 0.30 * r, 10], look=[x + lx + 10, y + ly, 95], fov=66)]
    if sea:
        new[0] = dict(name='new-vista', eye=[x + 0.95 * r, y - 3.3 * r, 85], look=[x + lx * 0.6, y - 0.2 * r, cr * 0.55], fov=40)
        new[1] = dict(name='new-quay', eye=[x - 0.55 * r, y - 0.925 * r, 7], look=[x + 0.2 * r, y - 1.08 * r, 34], fov=64)
        new.append(dict(name='new-basin', eye=[x - 0.7 * r, y - 1.52 * r, 30], look=[x + 0.25 * r, y - 0.55 * r, 100], fov=58))
    d['views'] = keep + new
    open(path, 'w').write(written(d))
    print(region, t['name'], 'roads', len(roads), 'castles', [c['name'] for c in d['castles']])
