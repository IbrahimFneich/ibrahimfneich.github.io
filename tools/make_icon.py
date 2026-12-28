"""Makes the site's tab icons from the avatar: the head with a thin pale edge, so it also shows on dark tabs.
   python3 make_icon.py <avatar-cutout.png> <outdir>   (needs numpy and Pillow)"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
soft = np.asarray(Image.fromarray(a[..., 3].astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255
a[..., 3] = np.clip((soft - .5) * 3.2 + .5, 0, 1) * 255                 # the cutout's stepped outline, smoothed
ys, xs = np.where(a[..., 3] > 20)
head = Image.fromarray(a.astype(np.uint8), "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

EDGE = 0.035                                                              # the pale edge, as a share of the icon's width


def sticker(size):
    """The head on a clear square, with a pale edge around it."""
    big = 1024
    side = int(big * (1 - 2 * EDGE) - 8)
    k = side / max(head.size)
    im = head.resize((round(head.width * k), round(head.height * k)), Image.LANCZOS)
    canvas = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((big - im.width) // 2, (big - im.height) // 2))
    grow = int(big * EDGE) | 1
    rim = canvas.split()[3].filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(3))
    edge = Image.new("RGBA", (big, big), (244, 247, 251, 0))
    edge.putalpha(rim)
    edge.alpha_composite(canvas)
    return edge.resize((size, size), Image.LANCZOS)


def tile(size, colour=(203, 220, 244, 255)):
    """The head on the site's sky colour, for phones: a home-screen icon cannot be see-through."""
    back = Image.new("RGBA", (size, size), colour)
    inner = sticker(int(size * .86))
    back.alpha_composite(inner, ((size - inner.width) // 2, (size - inner.height) // 2))
    return back.convert("RGB")


sticker(32).save(f"{out}/favicon-32.png", optimize=True)
sticker(192).save(f"{out}/favicon-192.png", optimize=True)
tile(180).save(f"{out}/apple-touch-icon.png", optimize=True)
print("wrote favicon-32.png, favicon-192.png, apple-touch-icon.png")
