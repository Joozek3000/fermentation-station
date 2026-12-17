# py brand/v5/campaign.py   (run from the project root after ads.py; needs Pillow and ffmpeg)
# Builds the campaign page: web-sized copies of the ads in images/campaign/, and the gallery in campaign.html between its BEGIN and END marks.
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
done = lambda n: (A / f'{n}-feed.png').exists()

def say(n):                               # the headline in sentence case
    s = re.sub(r'(^|[.?!]\s+)(\w)', lambda m: m[1] + m[2].upper(), ' '.join(WORDS[n]).lower())
    return re.sub(r'\bi\b', 'I', s)
def alt(n):
    what = f'a photo of {PHOTO[n]}' if n in PHOTO else 'the {} on vibrating {} rings'.format(*JAR[n.split('-')[0]])
    return html.escape(f'Ad with {what}: “{say(n)}” It’s supposed to do that.')
def thumb(n, f, w):
    im = Image.open(A / f'{n}-{f}.png'); h = im.height * w // im.width
    im.convert('RGB').resize((w, h), Image.LANCZOS).save(OUT / f'{n}-{f}.webp', quality=80); return h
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
def section(id, title, lead, items, kind=''):
    return (f'  <section class="wrap camp" id="{id}" aria-labelledby="{id}-t">\n    <h2 id="{id}-t">{title}</h2>\n    <p class="camp__lead">{lead}</p>\n'
            f'    <div class="camp__grid{kind}">\n      ' + '\n      '.join(items) + '\n    </div>\n  </section>\n')

jars = [n for n in K + [k + '-2' for k in K] if done(n)]
plates = [n for n in PHOTO if n.startswith('serve-') and done(n)]
scenes = [n for n in PHOTO if n.startswith('scene-') and done(n)]
moving = [n for n in jars if (A / f'motion/{n}-story.mp4').exists()]
parts = [section('jars', 'The jars talk', 'Every ferment has a face and an attitude, two lines each, and every ad ends the same way. Feed and story sizes.', [tile(n) for n in jars])]
if moving: parts.append(section('motion', 'In motion', 'Six-second loops for Stories and Reels: the rings keep coming and the jar won’t sit still.', [loop(n) for n in moving], ' camp__grid--tall'))
parts.append(section('plates', 'On the plate', 'The same voice, next to the food each ferment goes with.', [tile(n) for n in plates]))
if scenes: parts.append(section('scenes', 'Scenes', 'The things the jars warn you about, actually happening.', [tile(n) for n in scenes]))
parts.append(section('banners', 'Banners', 'Every headline in three web sizes: 1200×628 for link ads, 300×250 and 728×90 for display.', [banner(n) for n in jars + plates + scenes], ' camp__grid--wide'))
page = PAGE.read_text(encoding='utf-8')
a, b = '<!-- BEGIN gallery: written by brand/v5/campaign.py, edits here are overwritten -->\n', '<!-- END gallery -->'
PAGE.write_text(page.split(a)[0] + a + ''.join(parts) + b + page.split(b)[1], encoding='utf-8')
print(len(jars), 'jar ads,', len(moving), 'loops,', len(plates), 'plate ads,', len(scenes), 'scenes')
