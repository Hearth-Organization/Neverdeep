"""Cuts a big floor file down to the part around a point, so Hearth Engine's labyrinth_view can build it (the viewer
builds a floor in one piece, at most about 16 million voxels: a block a few hundred feet across).

python3 crop.py <floor.json> <x> <y> <half size, metres> <out.json>
Keeps everything that reaches into the square (boxes are trimmed to it, winding burrows split), and every view."""
import json, sys

src, cx, cy, R, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
M = 6.0
X0, Y0, X1, Y1 = cx - R, cy - R, cx + R, cy + R


def hits(x0, y0, x1, y1, pad=M):
    return x1 >= X0 - pad and x0 <= X1 + pad and y1 >= Y0 - pad and y0 <= Y1 + pad


def near(p, pad=M):
    return hits(p[0], p[1], p[0], p[1], pad)


d = json.load(open(src))
o = {}
for k, v in d.items():
    if not isinstance(v, list):
        o[k] = v
        continue
    keep = []
    for x in v:
        if k == "halls":
            a, b, r = x["from"], x["to"], x["radius"]
            if hits(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r):
                # trim a long hall to the part that reaches into the square (a bore is the same wherever it's cut)
                t0, t1 = 0.0, 1.0
                for i, (lo, hi) in enumerate(((X0 - M - r, X1 + M + r), (Y0 - M - r, Y1 + M + r))):
                    dd = b[i] - a[i]
                    if abs(dd) < 1e-9:
                        continue
                    u0, u1 = (lo - a[i]) / dd, (hi - a[i]) / dd
                    t0, t1 = max(t0, min(u0, u1)), min(t1, max(u0, u1))
                if t0 < t1:
                    y = dict(x)
                    y["from"] = [a[i] + (b[i] - a[i]) * t0 for i in range(3)]
                    y["to"] = [a[i] + (b[i] - a[i]) * t1 for i in range(3)]
                    keep.append(y)
        elif k == "rooms":
            a, r = x["at"], x["radius"] * (1 + x.get("rough", 0))
            if hits(a[0] - r, a[1] - r, a[0] + r, a[1] + r): keep.append(x)
        elif k == "blocks":
            lo, hi = x["min"], x["max"]
            if hits(lo[0], lo[1], hi[0], hi[1]):
                y = dict(x)
                y["min"] = [max(lo[0], X0 - M * 2), max(lo[1], Y0 - M * 2), lo[2]]
                y["max"] = [min(hi[0], X1 + M * 2), min(hi[1], Y1 + M * 2), hi[2]]
                keep.append(y)
        elif k == "burrows":
            run = []
            for p in x["points"] + [None]:
                if p is not None and near(p, M + x["radius"] * 2):
                    run.append(p)
                else:
                    if len(run) >= 2:
                        y = dict(x); y["points"] = run; keep.append(y)
                    run = []
        elif k in ("pools", "lava", "mist"):
            c = x["center"]; s = x.get("size") or [2 * h for h in x["half"][:2]]
            if hits(c[0] - s[0] / 2, c[1] - s[1] / 2, c[0] + s[0] / 2, c[1] + s[1] / 2): keep.append(x)
        elif k in ("stairs", "bridges", "garlands"):
            a, b = x["from"], x["to"]
            if hits(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])): keep.append(x)
        elif k == "falls":
            if near(x["top"]): keep.append(x)
        elif k in ("ladders", "ropes"):
            if near(x["top"]): keep.append(x)
        elif isinstance(x, dict) and "at" in x:
            if near(x["at"]): keep.append(x)
        elif isinstance(x, list) and len(x) >= 2:
            if near(x): keep.append(x)
        else:
            keep.append(x)
    o[k] = keep
o["views"] = d.get("views", {})
json.dump(o, open(out, "w"))
print(out, {k: len(v) for k, v in o.items() if isinstance(v, list) and v})
