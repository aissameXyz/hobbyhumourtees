# Hobby & Humour Tees website

Static multilingual site (English at /, German at /de/, Italian at /it/), served by GitHub Pages from `docs/` at https://www.hobbyhumourtees.com.

- `src/site.json`: designs (Amazon link, native-language text, tags), hobbies, gift collections, base URL, Pinterest verify code, legal_name / legal_address / contact_email
- `src/i18n.json`: translations of designs, hobbies and gift collections
- `src/guides.json`: gift guide articles (published only in their own language)
- `src/site.css`, `src/images/<design>/` (1.jpg = main photo, artwork.png = print art)
- Build: `pip install pillow && python3 build.py`, then commit `docs/`

Per-store links: add `"amazon_links": {"de": "...", "it": "...", "co.uk": "...", "com": "..."}` to a design; each language version picks its own store and falls back to `amazon`.

## Look of the site

Every shirt is an excuse: "Sorry, can't. It's darts night." Each design has its own colour and its model says the line.

- `src/site.json`, per design: `world` (background colour), `excuse` (`en`, `de`, `it`, under about 28 characters) and optional `scene` (number of the lifestyle photo used on the tiles).
- `src/cutouts/<img>.webp`: the studio photo (1.jpg) with its background removed, cropped to the person, transparent WebP about 1500 px high. A design without one still gets a tile but is left out of the home page picker.
- `src/fonts/`: `display.woff2` for headlines, `text.woff2` for everything else, both SIL Open Font License. Swap the file to change the font.

## Motion

`src/site.js` runs every animation; pages work without it, and visitors who ask their device for reduced motion get the still version.

- Each design has an `fx` in `site.json`: `darts`, `steam`, `mud`, `mugs`, `beans`, `fish`, `days`, `bell`, `objection` or `cupid`. A new design can reuse one or leave it out. `garment` is the shirt colour on the washing line.
- `src/fx/`: pieces cut out of the prints. `src/matter.min.js`: Matter.js 0.20 (MIT), loaded only when the falling hobby names come near the screen.
