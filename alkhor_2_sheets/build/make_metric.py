import json, copy, sys
from common import *
db = json.load(open('before.json'))
FR = '7E2D'
from cadlib import Drawing
d = Drawing('before.json'); b = d.sheets()[0]
H = set(d.inside(b)) - {FR}
def tp(p, neg=False):
    x = -p['x'] if neg else p['x']; q = M((x, p['y']))
    p['x'] = -q[0] if neg else q[0]; p['y'] = q[1]
n = 0
for e in db['entities']:
    if e['handle'] not in H: continue
    t = e['type']; neg = (e.get('extrusionDirection') or {}).get('z', 1) < 0; n += 1
    if t == 'LINE': tp(e['startPoint']); tp(e['endPoint'])
    elif t in ('ARC', 'CIRCLE'): tp(e['center'], neg); e['radius'] *= F
    elif t in ('LWPOLYLINE', 'POLYLINE2D'):
        for v in e['vertices']:
            tp(v, neg)
            for k in ('startWidth', 'endWidth'):
                if v.get(k): v[k] *= F
        if e.get('constantWidth'): e['constantWidth'] *= F
    elif t == 'INSERT':
        tp(e['insertionPoint'], neg)
        for k in ('xScale', 'yScale', 'zScale'):
            if k in e: e[k] *= F
    else: print('untouched', t, e['handle'])
json.dump(db, open('m.json', 'w')); print('transformed', n)
