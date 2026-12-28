"""Paints the soft sky behind every page. python3 make_sky.py <out.png> [seed] [warm 0..1]"""
import sys
import numpy as np
from PIL import Image

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7
warm = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
W, H = 1600, 1000
rng = np.random.default_rng(seed)

def layer(cells):
    """Smooth random field 0..1: a small random grid stretched to the full picture."""
    small = rng.random((max(2, round(cells * H / W)) + 1, cells + 1)).astype(np.float32)
    big = Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return np.asarray(big, dtype=np.float32) / 255

cloud = layer(3) * .55 + layer(6) * .3 + layer(12) * .15
cloud = (cloud - cloud.min()) / (cloud.max() - cloud.min())
cloud = np.clip((cloud - .38) / .42, 0, 1)
cloud = cloud * cloud * (3 - 2 * cloud)                     # soft edge

y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
top, low = np.array([196, 214, 241], np.float32), np.array([214, 226, 246], np.float32)
low = low * (1 - warm) + np.array([240, 228, 226], np.float32) * warm
sky = top + (low - top) * y[..., None] * np.ones((1, W, 1), np.float32)
white = np.array([238, 244, 252], np.float32) * (1 - warm * .5) + np.array([252, 244, 238], np.float32) * warm * .5
img = sky + (white - sky) * (cloud[..., None] * .9)
img += rng.normal(0, .6, img.shape)                          # a little grain, so the gradient does not band
Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(out)
