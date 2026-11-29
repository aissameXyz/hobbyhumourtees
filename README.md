# Hobby & Humour Tees website

Static multilingual site (English at /, German at /de/, Italian at /it/), served by GitHub Pages from `docs/` at https://www.hobbyhumourtees.com.

- `src/site.json`: designs (Amazon link, native-language text, tags), hobbies, gift collections, base URL, Pinterest verify code, legal_name / legal_address / contact_email
- `src/i18n.json`: translations of designs, hobbies and gift collections
- `src/guides.json`: gift guide articles (published only in their own language)
- `src/site.css`, `src/images/<design>/` (1.jpg = main photo, artwork.png = print art)
- Build: `pip install pillow && python3 build.py`, then commit `docs/`

Per-store links: add `"amazon_links": {"de": "...", "it": "...", "co.uk": "...", "com": "..."}` to a design; each language version picks its own store and falls back to `amazon`.
