"""Sample the accent in flat (non-3D) elements of rendered frames and compare to #D9773F.
usage: python3 tools/qc_colour.py FRAMES_DIR"""
import sys, cv2, numpy as np
D = sys.argv[1]
T = np.array([0x3F, 0x77, 0xD9], np.float32)  # BGR of #D9773F
def lab(c): return cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32) * [100/255, 1, 1] - [0, 128, 128]
checks = [("pill S1", 24, (470, 270, 560, 318)),           ("counter digit S2", 84, (380, 820, 700, 1120)), ("counter border S2", 84, (140, 900, 240, 1000)),
          ("italic word S3", 140, (300, 380, 780, 560)), ("card tags S4", 177, (0, 600, 1080, 1500)),
          ("dot S5", 228, (350, 552, 366, 568)), ("coin S5", 228, (130, 310, 230, 410))]
out = []
for name, f, (x0, y0, x1, y1) in checks:
    im = cv2.imread(f"{D}/{f:03d}.png")[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    hsv = cv2.cvtColor(im.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV).reshape(-1, 3)
    m = (hsv[:, 0] >= 8) & (hsv[:, 0] <= 18) & (hsv[:, 1] > 160) & (hsv[:, 2] > 150)
    if m.sum() < 5: out.append(f"{name:18s} f{f}: no accent pixels"); continue
    from collections import Counter
    c = np.array(Counter(map(tuple, im[m].astype(int))).most_common(1)[0][0], np.float32)  # dominant flat colour
    dE = float(np.linalg.norm(lab(c) - lab(T)))
    out.append(f"{name:18s} f{f}: #{int(c[2]):02X}{int(c[1]):02X}{int(c[0]):02X}  dE={dE:4.1f}  ({m.sum()} px)")
print("\n".join(out))
