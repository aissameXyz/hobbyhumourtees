#!/usr/bin/env python3
"""Builds the static site from src/site.json, src/guides.json and src/images into docs/.

Run:  pip install pillow && python3 build.py
Change the domain: edit "base_url" in src/site.json (docs/CNAME is written
automatically when base_url is not a github.io address), then rebuild.
"""
import json, os, shutil, html, datetime
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "docs")
cfg = json.load(open(os.path.join(SRC, "site.json"), encoding="utf-8"))
guides = json.load(open(os.path.join(SRC, "guides.json"), encoding="utf-8"))
BASE = cfg["base_url"].rstrip("/")
BRAND = cfg["brand"]
PIN = cfg["pinterest"]
TODAY = datetime.date.today().isoformat()
e = html.escape

UI = {
    "en": {"view": "Get it on {m}", "soon": "Coming soon to {m}", "more": "More {n} designs",
           "available": "Available as a {p} on {m}.", "home": "Home", "also": "You may also like",
           "soon_long": "This design is being published on {m}. The link appears here as soon as it is live.",
           "artwork": "The artwork", "for": "Great for", "read": "Read the guide",
           "note": "Sold and shipped by Amazon. Sizes, colours and prices are on the product page."},
    "de": {"view": "Auf {m} ansehen", "soon": "Bald auf {m}", "more": "Mehr {n} Motive",
           "available": "Erhältlich als {p} auf {m}.", "home": "Startseite", "also": "Das könnte dir auch gefallen",
           "soon_long": "Dieses Motiv wird gerade auf {m} veröffentlicht. Der Link erscheint hier, sobald es live ist.",
           "artwork": "Das Motiv", "for": "Passt zu", "read": "Zum Ratgeber",
           "note": "Verkauf und Versand durch Amazon. Größen, Farben und Preise stehen auf der Produktseite."},
    "it": {"view": "Vedi su {m}", "soon": "Presto su {m}", "more": "Altre grafiche {n}",
           "available": "Disponibile come {p} su {m}.", "home": "Home", "also": "Potrebbe piacerti anche",
           "soon_long": "Questa grafica è in pubblicazione su {m}. Il link apparirà qui appena sarà online.",
           "artwork": "La grafica", "for": "Ideale per", "read": "Leggi la guida",
           "note": "Venduto e spedito da Amazon. Taglie, colori e prezzi sono sulla pagina del prodotto."},
}
def ui(lang): return UI.get(lang.split("-")[0], UI["en"])
LOCALE = {"de": "de_DE", "it": "it_IT", "en": "en_US", "en-GB": "en_GB", "en-US": "en_US"}

niches = {n["slug"]: n for n in cfg["niches"]}
designs = cfg["designs"]
by_img = {d["img"]: d for d in designs}
by_slug = {d["slug"]: d for d in designs}
gifts = cfg.get("gifts", [])
gift_by = {g["slug"]: g for g in gifts}

# ---------------------------------------------------------------- images
def build_images():
    for d in designs:
        src = os.path.join(SRC, "images", d["img"])
        dst = os.path.join(OUT, "img", d["slug"])
        os.makedirs(dst, exist_ok=True)
        d["_imgs"] = []
        for f in sorted(f for f in os.listdir(src) if f.endswith(".jpg")):
            n = f[:-4]
            im = Image.open(os.path.join(src, f)).convert("RGB")
            w, h = im.size
            im.resize((800, int(h * 800 / w)), Image.LANCZOS).save(os.path.join(dst, f"{n}.webp"), quality=80, method=6)
            im.resize((480, int(h * 480 / w)), Image.LANCZOS).save(os.path.join(dst, f"{n}-sm.webp"), quality=78, method=6)
            im.save(os.path.join(dst, f"{n}.jpg"), quality=84, optimize=True, progressive=True)
            d["_imgs"].append((n, w, h))
            if n == "1":  # round face crop for the gift finder
                W, H = im.size
                face = im.crop((int(W * .25), int(H * .01), int(W * .75), int(H * .01 + W * .5)))
                face.resize((240, 240), Image.LANCZOS).save(os.path.join(dst, "face.webp"), quality=80, method=6)
        art = Image.open(os.path.join(src, "artwork.png")).convert("RGBA")
        art.thumbnail((640, 640), Image.LANCZOS)
        art.save(os.path.join(dst, "artwork.webp"), quality=85, method=6)
        d["_art"] = art.size
    logo = Image.open(os.path.join(SRC, "brand", "logo.png")).convert("RGB")
    bdir = os.path.join(OUT, "img", "brand"); os.makedirs(bdir, exist_ok=True)
    for s in (32, 180, 192, 512):
        logo.resize((s, s), Image.LANCZOS).save(os.path.join(bdir, f"logo-{s}.png"), optimize=True)
    # wide share image: three lifestyle photos on plum
    og = Image.new("RGB", (1200, 630), (66, 3, 64))
    x = 30
    for slug in ("darts-180", "rentner-2027", "cupid-missed", "abi-2027"):
        t = Image.open(os.path.join(SRC, "images", slug, "1.jpg")).convert("RGB").resize((380, 570))
        og.paste(t, (x, 30)); x += 290
    og.save(os.path.join(bdir, "share.jpg"), quality=84)

# ---------------------------------------------------------------- styles
CSS = """
:root{--plum:#42033f;--plum-2:#6a1463;--wine:#7a1747;--sun:#fdd835;--sun-soft:#fff3b0;--cream:#fbf5ea;--ink:#1f0d1d;--muted:#6f5f6c;--line:#eadfcd;--r:18px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--cream)}
img{max-width:100%;height:auto;display:block}
a{color:var(--plum-2)}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
h1,h2,h3{line-height:1.08;letter-spacing:-.025em;font-weight:900}
.eyebrow{display:inline-block;font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--wine)}
/* header */
header.top{background:var(--plum);color:#fff;position:sticky;top:0;z-index:20}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:60px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:900;letter-spacing:-.01em}
.logo img{width:36px;height:36px;border-radius:50%}
nav.main{display:flex;gap:18px;flex-wrap:wrap}
nav.main a{color:#fff;text-decoration:none;font-weight:700;font-size:.92rem;opacity:.88}
nav.main a:hover{opacity:1;color:var(--sun)}
/* buttons */
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--sun);color:var(--plum);font-weight:900;padding:13px 22px;border-radius:999px;text-decoration:none;border:2px solid var(--sun);transition:transform .15s,box-shadow .15s}
.btn:hover{transform:translateY(-2px);box-shadow:0 6px 0 rgba(0,0,0,.18)}
.btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.55)}
.btn.dark{background:var(--plum);border-color:var(--plum);color:#fff}
.btn.off{background:#efe5d3;border-color:#efe5d3;color:var(--muted);cursor:default;transform:none;box-shadow:none}
/* hero */
.hero{background:var(--plum);color:#fff;overflow:hidden;position:relative}
.hero:before{content:"";position:absolute;left:0;top:0;bottom:0;width:22px;background:var(--sun)}
.hero .wrap{display:grid;grid-template-columns:1.05fr .95fr;gap:24px;align-items:center;padding-top:48px;padding-bottom:64px}
.hero h1{font-size:clamp(2.5rem,7vw,5.2rem);margin:12px 0 18px}
.hero h1 em{font-style:normal;color:var(--sun);display:inline-block;transform:rotate(-2deg)}
.hero p{font-size:1.15rem;max-width:32em;margin:0 0 26px;opacity:.92}
.hero .eyebrow{color:var(--sun)}
.stack{position:relative;height:520px}
.stack a{position:absolute;width:56%;border-radius:20px;overflow:hidden;box-shadow:0 24px 50px rgba(0,0,0,.45);border:6px solid #fff;transition:transform .25s}
.stack a:nth-child(1){left:0;top:40px;transform:rotate(-7deg)}
.stack a:nth-child(2){left:22%;top:0;transform:rotate(2deg);z-index:2}
.stack a:nth-child(3){right:0;top:70px;transform:rotate(8deg)}
.stack a:hover{transform:rotate(0) scale(1.04);z-index:3}
.sticker{position:absolute;z-index:4;background:var(--sun);color:var(--plum);font-weight:900;border-radius:50%;width:118px;height:118px;display:grid;place-items:center;text-align:center;font-size:.92rem;line-height:1.1;transform:rotate(-12deg);box-shadow:0 8px 0 rgba(0,0,0,.25);right:6%;bottom:10px;padding:10px}
/* marquee */
.marquee{background:var(--sun);color:var(--plum);overflow:hidden;white-space:nowrap;border-block:3px solid var(--plum)}
.marquee div{display:inline-block;padding:12px 0;font-weight:900;font-size:1.25rem;letter-spacing:.02em;animation:scroll 38s linear infinite}
.marquee span{margin:0 18px}
@keyframes scroll{to{transform:translateX(-50%)}}
@media (prefers-reduced-motion:reduce){.marquee div{animation:none}}
/* sections */
section.band{padding:64px 0}
section.band.alt{background:#fff}
.head{display:flex;justify-content:space-between;align-items:end;gap:16px;margin-bottom:24px;flex-wrap:wrap}
.head h2{font-size:clamp(1.9rem,4.5vw,3rem);margin:6px 0 0}
.head p{margin:0;color:var(--muted);max-width:34em}
/* gift finder */
.finder{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:18px}
.chip{display:flex;flex-direction:column;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:800;text-align:center}
.chip img{width:116px;height:116px;border-radius:50%;object-fit:cover;border:5px solid var(--sun);transition:transform .2s,border-color .2s;background:var(--plum)}
.chip:hover img{transform:scale(1.07) rotate(-4deg);border-color:var(--plum)}
.chip small{display:block;font-weight:600;color:var(--muted);font-size:.8rem}
.tabs{display:flex;gap:8px;margin-bottom:22px;flex-wrap:wrap}
.tabs b{font-size:.85rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);margin-right:6px;align-self:center}
/* seasonal */
.seasons{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.season{position:relative;border-radius:var(--r);overflow:hidden;min-height:330px;color:#fff;text-decoration:none;display:flex;align-items:flex-end;background:var(--plum)}
.season img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top;transition:transform .4s}
.season:hover img{transform:scale(1.05)}
.season:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(31,13,29,0) 35%,rgba(31,13,29,.88))}
.season div{position:relative;z-index:1;padding:20px}
.season h3{font-size:1.55rem;margin:4px 0 2px}
.season p{margin:0;opacity:.9;font-size:.92rem}
.pill{display:inline-block;background:var(--sun);color:var(--plum);font-weight:900;font-size:.75rem;padding:4px 10px;border-radius:999px;letter-spacing:.04em}
/* design cards */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:22px}
.card{position:relative;text-decoration:none;color:inherit;display:flex;flex-direction:column}
.card .ph{position:relative;aspect-ratio:2/3;border-radius:var(--r);overflow:hidden;background:var(--plum)}
.card .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:opacity .3s,transform .4s}
.card .ph img.art{object-fit:contain;padding:14%;opacity:0;background:#1d1a1f}
.card:hover .ph img.art{opacity:1}
.card:hover .ph img:first-child{transform:scale(1.04)}
.card .mk{position:absolute;top:12px;left:12px;z-index:2;background:#fff;color:var(--plum);font-size:.72rem;font-weight:900;padding:5px 10px;border-radius:999px;letter-spacing:.03em}
.card .mk.soon{background:var(--sun)}
.card .quip{margin:14px 0 2px;font-weight:900;font-size:1.08rem;line-height:1.25;letter-spacing:-.01em}
.card .nm{color:var(--muted);font-size:.88rem}
/* hobbies */
.hobbies{display:flex;gap:14px;overflow-x:auto;padding-bottom:10px;scroll-snap-type:x mandatory}
.hobby{flex:0 0 180px;scroll-snap-align:start;position:relative;border-radius:var(--r);overflow:hidden;aspect-ratio:3/4;text-decoration:none;color:#fff;background:var(--plum)}
.hobby img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top}
.hobby span{position:absolute;left:0;right:0;bottom:0;padding:40px 14px 14px;background:linear-gradient(180deg,transparent,rgba(31,13,29,.9));font-weight:900;font-size:1.1rem;line-height:1.15}
/* guides */
.guides{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:22px}
.gcard{display:grid;grid-template-columns:110px 1fr;gap:16px;align-items:center;background:var(--cream);border-radius:var(--r);padding:14px;text-decoration:none;color:inherit;border:1px solid var(--line);transition:transform .15s}
.gcard:hover{transform:translateY(-3px)}
.gcard img{width:110px;height:140px;object-fit:cover;object-position:top;border-radius:12px}
.gcard h3{font-size:1.12rem;margin:4px 0 0;letter-spacing:-.01em}
/* pinterest band */
.pinband{background:var(--wine);color:#fff;text-align:center;padding:56px 16px}
.pinband h2{font-size:clamp(1.8rem,4vw,2.6rem);margin:0 0 10px}
.pinband p{margin:0 auto 22px;max-width:34em;opacity:.9}
/* page header */
.phead{background:var(--plum);color:#fff;padding:40px 0 44px;position:relative}
.phead:before{content:"";position:absolute;left:0;top:0;bottom:0;width:14px;background:var(--sun)}
.phead h1{font-size:clamp(2rem,5.5vw,3.6rem);margin:8px 0 12px;max-width:16em}
.phead p{max-width:40em;margin:0;opacity:.9;font-size:1.08rem}
.phead .eyebrow{color:var(--sun)}
.crumbs{font-size:.85rem;opacity:.8;margin-bottom:8px}.crumbs a{color:#fff}
main{padding:44px 0 64px}
/* product */
.prod{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:start}
.gal .main{border-radius:22px;overflow:hidden;aspect-ratio:2/3;background:var(--plum)}
.gal .main img{width:100%;height:100%;object-fit:cover}
.thumbs{display:flex;gap:10px;margin-top:12px;flex-wrap:wrap}
.thumbs button{padding:0;border:3px solid transparent;border-radius:12px;overflow:hidden;width:74px;cursor:pointer;background:none}
.thumbs button[aria-current=true]{border-color:var(--sun)}
.info .quipbig{font-size:clamp(1.9rem,4.5vw,2.8rem);line-height:1.1;letter-spacing:-.02em;margin:10px 0 8px}
.info h1.nm{font-size:1.1rem;font-weight:700;color:var(--muted);letter-spacing:0;margin:0 0 18px}
.info .cta{margin:24px 0 8px}
.info small.note{display:block;color:var(--muted);font-size:.82rem;margin-top:10px}
.tags{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 0;padding:0;list-style:none;align-items:center}
.tags a{display:inline-block;background:#fff;border:2px solid var(--plum);color:var(--plum);font-weight:800;font-size:.85rem;padding:6px 12px;border-radius:999px;text-decoration:none}
.tags a:hover{background:var(--plum);color:#fff}
.art{margin-top:28px;background:#1d1a1f;border-radius:var(--r);padding:24px;text-align:center}
.art h2{color:#fff;font-size:.78rem;text-transform:uppercase;letter-spacing:.12em;margin:0 0 12px;font-weight:800}
.art img{margin:0 auto;max-height:340px;width:auto}
.prose{max-width:720px}.prose h2{font-size:1.8rem;margin:1.8em 0 .4em}.prose h3{font-size:1.25rem;margin:1.5em 0 .3em;letter-spacing:-.01em}
.prose p,.prose li{font-size:1.06rem}
.inline-design{display:grid;grid-template-columns:120px 1fr;gap:18px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:14px;margin:22px 0;text-decoration:none;color:inherit}
.inline-design img{width:120px;height:180px;object-fit:cover;object-position:top;border-radius:12px}
.inline-design b{font-size:1.15rem;display:block;line-height:1.2}
.inline-design span.go{display:inline-block;margin-top:8px;font-weight:800;color:var(--wine)}
.fill{background:var(--sun-soft);padding:0 4px;border-radius:4px}
.count{font-weight:900;color:var(--sun)}
.hero .wrap,.phead .wrap{padding-left:44px}
footer{background:var(--ink);color:#d9c9d6;padding:36px 0;font-size:.88rem}
footer .wrap{display:flex;justify-content:space-between;gap:12px 16px;flex-wrap:wrap}
footer .fn{flex-basis:100%;order:-1;font-size:.84rem;line-height:2}
footer a{color:#fff}
@media (max-width:820px){
 .hero .wrap{grid-template-columns:1fr;padding-top:32px;padding-bottom:40px}
 .hero:before,.phead:before{width:10px}.hero .wrap,.phead .wrap{padding-left:26px}
 .stack{height:360px;order:-1}
 .sticker{width:92px;height:92px;font-size:.78rem}
 .prod{grid-template-columns:1fr;gap:26px}
 .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
 .card .quip{font-size:.95rem}
 section.band{padding:44px 0}
 .finder{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
 .chip img{width:92px;height:92px}
 nav.main{gap:12px}nav.main a{font-size:.85rem}
 .hobby{flex-basis:150px}
}
"""

# ---------------------------------------------------------------- layout
def page(path, title, desc, body, lang="en", og_img=None, og_type="website", extra_head="", jsonld=None):
    depth = path.count("/")
    r = "../" * depth
    url = BASE + "/" + (path[:-10] if path.endswith("index.html") else path)
    og_img = og_img or (BASE + "/img/brand/share.jpg")
    verify = cfg.get("pinterest_domain_verify")
    lds = jsonld if isinstance(jsonld, list) else ([jsonld] if jsonld else [])
    head = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="{e(BRAND)}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{LOCALE.get(lang, 'en_US')}">
<meta name="twitter:card" content="summary_large_image">
{('<meta name="p:domain_verify" content="' + e(verify) + '">') if verify else ''}
<meta name="theme-color" content="#42033f">
<link rel="icon" type="image/png" sizes="32x32" href="{r}img/brand/logo-32.png">
<link rel="apple-touch-icon" href="{r}img/brand/logo-180.png">
<link rel="stylesheet" href="{r}assets/site.css">
{extra_head}
{''.join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>' for j in lds)}
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="{r}"><img src="{r}img/brand/logo-192.png" alt="" width="36" height="36">{e(BRAND)}</a>
<nav class="main" aria-label="Main"><a href="{r}#gifts">Gift finder</a><a href="{r}#designs">Designs</a><a href="{r}#guides">Guides</a><a href="{r}about/">About</a></nav>
</div></header>
"""
    nl = " &middot; ".join(f'<a href="{r}niches/{n["slug"]}/">{e(n["name"])}</a>' for n in cfg["niches"])
    gl = " &middot; ".join(f'<a href="{r}gifts/{g["slug"]}/">{e(g["title"])}</a>' for g in gifts)
    foot = f"""<footer><div class="wrap">
<div class="fn">{nl}<br>{gl}</div>
<div>&copy; {datetime.date.today().year} {e(BRAND)}. Original designs, printed on demand and sold through Amazon.</div>
<div><a href="{r}about/">About</a> &middot; <a href="{r}legal/">Imprint &amp; privacy</a> &middot; <a href="{PIN}" rel="me noopener">Pinterest</a></div>
</div></footer>
</body></html>
"""
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(head + body.replace("{R}", r) + foot)
    return url

def marker(d):
    u = ui(d["lang"])
    if d["amazon"]:
        return f'<span class="mk">{e(d["market"])}</span>'
    return f'<span class="mk soon">{e(u["soon"].format(m=d["market"]))}</span>'

def card(d, lazy=True):
    ld = ' loading="lazy"' if lazy else ''
    return f"""<a class="card" href="{{R}}designs/{d['slug']}/" lang="{d['lang']}">
<div class="ph">{marker(d)}<img src="{{R}}img/{d['slug']}/1-sm.webp" alt="{e(d.get('alt') or d['name'])}" width="480" height="720"{ld}><img class="art" src="{{R}}img/{d['slug']}/artwork.webp" alt="" width="{d['_art'][0]}" height="{d['_art'][1]}" loading="lazy"></div>
<div class="quip">{e(d.get('quip') or d['name'])}</div><div class="nm">{e(d['name'])} &middot; {e(d['product'])}</div></a>"""

def inline_design(d):
    u = ui(d["lang"])
    go = u["view"].format(m=d["market"]) if d["amazon"] else u["soon"].format(m=d["market"])
    return f"""<a class="inline-design" href="{{R}}designs/{d['slug']}/"><img src="{{R}}img/{d['slug']}/1-sm.webp" alt="{e(d.get('alt') or d['name'])}" width="120" height="180" loading="lazy"><span><b>{e(d['name'])}</b>{e(d['summary'])}<br><span class="go">&rarr; {e(go)}</span></span></a>"""

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
def itemlist(ds):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/designs/{d['slug']}/", "name": d["name"]} for i, d in enumerate(ds)]}
def in_gift(g): return [d for d in designs if g["slug"] in d.get("tags", [])]
def live_first(ds): return [d for d in ds if d["amazon"]] + [d for d in ds if not d["amazon"]]
def niche_designs(ns): return [d for d in designs if d["niche"] == ns]

# ---------------------------------------------------------------- pages
def build_pages():
    urls = []
    # ---------- home
    words = ["DARTS", "AIRSOFT", "ALLOTMENT", "SAUNA", "ICE FISHING", "ABI 2027", "RENTE 2027", "MOCK TRIAL", "CUPID MISSED"]
    mq = "".join(f"<span>{w}</span><span>&#10022;</span>" for w in words) * 2
    stack = "".join(f'<a href="{{R}}designs/{by_img[s]["slug"]}/"><img src="{{R}}img/{by_img[s]["slug"]}/1-sm.webp" alt="{e(by_img[s]["alt"])}" width="480" height="720"{" fetchpriority=\"high\"" if i==1 else ""}></a>' for i, s in enumerate(["rentner-2027", "darts-180", "cupid-missed"]))
    def chips(group):
        out = []
        for g in gifts:
            if g["group"] != group: continue
            f = by_img[g["face"]]["slug"]
            out.append(f'<a class="chip" href="{{R}}gifts/{g["slug"]}/"><img src="{{R}}img/{f}/face.webp" alt="" width="116" height="116" loading="lazy"><span>{e(g["label"])}<small>{len(in_gift(g))} design{"s" if len(in_gift(g)) != 1 else ""}</small></span></a>')
        return "".join(out)
    seasons = [
        ("valentines", "cupid-missed", "14 Feb 2027", "Anti-Valentine's", "For everyone Cupid missed.", "2027-02-14"),
        ("graduation", "abi-2027", "Spring 2027", "Abi & graduation", "The last school bell is coming.", None),
        ("retirement", "rentner-2027", "All year", "Rente 2027", "For the last day at work.", None),
        ("winter", "ice-fishing", "Now", "Winter hobbies", "Darts season, first ice, sauna nights.", None),
    ]
    sea = "".join(f"""<a class="season" href="{{R}}gifts/{g}/"><img src="{{R}}img/{by_img[img]['slug']}/1-sm.webp" alt="" width="480" height="720" loading="lazy"><div><span class="pill"{f' data-date="{dt}"' if dt else ''}>{e(when)}</span><h3>{e(t)}</h3><p>{e(p)}</p></div></a>""" for g, img, when, t, p, dt in seasons)
    hob = "".join(f'<a class="hobby" href="{{R}}niches/{n["slug"]}/"><img src="{{R}}img/{niche_designs(n["slug"])[0]["slug"]}/1-sm.webp" alt="" width="480" height="720" loading="lazy"><span>{e(n["name"])}</span></a>' for n in cfg["niches"])
    gds = "".join(f'<a class="gcard" href="{{R}}guides/{g["slug"]}/" lang="{g["lang"]}"><img src="{{R}}img/{by_img[g["cover"]]["slug"]}/1-sm.webp" alt="" width="110" height="140" loading="lazy"><span><span class="eyebrow">{e(g["kicker"])}</span><h3>{e(g["title"])}</h3></span></a>' for g in guides)
    body = f"""<section class="hero"><div class="wrap">
<div><span class="eyebrow">Hobby &amp; Humour Tees</span>
<h1>Wear the hobby. <em>Get the laugh.</em></h1>
<p>Original funny shirts and jumpers for darts nights, airsoft weekends, the allotment, the sauna, the ice shack, the last school bell and the first day of retirement.</p>
<a class="btn" href="#gifts">Find a gift</a> <a class="btn ghost" href="#designs">See all designs</a></div>
<div class="stack">{stack}<span class="sticker">10 designs<br>4 countries</span></div>
</div></section>
<div class="marquee" aria-hidden="true"><div>{mq}</div></div>
<section class="band" id="gifts"><div class="wrap">
<div class="head"><div><span class="eyebrow">Gift finder</span><h2>Who's it for?</h2></div><p>Pick the person. We'll show the jokes they'll actually wear.</p></div>
<div class="finder">{chips("who")}</div>
<div class="head" style="margin-top:44px"><div><h2 style="font-size:1.6rem">Or pick the occasion</h2></div></div>
<div class="finder">{chips("when")}</div>
</div></section>
<section class="band alt"><div class="wrap">
<div class="head"><div><span class="eyebrow">Coming up</span><h2>In season now</h2></div><p>Order a couple of weeks ahead. Amazon prints each one on demand.</p></div>
<div class="seasons">{sea}</div>
</div></section>
<section class="band" id="designs"><div class="wrap">
<div class="head"><div><span class="eyebrow">The collection</span><h2>All designs</h2></div><p>Hover (or tap) a photo to see the artwork.</p></div>
<div class="grid">{''.join(card(d) for d in live_first(designs))}</div>
</div></section>
<section class="band alt"><div class="wrap">
<div class="head"><div><span class="eyebrow">Browse</span><h2>By hobby</h2></div></div>
<div class="hobbies">{hob}</div>
</div></section>
<section class="band" id="guides"><div class="wrap">
<div class="head"><div><span class="eyebrow">Ratgeber &middot; Guides</span><h2>Gift guides</h2></div><p>Honest, useful ideas for the hobbies we design for.</p></div>
<div class="guides">{gds}</div>
</div></section>
<section class="pinband"><h2>New designs land on Pinterest first</h2><p>Follow along for new hobbies, seasonal drops and the photos behind each design.</p><a class="btn" href="{PIN}" rel="me noopener">Follow on Pinterest</a></section>
<script>document.querySelectorAll('[data-date]').forEach(el=>{{const d=Math.ceil((new Date(el.dataset.date)-new Date())/864e5);if(d>0&&d<120)el.textContent='In '+d+' days';}});</script>"""
    ld = [{"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "url": BASE + "/",
           "logo": BASE + "/img/brand/logo-512.png", "sameAs": [PIN]},
          {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": BASE + "/"},
          itemlist(live_first(designs))]
    urls.append(page("index.html", f"{BRAND} | Funny hobby shirts and gift ideas",
                     "Funny shirts and jumpers for darts, airsoft, allotment, ice fishing, sauna, retirement and graduation. Find a gift by person or occasion.",
                     body, jsonld=ld, extra_head='<link rel="preload" as="image" href="img/im-only-here-for-the-180s/1-sm.webp">'))

    # ---------- niches
    for n in cfg["niches"]:
        ds = niche_designs(n["slug"])
        u = ui(n["lang"])
        body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{R}}">{e(u['home'])}</a> / {e(n['name'])}</div>
<span class="eyebrow">{e(n['name'])}</span><h1>{e(n['title'])}</h1><p>{e(n['intro'])}</p></div></div>
<main><div class="wrap">
<div class="grid">{''.join(card(d, lazy=False) for d in ds)}</div>
<div class="prose" style="margin-top:36px"><p>{e(n.get('more', ''))}</p></div>
</div></main>"""
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": n["title"], "inLanguage": n["lang"],
               "breadcrumb": crumbs([("Home", BASE + "/"), (n["name"], f"{BASE}/niches/{n['slug']}/")])}, itemlist(ds)]
        urls.append(page(f"niches/{n['slug']}/index.html", n.get("seo_title") or f"{n['title']} | {BRAND}",
                         n.get("seo_desc") or n["intro"][:158], body, lang=n["lang"],
                         og_img=f"{BASE}/img/{ds[0]['slug']}/1.jpg", jsonld=ld))

    # ---------- gift collections
    for g in gifts:
        ds = live_first(in_gift(g))
        dt = f' data-date="{g["date"]}"' if g.get("date") else ""
        body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{R}}">Home</a> / <a href="{{R}}#gifts">Gift finder</a> / {e(g['label'])}</div>
<span class="eyebrow"{dt}>Gift finder</span><h1>{e(g['title'])}</h1><p>{e(g['intro'])}</p></div></div>
<main><div class="wrap"><div class="grid">{''.join(card(d, lazy=False) for d in ds)}</div>
<p style="margin-top:36px"><a class="btn dark" href="{{R}}#gifts">&larr; More gift ideas</a></p></div></main>"""
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": g["title"],
               "breadcrumb": crumbs([("Home", BASE + "/"), (g["label"], f"{BASE}/gifts/{g['slug']}/")])}, itemlist(ds)]
        urls.append(page(f"gifts/{g['slug']}/index.html", f"{g['title']} | {BRAND}", g["intro"][:158], body,
                         og_img=f"{BASE}/img/{ds[0]['slug']}/1.jpg", jsonld=ld))

    # ---------- designs
    for d in designs:
        u = ui(d["lang"]); n = niches[d["niche"]]
        imgs = d["_imgs"]
        thumbs = "".join(f"""<button type="button" data-src="{{R}}img/{d['slug']}/{i[0]}.webp" aria-current="{'true' if k == 0 else 'false'}" aria-label="Image {k + 1}"><img src="{{R}}img/{d['slug']}/{i[0]}-sm.webp" alt="" width="74" height="111" loading="lazy"></button>""" for k, i in enumerate(imgs)) if len(imgs) > 1 else ""
        if d["amazon"]:
            cta = f"""<p>{e(u['available'].format(p=d['product'], m=d['market']))}</p>
<div class="cta"><a class="btn" href="{e(d['amazon'])}" rel="nofollow noopener" target="_blank">{e(u['view'].format(m=d['market']))} &rarr;</a></div>
<small class="note">{e(u['note'])}</small>"""
        else:
            cta = f"""<p>{e(u['soon_long'].format(m=d['market']))}</p>
<div class="cta"><span class="btn off" aria-disabled="true">{e(u['soon'].format(m=d['market']))}</span></div>"""
        tl = [f'<li><a href="{{R}}gifts/{t}/">{e(gift_by[t]["label"])}</a></li>' for t in d.get("tags", []) if t in gift_by]
        tags = f'<ul class="tags"><li><b>{e(u["for"])}:</b></li>{"".join(tl)}</ul>' if tl else ""
        gl = [g for g in guides if d["slug"] in g["designs"]]
        guide_link = "".join(f'<p style="margin-top:18px"><a href="{{R}}guides/{g["slug"]}/"><b>{e(u["read"])}:</b> {e(g["title"])}</a></p>' for g in gl)
        others = [x for x in designs if x["niche"] == d["niche"] and x is not d]
        if others:
            htitle, rest = u["more"].format(n=n["name"]), others
        else:
            rest = [x for x in designs if x is not d and x["lang"].split("-")[0] == d["lang"].split("-")[0]]
            rest += [x for x in designs if x is not d and x not in rest]
            htitle, rest = u["also"], rest[:4]
        more = f"""<section class="band alt" style="margin-top:56px"><div class="wrap"><div class="head"><h2>{e(htitle)}</h2></div><div class="grid">{''.join(card(x) for x in rest)}</div></div></section>"""
        body = f"""<main><div class="wrap">
<div class="crumbs" style="opacity:1;color:var(--muted)"><a style="color:var(--muted)" href="{{R}}">{e(u['home'])}</a> / <a style="color:var(--muted)" href="{{R}}niches/{n['slug']}/">{e(n['name'])}</a> / {e(d['name'])}</div>
<div class="prod">
<div class="gal"><div class="main"><img id="mainimg" src="{{R}}img/{d['slug']}/1.webp" alt="{e(d.get('alt') or d['name'])}" width="800" height="1200" fetchpriority="high"></div><div class="thumbs">{thumbs}</div></div>
<div class="info"><span class="eyebrow">{e(n['name'])} &middot; {e(d['product'])}</span>
<p class="quipbig"><b>{e(d.get('quip') or d['summary'])}</b></p>
<h1 class="nm">{e(d['name'])}</h1>
{''.join(f'<p>{e(p)}</p>' for p in d['body'])}
{cta}
{tags}
{guide_link}
<div class="art"><h2>{e(u['artwork'])}</h2><img src="{{R}}img/{d['slug']}/artwork.webp" alt="{e(d['name'])} artwork" width="{d['_art'][0]}" height="{d['_art'][1]}" loading="lazy"></div>
</div></div></div></main>
{more}
<script>document.querySelectorAll('.thumbs button').forEach(b=>b.addEventListener('click',()=>{{document.getElementById('mainimg').src=b.dataset.src;document.querySelectorAll('.thumbs button').forEach(x=>x.setAttribute('aria-current',x===b));}}));</script>"""
        desc = d.get("seo_desc") or (d["summary"] + " " + d["body"][0])[:158]
        url = f"{BASE}/designs/{d['slug']}/"
        ld = {"@context": "https://schema.org", "@type": "WebPage", "name": d["name"], "inLanguage": d["lang"],
              "description": desc, "primaryImageOfPage": f"{BASE}/img/{d['slug']}/1.jpg",
              "breadcrumb": crumbs([("Home", BASE + "/"), (n["name"], f"{BASE}/niches/{n['slug']}/"), (d["name"], url)])}
        extra = (f'<meta property="article:published_time" content="{TODAY}">\n<meta property="article:section" content="{e(n["name"])}">'
                 f'\n<link rel="preload" as="image" href="../../img/{d["slug"]}/1.webp" fetchpriority="high">')
        urls.append(page(f"designs/{d['slug']}/index.html", d.get("seo_title") or f"{d['name']} {d['product']} | {BRAND}", desc, body,
                         lang=d["lang"], og_img=f"{BASE}/img/{d['slug']}/1.jpg", og_type="article", extra_head=extra, jsonld=ld))

    # ---------- guides
    for g in guides:
        u = ui(g["lang"])
        parts = []
        for b in g["blocks"]:
            k, v = b[0], b[1]
            if k == "p": parts.append(f"<p>{e(v)}</p>")
            elif k == "h2": parts.append(f"<h2>{e(v)}</h2>")
            elif k == "h3": parts.append(f"<h3>{e(v)}</h3>")
            elif k == "ul": parts.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul>")
            elif k == "design": parts.append(inline_design(by_slug[v]))
        cover = by_img[g["cover"]]
        body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{R}}">{e(u['home'])}</a> / <a href="{{R}}#guides">Guides</a></div>
<span class="eyebrow">{e(g['kicker'])}</span><h1>{e(g['title'])}</h1></div></div>
<main><div class="wrap prose">{''.join(parts)}</div></main>"""
        url = f"{BASE}/guides/{g['slug']}/"
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "inLanguage": g["lang"],
               "description": g["desc"], "image": f"{BASE}/img/{cover['slug']}/1.jpg", "datePublished": TODAY,
               "author": {"@type": "Organization", "name": BRAND}, "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": BASE + "/img/brand/logo-512.png"}},
               "mainEntityOfPage": url},
              {"@context": "https://schema.org", **crumbs([("Home", BASE + "/"), (g["title"], url)])}]
        extra = f'<meta property="article:published_time" content="{TODAY}">'
        urls.append(page(f"guides/{g['slug']}/index.html", g["title"], g["desc"], body, lang=g["lang"],
                         og_img=f"{BASE}/img/{cover['slug']}/1.jpg", og_type="article", extra_head=extra, jsonld=ld))

    # ---------- about
    body = f"""<div class="phead"><div class="wrap"><span class="eyebrow">About</span><h1>Jokes from inside the hobby.</h1><p>{e(BRAND)} makes funny, original designs for the hobbies and life moments big brands skip.</p></div></div>
<main><div class="wrap prose">
<p>The darts league, the allotment, the ice shack, the sauna, the airsoft field, the last day of school and the first day of retirement. Every design starts from a real hobby and the jokes people in that hobby actually make.</p>
<p>We write each design for its own country and language, so a German sauna joke stays German and a British allotment joke stays British.</p>
<h2>How it works</h2>
<p>The shirts and jumpers are printed on demand and sold and shipped by Amazon through its Merch on Demand programme. Each design page links straight to the right Amazon store, where you choose the size and colour. Prices, delivery and returns are handled by Amazon.</p>
<h2>Follow along</h2>
<p>New designs land on <a href="{PIN}" rel="me noopener">Pinterest</a> first.</p>
</div></main>"""
    urls.append(page("about/index.html", f"About | {BRAND}", f"About {BRAND}: original funny designs for niche hobbies, printed on demand and sold through Amazon.", body))

    # ---------- legal
    email = cfg.get("contact_email") or ""
    em = f'<a href="mailto:{e(email)}">{e(email)}</a>' if email else '<span class="fill">[contact email to be added]</span>'
    body = f"""<div class="phead"><div class="wrap"><h1>Imprint &amp; privacy</h1></div></div>
<main><div class="wrap prose">
<h2>Imprint / Impressum</h2>
<p>Responsible for the content of this website:<br>
<span class="fill">[Full name]</span><br>
<span class="fill">[Postal address, Morocco]</span><br>
Email: {em}</p>
<p>{e(BRAND)} is a design label. Products are sold and shipped by Amazon, which is the seller of record and is responsible for orders, payment, delivery and returns.</p>
<h2>Privacy</h2>
<p>This website does not use cookies, analytics, advertising trackers or contact forms, and it does not collect personal data from you.</p>
<p><b>Hosting.</b> The site is hosted on GitHub Pages (GitHub, Inc., USA). When you open a page, GitHub processes technical data such as your IP address in server logs to deliver the site and keep it secure. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub Privacy Statement</a>.</p>
<p><b>Links to Amazon and Pinterest.</b> Buttons on this site link to Amazon product pages and to Pinterest. Once you follow a link, the privacy policy of that site applies. The links are plain links, not affiliate links.</p>
<p><b>Your rights.</b> If you have a question about your data, write to the email address above.</p>
<h2>Trademarks</h2>
<p>Amazon is a trademark of Amazon.com, Inc. or its affiliates. {e(BRAND)} is not affiliated with or endorsed by Amazon or Pinterest. All designs on this site are original artwork.</p>
<p><small>Last updated {TODAY}.</small></p>
</div></main>"""
    urls.append(page("legal/index.html", f"Imprint & privacy | {BRAND}", f"Imprint and privacy information for {BRAND}.", body))
    page("404.html", f"Page not found | {BRAND}", "This page does not exist.",
         f"""<div class="phead"><div class="wrap"><h1>Page not found</h1><p>That page has wandered off to the allotment.</p></div></div><main><div class="wrap"><a class="btn dark" href="{BASE}/">Back to all designs</a></div></main>""")
    return urls

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    open(os.path.join(OUT, "assets", "site.css"), "w").write(CSS.strip())
    build_images()
    urls = build_pages()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    bys = {f"{BASE}/designs/{d['slug']}/": d for d in designs}
    for u in urls:
        d = bys.get(u)
        imgs = "".join(f"<image:image><image:loc>{BASE}/img/{d['slug']}/{i[0]}.jpg</image:loc></image:image>" for i in d["_imgs"]) if d else ""
        sm.append(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod>{imgs}</url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    host = BASE.split("//", 1)[1].split("/")[0]
    if not host.endswith("github.io"):
        open(os.path.join(OUT, "CNAME"), "w").write(host + "\n")
    print(f"Built {len(urls)} pages into docs/")

if __name__ == "__main__":
    main()
