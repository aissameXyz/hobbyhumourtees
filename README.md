# Hobby & Humour Tees website

Static site for the Hobby & Humour Tees designs, served by GitHub Pages from `docs/`.

- Content: `src/site.json` (designs, niches, Amazon links, base URL, Pinterest verify code, contact email)
- Images: `src/images/<design>/` (1.jpg is the main image, artwork.png is the print art)
- Build: `pip install pillow && python3 build.py` (rewrites `docs/`)

## Adding an Amazon link
Set `"amazon"` for the design in `src/site.json`, rebuild, commit.

## Custom domain
1. Set `"base_url"` in `src/site.json` to `https://www.yourdomain.com`, rebuild (writes `docs/CNAME`), commit.
2. DNS at the registrar: `CNAME www -> aissamexyz.github.io` and four `A @` records:
   185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
3. GitHub repo Settings > Pages > Custom domain: `www.yourdomain.com`, then tick "Enforce HTTPS".
