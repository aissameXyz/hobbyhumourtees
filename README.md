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
- `when`, `mood`: which designs are shown as related
- A new niche also needs a label under `choices.hobby` in `src/labels.json`, and its slug in the `t` list of the matching interest in `src/finder.json`. That is how the gift finder knows which shirt to put first.
- `print` (optional): the language of the words on the print, when it differs from `lang`
- `why` and `extra`: who would wear it, and a small thing to give with it (`en`, `de`, `it`). No invented offers, prices or reviews.

The first design in the file opens the home page. The order in the file is the order everywhere. A design without an Amazon link stays out of the slider and the finder until it has one: set `amazon` (or `buy`), and it appears there and gets its button. The print goes in `src/images/<img>/artwork.png`, no wider than 5:6 (pad taller prints). Photos `1.jpg`, `2.jpg` … are optional; without them the page leaves the photo part out.

`MOVES` in `worlds.py` gives five prints their own movement (sun, steam, snow, arrow, darts). The masks in `src/site.css` follow the pixels of those exact prints, so do not reuse them.

- `src/site.js`: slider, photo switcher, menu. Pages work without JavaScript, and visitors who ask for reduced motion get the still version.
- `src/fonts/`: `display.woff2` for headlines, `text.woff2` for everything else, both SIL Open Font License.

## The gift finder

A guessing game: a talking parcel asks up to nine questions and unwraps its guesses. It is for everyone, not only for hobbies we print.

- `src/gifts.txt`: the ideas, one block each. The top of the file explains the codes. Add an idea there and rebuild; there is nothing else to change.
- `src/finder.json`: questions, answers and copy as `[en, de, it]`. `k` holds the words that the "describe them in one line" box understands.
- `src/match.js`: the guessing, without page code. What they love counts 10, a matching occasion 5 (8 if the idea exists only for it), the wanted reaction and a full cupboard 4 each. Wrong age and over budget are ruled out. One of our shirts comes first when its hobby or occasion matches and the reader understands the print. Questions that would not change the guesses are skipped.
- `src/game.js` and `src/game.css`: the page. `finder.py` puts it together and holds the parcel. The people and rooms are in `worlds.py`.
- `src/icons/`: Phosphor Icons, duotone, MIT licence (`LICENSE.txt`). Icon names: phosphoricons.com. Copy a new one there before using it.
- Answers stay in the part of the address after `#`; the gift card text never leaves the device.
- Shop links of the general ideas are plain Amazon searches, without a referral code. Shirts without an Amazon link stay out until they have one.
- `people` and `moments` in `src/finder.json` are the lists by person and by occasion under the game (idea ids from `gifts.txt`, checked when building). `{n}` in the copy becomes the number of ideas.
- A shirt that only suits some people gets `"for": ["dad"]` in `src/site.json`.
- Blog posts can use the parcel as `"cover": "finder"`, the block `["play", ""]` (the first question, as links into the game) and `["img", [file, alt, width, height]]` for a picture in `src/images/gift-finder/`. Posts with the same `"set"` are translations of each other. Every other gift post ends with an invitation to play.
