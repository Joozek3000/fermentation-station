# py brand/v5/cutouts.py   (run from the project root; needs numpy, scipy and Pillow)
# Cuts the jar out of each v5 photo for the ads, at the size and place of the v4 cutouts (896 x 1152 at 2x).
# The jars face the camera on a plain backdrop, so each row's left edge (the side the shadow never falls on) is mirrored around the jar's axis.
import numpy as np
from PIL import Image
from scipy import ndimage as nd
K = ['kimchi', 'carrots', 'kombucha', 'kraut', 'pickles', 'kvas']
BOX = {'kombucha': (909, 1192, 1932)}          # centre x, centre y and height in the 1792 x 2304 cutout
JAR = (898, 1169, 1798)

def cut(k):
    im = Image.open(f'brand/v5/photos/{k}.jpg').convert('RGB'); a = np.asarray(im, float); H, W, _ = a.shape
    y, x = np.mgrid[:H, :W] / [[[H]], [[W]]]
    A = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
    edge = (x < .06) | (x > .94) | (y < .06) | (y > .94)               # the backdrop: a smooth fit to the frame
    bg = A @ np.linalg.lstsq(A[edge], a[edge], rcond=None)[0]
    fg = np.sqrt(((a - bg) ** 2).sum(-1)) > 30
    lab, n = nd.label(nd.binary_opening(fg, iterations=3)); fg = lab == np.bincount(lab.ravel())[1:].argmax() + 1
    rows = np.flatnonzero(fg.any(1)); t, b = rows[0], rows[-1]
    xl = np.where(fg.any(1), fg.argmax(1), W).astype(float); xr = np.where(fg.any(1), W - 1 - fg[:, ::-1].argmax(1), -1)
    axis = np.median(((xl + xr) / 2)[t:t + (b - t) * 2 // 5])           # lid and shoulder, well above the shadow
    half = np.clip(axis - xl, 0, None)
    up = np.arange(H) < t + (b - t) * 3 // 5                           # the shadow only reaches the lower right: up here both sides count,
    half[up] = np.maximum(half, xr - axis)[up]                         # which saves a lid as pale as its backdrop
    half = nd.grey_closing(nd.median_filter(half, 9), size=41) - 1.5   # close notches, pull the edge in to drop the backdrop fringe
    alpha = np.clip(half[:, None] - np.abs(np.arange(W) + .5 - axis) + .5, 0, 1) * (half[:, None] > 0)
    rows = np.flatnonzero(half > 0); t, b = rows[0], rows[-1] + 1
    cx, cy, h = BOX.get(k, JAR); s = (b - t) / h                       # source pixels per cutout pixel
    m = (s, 0, axis - cx * s, 0, s, (t + b) / 2 - cy * s)
    rgba = Image.fromarray(np.dstack([a, alpha * 255]).astype('uint8'), 'RGBA')
    rgba.transform((1792, 2304), Image.AFFINE, m, Image.BICUBIC).save(f'brand/v5/cutouts/{k}.png')
    print(k, 'jar', int(b - t), 'x', int(2 * half.max()), 'px in the photo')

for k in K: cut(k)
