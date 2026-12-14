"""Per-frame stability check.
1) Frame-to-frame mean abs difference of the edit; spikes are listed with the beat they sit on.
2) Monitor drift in framed frames: track the bezel with phase correlation on the desk/wall
   area and report the 2nd difference (acceleration) of the motion; jitter shows up as spikes.
usage: python3 tools/jitter.py EDIT_FRAMES FRAMED_FRAMES OUT.txt"""
import sys, glob, cv2, numpy as np
ef, ff, out = sys.argv[1:4]
E = sorted(glob.glob(ef + "/*.png")); F = sorted(glob.glob(ff + "/*.png"))
def g(p): return cv2.resize(cv2.imread(p, 0), (270, 480)).astype(np.float32)
d = []; prev = g(E[0])
for p in E[1:]:
    cur = g(p); d.append(float(np.abs(cur - prev).mean())); prev = cur
d = np.array(d); med = np.median(d)
lines = [f"edit: median frame diff {med:.2f}, max {d.max():.2f}"]
lines += [f"  spike f{i+1}: {v:.1f}" for i, v in enumerate(d) if v > max(8, 6 * med)]
# monitor motion from phase correlation on the bezel strip (screen content masked)
mot = []; prev = None
for p in F:
    im = cv2.imread(p, 0).astype(np.float32)
    roi = im[1250:1500, 0:1000]          # desk + monitor bottom bezel, no screen content
    if prev is not None:
        (dx, dy), _ = cv2.phaseCorrelate(prev, roi, cv2.createHanningWindow(roi.shape[::-1], cv2.CV_32F))
        mot.append((dx, dy))
    prev = roi
mot = np.array(mot); acc = np.abs(np.diff(mot, axis=0)).max(axis=1)
lines.append(f"framed: monitor speed max {np.abs(mot).max():.2f}px/frame, max acceleration {acc.max():.2f}px/frame^2")
lines += [f"  jerk f{i+2}: {v:.2f}" for i, v in enumerate(acc) if v > 0.75]
open(out, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
