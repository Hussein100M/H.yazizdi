"""Reference analysis: track the program monitor in every frame of the reference and undo the perspective.
usage: python3 tools/rectify.py REF_FRAMES_DIR(f%03d.png, 720x1280) OUT_DIR
writes OUT_DIR/e%03d.png (540x960 rectified edit) and OUT_DIR/corners.json"""
import cv2, numpy as np, glob, json, sys, os
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
fs = sorted(glob.glob(f"{src}/f*.png"))
C30 = np.float32([[259, 381], [516, 379], [535, 841], [235, 842]])   # program monitor corners at f30
ref = cv2.cvtColor(cv2.imread(fs[30]), cv2.COLOR_BGR2GRAY)
mask = np.full(ref.shape, 255, np.uint8)
cv2.fillPoly(mask, [C30.astype(np.int32)], 0); mask[:260] = 0       # ignore the edit itself and the top captions
orb = cv2.ORB_create(4000); k0, d0 = orb.detectAndCompute(ref, mask)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
W, H = 540, 960; dst = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); corners = {}
for i, f in enumerate(fs):
    im = cv2.imread(f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(g, mask)
    m = sorted(bf.match(d0, d1), key=lambda x: x.distance)[:600]
    A = np.float32([k0[x.queryIdx].pt for x in m]); Bp = np.float32([k1[x.trainIdx].pt for x in m])
    Hm, _ = cv2.findHomography(A, Bp, cv2.RANSAC, 2.0)
    c = cv2.perspectiveTransform(C30[None], Hm)[0]; corners[i] = c.tolist()
    cv2.imwrite(f"{out}/e{i:03d}.png", cv2.warpPerspective(im, cv2.getPerspectiveTransform(c, dst), (W, H), flags=cv2.INTER_CUBIC))
json.dump(corners, open(f"{out}/corners.json", "w"))
