from te_geo import *; from sheetkit import *; import review
from dims import DimPlan, text_ratio, spread, axes as axes_of
soft = [LineString(Q) for h in DOORH+L('STAIR') for Q, _, _, _ in d.byh[h]]
P = DimPlan(w, soft, char=text_ratio(D0, 'TNF-10'))
P.add_openings(OPS)
X, Y = axes_of(COLS)
# ---------- outside chains: side -> (breaks, opening ends on that side, first line position, direction)
BRK = {S: [7111.96, 7120.26, 7123.66, 7126.46, 7126.86], N: [7111.96, 7112.56, 7112.96, 7116.96, 7120.06, 7126.86],
       W: [3765.904, 3771.754, 3776.304, 3776.804], E: [3765.904, 3766.604, 3767.304, 3776.804]}
FACE = {S: (3765.85, 3766.85), N: (3774.85, 3776.85), W: (7111.9, 7112.8), E: (7126.6, 7126.9)}
def side_ops(sd):
    o = 'H' if sd in (S, N) else 'V'; lo, hi = FACE[sd]
    return [q for q in OPS if q['o'] == o and lo <= q['f1'] <= hi and (sd != N or q['handle'] not in ())]
LINE0 = {S: 3763.1, N: 3777.4, W: 7109.66, E: 7127.46}; STEP = {S: -.75, N: .75, W: -.75, E: .75}
OUT = {}
for sd in (S, N, W, E):
    o = 'H' if sd in (S, N) else 'V'; b = BRK[sd]; ops = [v for q in side_ops(sd) for v in (q['a'], q['b'])]
    ax = X if o == 'H' else Y
    lev = [sorted(set(b+ops)), b, sorted(set(ax)), [b[0], b[-1]]]
    for i, pts in enumerate(lev):
        l = LINE0[sd]+STEP[sd]*i; P.outside(o, pts, l, h=.14, grp='out%s%d' % (sd, i), small=.10); OUT[(sd, i)] = l
# ---------- rooms
ROOMDIM = ['living', 'dining', 'kitchen', 'wc', 'bath', 'bed', 'store', 'corr', 'garage']
for k in ROOMDIM: P.room(R[k], k)
inside_boxes = [R[k] for k in R]
def inside(x, y): return any(b[0]-.02 <= x <= b[2]+.02 and b[1]-.02 <= y <= b[3]+.02 for b in inside_boxes)
MISS = P.details(inside)
# ---------- tags
WT = {}; DT = {}
def wkind(q):
    bath = any(R[k][0]-.3 <= (q['a']+q['b'])/2 <= R[k][2]+.3 and R[k][1]-.3 <= q['f1'] <= R[k][3]+.3 for k in ('wc', 'bath')) if q['o'] == 'H' else False
    return (round(q['w'], 2), 'bath' if bath else 'room')
wk = sorted({wkind(q) for q in OPS if q['kind'] == 'W'}, key=lambda t: (-t[0], t[1]))
WNAME = {k: 'W%d' % (i+1) for i, k in enumerate(wk)}
dk = sorted({round(q['w'], 2) for q in OPS if q['kind'] == 'D'}, reverse=True)
DNAME = {k: 'D%d' % (i+1) for i, k in enumerate(dk)}
TAGS = []
for q in OPS:
    m = (q['a']+q['b'])/2; out = 1
    if q['kind'] == 'W':
        n = WNAME[wkind(q)]
        side = 1 if (q['o'] == 'H' and q['f2'] > 3774.8) or (q['o'] == 'V' and q['f1'] > 7126) else -1
        c = (m, (q['f2'] if side > 0 else q['f1'])+side*.42) if q['o'] == 'H' else ((q['f2'] if side > 0 else q['f1'])+side*.42, m)
    else:
        n = DNAME[round(q['w'], 2)]
        c = (m, q['f1']-.42) if q['o'] == 'H' else (q['f1']-.42, m)
        if q['handle'] in ('9325',): c = (m, q['f2']+.42)
        if q['handle'] in ('92C9',): c = (m, q['f1']-.75)
        if q['handle'] in ('9308', '930F'): c = (q['f2']+.42, m)
        if q['handle'] in ('9300',): c = (m+.55, q['f1']-.35)
    x, y, k = P.label(c[0], c[1], .42, .42, .5, .05); TAGS.append((n, x, y, q))
# ---------- room names
NAMES = []
for k in R:
    b = R[k]; cx, cy = Walls.center(b); t = AR[k]; wd = len(t)*.2*.55
    x, y, kk = P.label(cx, cy, wd, .22, 1.0, .05); NAMES.append((t, x, y))
if __name__ == '__main__':
    print('axes', [round(v, 2) for v in X], [round(v, 2) for v in Y])
    print('missing detail chains', [(q['handle'], q['o'], round(q['a'], 2), round(q['b'], 2)) for q in MISS])
    print('report', P.report())
    print('chains', review.chains(P.dims, w))
    print('axes cover', review.axes_cover(COLS, X, Y))
    print(WNAME, DNAME)

P.outside('H', [7112.16, 7112.56, 7114.36, 7115.06, 7116.86, 7117.56, 7119.36, 7120.06], 3766.55, h=.10, grp='detail living S', small=.07)
TEKEEP = [h for h in KEEP if D0.H[h]['layer'] in ('WALL', 'COLUMN', 'WINDOW', 'STAIR', 'BALCONY', 'PUB_WINDW')]
LET = [c for c in 'ABCDEFGHJKLMNPQRSTUVWXYZ']
def make():
    s = Scr('te'); o = OFF['te']
    for n, c in (('T-DIM', 7), ('T-DIM-DETAIL', 8), ('T-TAG', 7), ('T-ROOM', 3), ('T-TABLE', 7), ('T-WINDOW', 5), ('S-Grid', 1), ('S-GRID-IDEN', 1), ('AXES', 3)): s.layer(n, c)
    s.zoom(slot('te')); put_frame(s, 'te')
    put_plan(s, 'te', TEKEEP)
    sty = {.14: ('KH-T14', 'TNF-14', 'T-DIM'), .10: ('KH-T10', 'TNF-10', 'T-DIM-DETAIL'), .07: ('KH-T07', 'TNF-07', 'T-DIM-DETAIL')}
    cur = None
    for dd in sorted(P.dims, key=lambda q: (q['grp'].startswith('detail'), -q['h'])):
        h = round(dd['h'], 2); lay = 'T-DIM' if not dd['grp'].startswith('detail') else 'T-DIM-DETAIL'
        key = (h, lay)
        if key != cur:
            n, base, _ = sty[h]; s.dimstyle(n+('D' if lay != 'T-DIM' else ''), base, h, layer=lay); cur = key
        s.dim(dd, o[0], o[1])
    # axes
    yb, yt = OUT[(S, 3)]-.95, OUT[(N, 3)]+.95; xl, xr = OUT[(W, 3)]-.95, OUT[(E, 3)]+.95
    for i, (v, _, u) in enumerate(spread([(i, v) for i, v in enumerate(X)])):
        pass
    sx = spread([(LET[i], v) for i, v in enumerate(X)]); sy = spread([(str(i+1), v) for i, v in enumerate(sorted(Y, reverse=True))])
    for name, v, u in sx:
        pts = [(u, yb+.4), (u, yb+.55), (v, yb+.85), (v, yt-.85), (u, yt-.55), (u, yt-.4)]
        s.line('S-Grid', [(x+o[0], y+o[1]) for x, y in pts], ltype='DASHDOT2', lts=.012)
        for yy in (yb, yt): s.circle('S-GRID-IDEN', u+o[0], yy+o[1], .4); s.text('AXES', u+o[0], yy+o[1], .3, name)
    for name, v, u in sy:
        pts = [(xl+.4, u), (xl+.55, u), (xl+.85, v), (xr-.85, v), (xr-.55, u), (xr-.4, u)]
        s.line('S-Grid', [(x+o[0], y+o[1]) for x, y in pts], ltype='DASHDOT2', lts=.012)
        for xx in (xl, xr): s.circle('S-GRID-IDEN', xx+o[0], u+o[1], .4); s.text('AXES', xx+o[0], u+o[1], .3, name)
    for n, x, y, q in TAGS: s.tag('T-TAG', x+o[0], y+o[1], .2, n, .14)
    for t, x, y in NAMES: s.text('T-ROOM', x+o[0], y+o[1], .2, t)
    # schedules
    cnt = lambda n: sum(1 for t in TAGS if t[0] == n)
    WROWS = {'W1': ('1.80', '1.50', '1.00', 'صالة وغرفة طعام'), 'W2': ('1.20', '1.50', '1.00', 'مطبخ وغرفة نوم'),
             'W3': ('0.90', '1.00', '1.60', 'حمامات'), 'W4': ('0.90', '1.50', '1.00', 'صالة وطعام ومخزن ودرج')}
    DROWS = {'D1': ('1.50', '2.40', 'المدخل الرئيسي'), 'D2': ('0.90', '2.20', 'باب خارجي وغرفة نوم'),
             'D3': ('0.80', '2.20', 'المطبخ'), 'D4': ('0.70', '2.20', 'حمام ومخزن وباب خدمة')}
    assert set(WROWS) == set(WNAME.values()) and set(DROWS) == set(DNAME.values())
    tx, ty = 7125.0, 3693.0; wd = [6.2, 1.3, 1.3, 1.3, 1.3, 1.4]
    s.text('T-TABLE', tx+sum(wd)/2, ty+.45, .3, 'جدول النوافذ')
    rows = [(v[3], str(cnt(k)), v[2], v[1], v[0], k) for k, v in sorted(WROWS.items())]
    yb2 = s.table('T-TABLE', tx, ty, wd, ['الموقع', 'العدد', 'الجلسة', 'الارتفاع', 'العرض', 'النافذة'], rows, rh=.6, th=.2)
    ty = yb2-1.2; s.text('T-TABLE', tx+sum(wd)/2, ty+.45, .3, 'جدول الأبواب')
    rows = [(v[2], str(cnt(k)), '-', v[1], v[0], k) for k, v in sorted(DROWS.items())]
    yb3 = s.table('T-TABLE', tx, ty, wd, ['الموقع', 'العدد', '-', 'الارتفاع', 'العرض', 'الباب'], rows, rh=.6, th=.2)
    notes = ['ملاحظات', 'جميع الأبعاد بالمتر', 'سماكة الجدران 20 سم ما لم يذكر غير ذلك', 'أبعاد الغرف صافية من وجه الجدار إلى وجه الجدار',
             'مقاسات النوافذ والأبواب حسب المخطط المعماري', 'ارتفاعات وجلسات النوافذ مقترحة وتعتمد قبل التنفيذ', 'جلسة نافذة الدرج تحدد حسب منسوب البسطة']
    for i, t in enumerate(notes): s.text('T-TABLE', tx+sum(wd)-3.6, yb3-1.0-i*.5, .22 if i else .26, t)
    s.save('te.scr', zoom=slot('te'))
    return s
if __name__ == '__main__':
    print('report', P.report()); make()
    review.preview(D0, 'te.scr.expect.json', slot('te'), 'inv/te_prev.png', 34)
    o = OFF['te']; review.preview(D0, 'te.scr.expect.json', (7105+o[0], 3759+o[1], 7132+o[0], 3781+o[1]), 'inv/te_plan.png', 34)
    print(review.in_area('te.scr.expect.json', area('te')))
