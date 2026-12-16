# Map: Fermentation Station

How the project is put together. Keep this at the level of "where to look" and let the code and assets speak for the details.

## Layout

- `index.html`: the page and all its words, prices and class details.
- `styles.css`: all styling. The six ferment colors are the `.f-*` classes at the top.
- `main.js`: basket, quiz, color stripe and tab icon, workshop dates, menu, mascot and reveals.
- `images/`: the web-sized images the page loads.
- `image-sources/`: not used by the page. `brand/v4/photos/` has the current product photos, `jars-first-fill/` and `jars-2026-12/` have the first version with the new labels, `jars-before/` has the first ones with mixed jars, and `serving/` has the full-size photos used in the six sections and in "Packed by hand" (`kitchen.jpg`). `kimchi-old-jar.jpg` there is no longer used.
- `brand/board.html`: draft jar, label and campaign designs, drawn in code. `board.png` is a picture of it. `brand/v2/` has the second round, with jars rendered in Blender from `jars.py` and labels from `labels.html`. `brand/v3/` has photo mockups of the two preferred directions. **`brand/v4/` is the final design:** `labels.html` (label artwork), `jars.py` (Blender layouts), `photos/`, `cutouts/`, and `ads.py`, which renders `ads/` from `ads.html`.
- `old/`: the previous pastel version of the site.
- `.hallmark/`: a design log from the first version. The two logo PNGs in the root are the source art.

## How it flows

Each ferment has one key (`kimchi`, `carrots`, `kombucha`, `kraut`, `pickles`, `kvas`) that ties everything together: the section id, the `.f-*` class, `data-band`, `data-add`, the image names and the `FLAVORS` list in `main.js`.

Some things live in more than one place and must be changed together:

- **Prices:** the visible text, `data-price`, and the counter at the top. The sampler price is also in the empty-basket text.
- **Colors:** the `.f-*` classes and the `body[data-flavor=…]` stripe colors in `styles.css`.

Photos: full-size original in `image-sources/`, cropped to 4:5, then saved to `images/` as WebP. Ferment sections use `<name>-448.webp` and `<name>-896.webp`. The counter, sampler and quiz use `hero-<name>-448.webp` and `hero-<name>-800.webp`.

The basket is kept in `sessionStorage` for the browser tab. Nothing is sent anywhere.

## External pieces

- **Google Fonts:** Big Shoulders Display and Figtree, loaded by the page.
- **Google Flow (Nano Banana 3):** makes the serving photos, through the owner's signed-in Chrome.
- **Magnific:** made the other photos.
- **GitHub:** `Joozek3000/fermentation-station` (private).
- **Hosting:** none yet. `og:image` needs the full address once there is one.
