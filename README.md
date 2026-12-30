# Hobby & Humour Tees website

Static multilingual site (English at /, German at /de/, Italian at /it/), served by GitHub Pages from `docs/` at https://www.hobbyhumourtees.com.

- `src/site.json`: designs (Amazon link, native-language text, tags), hobbies, gift collections, base URL, Pinterest verify code, legal_name / legal_address / contact_email
- `src/i18n.json`: translations of designs, hobbies and gift collections
- `src/guides.json`: gift guide articles (published only in their own language)
- `src/labels.json`: short labels, the gift finder's questions and answers, starting points (each as English, German, Italian)
- `src/site.css`, `src/images/<design>/` (1.jpg = main photo, artwork.png = print art)
- Build: `pip install pillow && python3 build.py`, then commit `docs/`

Per-store links: add `"amazon_links": {"de": "...", "it": "...", "co.uk": "...", "com": "..."}` to a design; each language version picks its own store and falls back to `amazon`.

## Look of the site

Living Prints: every print stands in an illustrated world of its own (a beach, a pub, a frozen lake). No models on the home page; the photos are on each design's page.

A design in `src/site.json` needs, next to its texts and links:

- `theme`: a scene from `SCENES` in `worlds.py` (beach, pub, lake, garden, trail, camp, cedar, bell, court, hearts, padel, sea, meadow, night, bistro, fair, fuses, chess, jigsaw, arena, theatre, party). For a new one, draw 640 x 640 SVG scenery there and keep the middle clear.
- `sky` and `color`: two six-digit hex colours, for the page and for the tile behind the print
- `quip`: the first-person joke that is the headline on the home page (translations in `src/i18n.json`)
- `who`, `when`, `mood`: gift finder answers, keys from `choices` in `src/labels.json`. The niche slug is the hobby answer, so a new niche also needs an entry under `choices.hobby`.
- `why` and `extra`: who would wear it, and a small thing to give with it (`en`, `de`, `it`). No invented offers, prices or reviews.

The first design in the file opens the home page. The order in the file is the order everywhere. A design without an Amazon link stays out of the slider and the finder until it has one: set `amazon` (or `buy`), and it appears there and gets its button. The print goes in `src/images/<img>/artwork.png`, no wider than 5:6 (pad taller prints). Photos `1.jpg`, `2.jpg` … are optional; without them the page leaves the photo part out.

`MOVES` in `worlds.py` gives five prints their own movement (sun, steam, snow, arrow, darts). The masks in `src/site.css` follow the pixels of those exact prints, so do not reuse them.

- `src/site.js`: slider, photo switcher, menu, gift finder. `src/match.js`: the finder's matching (hobby 8, occasion 4, person 2, style 1; store, garment and print language are never relaxed). Pages work without JavaScript, and visitors who ask for reduced motion get the still version.
- The finder keeps its answers in the part of the address after `#`; the gift card text never leaves the device.
- `src/fonts/`: `display.woff2` for headlines, `text.woff2` for everything else, both SIL Open Font License.
