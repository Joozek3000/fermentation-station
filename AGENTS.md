# Fermentation Station

A made-up online shop for fermented goods, laid out like a market counter. It is a static demo site built for fun, and nothing on it is for sale. {{Who it is for and why it exists, e.g. portfolio piece, client demo, practice.}}

## Where things are

- `docs/SPEC.md` holds the goal, the reasons behind it, the maturity level and the definition of done. Read it before starting a piece of work.
- `docs/MAP.md` explains how the project is put together.
- `docs/DECISIONS.md` lists calls already made and why. Check it before reopening one, and add an entry when you make a call someone might question later.
- `README.md` describes what is on the page and how to change prices, colors, workshops and photos.

## Working here

- Plain HTML, CSS and JavaScript, plus `server.py` (Python standard library) for demo orders. No dependencies and no build step. To run it, open `index.html`, or run `py server.py`, which serves the folder at http://127.0.0.1:8137 and collects the demo orders (without it, check out numbers orders in the browser). `py test_server.py` checks the order API; there is no other test suite.
- Match the conventions of the code or assets around the change: naming, structure, comment density, file layout.
- Use sub-agents for pieces that split cleanly and need different context, such as independent research threads. Don't use them to re-check each step, because every sub-agent re-reads the project and that cost adds up fast.
- When the work is finished, check it against the definition of done in `docs/SPEC.md` and say what you checked and how. If an item can't be met, name it and say why instead of stopping quietly.

## Hard limits

- Don't stage, commit or push. A person reviews the diff and commits it. (Claude Code also enforces this in `.claude/settings.json`.)
- Don't read or print secrets such as `.env` files, keys or credentials. If a task seems to need one, stop and ask.
- Ask before deleting anything: until a file is committed, it can't be recovered. Copy a photo to `image-sources/` before replacing it.
- Image generation uses the owner's paid accounts (Google Flow, Comfy Cloud, Magnific). Agree on what will be made, and with which service, before starting.

## Setup problems

If a file, command, credential or tool mentioned here is missing, broken or fails without an error, list it under "Setup problems" in your final message. Those reports are how this setup gets fixed.
