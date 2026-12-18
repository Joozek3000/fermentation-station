# py stickers.py   The six faces as an A4 die-cut sticker sheet: print/stickers-a4.pdf, page 1 the art, page 2 the cut lines
# (magenta hairlines, for the printer's cut layer, often called CutContour), and print/stickers-proof.jpg with both.
# The art is brand/v4/labels.html?sticker=i, kept vector. Each cut line runs 3 mm outside its sticker, traced from a render of it.
# Its words use non-scaling strokes, which follow the device pixel too: so everything is drawn at one label unit per pixel,
# and the PDF and the proof are scaled down after.
import pathlib, re, subprocess, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage import measure
from pypdf import PdfReader, PdfWriter
from ads import CH
HERE = pathlib.Path(__file__).resolve().parent
LAB = (HERE.parent / 'v4/labels.html').as_uri()
SB = (1624 - 680, -150, 1360, 1140)         # the sticker's box in label units, as in labels.html
MM = 88 / 1320                               # mm per unit: a sticker box is 88 mm wide
PW, PH = round(210 / MM), round(297 / MM)    # A4 in units
SPOTS = [(PW / 4 + c * PW / 2, PH / 6 + r * PH / 3) for r in range(3) for c in range(2)]   # sticker centres, 2 by 3

def chrome(tmp, *a, **kw):
    return subprocess.run([CH, '--headless=new', '--disable-gpu', f'--user-data-dir={tmp}/prof', '--allow-file-access-from-files',
                           '--hide-scrollbars', '--virtual-time-budget=8000', *a], capture_output=True, timeout=120, **kw)

def cut(tmp, i):                             # the cut line: 3 mm around the art, as a path in label units
    png = f'{tmp}/s{i}.png'
    chrome(tmp, '--default-background-color=00000000', f'--window-size={SB[2]},{SB[3]}', f'--screenshot={png}', f'{LAB}?sticker={i}')
    a = np.asarray(Image.open(png).convert('RGBA'))[..., 3] > 0
    assert not (a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any()), f'sticker {i} runs off its box'
    m = ndimage.gaussian_filter((ndimage.distance_transform_edt(~a) <= 3 / MM).astype(float), 1.5)
    c = measure.approximate_polygon(max(measure.find_contours(m, .5), key=len), .3)
    assert c.min() > 1 and c[:, 0].max() < a.shape[0] - 2 and c[:, 1].max() < a.shape[1] - 2, f'cut line {i} runs off its box'
    return 'M' + ' L'.join(f'{SB[0] + x:.1f} {SB[1] + y:.1f}' for y, x in c) + 'Z'

def art(tmp, i):                             # the sticker's SVG, as labels.html draws it
    dom = chrome(tmp, '--dump-dom', f'{LAB}?sticker={i}', encoding='utf-8').stdout
    return re.search(r'<svg.*</svg>', dom, re.S).group(0)

def page(body):
    return f'<div class="pg">{body}</div>'

if __name__ == '__main__':
    out = HERE / 'print'; out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        arts, cuts = [], []
        for i, (cx, cy) in enumerate(SPOTS):
            x, y = cx - SB[2] / 2, cy - SB[3] / 2
            arts.append(art(tmp, i).replace('<svg ', f'<svg style="left:{x:.1f}px;top:{y:.1f}px" ', 1))
            cuts.append(f'<path transform="translate({x - SB[0]:.1f} {y - SB[1]:.1f})" d="{cut(tmp, i)}"/>')
            print('sticker', i, flush=True)
        lines = f'<svg width="{PW}" height="{PH}" style="left:0;top:0" fill="none" stroke="#EC008C" stroke-width="1.5">{"".join(cuts)}</svg>'
        head = ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Modak&display=block" rel="stylesheet">'
                f'<style>@page{{size:{PW}px {PH}px;margin:0}}body{{margin:0}}.pg{{position:relative;width:{PW}px;height:{PH}px;overflow:hidden;break-after:page}}.pg>svg{{position:absolute}}</style></head><body>')
        sheet, proof = pathlib.Path(tmp) / 'sheet.html', pathlib.Path(tmp) / 'proof.html'
        sheet.write_text(head + page(''.join(arts)) + page(lines) + '</body></html>', encoding='utf-8')
        proof.write_text(head + page(''.join(arts) + lines) + '</body></html>', encoding='utf-8')
        pdf = out / 'stickers-a4.pdf'
        chrome(tmp, f'--print-to-pdf={pdf}', '--no-pdf-header-footer', sheet.as_uri())
        chrome(tmp, f'--window-size={PW},{PH}', f'--screenshot={tmp}/proof.png', proof.as_uri())
        Image.open(f'{tmp}/proof.png').convert('RGB').resize((PW * 3 // 10, PH * 3 // 10), Image.LANCZOS).save(out / 'stickers-proof.jpg', quality=90)
    w = PdfWriter(clone_from=PdfReader(pdf))
    for pg in w.pages:                       # one unit per CSS pixel -> A4
        pg.scale_by(210 / 25.4 * 72 / float(pg.mediabox.width))
    w.write(pdf)
    r = PdfReader(pdf)
    print(pdf.name, len(r.pages), 'pages,', ' x '.join(f'{float(v) * 25.4 / 72:.1f}' for v in (r.pages[0].mediabox.width, r.pages[0].mediabox.height)), 'mm')
