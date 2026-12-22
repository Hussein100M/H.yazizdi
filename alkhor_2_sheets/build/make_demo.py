"""Make all_demo.scr: the same sheets as all.scr, with animated "agent" cursors.

Before each element is drawn, coloured mouse-pointer arrows with numbered tags fly over
the sheet and one of them lands on the element's spot. The arrows are AutoCAD temporary
graphics (GRVECS): they are never saved and vanish on REDRAW/REGEN, so the drawing that
results is exactly the drawing all.scr makes.

Usage: python3 make_demo.py all.scr all_demo.scr
"""
import json, os, re, sys

N_AGENTS = 14
COLORS = [1, 30, 2, 92, 3, 4, 140, 150, 6, 210, 40, 130, 11, 52]   # bright AutoCAD colours
DIGIT_COLOR = 250                                                     # dark grey on the bright tag

# ---------------------------------------------------------------- shapes (unit = arrow height)
ARROW = [(0, 0), (0, -1.0), (0.24, -0.78), (0.40, -1.12), (0.54, -1.06), (0.38, -0.72), (0.70, -0.70)]


def scanfill(poly, step):
    """Horizontal segments that fill a closed polygon."""
    ys = [p[1] for p in poly]; segs = []; y = min(ys) + step / 2
    while y < max(ys):
        xs = []
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1): xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        segs += [((xs[i], y), (xs[i + 1], y)) for i in range(0, len(xs) - 1, 2)]
        y += step
    return segs


SEG7 = {'a': ((0, 1), (1, 1)), 'b': ((1, 1), (1, .5)), 'c': ((1, .5), (1, 0)), 'd': ((0, 0), (1, 0)),
        'e': ((0, 0), (0, .5)), 'f': ((0, .5), (0, 1)), 'g': ((0, .5), (1, .5))}
DIG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def agent_vectors(i):
    col = COLORS[i % len(COLORS)]; num = str(i + 1)
    v = [col] + [p for s in scanfill(ARROW, .045) for p in s]
    v += [7] + [p for a, b in zip(ARROW, ARROW[1:] + ARROW[:1]) for p in (a, b)]
    w, h, x0, y1 = .2 + .2 * len(num), .34, .58, -.98                     # tag box right of the arrow
    box = [(x0, y1), (x0 + w, y1), (x0 + w, y1 - h), (x0, y1 - h)]
    v += [col] + [p for s in scanfill(box, .035) for p in s]
    v += [DIGIT_COLOR]
    for k, ch in enumerate(num):
        ox, oy, sw, sh = x0 + .1 + .2 * k, y1 - h + .07, .12, .2
        for seg in DIG[ch]:
            (a, b), (c, d) = SEG7[seg]
            v += [(ox + a * sw, oy + b * sh), (ox + c * sw, oy + d * sh)]
    return v


def lisp_list(v):
    out = []
    for q in v:
        out.append(str(q) if isinstance(q, int) else '(%.3f %.3f)' % q)
    lines, cur = [], ''
    for t in out:
        if len(cur) + len(t) > 180: lines.append(cur); cur = ''
        cur += (' ' if cur else '') + t
    lines.append(cur)
    return '(' + '\n'.join(lines) + ')'


HEAD = r'''(setq ag:on T ag:n %(n)d ag:ms 8 ag:i -1 ag:g 0 ag:v nil ag:seed 4242.0 ag:s 1.0 ag:tx nil ag:ty nil)
(defun ag:rnd () (setq ag:seed (rem (* ag:seed 16807.0) 2147483647.0)) (/ ag:seed 2147483647.0))
(defun ag:vw () (list (getvar "VIEWCTR") (getvar "VIEWSIZE")))
(defun ag:dims (/ c h w)
 (setq c (getvar "VIEWCTR") h (getvar "VIEWSIZE"))
 (setq w (* h (/ (car (getvar "SCREENSIZE")) (cadr (getvar "SCREENSIZE")))))
 (list (car c) (cadr c) w h))
(defun ag:put (L i v / r j)
 (setq j 0)
 (foreach q L (setq r (cons (if (= j i) v q) r) j (1+ j)))
 (reverse r))
(defun ag:fly (nf / k e sx sy j x y)
 (setq sx ag:px sy ag:py k 1)
 (while (<= k nf)
  (setq e (- 1.0 (/ (float k) nf)) e (- 1.0 (* e e e)) ag:g (1+ ag:g))
  (redraw)
  (setq j 0)
  (while (< j ag:n)
   (setq x (+ (nth j sx) (* (- (nth j ag:hx) (nth j sx)) e) (* 0.2 ag:s (sin (+ (* 0.5 ag:g) j)))))
   (setq y (+ (nth j sy) (* (- (nth j ag:hy) (nth j sy)) e) (* 0.2 ag:s (cos (+ (* 0.4 ag:g) (* 2 j))))))
   (grvecs (nth j ag:vl) (list (list ag:s 0.0 0.0 x) (list 0.0 ag:s 0.0 y) '(0.0 0.0 1.0 0.0) '(0.0 0.0 0.0 1.0)))
   (setq j (1+ j)))
  (command "_.DELAY" ag:ms)
  (setq k (1+ k)))
 (setq ag:px ag:hx ag:py ag:hy))
(defun ag:scatter (nf)
 (if (or (not ag:px) (not (equal ag:v (ag:vw) 1e-6)))
  (progn (setq ag:v (ag:vw)) (ag:reset))
  (ag:spread nf)))
(defun ag:spread (nf / d j)
 (setq d (ag:dims) ag:hx nil ag:hy nil j 0)
 (while (< j ag:n)
  (setq ag:hx (append ag:hx (list (+ (car d) (* (nth 2 d) (- (ag:rnd) 0.5) 0.8)))))
  (setq ag:hy (append ag:hy (list (+ (cadr d) (* (nth 3 d) (- (ag:rnd) 0.5) 0.8)))))
  (setq j (1+ j)))
 (ag:fly nf))
(defun ag:reset (/ d j a)
 (setq d (ag:dims) ag:s (* 0.04 (nth 3 d)) ag:px nil ag:py nil j 0)
 (while (< j ag:n)
  (setq a (* 6.2831853 (ag:rnd)))
  (setq ag:px (append ag:px (list (+ (car d) (* 0.62 (nth 2 d) (cos a))))))
  (setq ag:py (append ag:py (list (+ (cadr d) (* 0.62 (nth 3 d) (sin a))))))
  (setq j (1+ j)))
 (ag:spread 12))
(defun ag:go (x y nf / p)
 (if ag:on
  (progn
   (if (not (equal ag:v (ag:vw) 1e-6)) (progn (setq ag:v (ag:vw)) (ag:reset)))
   (setq p (trans (list x y 0.0) 0 1) ag:i (rem (1+ ag:i) ag:n))
   (setq ag:hx (ag:put ag:hx ag:i (car p)) ag:hy (ag:put ag:hy ag:i (cadr p)))
   (ag:fly nf))))
'''

# wrappers: name suffix -> (param list, ag:go target, frames)
WRAP = {
    'i': ('k c n x y r a b', 'x y', 4),
    'c': ('k x y r', 'x y', 3),
    'g': ('k c lt ls lw x1 y1 x2 y2', '(/ (+ x1 x2) 2.0) (/ (+ y1 y2) 2.0)', 2),
    't': ('k x y h s', 'x y', 1),
    'dh': ('x1 x2 y u v', '(/ (+ x1 x2) 2.0) y', 2),
    'dv': ('y1 y2 x u v', 'x (/ (+ y1 y2) 2.0)', 2),
    'da': ('x1 y1 x2 y2 x3 y3', 'x3 y3', 2),
}
PREFIXES = ['el', 'pl', 'pd', 'te', 'ac']


def defun_end(lines, i):
    """Index of the line where the defun starting at line i closes."""
    depth = 0; ins = False
    for j in range(i, len(lines)):
        s = lines[j]; k = 0
        while k < len(s):
            ch = s[k]
            if ins:
                if ch == '\\': k += 1
                elif ch == '"': ins = False
            elif ch == '"': ins = True
            elif ch == ';': break
            elif ch == '(': depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0: return j
            k += 1
    raise ValueError('unclosed defun at line %d' % (i + 1))


def main(src, dst):
    L = open(src, encoding='ascii').read().split('\n')
    T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo_targets.json')))
    seen = {p: 0 for p in PREFIXES}   # visual centres of inserted blocks, in call order
    out = []; i = 0; wrapped = 0
    pat = re.compile(r'^\(defun (%s)_(%s|ch) \(' % ('|'.join(PREFIXES), '|'.join(WRAP)))
    while i < len(L):
        m = pat.match(L[i])
        if not m:
            c = re.match(r'^\((%s)_i ' % '|'.join(PREFIXES), L[i])
            if c:
                p = c.group(1); x, y = T[p][seen[p]]; seen[p] += 1
                out.append('(setq ag:tx %.4f ag:ty %.4f)' % (x, y))
            out.append(L[i]); i += 1; continue
        pre, suf = m.groups(); j = defun_end(L, i)
        body = L[i:j + 1]; body[0] = body[0].replace('(defun %s_%s (' % (pre, suf), '(defun %s_%s0 (' % (pre, suf), 1)
        out += body
        if suf == 'ch':
            out.append('(defun %s_ch (b v / r) (setq r (%s_ch0 b v)) (if ag:on (ag:scatter 8)) r)' % (pre, pre))
        elif suf == 'i':
            P, tgt, nf = WRAP[suf]
            out.append('(defun %s_i (%s) (if ag:tx (ag:go ag:tx ag:ty %d) (ag:go %s %d)) (setq ag:tx nil) (%s_i0 %s))' % (pre, P, nf, tgt, nf, pre, P))
        else:
            P, tgt, nf = WRAP[suf]
            out.append('(defun %s_%s (%s) (ag:go %s %d) (%s_%s0 %s))' % (pre, suf, P, tgt, nf, pre, suf, P))
        wrapped += 1; i = j + 1
    assert all(seen[p] == len(T[p]) for p in PREFIXES), seen
    vl = '(setq ag:vl (list\n' + '\n'.join("'" + lisp_list(agent_vectors(k)) for k in range(N_AGENTS)) + '))'
    head = HEAD % dict(n=N_AGENTS) + vl
    tail = ['(redraw)', '(princ "\\nDEMO DONE - the agent arrows were temporary and are gone.")']
    text = head + '\n' + '\n'.join(out).rstrip('\n') + '\n' + '\n'.join(tail) + '\n'
    open(dst, 'w', encoding='ascii', newline='\n').write(text)
    print('wrapped functions:', wrapped, 'lines:', text.count('\n'), 'max line:', max(len(x) for x in text.split('\n')))


if __name__ == '__main__':
    main(*sys.argv[1:3])
