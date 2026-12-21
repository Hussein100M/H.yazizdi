import json, review
import build_el as el, build_pl as pl, build_te as te, build_ac as ac
from sheetkit import *
n = 0; errs = []
def chk(name, items, res):
    global n; n += items; errs.extend(name+': '+r for r in res); print('%-30s %4d checked, %d problems' % (name, items, len(res)))
chk('el symbols on walls/doors/cols', len(el.P), review.symbols(el.w, el.P, el.doors+[dict(o, kind='W') for o in el.wins]))
chk('el fans centred', len(el.fans), review.centred(el.fans))
acs = [q for q in el.P if q['name'] == 'wd']; acsw = [q for q in el.P if q['name'] == 'kon']
chk('el AC socket+switch per unit', len(ac.UNITS), [] if len(acs) == len(ac.UNITS) == len(acsw) else ['%d sockets %d switches %d units' % (len(acs), len(acsw), len(ac.UNITS))])
ex = [q for q in el.P if q['name'] == 'lflgk']; chk('el exhaust kitchen/baths', 3, [] if len(ex) == 3 else ['exhaust count %d' % len(ex)])
db = [q for q in el.P if q['name'] == 'reee']; chk('el distribution board', 1, [] if len(db) == 1 else ['boards %d' % len(db)])
chk('pl floor drains', len(pl.FDS)+len(pl.BATHS), review.drains(pl.BATHS, pl.FDS, pl.FIX, pl.doors))
chk('pl WC supply on the right', len(pl.WCS), review.wc_supply(pl.WCS))
ends = [P[-1] for P in pl.DR]; good = pl.MH+pl.FDS
chk('pl drains end at chamber/drain', len(pl.DR), [str(e) for e in ends if min(math.dist(e, g) for g in good) > .15])
chk('te dimension texts', len(te.P.dims), te.P.report())
chk('te chains', len(te.P.dims), review.chains(te.P.dims, te.w))
chk('te axes cover columns', len(te.COLS), review.axes_cover(te.COLS, te.X, te.Y))
e, notes = review.ac(D0, ac.w, ac.UNITS, ac.doors, [dict(q, kind='W') for q in ac.wins], ac.NEED)
chk('ac units', len(ac.UNITS)*2, e)
for f, a in (('el', area('el')), ('pl', area('pl')), ('te', area('te')), ('ac', area('ac')), ('pd', (pl.DET[0], pl.DET[1]+1.46, pl.DET[2], pl.DET[3]))):
    X = json.load(open(f+'.scr.expect.json')); chk(f+' inside its frame', len(X), review.in_area(f+'.scr.expect.json', a))
print('TOTAL', n, 'checked,', len(errs), 'problems'); [print(' -', q) for q in errs]
