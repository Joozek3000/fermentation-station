# Decisions

Newest first. One entry per call that someone might question later.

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

## 2026-12-16: Keep the old version

- **Decision:** keep `old/` and the unused `images/grain.png`.
- **Why:** they are small, don't affect the page, and can't be recovered without git.
- **Rejected:** deleting both.
