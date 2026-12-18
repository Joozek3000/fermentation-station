# Decisions

Newest first. One entry per call that someone might question later.

## 2026-12-17: A bigger campaign and its own page

- **Decision:** the campaign grows from 12 ads to 23: a second headline for each jar, 7 ads on the serving photos, and 4 new scenes made in Google Flow (Nano Banana 3) where the warning comes true: kombucha popping its cap, kvas on a white shirt, the six jars in the fridge at night, and kimchi throwing off its lid. Each ad comes in feed, story and three banner sizes, and the 12 jar ads also come as 6-second story loops. `campaign.html` shows them all, says they are concept work and that the photos are AI-made, and is linked from the shop's footer.
- **Why:** the owner asked for more than the 12 ads and for a campaign page, and chose new headlines, animated ads, serving ads, web banners and new scenes.
- **Loops are made in code** (the rings move outward and the jar rocks), not in a video model, so they stay sharp and on brand and cost nothing to redo.
- **The first kimchi scene was redone:** Flow drew the jar taller than the v5 jar. Both tries are in `brand/v5/scenes/flow/kimchi/`.

## 2026-12-16: Demo check out on a local server

- **Decision:** Check out works. `server.py` (Python standard library, no dependencies) serves the site and saves each order to `orders.jsonl` with a number like FS-1001. There is no payment, nothing is sent anywhere, and the page still says it is a demo. The server takes names and prices from `index.html`, never from the browser, and only accepts JSON, so another site can't post orders to it.
- **Why:** the owner asked for a backend for the basket.
- **Without the server** (opened as a file, or on GitHub Pages) the browser numbers the order itself, so the demo works on static hosting too. The owner chose this over hosting the API on a separate service.
- **Rejected:** saving the basket only, Stripe test-mode checkout, and hosting it on Cloudflare, Netlify or Vercel. There is no hosting yet, so it runs locally for now.

## 2026-12-16: Artisan jar with colored lids (v5)

- **Decision:** the jar becomes compact and straight-sided with a gently rounded shoulder, after the owner's reference `jar_example.png`. The white twist-off cap becomes a ridged enamel lid in each label's accent color: pink kimchi, light blue carrots, yellow kombucha, dark green kraut, pink pickles, orange kvas. The labels don't change and stay a band around the middle. The layout is in `brand/v5/jars.py` (renders in `brand/v5/renders/`), and Google Flow (Nano Banana 3) edits the existing photos to swap in the new jar. The campaign keeps its words and layouts with the new jar cut out of those photos (`brand/v5/ads/`); its rings now follow each jar's own outline instead of one drawn jar shape.
- **Why:** the owner said the labels look modern and fun but the jar looked old-school, and that the lids should be colorful too.
- **Rejected:** a taller, slimmer mason-style jar (the owner tried it on every photo, then preferred the shorter one; the tall versions are kept in the `flow/` folders), lids in the label's main color, taller labels like the reference, and ComfyUI (its cloud subscription was inactive last time).

## 2026-12-16: Beets became Kvas, and the jars were refilled

- **Decision:** the beet product is called Kvas (full name "Beet kvas") everywhere, including its key, link and file names. The other five product photos were edited in Google Flow (Nano Banana 3) so the food looks home-fermented; jars, labels and light stayed the same.
- **Why:** the owner said the fillings looked fake, and that the beet ferment is really kvas.

## 2026-12-16: Moods and Fizz combined

- **Decision:** the labels combine a face for each ferment with bubble lettering and vibrating outlines (`brand/v4/`). Every jar has a white lid. In the campaign the jars speak, and every ad ends with "It's supposed to do that."
- **Why:** the owner liked both directions. The faces give the campaign its characters, and the lettering gives it color and energy.
- **Rejected:** plain labels with one bubble per day ("a bit meh"), and the text-only "Fair warning" labels.

## 2026-12-16: One jar and lid for the whole range (look still to be approved)

- **Decision:** every ferment gets the same jar and lid, plus a label, and there is a mock marketing campaign. The first draft (`brand/board.html`) was turned down as "a bit meh". Three new directions are in `brand/v2/board.html`, and the owner likes 1 (Moods) and 2 (Fizz). Photo mockups of both are in `brand/v3/`, and the owner still has to choose between them or combine them.
- **Mockups:** a taller jar with a slim lid is laid out in Blender (`brand/v3/jars.py`), then Magnific (free plan) turns the layout into a realistic photo.
- **How:** the jars are one 3D model in Blender (`brand/v2/jars.py`), so every jar, lid and label matches exactly. The label artwork is in `brand/v2/labels.html`.
- **Why:** the first product photos used a different jar and lid for each ferment, so they didn't look like one brand.
- **Rejected:** keeping the mixed jars. The finished kimchi serving photo shows the old jar, so it has to be redone.

## 2026-12-16: Serving photos in the ferment sections

- **Decision:** replace the jar photo in each ferment's section with the food it is good with, keeping the same jar in the background. Kimchi is done; the other five wait for the owner's approval of the style.
- **Why:** each section repeated the jar shot already shown on the counter at the top.
- **Rejected:** redoing all the jars, or redoing only the packing and workshop photos.

## 2026-12-16: Google Flow for image generation

- **Decision:** make the serving photos with Nano Banana 3 in Google Flow.
- **Why:** Comfy Cloud was the first choice, but it refused to run jobs because the subscription is inactive. Flow works with the owner's existing Google membership.
- **Rejected:** reactivating Comfy Cloud for this.

## 2026-12-17: Prices in pounds

- **Decision:** show every price in £, with the same numbers.
- **Why:** the owner asked for it; the shop reads as British.
- **Rejected:** converting the amounts.

## 2026-12-17: Kombucha in a short bottle, in three flavors

- **Decision:** a short, stubby bottle as tall as the jars, with its label at jar size, in Golden, Ginger lemon and Hibiscus. The three share one band with a flavor picker, not three bands.
- **Why:** the tall bottle looked out of scale on the counter, and three more bands would make the page much longer for one product.
- **Rejected:** keeping the tall bottle; a band per flavor.

## 2026-12-17: The counter keeps its photos and its widening hover

- **Decision:** the counter shows the jar photos and a hovered column widens, as before.
- **Why:** the owner tried animated rings around the jars (WebGL) and a hover that only lifts the jar, and preferred the original. Widening the column is a layout animation, but measured smooth: about 6 ms frames and no long frames on the dev machine.
- **Rejected:** the living rings and the lift-only hover.

## 2026-12-17: Print files

- **Decision:** A2 posters are CMYK PDFs converted with Windows' own SWOP profile (`RSWOP.icm`), with 3 mm bleed and the trim marked. The sticker sheet is an RGB vector PDF from Chrome, its cut lines on page 2.
- **Why:** no FOGRA39 profile, which UK printers usually want, is on this machine, and Chrome can't write CMYK. A printer should convert with its own profile. The jar photos are about 125 dpi at A2; the type and rings are 300 dpi.
- **Rejected:** upscaling the photos with Magnific (a paid service, not agreed for this).

## 2026-12-16: Keep the old version

- **Decision:** keep `old/` and the unused `images/grain.png`.
- **Why:** they are small, don't affect the page, and can't be recovered without git.
- **Rejected:** deleting both.
