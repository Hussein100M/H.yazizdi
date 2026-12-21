from rooms import *; from sheetkit import *; import review
S_ = lambda h, rd, sc=1.0, lay='0': Symbol(D0, h, rd, sc, lay)
DB = S_('4E4C', N, lay='E-DB'); SO = S_('5FF5', N, lay='E-SOCKETS'); ACS = S_('4E79', N, lay='E-AC')
EX = S_('4EB1', N, lay='E-SOCKETS'); SW = S_('4E62', W, lay='E-SWITCHES'); ACSW = S_('4E6E', E, lay='E-AC')
TW = S_('4E46', W, lay='E-SWITCHES'); TV = S_('4E4D', N, lay='E-DATA'); NET = S_('4E97', W, lay='E-DATA')
WL = S_('4E49', E, lay='E-LIGHTS'); STL = S_('4E3E', N, lay='E-LIGHTS')
FAN = S_('4DA1', None, lay='E-FANS'); LT = S_('4D87', None, lay='E-LIGHTS')
P = []                                     # placed wall symbols (virtual coords)
def on(sym, x, y, d): r = sym.on_wall(w, x, y, d); P.append(r); return r
C = []                                     # ceiling symbols
def at(sym, x, y): r = sym.at(x, y); C.append(r); return r
cx = lambda k: Walls.center(R[k])
# ---- living
L = R['living']; hx = (L[2]-L[0])/4; yc = (L[1]+L[3])/2
fans = [('living W', (L[0]+hx, yc), (L[0], L[1], (L[0]+L[2])/2, L[3])), ('living E', (L[2]-hx, yc), ((L[0]+L[2])/2, L[1], L[2], L[3]))]
for _, p, _ in fans: at(FAN, *p)
for x in (L[0]+(L[2]-L[0])/6, (L[0]+L[2])/2, L[2]-(L[2]-L[0])/6):
    for y in (L[1]+1.35, L[3]-1.35): at(LT, x, y)
on(SO, 7112.5, 3767.7, W); on(TV, 7112.5, 3768.15, W); on(ACS, 7112.5, 3768.6, W); on(NET, 7112.5, 3769.35, W); on(SO, 7112.5, 3769.8, W)
on(SO, 7113.3, 3771.2, N); on(SO, 7114.0, 3771.2, N); on(SW, 7115.2, 3771.2, N); on(ACSW, 7114.75, 3771.2, N)
# ---- entry
E_ = R['entry']; ex = (E_[0]+E_[2])/2
at(LT, ex, 3768.0); at(LT, ex, 3770.4)
on(SW, 7120.8, 3767.2, S); on(DB, 7121.1, 3771.2, N)
on(ACS, 7122.9, 3769.0, E); on(ACSW, 7120.45, 3767.2, S)          # second living AC unit (entry side)
on(WL, 7120.7, 3766.3, N); on(WL, 7122.85, 3766.3, N)            # outside, both sides of the entrance
# ---- dining
c = cx('dining'); at(FAN, *c); fans.append(('dining', c, R['dining'])); at(LT, c[0]-1.1, c[1]); at(LT, c[0]+1.1, c[1])
on(SW, 7114.85, 3772.0, S); on(ACSW, 7114.45, 3772.0, S); on(ACS, 7114.85, 3774.5, N)
on(SO, 7116.7, 3774.3, E); on(SO, 7113.1, 3773.4, W); on(SO, 7113.4, 3772.0, S)
# ---- kitchen
c = cx('kitchen'); at(FAN, *c); fans.append(('kitchen', c, R['kitchen'])); at(LT, c[0], c[1]-1.25); at(LT, c[0], c[1]+1.25)
on(SW, 7117.5, 3773.62, W); on(SO, 7117.5, 3774.1, W); on(SO, 7117.5, 3775.65, W)
on(SO, 7117.65, 3775.8, N); on(EX, 7119.6, 3775.8, N)
on(SO, 7119.7, 3774.4, E); on(SO, 7119.7, 3775.5, E); on(SO, 7119.6, 3772.0, S); on(SO, 7117.9, 3772.0, S)
on(SW, 7119.7, 3773.62, E)                                        # service bath light + exhaust (outside the bath)
# ---- service bath
at(LT, 7121.235, 3773.0); at(LT, 7121.235, 3775.3); on(EX, 7121.8, 3776.1, E)
# ---- bath
c = cx('bath'); at(LT, *c); on(EX, 7122.535, 3776.3, N); on(SW, 7123.35, 3774.2, N)
# ---- bedroom
c = cx('bed'); at(FAN, *c); fans.append(('bed', c, R['bed'])); at(LT, c[0], 3774.1); at(LT, c[0], 3775.95)
on(SW, 7124.3, 3774.66, W); on(ACSW, 7124.3, 3775.0, W); on(ACS, 7124.3, 3776.3, W)
on(SO, 7125.4, 3473.8+300, S); on(SO, 7126.3, 3775.85, E); on(SO, 7124.3, 3775.6, W)
# ---- store, corridor, stair, garage
c = cx('store'); at(LT, *c); on(SW, 7124.3, 3772.72, W)
c = cx('corr'); at(LT, *c); on(SW, 7122.7, 3772.0, W)
at(LT, 7125.4, 3770.4); on(STL, 7124.0, 3771.2, N); on(TW, 7125.6, 3771.2, N)
at(LT, 7125.16, 3765.3); at(LT, 7125.16, 3767.8); on(SO, 7124.0, 3767.5, W); on(SW, 7124.0, 3768.6, W)

def make():
    s = Scr('el')
    for n, c in (('E-FURN-GRAY', 8), ('E-SOCKETS', 7), ('E-SWITCHES', 1), ('E-AC', 1), ('E-LIGHTS', 6), ('E-FANS', 5), ('E-DATA', 5), ('E-DB', 30)): s.layer(n, c)
    s.zoom(slot('el'))
    put_frame(s, 'el')
    o = put_plan(s, 'el', KEEP, gray=FURN+SAN)
    copy_box(s, (7271.8, 3775.4, 7280.4, 3790.3))          # legend
    copy_box(s, (7229.3, 3780.5, 7245, 3790.4))            # heights table
    for r in P+C: s.insert(r, dx=o[0], dy=o[1])
    s.save('el.scr', zoom=slot('el'))
    return s
if __name__ == '__main__':
    make()
    import review
    review.preview(D0, 'el.scr.expect.json', slot('el'), 'inv/el_prev.png', 30)
    print(review.in_area('el.scr.expect.json', area('el')))
