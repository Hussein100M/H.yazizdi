"""Frames, title blocks and plan copies for the new sheets."""
import re
from cadlib import *; from scr import *; from common import *
D0 = Drawing('before.json')
FRAME0 = '7E2D'
ALLH = [h for h in D0.inside(D0.sheets()[0]) if h != FRAME0]
FURN = [h for h in ALLH if D0.H[h]['layer'] in ('FURN',)]
SAN = [h for h in ALLH if D0.H[h]['layer'] in ('LVTRY',)]
KEEP = [h for h in ALLH if h not in FURN and h not in SAN]
OFF = dict(el=(1.5, 0.0), pl=(1.5, -44.91), te=(-12.57, -94.4), ac=(1.5, -163.73))
NUM = dict(el='02', pl='03', te='04', ac='06', de='05')
TYPE = dict(el='كهرباء', pl='صرف صحي', te='تنفيذي', ac='تكييف')

def frame_parts(b, strip, pad=.45):
    inner = (b[0]+pad, b[1]+strip+pad, b[2]-pad, b[3]-pad); I = set(D0.inside(inner)); H = []
    for h in D0.inside(b):
        if h in I: continue
        p = D0.pos(D0.H[h])
        if p and D0.H[h]['type'] not in ('TEXT', 'MTEXT') and (p[2]-p[0])+(p[3]-p[1]) < .1: continue
        H.append(h)
    T = {}
    for h in H:
        x = D0.H[h]
        if x['type'] not in ('TEXT', 'MTEXT'): continue
        t = clean_text(x.get('text')); p = D0.pos(x)[:2]
        if re.fullmatch(r'\d\d', t): T['num'] = p
        elif '2026' in t: T['date'] = p
        elif 'مختار' in t: T['owner'] = p
        elif 'مبنى' in t: T['project'] = p
        elif 'عدن' in t: T['place'] = p
        elif 'الدور' in t: T['floor'] = p
        elif t in ('كهرباء', 'صرف صحي', 'تنفيذي', 'تكييف', 'معماري', 'تفاصيل'): T['type'] = p
    return H, T

PLAIN = True   # user: frames without names, titles or logo

def plain_parts(H):
    """Only the frame's border and empty title cells: no text, no logo block, no name underlines."""
    return [h for h in H if D0.H[h]['type'] not in ('TEXT', 'MTEXT', 'INSERT', 'ATTRIB', 'ATTDEF') and D0.H[h]['layer'] != 'خط مفتاح']

def put_frame(s, k, num=None, typ=None, ref=None, shift=None, strip=None, pad=.45):
    """Copy the reference frame + title strip of sheet kind k into the new slot and fill it."""
    b = ref or REF[k]; strip = strip or (7.54 if k == 'te' else 5.38)
    H, T = frame_parts(b, strip, pad); dx, dy = shift or (DX, DY)
    if PLAIN:
        H = plain_parts(H); s.copy(H, (b[0], b[1]), (b[0]+dx, b[1]+dy)); return H
    s.copy(H, (b[0], b[1]), (b[0]+dx, b[1]+dy))
    val = dict(num=num or NUM[k], type=typ or TYPE[k], date='ديسمبر 2026', owner='-', project='-', place='-', floor='الدور الأرضي')
    for key, (x, y) in T.items():
        v = val[key]; s.title(x+dx, y+dy, esc(v) if v.isascii() else arabic(v))
    missing = set(val)-set(T)
    if missing: print('title fields not found:', missing)
    return H

def put_plan(s, k, keep=KEEP, gray=None, gray_layer='E-FURN-GRAY'):
    """Copy the plan (scaled to metres) into sheet k. gray: second group to copy and turn gray."""
    o = OFF[k]; to = (VC[0]+o[0], VC[1]+o[1])
    s.copy(keep, PC, to, F)
    if gray: s.copy(gray, PC, to, F); s.gray(gray_layer)
    return o

def copy_box(s, b, k_off=(DX, DY), extra=()):
    """Copy everything fully inside reference box b (legend, table) to the same place in the left slot."""
    H = list(D0.inside(b))+list(extra); s.copy(H, (b[0], b[1]), (b[0]+k_off[0], b[1]+k_off[1])); return H
