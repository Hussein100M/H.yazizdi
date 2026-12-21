"""Shared decisions for the Al-Khor villa sheets."""
import sys, json, math
K = 2.8288119257007783            # furniture plan was drawn x K (0.2 m wall = 0.5658)
F = 1/K
PC = (7119.75, 3812.75)          # centre of the furniture plan (original units)
DX, DY = 7078.8-7215.13, 3844.81-3849.53    # reference slot -> left slot
# reference sheet frames (outer frame + title strip) and the slot of the new sheet
REF = dict(el=(7228.81, 3753.95, 7281.0, 3790.86), pl=(7228.81, 3709.04, 7281.0, 3745.95),
           te=(7218.69, 3649.36, 7291.76, 3701.03), ac=(7228.81, 3590.22, 7281.0, 3627.12))
def slot(k): b = REF[k]; return (b[0]+DX, b[1]+DY, b[2]+DX, b[3]+DY)
def area(k):                       # drawing area above the title strip (new slot)
    b = slot(k); t = 7.54 if k == 'te' else 5.38; return (b[0], b[1]+t, b[2], b[3])
VC = (7118.57, 3770.4)              # where the metric virtual plan sits in m.json (electrical slot centre)
def M(p): return (VC[0]+(p[0]-PC[0])*F, VC[1]+(p[1]-PC[1])*F)
