from rooms import *; from sheetkit import *; import review
WC_SRC = [h for h in L('LVTRY') if (lambda p: p and p[0] > 7120.2 and p[2] < 7121.0 and p[1] > 7774.4-4000+.0 and p[3] < 3775.2 and p[1] > 3774.4)(d.pos(d.H[h]))]
WC_T = (2.05, 1.295)                                      # proposed WC in the small bath = copy of the service-bath WC
BASIN = Symbol(D0, '50FE', W, 1.0, 'P-FIXTURE')
FD = Symbol(D0, '53C5', None, 1.0, 'P-FLOORDRAIN')
basin_b = BASIN.at(7123.4, 3776.604, N)
# fixtures (virtual coords): kind, box
FIX = [('wc', (7120.26, 3774.459, 7120.966, 3775.149)), ('basin', (7120.36, 3775.994, 7120.82, 3776.604)),
       ('wc', (7120.26+WC_T[0], 3774.459+WC_T[1], 7120.966+WC_T[0], 3775.149+WC_T[1])), ('counter', (7117.16, 3773.504, 7120.06, 3776.1))]
bb = D0.geom([dict(type='INSERT', handle='x', layer='0', name=basin_b['name'], insertionPoint=dict(x=basin_b['x'], y=basin_b['y']), rotation=basin_b['rot'], xScale=basin_b['sx'], yScale=basin_b['sy'])])
import numpy as np
A = np.vstack([q[0] for q in bb]); FIX.append(('basin', (*A.min(0), *A.max(0))))
FDS = [(7120.52, 3775.55), (7123.66, 3775.5)]
MH = [(7121.1, 3777.12), (7123.1, 3777.12), (7118.66, 3776.75)]
DR = [  # drain polylines
    [(7120.55, 3774.8), (7121.25, 3774.8), (7121.25, 3776.97), MH[0]],          # service WC -> chamber
    [FDS[0], (7120.95, 3775.55), (7120.95, 3776.97), MH[0]],                      # service floor drain -> chamber
    [(7120.59, 3776.15), (7120.59, 3775.66)],                                     # service basin -> floor drain
    [(7122.6, 3776.1), (7122.6, 3777.12), MH[1]],                                 # bath WC -> chamber
    [FDS[1], (7123.66, 3777.12), MH[1]],                                          # bath floor drain -> chamber
    [((FIX[-1][1][0]+FIX[-1][1][2])/2, 3776.1), ((FIX[-1][1][0]+FIX[-1][1][2])/2, 3775.5), (7123.55, 3775.5)],   # bath basin -> floor drain
    [(7118.66, 3775.7), MH[2]]]                                                   # kitchen sink -> chamber
bx = (FIX[-1][1][0]+FIX[-1][1][2])/2
WA = [  # water polylines
    [(7119.75, 3776.9), (7119.75, 3776.04), (7118.9, 3776.04)],                  # kitchen sink
    [(7119.75, 3776.9), (7122.37, 3776.9), (7122.37, 3776.54), (7122.37, 3775.68)],   # main + bath WC
    [(7120.32, 3776.9), (7120.32, 3774.40)],                                      # service WC (right hand of the user = south)
    [(7120.32, 3776.45), (7120.59, 3776.45)],                                     # service basin
    [(7122.37, 3776.54), (bx-.2, 3776.54)]]                                       # bath basin
WCS = [('service WC', (7120.61, 3774.80), 0, (7120.32, 3774.40)), ('bath WC', (7120.61+WC_T[0], 3774.80+WC_T[1]), 0, (7122.37, 3775.68))]
BATHS = {'wc': (R['wc'], False), 'bath': (R['bath'], False)}
AREAS = {'A': (7116.95, 3771.45, 7122.27, 3777.4), 'B': (7122.27, 3774.4, 7124.0, 3777.4)}
LABEL = dict(living=(7116.1, 3768.8), entry=(7121.9, 3769.0), dining=(7114.9, 3773.25), kitchen=(7118.6, 3772.6), wc=(7121.4, 3773.1),
             bath=(7122.95, 3775.3), bed=(7125.3, 3775.0), store=(7125.3, 3772.5), corr=(7123.06, 3772.6), stair=(7125.5, 3770.7), garage=(7125.16, 3766.5))
DET = (7081.46, 3628.41, 7095.15, 3638.22)                # detail sheet slot (left row, first place)
DOFF = {'A': (7082.2-AREAS['A'][0], 3630.6-AREAS['A'][1]), 'B': (7087.75-AREAS['B'][0], 3633.35-AREAS['B'][1])}

def draw_net(s, o, box=None):
    """Pipes, drains, chambers - from the same lists for the main sheet and the details."""
    inb = lambda p: box is None or (box[0]-.3 <= p[0] <= box[2]+.3 and box[1]-.3 <= p[1] <= box[3]+.3)
    sh = lambda P: [(x+o[0], y+o[1]) for x, y in P]
    for P in DR:
        if all(inb(p) for p in P): s.line('P-DRAIN', sh(P), ltype='CENTER2', lts=.015, lw=30)
    for P in WA:
        if all(inb(p) for p in P): s.line('P-WATER', sh(P), ltype='ACAD_ISO06W100', lts=.01, lw=30)
    for p in FDS:
        if inb(p): s.insert(FD.at(*p), dx=o[0], dy=o[1])
    for p in MH:
        if inb(p): s.circle('P-MANHOLE', p[0]+o[0], p[1]+o[1], .136)
    if inb((7123.4, 3776.3)): s.insert(basin_b, dx=o[0], dy=o[1])

def make():
    s = Scr('pl')
    for n, c in (('P-DRAIN', 240), ('P-WATER', 146), ('P-FLOORDRAIN', 7), ('P-MANHOLE', 1), ('P-AREA', 251), ('P-TEXT', 7), ('P-FIXTURE', 30), ('P-DIM', 7)): s.layer(n, c)
    s.zoom(slot('pl')); put_frame(s, 'pl')
    o = put_plan(s, 'pl', KEEP+SAN)
    s.copy(WC_SRC, PC, (VC[0]+o[0]+WC_T[0], VC[1]+o[1]+WC_T[1]), F)     # proposed WC, small bath
    copy_box(s, (7269.9, 3736.8, 7280.4, 3745.3), extra=['532C', '532E', '5330', '5337'])                    # legend
    draw_net(s, o)
    for k, (x, y) in LABEL.items(): s.text('P-TEXT', x+o[0], y+o[1], .2, AR[k])
    for k, b in AREAS.items(): s.rect('P-AREA', (b[0]+o[0], b[1]+o[1], b[2]+o[0], b[3]+o[1]), ltype='HIDDEN', lts=.3)
    s.save('pl.scr', zoom=slot('pl'))
    # ---------------- detail sheet
    t = Scr('pd'); 
    for n, c in (('P-DRAIN', 240), ('P-WATER', 146), ('P-FLOORDRAIN', 7), ('P-MANHOLE', 1), ('P-AREA', 251), ('P-TEXT', 7), ('P-FIXTURE', 30), ('P-DIM', 7), ('P-DETAIL-WALL', 7)): t.layer(n, c)
    t.zoom(DET)
    put_frame(t, 'de', num=NUM['de'], typ='صرف صحي', ref=(7217.79, 3633.13, 7231.48, 3642.94), strip=1.46, pad=.1)
    copy_box(t, (7225.85, 3635.5, 7230.65, 3638.8))                     # legend of the reference detail
    t.dimstyle('KH-P-DIM', 'P-DIM', .06, layer='P-DIM')
    for k, b in AREAS.items():
        o = DOFF[k]; full = [h for h in d.inside(b) if h in set(KEEP+SAN)]
        t.copy(full, PC, (VC[0]+o[0], VC[1]+o[1]), F)
        if k == 'B': t.copy(WC_SRC, PC, (VC[0]+o[0]+WC_T[0], VC[1]+o[1]+WC_T[1]), F)
        part = [h for h in d.inside(b, partly=True) if h not in set(full) and d.H[h]['layer'] == 'WALL']
        for h in part:
            for p, q, c in d.clip(h, b): t.line('P-DETAIL-WALL', [(p[0]+o[0], p[1]+o[1]), (q[0]+o[0], q[1]+o[1])])
        draw_net(t, o, b)
        t.rect('P-AREA', (b[0]+o[0], b[1]+o[1], b[2]+o[0], b[3]+o[1]), ltype='HIDDEN', lts=.3)
        ttl = 'مطبخ وحمام خدمة - الدور الأرضي' if k == 'A' else 'حمام - الدور الأرضي'
        t.text('P-TEXT', (b[0]+b[2])/2+o[0], b[1]+o[1]-.3, .14, ttl)
        for dd in DIMS[k]: t.dim(dd, o[0], o[1])
    t.save('pd.scr', zoom=DET)
    return s, t

def hdim(a, b, l, h=.06):
    a, b = min(a, b), max(a, b); return dict(o='H', a=a, b=b, l=l, tx=(a+b)/2, ty=l+.06, h=h)
def vdim(a, b, l, h=.06):
    a, b = min(a, b), max(a, b); return dict(o='V', a=a, b=b, l=l, tx=l-.06, ty=(a+b)/2, h=h)
DIMS = {'A': [hdim(7120.26, FDS[0][0], 3775.85), vdim(3775.149, FDS[0][1], 7120.05),          # service floor drain from two walls
              hdim(7120.26, 7120.32, 3774.25), vdim(3774.40, 3774.459, 7120.12),            # service WC supply
              vdim(MH[0][1], 3776.804, 7121.55), hdim(7120.26, MH[0][0], 3777.45),          # chamber
              hdim(7118.66, 7120.06, 3775.25), vdim(MH[2][1], 3776.3, 7118.25)],            # sink axis, kitchen chamber
        'B': [hdim(FDS[1][0], 7123.81, 3775.25), vdim(3774.65, FDS[1][1], 7123.95),
              vdim(3774.65, 3775.68, 7122.15), hdim(7122.31, MH[1][0], 3777.33)]}

if __name__ == '__main__':
    print('WC parts', len(WC_SRC))
    s, t = make()
    print(review.drains(BATHS, FDS, FIX, doors))
    print(review.wc_supply(WCS))
    review.preview(D0, 'pl.scr.expect.json', slot('pl'), 'inv/pl_prev.png', 30)
    review.preview(D0, 'pd.scr.expect.json', DET, 'inv/pd_prev.png', 26)
    print(review.in_area('pl.scr.expect.json', area('pl')), review.in_area('pd.scr.expect.json', (DET[0], DET[1]+1.46, DET[2], DET[3])))
