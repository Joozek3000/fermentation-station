# Map: Fermentation Station

How the project is put together. Keep this at the level of "where to look" and let the code and assets speak for the details.

## Layout

- `index.html`: the page and all its words, prices and class details.
- `styles.css`: all styling. The six ferment colors are the `.f-*` classes at the top.
- `main.js`: basket, check out, quiz, color stripe and tab icon, workshop dates, menu, mascot and reveals.
- `campaign.html`: the campaign page, a gallery of every ad. The part between its `BEGIN gallery` and `END gallery` comments is written by `brand/v5/campaign.py`, so edit the script, not that part. It shares `styles.css` (the `campaign page` block) and needs no `main.js`.
- `server.py`: serves the folder at http://127.0.0.1:8137 and takes demo orders at `POST /api/orders`. `test_server.py` checks it.
- `images/`: the web-sized images the page loads.
- `image-sources/`: not used by the page. `brand/v5/photos/` has the current product photos, `serving-v5/` has the current serving photos and "Packed by hand" (`kitchen.jpg`) with the v5 jar, `web-v4/` has the web images and link preview they replaced, `jars-first-fill/` and `jars-2026-12/` have the first version with the new labels, `jars-before/` has the first ones with mixed jars, and `serving/` has the serving photos with the v4 jar. `kimchi-old-jar.jpg` there is no longer used.
- `brand/board.html`: draft jar, label and campaign designs, drawn in code. `board.png` is a picture of it. `brand/v2/` has the second round, with jars rendered in Blender from `jars.py` and labels from `labels.html`. `brand/v3/` has photo mockups of the two preferred directions. `brand/v4/` has the label artwork (`labels.html`, `tex/`), the v4 jar photos, `cutouts/`, and the v4 campaign (`ads.py` renders `ads/` from `ads.html`). **`brand/v5/` is the current jar:** the v4 labels on a compact, straight-sided jar with a lid in each label's accent color. `jars.py` lays it out in Blender, `photos/` has the Flow edits used on the page (`flow/` keeps every variant), `web.py` makes the web images, `cutouts.py` cuts the jars out of the photos, and `ads.py` renders the current campaign into `ads/` from `ads.html`: 12 jar ads (two headlines per ferment), 7 serving ads on the photos in `image-sources/serving-v5/`, and 4 scene ads on the Flow photos in `scenes/` (`scenes/flow/` keeps every variant). Each comes as feed 1080x1350, story 1080x1920 and banners `wide` 1200x628, `mrec` 300x250 and `leader` 728x90. `py ads.py --motion` makes 6-second story loops of the jar ads in `ads/motion/`, `--reel` cuts them with two title cards into `ads/motion/reel-30s.mp4`, and `--poster` writes A2 print PDFs to `ads/print/` (needs ffmpeg). `places.py` puts the real ads into the Flow scenes in `places/flow/` (a bus shelter, a billboard, a phone with the made-up feed in `places/feed.html`) by keying their green panels. `stickers.py` lays out the faces from `brand/v4/labels.html?sticker=i` as an A4 die-cut sheet in `print/`. `campaign.py` then copies them at web size to `images/campaign/` and writes the gallery into `campaign.html`. `campaign-board.jpg` shows the 12 jar ads. These scripts need numpy and scipy as well as Pillow: run them with `py`, because `python` here can resolve to another tool's virtual environment.
- `old/`: the previous pastel version of the site.
- `.hallmark/`: a design log from the first version. The two logo PNGs in the root are the source art.

## How it flows

Each ferment has one key (`kimchi`, `carrots`, `kombucha`, `kraut`, `pickles`, `kvas`) that ties everything together: the section id, the `.f-*` class, `data-band`, `data-add`, the image names and the `FLAVORS` list in `main.js`.

Some things live in more than one place and must be changed together:

- **Prices:** the visible text, `data-price`, and the counter at the top. The sampler price is also in the empty-basket text.
- **Colors:** the `.f-*` classes and the `body[data-flavor=…]` stripe colors in `styles.css`.
- **Kombucha's flavors:** one band with a picker. Each flavor has a `data-pick` button (its words in `data-` attributes), an Add button (`data-add` `kombucha`, `kombucha-ginger`, `kombucha-hibiscus`, tied to the picker by `data-for`), a color class (`.f-kombucha`, `.f-ginger`, `.f-hibiscus`) and photos named after it.

Photos: full-size original in `brand/v5/photos/` or `image-sources/`, 4:5, then saved to `images/` as WebP by `py brand/v5/web.py`, which also rebuilds the jars in `og-image.jpg`. Ferment sections use `<name>-448` to `-1792.webp`. The counter, sampler and quiz use `hero-<name>-448` to `-1200.webp`.

The basket is kept in `sessionStorage` for the browser tab. Check out posts the ids and quantities to `server.py`, which prices them from the `data-add` buttons in `index.html` (read at start-up) and appends the order to `orders.jsonl`, which git ignores. When nothing answers as `server.py` would, the browser makes the order itself, numbering it from a counter in `localStorage` (`fs-demo-orders`). Nothing is charged or sent anywhere else.

## External pieces

- **Google Fonts:** Big Shoulders Display and Figtree, loaded by the page.
- **Google Flow (Nano Banana 3):** makes the serving photos, through the owner's signed-in Chrome.
- **Magnific:** made the other photos.
- **GitHub:** `Joozek3000/fermentation-station` (private).
- **Hosting:** GitHub Pages from `main` at https://joozek3000.github.io/fermentation-station/ (`og:image` in `index.html` points there). `.nojekyll` stops GitHub running Jekyll, which would trip over the `{{…}}` placeholders in the docs. Static hosting such as GitHub Pages runs everything, with check out numbering orders in the browser. Orders are only collected where `server.py` (or a port of its one endpoint) runs.
