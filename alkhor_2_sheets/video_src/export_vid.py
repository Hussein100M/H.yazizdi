import json, math, numpy as np, sys
from cadlib import *
from plan import d as dm, PLAN
OUT = '/tmp/claude-0/s/841840593183/scratchpad/vid/web/geo.json'
def cat_layer(l):
    u = l.upper()
    if u in ('WALL',): return 'wall'
    if u in ('COLUMN',): return 'col'
    if u in ('WINDOW', 'A-DOOR-FRAM', 'T-WINDOW'): return 'open'
    if u in ('FURN', 'FIRNTUR', '3DJORDAN', 'LVTRY', 'E-FURN-GRAY', 'AC-GRAY'): return 'furn'
    return 'misc'
def simp(P, box):
    x0, y0 = box[0], box[3]
    return [[round(p[0]-x0, 3), round(y0-p[1], 3)] for p in P]
res = {}
# furniture plan (metric copy)
box = (7109.2, 3762.6, 7128.0, 3778.0); segs = {}
for h in dm.inside(box):
    if h == '7E2D': continue
    x = dm.H[h]
    for P, c, hh, _ in dm.byh.get(h, []):
        if len(P) < 2: continue
        segs.setdefault(cat_layer(x['layer']), []).append(simp(P, box))
res['plan'] = dict(w=box[2]-box[0], h=box[3]-box[1], g=segs)
dw = Drawing('before.json')
def sheet(name):
    X = json.load(open(name+'.scr.expect.json'))
    pts = []
    for q in X:
        if q['k'] == 'insert':
            for P, _, _, _ in dw.geom([dict(type='INSERT', handle='p', layer='0', name=q['name'], insertionPoint=dict(x=q['x'], y=q['y']), rotation=q['rot'], xScale=q['sx'], yScale=q['sy'])]): pts += list(map(tuple, P))
        elif q['k'] == 'line': pts += [tuple(q['p']), tuple(q['q'])]
        elif q['k'] == 'dim': pts += [(q['a'], q['l']), (q['b'], q['l'])] if q['o'] == 'H' else [(q['l'], q['a']), (q['l'], q['b'])]
    return X, pts
def build(name, box):
    X = json.load(open(name+'.scr.expect.json')); g = {}; items = []
    inside = lambda P: P[:, 0].min() >= box[0] and P[:, 0].max() <= box[2] and P[:, 1].min() >= box[1] and P[:, 1].max() <= box[3]
    for i, q in enumerate(X):
        k = q['k']
        if k == 'copy':
            gray = i+1 < len(X) and X[i+1]['k'] == 'gray'; T, F, s = np.array(q['to']), np.array(q['frm']), q['f']
            for hh in q['handles']:
                x = dw.H.get(hh)
                for P, c, _, _ in dw.byh.get(hh, []):
                    P = (P-F)*s+T
                    if len(P) < 2 or not inside(P): continue
                    cl = 'furn' if gray and cat_layer(x['layer']) not in ('wall','col','open') else cat_layer(x['layer'])
                    if gray and x['layer'] not in ('WALL','COLUMN'): cl = 'furn' if cat_layer(x['layer'])=='furn' or cl=='misc' else cl
                    g.setdefault(cl, []).append(simp(P, box))
        elif k == 'insert':
            Ps = [simp(P, box) for P, _, _, _ in dw.geom([dict(type='INSERT', handle='p', layer='0', name=q['name'], insertionPoint=dict(x=q['x'], y=q['y']), rotation=q['rot'], xScale=q['sx'], yScale=q['sy'])]) if len(P) > 1]
            if Ps and all(inside(np.array([[p[0]+box[0], box[3]-p[1]] for p in P])) for P in Ps):
                xs = [p[0] for P in Ps for p in P]; ys = [p[1] for P in Ps for p in P]
                items.append(dict(t='sym', layer=q['layer'], c=[(min(xs)+max(xs))/2, (min(ys)+max(ys))/2], p=Ps))
        elif k == 'line':
            P = np.array([q['p'], q['q']])
            if inside(P): items.append(dict(t='line', layer=q['layer'], p=[simp(P, box)]))
        elif k == 'circle':
            if box[0] < q['x'] < box[2] and box[1] < q['y'] < box[3]:
                items.append(dict(t='circle', layer=q['layer'], c=[q['x']-box[0], box[3]-q['y']], r=q['r']))
        elif k == 'dim':
            H_ = q['o'] == 'H'; P = np.array([(q['a'], q['l']), (q['b'], q['l'])] if H_ else [(q['l'], q['a']), (q['l'], q['b'])])
            if inside(P): items.append(dict(t='dim', o=q['o'], p=[simp(P, box)], v=round(q['v'], 2), tc=[q['tx']-box[0], box[3]-q['ty']]))
    return dict(w=box[2]-box[0], h=box[3]-box[1], g=g, items=items)
for name in ['el', 'pl', 'te', 'ac']:
    X, pts = sheet(name)
    from sheetkit import OFF
    o = OFF[name]; vb = (7107.6, 3761.2, 7129.4, 3779.2) if name == 'te' else (7109.2, 3762.6, 7128.0, 3778.0)
    box = (vb[0]+o[0], vb[1]+o[1], vb[2]+o[0], vb[3]+o[1])
    res[name] = build(name, box); print(name, [round(v, 2) for v in box], {k: len(v) for k, v in res[name]['g'].items()}, len(res[name]['items']))
print('plan', {k: len(v) for k, v in res['plan']['g'].items()}, res['plan']['w'], res['plan']['h'])
json.dump(res, open(OUT, 'w'))
