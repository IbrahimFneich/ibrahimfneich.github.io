"""Makes the head picture without its eyes (the page draws the eyes itself, so they can move and blink).
   python3 make_face.py <avatar-cutout.png> <out.png>"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
a = np.asarray(im).astype(np.float32)
rgb, alpha = a[..., :3].copy(), a[..., 3]
H, W = alpha.shape

# Each eye: a box that holds it, in picture pixels.
BOXES = {"l": (322, 498, 488, 598), "r": (578, 478, 740, 574)}

def not_skin(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    mx, mn = c.max(-1), c.min(-1)
    white = (mn > 196) & (mx - mn < 34)
    dark = mx < 150
    brown = (r - b > 62) & (r < 214) & (g < 168)
    return white | dark | brown

mask = np.zeros((H, W), bool)
for x0, y0, x1, y1 in BOXES.values():
    mask[y0:y1, x0:x1] = not_skin(rgb[y0:y1, x0:x1])
# grow the mask so the soft rim of each eye goes too
m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))
mask = np.asarray(m) > 0

# Fill the holes with skin: every hole pixel becomes the average of its four neighbours, repeated until it settles.
fill = rgb.copy()
ys, xs = np.where(mask)
y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
sub, sm = fill[y0:y1, x0:x1], mask[y0:y1, x0:x1]
sub[sm] = sub[~sm].mean(0)
for _ in range(4000):
    avg = (np.roll(sub, 1, 0) + np.roll(sub, -1, 0) + np.roll(sub, 1, 1) + np.roll(sub, -1, 1)) / 4
    sub[sm] = avg[sm]
fill[y0:y1, x0:x1] = sub
# the cutout's outline comes in 4 px steps: blur the edge, then tighten it again, so it is smooth but still crisp
soft = np.asarray(Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255
alpha = np.clip((soft - .5) * 3.2 + .5, 0, 1) * 255
res = np.dstack([fill, alpha]).clip(0, 255).astype(np.uint8)
Image.fromarray(res, "RGBA").save(out)
Image.fromarray((mask * 255).astype(np.uint8)).save(out.replace(".png", "-mask.png"))
print("eye pixels filled:", int(mask.sum()))
