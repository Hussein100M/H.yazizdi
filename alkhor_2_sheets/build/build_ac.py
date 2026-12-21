from te_geo import *; from sheetkit import *; import review
IN15 = Symbol(D0, '6317', S, 1.0, 'AC-INDOOR'); IN10 = Symbol(D0, '6321', S, 1.0, 'AC-INDOOR')
OU = Symbol(D0, '631C', N, 1.0, 'AC-OUTDOOR')
UNITS = [
    dict(room='living', size='1.5', indoor=IN15.on_wall(w, 7112.6, 3768.8, W), outdoor=OU.on_wall(w, 7110.9, 3768.8, E), pipe=None),
    dict(room='living', size='1.5', indoor=IN15.on_wall(w, 7122.8, 3768.0, E), outdoor=OU.on_wall(w, 7124.4, 3768.0, W), pipe=None),
    dict(room='dining', size='1', indoor=IN10.on_wall(w, 7113.95, 3774.0, N), outdoor=OU.on_wall(w, 7113.95, 3775.6, S), pipe=None),
    dict(room='bed', size='1', indoor=IN10.on_wall(w, 7124.48, 3775.5, N), outdoor=OU.on_wall(w, 7124.48, 3777.1, S), pipe=None)]
for u in UNITS:
    if u['size'] == '1.5': pass
NEED = ['living', 'dining', 'bed']
ACKEEP_C = [h for h in KEEP if D0.H[h]['layer'] == 'COLUMN']
ACKEEP_G = [h for h in KEEP if D0.H[h]['layer'] in ('WALL', 'WINDOW', 'STAIR', 'BALCONY', 'PUB_WINDW', 'GROUND', 'ROOF')]
LEG = (7270.5, 3620.9, 7281, 3626.5)
def make():
    s = Scr('ac'); o = OFF['ac']
    for n, c in (('AC-INDOOR', 7), ('AC-OUTDOOR', 7), ('AC-PIPE', 30), ('AC-TEXT', 7), ('AC-GRAY', 8)): s.layer(n, c)
    s.zoom(slot('ac')); put_frame(s, 'ac')
    put_plan(s, 'ac', ACKEEP_C)
    put_plan(s, 'ac', ACKEEP_G, gray=None)
    s.gray('AC-GRAY')
    copy_box(s, LEG)
    for u in UNITS:
        s.insert(u['indoor'], dx=o[0], dy=o[1]); s.insert(u['outdoor'], dx=o[0], dy=o[1])
    for k in R:
        b = R[k]; x, y = Walls.center(b)
        if k == 'living': x, y = 7116.1, 3767.3
        if k == 'bed': y -= .5
        if k == 'dining': y -= .55
        s.text('AC-TEXT', x+o[0], y+o[1], .2, AR[k])
    nx, ny = 7276.07+DX, 3619.9+DY
    NOTES = ['ملاحظات', 'القدرات مقترحة حسب مساحة الغرفة وتعتمد قبل التنفيذ', 'الوحدة الخارجية تثبت على الواجهة خلف الوحدة الداخلية',
             'تصريف مياه المكيف إلى أقرب صفاية أو نازل', 'الصالة 42 م2 تقريباً - وحدتان 1.5 طن', 'غرفة الطعام وغرفة النوم - وحدة 1 طن لكل منهما']
    for i, t in enumerate(NOTES): s.text('AC-TEXT', nx, ny-i*.5, .24 if i == 0 else .2, t)
    s.save('ac.scr', zoom=slot('ac'))
if __name__ == '__main__':
    e, n = review.ac(D0, w, UNITS, doors, wins and [dict(q, kind='W') for q in wins], NEED)
    print('errors', e); print('notes', n)
    make()
    review.preview(D0, 'ac.scr.expect.json', slot('ac'), 'inv/ac_prev.png', 30)
    print(review.in_area('ac.scr.expect.json', area('ac')))
