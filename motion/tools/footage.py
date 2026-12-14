"""Footage prep: crop the shop photo to 9:16, recolour it (navy sofa, white pillows) for the closing scene,
grade both dark and warm, and cut out the sofa + everything in front of it (so glass can sit behind)."""
import cv2, numpy as np, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "catalog-tools"))
from preview import paint
S, OUT = sys.argv[1], sys.argv[2]          # scratchpad, output folder
src = cv2.imread(f"{S}/src/green.jpg").astype(np.float32)           # 1920x2560
h, w = src.shape[:2]
def up(name):                                                        # work-res masks (1200x1600) -> source res, soft
    m = cv2.imread(f"{S}/work/{name}", 0).astype(np.float32) / 255
    return cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 1.6)
sofa, pil = up("green_mask.png"), up("green_pmask.png")
navy = paint(src, sofa, "#1e2b42", 1.0, 0.4); navy = paint(navy, pil, "#f0eee9", 1.0, 0.15)

def grade(im):
    x = np.clip(im / 255, 0, 1)
    x = x ** 1.4 * 0.52                                   # darker, deeper shadows
    lum = x.mean(2, keepdims=True); x = lum + (x - lum) * 0.82   # a little less saturated
    x = x * np.array([0.86, 0.97, 1.10])                   # BGR: warm (less blue, more red)
    yy, xx = np.mgrid[0:x.shape[0], 0:x.shape[1]]
    r = np.hypot((xx - x.shape[1] / 2) / (x.shape[1] * 0.62), (yy - x.shape[0] * 0.55) / (x.shape[0] * 0.62))
    x *= (1 - 0.55 * np.clip(r, 0, 1) ** 2)[..., None]   # vignette
    return np.clip(x * 255, 0, 255).astype(np.uint8)

# 9:16 crop: 1440 x 2560, centred
x0 = (w - 1440) // 2
def crop(a): return cv2.resize(a[:, x0:x0 + 1440], (1080, 1920), interpolation=cv2.INTER_AREA)
fg = np.maximum(sofa, pil)
# everything below the sofa's top edge is in front of the wall (sofa, table, floor)
hard = (cv2.resize(cv2.imread(f"{S}/work/green_mask.png", 0), (w, h)) > 127) | (cv2.resize(cv2.imread(f"{S}/work/green_pmask.png", 0), (w, h)) > 127)
below = np.maximum.accumulate(hard, axis=0).astype(np.float32)
fg = np.maximum(fg, cv2.GaussianBlur(below, (0, 0), 1.6))
os.makedirs(OUT, exist_ok=True)
for name, im in (("open", src), ("close", navy)):
    g = crop(grade(im))
    cv2.imwrite(f"{OUT}/{name}.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 93])
    a = crop((fg * 255).astype(np.uint8)[..., None].repeat(3, 2))[..., 0]
    cv2.imwrite(f"{OUT}/{name}_fg.png", np.dstack([g, a]))
print("ok")
