# Fermentation Station

A made-up online shop for fermented goods, laid out like a market counter: one deep color per ferment, big signage type and a white counter. Nothing on it is for sale.

**Open it:** double-click `index.html`. No install, no build. (It loads two Google Fonts, so it wants an internet connection to look its best.)

**Check out** works everywhere, including GitHub Pages. To collect the orders, run `py server.py` and open http://127.0.0.1:8137: it serves the page and saves each demo order to `orders.jsonl`, using nothing but Python. `py test_server.py` checks the order API.

## What is on the page

- **The counter (hero):** "Still bubbling." and six touching color columns, one jar each. Hover widens a column; clicking jumps to that ferment.
- **One band per ferment:** a full-width band in the ferment's color with the photo, the name, how long it waits, what it is good with, and a white price card with Add to basket. The card wobbles when you add.
- **Kombucha comes in three flavors:** Golden, Ginger lemon and Hibiscus. The buttons under its name swap the photo, the words, the color and the Add button. With scripting off, all three Add buttons show instead.
- **The stripe under the nav** takes the color of the band you are looking at, and so do the basket count, the tab icon and the browser bar on phones.
- **Packed by hand:** a photo of the jars being packed and a few lines about how.
- **Waiting times:** thick bars in each ferment's color.
- **Workshops:** four tickets, each showing its next real date (worked out from today, so it never goes stale).
- **Sampler:** four jars in a box, with the saving shown.
- **Quiz:** "Which ferment are you?" opens three questions; the answer takes that ferment's color.
- **Basket:** slides in from the right and is kept for the browser tab. Check out sends it to `server.py`, which saves a pretend order and shows its number (FS-1001 and up). Without the server (the page opened as a file, or on static hosting such as GitHub Pages), the browser numbers the order itself and keeps nothing else. Nothing is charged or sent anywhere.

All motion switches off for visitors who ask their device for reduced motion, and the page works with scripting off (the basket, add buttons and quiz are simply not shown).

## Files

| File | What it is |
| --- | --- |
| `index.html` | The page and all its words, prices, serving ideas and class details |
| `styles.css` | All styling. The six colors are the `.f-*` classes at the top |
| `main.js` | Basket, check out, quiz, color stripe and tab icon, workshop dates, menu, mascot, reveals |
| `campaign.html` | The campaign page: every ad, the loops, the 30-second reel, the ads out in the world, the posters and stickers, and the banners. Linked from the footer |
| `server.py` | Serves the site and the demo order API (`POST /api/orders`). Python standard library only |
| `test_server.py` | Checks the order API: `py test_server.py` |
| `images/` | Photos, logo layers, favicon and `og-image.jpg` (the link preview) |
| `image-sources/` | Full-size originals of new photos, and the photos they replaced. Not used by the page |
| `brand/` | Jar, label and campaign designs. The labels are in `v4/`; the current jar, product photos and ads are in `v5/` |
| `docs/`, `AGENTS.md`, `CLAUDE.md` | Goal, map, decisions and rules for AI tools |
| `old/` | The previous pastel version, kept working. Safe to delete |

## Changing things

- **Prices and products:** search `index.html`. Prices are in pounds (`money()` in `main.js` writes the basket's). Each Add button carries `data-name` and `data-price`, and `server.py` reads its prices from them too (restart it after a change).
- **Colors:** the `.f-kimchi` … `.f-kvas` classes at the top of `styles.css`. `--c` is the color, `--on` is the text color on it. The nav stripe colors (`body[data-flavor=…]`) repeat them.
- **Workshops:** the four `.ticket` items in `index.html`. The next date is worked out from `data-nth` (1st to 4th Saturday).
- **Campaign:** words and layouts are in `brand/v5/ads.html`. Run `py brand/v5/ads.py` (add `--motion` for the loops, `--reel` for the 30-second reel, `--poster` for the A2 print PDFs), `py brand/v5/places.py` for the ads in the street and on a phone, and `py brand/v5/stickers.py` for the sticker sheet. Then `py brand/v5/campaign.py` from the project root refreshes `campaign.html` and `images/campaign/`. The loops and the reel need ffmpeg.
- **Photos:** replace files in `images/` and keep the names. Bands use `<name>-448`, `-896`, `-1344` and `-1792.webp` (4:5; kombucha's other flavors are `kombucha-ginger-…` and `kombucha-hibiscus-…`), the counter, sampler and quiz use `hero-<name>-448`, `-800` and `-1200.webp`. `py brand/v5/web.py` makes all of them from the full-size photos.
- **Link preview:** `og:image` in `index.html` is the full URL of `images/og-image.jpg` on GitHub Pages (https://joozek3000.github.io/fermentation-station/). Change it if the site moves.

## Good to know

- The photographs were generated with AI (Magnific and Google Nano Banana 3). Check their terms before using them on a real site.
- Prices, wait times, class times and policies are samples. The footer says the shop is made up.
- `.hallmark/` holds an old design log and the two original logo PNGs are the source art; none of them are used by the page.
