# py brand/v5/campaign.py   (run from the project root after ads.py; needs Pillow and ffmpeg)
# Builds the campaign page: web-sized copies of the ads in images/campaign/, and the gallery in campaign.html between its BEGIN and END marks.
# It also picks up the reel (ads.py --reel), the ads out in the world (places.py), the posters (ads.py --poster) and the sticker sheet (stickers.py).
# The ads' names and words come from ads.html, so a new or reworded ad only needs ads.py and then this.
import re, html, subprocess, pathlib
from PIL import Image
A, OUT, PAGE = pathlib.Path('brand/v5/ads'), pathlib.Path('images/campaign'), pathlib.Path('campaign.html')
OUT.mkdir(exist_ok=True)
src = pathlib.Path('brand/v5/ads.html').read_text(encoding='utf-8')
block = lambda name: src.split(f'const {name}=')[1].split(';')[0]
WORDS = {a or b: re.findall(r"'([^']*)'", inner) for a, b, inner in re.findall(r"(?:'([\w-]+)'|\b(\w+)):\[(\[[^\]]*\](?:,\[[^\]]*\])*)\]", block('LINES'))}
WORDS |= {n: re.findall(r"'([^']*)'", ls) for n, ls in re.findall(r"'([\w-]+)':\{k:'\w+'.*?lines:\[([^\]]*)\]\}", block('PHOTOS'))}
JAR = {'kimchi': ('kimchi jar', 'red and pink'), 'carrots': ('ginger carrots jar', 'orange and light blue'), 'kombucha': ('kombucha bottle', 'blue and yellow'),
       'kraut': ('sauerkraut jar', 'lime and dark green'), 'pickles': ('dill pickles jar', 'green and pink'), 'kvas': ('beet kvas jar', 'plum and orange')}
PHOTO = {'serve-kimchi': 'kimchi beside a bowl of fried rice with a fried egg', 'serve-carrots': 'ginger carrots beside a plate of tacos',
         'serve-kombucha': 'kombucha beside an iced glass with lemon', 'serve-kraut': 'sauerkraut beside sausage and rye bread',
         'serve-pickles': 'dill pickles beside a cheeseburger', 'serve-kvas': 'beet kvas beside a glass on a stained napkin',
         'serve-kitchen': 'two hands packing kimchi into jars', 'scene-kombucha': 'the kombucha bottle popping its cap in a burst of foam',
         'scene-kvas': 'a white shirt splashed with kvas, the open jar beside it', 'scene-fridge': 'the six jars in an open fridge door at night',
         'scene-kimchi': 'the kimchi jar with its lid floating off as chili flakes escape'}
K = list(JAR)
NAME = {'kimchi': 'kimchi', 'carrots': 'ginger carrots', 'kombucha': 'kombucha', 'kraut': 'sauerkraut', 'pickles': 'dill pickles', 'kvas': 'beet kvas'}
PLACES = {'shelter': ('Bus shelter', 'a glass bus shelter on a wet British high street, the {} poster lit up in its case'),
          'billboard': ('Billboard', 'a billboard on the brick gable of a terraced street, showing the {} banner'),
          'phone': ('Phone', 'a hand holding a phone over a café table, scrolling past the {} ad as a sponsored post')}
done = lambda n: (A / f'{n}-feed.png').exists()

def say(n):                               # the headline in sentence case
    s = re.sub(r'(^|[.?!]\s+)(\w)', lambda m: m[1] + m[2].upper(), ' '.join(WORDS[n]).lower())
    return re.sub(r'\bi\b', 'I', s)
def alt(n):
    what = f'a photo of {PHOTO[n]}' if n in PHOTO else 'the {} on vibrating {} rings'.format(*JAR[n.split('-')[0]])
    return html.escape(f'Ad with {what}: “{say(n)}” It’s supposed to do that.')
def shrink(path, name, w):              # a web copy in images/campaign/, w wide; gives back its height
    im = Image.open(path); h = im.height * w // im.width
    im.convert('RGB').resize((w, h), Image.LANCZOS).save(OUT / f'{name}.webp', quality=80); return h
thumb = lambda n, f, w: shrink(A / f'{n}-{f}.png', f'{n}-{f}', w)
links = lambda pairs: ' · '.join(f'<a href="{h}">{label}</a>' for h, label in pairs)
def tile(n):
    h = thumb(n, 'feed', 540)
    return (f'<figure class="ad"><a href="brand/v5/ads/{n}-feed.png"><img src="images/campaign/{n}-feed.webp" width="540" height="{h}" loading="lazy" alt="{alt(n)}"></a>'
            f'<figcaption><b>{html.escape(say(n))}</b><span>{links([(f"brand/v5/ads/{n}-feed.png", "Feed 1080×1350"), (f"brand/v5/ads/{n}-story.png", "Story 1080×1920")])}</span></figcaption></figure>')
def loop(n):
    thumb(n, 'story', 540)                # the poster
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(A / f'motion/{n}-story.mp4'), '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '27',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', str(OUT / f'{n}-story.mp4')], check=True)
    return (f'<figure class="ad"><video src="images/campaign/{n}-story.mp4" poster="images/campaign/{n}-story.webp" width="540" height="960" muted loop playsinline preload="none" controls '
            f'aria-label="Animated story ad: {html.escape(say(n))}"></video><figcaption><b>{html.escape(say(n))}</b><span>{links([(f"brand/v5/ads/motion/{n}-story.mp4", "MP4 1080×1920")])}</span></figcaption></figure>')
def banner(n):
    h = thumb(n, 'wide', 600)
    return (f'<figure class="ad"><a href="brand/v5/ads/{n}-wide.png"><img src="images/campaign/{n}-wide.webp" width="600" height="{h}" loading="lazy" alt="{alt(n)}"></a>'
            f'<figcaption><b>{html.escape(say(n))}</b><span>{links((f"brand/v5/ads/{n}-{f}.png", label) for f, label in (("wide", "1200×628"), ("mrec", "300×250"), ("leader", "728×90")))}</span></figcaption></figure>')
def fig(href, src, w, h, alt_, title, more):
    return (f'<figure class="ad"><a href="{href}"><img src="images/campaign/{src}.webp" width="{w}" height="{h}" loading="lazy" alt="{alt_}"></a>'
            f'<figcaption><b>{title}</b><span>{more}</span></figcaption></figure>')
def place(n):
    where, k = n.split('-'); label, what = PLACES[where]; path = f'brand/v5/places/{n}.jpg'
    return fig(path, n, 600, shrink(path, n, 600), html.escape(f'Mock-up: {what.format(NAME[k])}.'), f'{label}, {NAME[k]}', links([(path, 'JPG')]))
def poster(k):
    pdf = f'brand/v5/ads/print/{k}-a2.pdf'
    return fig(pdf, f'{k}-a2', 540, shrink(A / f'print/{k}-a2.jpg', f'{k}-a2', 540), alt(k).replace('Ad with', 'A2 poster with', 1),
               html.escape(say(k)), links([(pdf, 'A2 PDF, 3 mm bleed, CMYK')]))
def stickers():
    pdf = 'brand/v5/print/stickers-a4.pdf'
    return fig(pdf, 'stickers-a4', 540, shrink('brand/v5/print/stickers-proof.jpg', 'stickers-a4', 540),
               'Sticker sheet: the six jar faces, each with its name in rings, with thin pink cut lines around them.', 'Sticker sheet', links([(pdf, 'A4 PDF: art, then cut lines')]))
def reel():
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1', '-i', str(A / 'motion/reel-30s.mp4'), '-frames:v', '1', '-vf', 'scale=540:-2', str(OUT / 'reel-30s.webp')], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(A / 'motion/reel-30s.mp4'), '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '27',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', str(OUT / 'reel-30s.mp4')], check=True)
    return (f'<figure class="ad"><video src="images/campaign/reel-30s.mp4" poster="images/campaign/reel-30s.webp" width="540" height="960" muted playsinline preload="none" controls '
            f'aria-label="The 30-second reel: a title card, then each jar ad in motion, then an end card"></video><figcaption><b>Six jars. All of them alive.</b>'
            f'<span>{links([("brand/v5/ads/motion/reel-30s.mp4", "MP4 1080×1920, 30 s")])}</span></figcaption></figure>')
def section(id, title, lead, items, kind=''):
    return (f'  <section class="wrap camp" id="{id}" aria-labelledby="{id}-t">\n    <h2 id="{id}-t">{title}</h2>\n    <p class="camp__lead">{lead}</p>\n'
            f'    <div class="camp__grid{kind}">\n      ' + '\n      '.join(items) + '\n    </div>\n  </section>\n')

jars = [n for n in K + [k + '-2' for k in K] if done(n)]
plates = [n for n in PHOTO if n.startswith('serve-') and done(n)]
scenes = [n for n in PHOTO if n.startswith('scene-') and done(n)]
moving = [n for n in jars if (A / f'motion/{n}-story.mp4').exists()]
parts = [section('jars', 'The jars talk', 'Every ferment has a face and an attitude, two lines each, and every ad ends the same way. Feed and story sizes.', [tile(n) for n in jars])]
if moving: parts.append(section('motion', 'In motion', 'Six-second loops for Stories and Reels: the rings keep coming and the jar won’t sit still.', [loop(n) for n in moving], ' camp__grid--tall'))
if (A / 'motion/reel-30s.mp4').exists(): parts.append(section('reel', 'The reel', 'Thirty seconds for Stories and Reels: a title card, four seconds of each jar, and the end card. No sound needed.', [reel()], ' camp__grid--tall'))
parts.append(section('plates', 'On the plate', 'The same voice, next to the food each ferment goes with.', [tile(n) for n in plates]))
if scenes: parts.append(section('scenes', 'Scenes', 'The things the jars warn you about, actually happening.', [tile(n) for n in scenes]))
seen = [n for w in PLACES for k in K if (pathlib.Path('brand/v5/places') / f'{w}-{k}.jpg').exists() for n in [f'{w}-{k}']]
if seen: parts.append(section('places', 'Out in the world', 'The ads where people would meet them: a bus shelter, a billboard and a phone. Mock-ups: AI-made scenes with the real ads put in.', [place(n) for n in seen], ' camp__grid--wide'))
printed = [k for k in K if (A / f'print/{k}-a2.pdf').exists()]
if printed: parts.append(section('print', 'In print', 'A2 posters ready for the printer, with 3 mm bleed, and a die-cut sticker sheet of the faces.', [poster(k) for k in printed] + [stickers()]))
parts.append(section('banners', 'Banners', 'Every headline in three web sizes: 1200×628 for link ads, 300×250 and 728×90 for display.', [banner(n) for n in jars + plates + scenes], ' camp__grid--wide'))
page = PAGE.read_text(encoding='utf-8')
a, b = '<!-- BEGIN gallery: written by brand/v5/campaign.py, edits here are overwritten -->\n', '<!-- END gallery -->'
PAGE.write_text(page.split(a)[0] + a + ''.join(parts) + b + page.split(b)[1], encoding='utf-8')
print(len(jars), 'jar ads,', len(moving), 'loops,', len(plates), 'plate ads,', len(scenes), 'scenes,', len(seen), 'places,', len(printed), 'posters')
