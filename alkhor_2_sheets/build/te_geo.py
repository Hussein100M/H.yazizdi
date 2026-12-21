from rooms import *; import dims
from shapely.geometry import LineString, box as sbox
WALLSEG = w.seg
def touches(c): return any(LineString([s[:2], s[2:]]).distance(sbox(*c)) < .02 for s in WALLSEG)
POSTS = [c for c in COLS if not touches(c)]
BODY = [c for c in COLS if touches(c)]
OPS = [dict(o, kind='D') for o in doors]+[dict(o, kind='W') for o in wins]
def closing():
    return [s for q in OPS for f in (q['f1'], q['f2']) for s in [(q['a'], f, q['b'], f) if q['o'] == 'H' else (f, q['a'], f, q['b'])]]
def silhouette(side, lo, hi, step=.01):
    """outer face seen from one side: list of (coord along, face) samples; walls + attached columns + closed openings."""
    segs = WALLSEG+[e for c in BODY for e in [(c[0], c[1], c[2], c[1]), (c[2], c[1], c[2], c[3]), (c[2], c[3], c[0], c[3]), (c[0], c[3], c[0], c[1])]]+closing()
    out = []; n = int((hi-lo)/step)
    for i in range(n+1):
        t = lo+i*step; best = None
        for x1, y1, x2, y2 in segs:
            if side in (S, N):
                if abs(y1-y2) > 1e-6 or not min(x1, x2)-1e-6 <= t <= max(x1, x2)+1e-6: continue
                v = y1
                if best is None or (v < best if side == S else v > best): best = v
            else:
                if abs(x1-x2) > 1e-6 or not min(y1, y2)-1e-6 <= t <= max(y1, y2)+1e-6: continue
                v = x1
                if best is None or (v < best if side == W else v > best): best = v
        out.append((t, best))
    return out
