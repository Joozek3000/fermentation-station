# py places.py   Puts the real ads into the Flow scenes in places/flow/: a bus shelter, a billboard and a phone. Writes places/<name>.jpg.
# Each scene's panel is chroma green. This keys it, fits a straight line to each of its four edges (so a phone's rounded corners don't matter),
# warps the ad onto that quad and lets the key's soft edge and anything in front of the panel (a thumb) stay on top.
# The phone shows the feed ad in places/feed.html, a made-up social feed, drawn by Chrome. Needs the posters (ads.py --poster) and the ads.
import pathlib, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from ads import CH
HERE = pathlib.Path(__file__).resolve().parent
FLOW = HERE / 'places/flow'
SCENES = {   # output: (scene, ad, how much the scene's light dims the ad)
    'shelter-kimchi': ('Bus_shelter_with_green_screen_80e72eb0.jpg', 'poster:kimchi', .95),
    'shelter-pickles': ('Bus_shelter_on_wet_street_198fba88.jpg', 'poster:pickles', .95),
    'billboard-kvas': ('Green_billboard_on_brick_building_0dbb5d6f.jpg', 'wide:kvas', .9),
    'billboard-carrots': ('Roadside_billboard_on_brick_building_ae37b244.jpg', 'wide:carrots', .9),
    'phone-kombucha': ('Hand_holding_green_screen_phone_6104d95e.jpg', 'feed:kombucha', .97),
    'phone-kraut': ('Hand_holding_smartphone_scrolling_7a4999f0.jpg', 'feed:kraut', .97),
}

def key(im):                           # 1 on the green panel, soft at its edge
    a = np.asarray(im, float)
    g = a[..., 1] - np.maximum(a[..., 0], a[..., 2])
    return np.clip((g - 60) / 80, 0, 1)

def corners(k):                        # the panel's four corners: lines fitted to its edges, crossed
    m = k > .5
    lab, n = ndimage.label(m)
    m = lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1
    y, x = np.nonzero(m & ~ndimage.binary_erosion(m))
    p = np.stack([x, y], 1).astype(float)
    c = [p[np.argmin(x + y)], p[np.argmax(x - y)], p[np.argmax(x + y)], p[np.argmin(x - y)]]   # rough: TL, TR, BR, BL
    lines = []
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; d = b - a; L = np.hypot(*d); u = d / L; nrm = np.array([-u[1], u[0]])
        t = (p - a) @ u / L; off = (p - a) @ nrm
        q = p[(t > .15) & (t < .85) & (np.abs(off) < .03 * L)]
        mu = q.mean(0); _, _, vt = np.linalg.svd(q - mu); lines.append((mu, vt[0]))
    out = []
    for i in range(4):                 # corner i sits between edge i-1 and edge i
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        s = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1); out.append(p1 + s[0] * d1)
    ctr = np.mean(out, 0)
    return [ctr + (o - ctr) * 1.004 for o in out]   # a hair outward, under the key's soft edge

def warp(ad, quad, size):              # PIL wants output -> input: solve the 8 perspective coefficients
    w, h = ad.size; src = [(0, 0), (w, 0), (w, h), (0, h)]; A, B = [], []
    for (X, Y), (u, v) in zip(quad, src):
        A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; B += [u, v]
    return ad.transform(size, Image.PERSPECTIVE, list(np.linalg.solve(A, B)), Image.BICUBIC, fillcolor=(0, 0, 0, 0))

def source(spec, tmp):
    kind, k = spec.split(':')
    if kind == 'poster':               # the A2 preview, trimmed of its 3 mm bleed
        im = Image.open(HERE / f'ads/print/{k}-a2.jpg'); b = round(im.width * 3 / 426)
        return im.crop((b, b, im.width - b, im.height - b))
    if kind == 'wide': return Image.open(HERE / f'ads/{k}-wide.png')
    out = pathlib.Path(tmp) / f'feed-{k}.png'     # phone: the feed ad inside a made-up feed, at 3x
    subprocess.run([CH, '--headless=new', '--disable-gpu', f'--user-data-dir={tmp}/prof', '--allow-file-access-from-files', '--hide-scrollbars',
                    '--force-device-scale-factor=3', '--window-size=390,844', '--virtual-time-budget=6000', f'--screenshot={out}',
                    (HERE / 'places/feed.html').as_uri() + f'?ad={k}'], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=90)
    return Image.open(out)

def place(name, scene, spec, light, tmp):
    im = Image.open(FLOW / scene).convert('RGB'); k = key(im); quad = corners(k)
    side = max(np.hypot(*(quad[i] - quad[i - 1])) for i in range(4))
    ad = source(spec, tmp).convert('RGBA'); ad = ad.resize((round(ad.width * 1.5 * side / max(ad.size)), round(ad.height * 1.5 * side / max(ad.size))), Image.LANCZOS)
    wa = np.asarray(warp(ad, quad, im.size), float) / 255
    s = np.asarray(im, float) / 255
    s[..., 1] = np.where(k > 0, np.minimum(s[..., 1], np.maximum(s[..., 0], s[..., 2])), s[..., 1])   # no green fringe
    a = (k * wa[..., 3])[..., None]
    adc = (wa[..., :3] * .94 + .03) * light                       # a little less contrast, and the scene's light
    out = Image.fromarray((np.clip(s * (1 - a) + adc * a, 0, 1) * 255).astype('uint8'))
    out.filter(ImageFilter.UnsharpMask(1, 30, 2)).save(HERE / f'places/{name}.jpg', quality=90)
    print(name, [tuple(np.round(q).astype(int)) for q in quad], flush=True)

if __name__ == '__main__':
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, (scene, spec, light) in SCENES.items():
            if (FLOW / scene).exists(): place(name, scene, spec, light, tmp)
            else: print(name, 'skipped: no', scene)
