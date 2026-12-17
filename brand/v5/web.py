# python brand/v5/web.py   (run from the project root; needs Pillow)
# Turns the v5 photos into the web images the page loads, and rebuilds the jar grid in og-image.jpg.
from PIL import Image
K = ['kimchi', 'carrots', 'kombucha', 'kraut', 'pickles', 'kvas']

def webp(src, name, widths):
    im = Image.open(src).convert('RGB')
    for w in widths:
        im.resize((w, w * 5 // 4), Image.LANCZOS).save(f'images/{name}-{w}.webp', quality=80, method=6)

for k in K:
    webp(f'brand/v5/photos/{k}.jpg', f'hero-{k}', (448, 800))          # counter, sampler, quiz
    webp(f'image-sources/serving-v5/{k}.jpg', k, (448, 896))           # ferment bands
webp('image-sources/serving-v5/kitchen.jpg', 'maker', (448, 896))       # Packed by hand

# og-image: keep the logo half from the old preview, redo the 3 x 2 jar grid on the right
og = Image.open('image-sources/web-v4/og-image.jpg').convert('RGB')
TW, TH = 190, 315
for i, k in enumerate(K):
    im = Image.open(f'brand/v5/photos/{k}.jpg').convert('RGB')
    h = int(im.height * .84); w = h * TW // TH; x = (im.width - w) // 2; y = int(im.height * .1)
    og.paste(im.crop((x, y, x + w, y + h)).resize((TW, TH), Image.LANCZOS), (630 + i % 3 * TW, i // 3 * TH))
og.save('images/og-image.jpg', quality=86)
