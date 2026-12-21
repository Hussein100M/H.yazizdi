"""Metric model of the villa plan (virtual position = electrical sheet)."""
from cadlib import *; from common import *
from shapely.geometry import LineString
d = Drawing('m.json')
PLAN = (VC[0]-9.6, VC[1]-8.2, VC[0]+9.6, VC[1]+8.2)
ALL = [h for h in d.inside(PLAN) if h != '7E2D']
def L(*names): return [h for h in ALL if d.H[h]['layer'] in names]
COLS = []
for h in L('COLUMN'):
    x = d.H[h]; p = x['insertionPoint']; sx, sy = abs(x['xScale'])/2, abs(x['yScale'])/2
    COLS.append((p['x']-sx, p['y']-sy, p['x']+sx, p['y']+sy))
w = Walls(d, PLAN, wall_layers=['WALL'])
for c in COLS:
    e = [(c[0], c[1], c[2], c[1]), (c[2], c[1], c[2], c[3]), (c[2], c[3], c[0], c[3]), (c[0], c[3], c[0], c[1])]
    w.colseg += e
w.cols = COLS; w.solid = [LineString([s[:2], s[2:]]) for s in w.seg+w.colseg]
DOORH = [h for h in L('WINDOW') if d.H[h]['type'] == 'INSERT' and d.H[h]['name'] in ('_DBLK', 'M_A2ZXL', '_A8TLZ')]
WINH = [h for h in L('WINDOW') if d.H[h]['type'] == 'INSERT' and d.H[h]['name'] in ('_WBLK', '_B1FJZ')]
doors, unread = w.openings(DOORH)
doors.append(dict(handle='9325', o='H', a=7121.46, b=7122.16, f1=3776.6, f2=3776.8, w=0.7))
wins, wunread = w.openings(WINH, wmin=.4)
CLOSE = doors+wins
wins += [dict(handle='92A6', o='H', a=7115.16, b=7116.96, f1=3774.904, f2=3775.104, w=1.8),
         dict(handle='9329', o='H', a=7120.56, b=7121.46, f1=3776.6, f2=3776.8, w=0.9)]
CLOSE = doors+wins
