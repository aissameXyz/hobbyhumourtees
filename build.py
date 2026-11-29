#!/usr/bin/env python3
"""Builds the static site from src/site.json and src/images into docs/.

Run:  python3 build.py
Change the domain: edit "base_url" in src/site.json (and docs/CNAME is written
automatically when base_url is not a github.io address), then rebuild.
"""
import json, os, shutil, html, datetime
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "docs")
cfg = json.load(open(os.path.join(SRC, "site.json"), encoding="utf-8"))
BASE = cfg["base_url"].rstrip("/")
BRAND = cfg["brand"]
TODAY = datetime.date.today().isoformat()
e = html.escape

UI = {
    "en": {"view": "View on {m}", "soon": "Coming soon to {m}", "more": "More {n} designs",
           "all": "All designs", "niche": "Niche", "available": "Available as a {p} on {m}.",
           "soon_long": "This design is being published on {m}. The link appears here as soon as it is live.",
           "artwork": "The artwork", "home": "Home", "also": "You may also like", "note": "Sold and shipped by Amazon. Prices, sizes and colours are on the product page."},
    "de": {"view": "Bei {m} ansehen", "soon": "Bald auf {m}", "more": "Mehr {n} Motive",
           "all": "Alle Motive", "niche": "Thema", "available": "Erhältlich als {p} auf {m}.",
           "soon_long": "Dieses Motiv wird gerade auf {m} veröffentlicht. Der Link erscheint hier, sobald es live ist.",
           "artwork": "Das Motiv", "home": "Startseite", "also": "Das könnte dir auch gefallen", "note": "Verkauf und Versand durch Amazon. Preise, Größen und Farben stehen auf der Produktseite."},
    "it": {"view": "Vedi su {m}", "soon": "Presto su {m}", "more": "Altre grafiche {n}",
           "all": "Tutte le grafiche", "niche": "Tema", "available": "Disponibile come {p} su {m}.",
           "soon_long": "Questa grafica è in pubblicazione su {m}. Il link apparirà qui appena sarà online.",
           "artwork": "La grafica", "home": "Home", "also": "Potrebbe piacerti anche", "note": "Venduto e spedito da Amazon. Prezzi, taglie e colori sono sulla pagina del prodotto."},
}
def ui(lang): return UI.get(lang.split("-")[0], UI["en"])

niches = {n["slug"]: n for n in cfg["niches"]}
designs = cfg["designs"]

# ---------- images ----------
def build_images():
    for d in designs:
        src = os.path.join(SRC, "images", d["img"])
        dst = os.path.join(OUT, "img", d["slug"])
        os.makedirs(dst, exist_ok=True)
        jpgs = sorted(f for f in os.listdir(src) if f.endswith(".jpg"))
        d["_imgs"] = []
        for f in jpgs:
            n = f[:-4]
            im = Image.open(os.path.join(src, f)).convert("RGB")
            w, h = im.size
            im.resize((800, int(h * 800 / w)), Image.LANCZOS).save(os.path.join(dst, f"{n}.webp"), quality=80, method=6)
            im.resize((480, int(h * 480 / w)), Image.LANCZOS).save(os.path.join(dst, f"{n}-sm.webp"), quality=78, method=6)
            im.save(os.path.join(dst, f"{n}.jpg"), quality=84, optimize=True, progressive=True)
            d["_imgs"].append((n, w, h))
        art = Image.open(os.path.join(src, "artwork.png")).convert("RGBA")
        art.thumbnail((640, 640), Image.LANCZOS)
        art.save(os.path.join(dst, "artwork.webp"), quality=85, method=6)
        d["_art"] = art.size
    logo = Image.open(os.path.join(SRC, "brand", "logo.png")).convert("RGB")
    bdir = os.path.join(OUT, "img", "brand"); os.makedirs(bdir, exist_ok=True)
    for s in (32, 180, 192, 512):
        logo.resize((s, s), Image.LANCZOS).save(os.path.join(bdir, f"logo-{s}.png"), optimize=True)
    logo.resize((320, 320), Image.LANCZOS).save(os.path.join(bdir, "logo-320.webp"), quality=85)
    # wide share image for home / niche pages
    og = Image.new("RGB", (1200, 630), (66, 3, 64))
    l = logo.resize((630, 630), Image.LANCZOS); og.paste(l, (0, 0))
    x = 640
    for d in designs[:3]:
        t = Image.open(os.path.join(SRC, "images", d["img"], "1.jpg")).convert("RGB").resize((180, 270))
        og.paste(t, (x, 180)); x += 186
    og.save(os.path.join(bdir, "share.jpg"), quality=84)

# ---------- layout ----------
CSS = """
:root{--plum:#42033f;--plum-2:#5b1257;--sun:#fdea67;--cream:#f7f0e4;--ink:#22101f;--muted:#6b5a68;--card:#fff;--line:#e7dccb}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--cream)}
img{max-width:100%;height:auto;display:block}
a{color:var(--plum)}
.wrap{max-width:1120px;margin:0 auto;padding:0 16px}
header.top{background:var(--plum);color:#fff}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:64px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:800;font-size:1.05rem;letter-spacing:.01em}
.logo img{width:40px;height:40px;border-radius:50%}
nav.main{display:flex;gap:16px;flex-wrap:wrap}
nav.main a{color:#fff;text-decoration:none;font-weight:600;font-size:.95rem;opacity:.9}
nav.main a:hover{opacity:1;text-decoration:underline;text-decoration-color:var(--sun)}
.hero{background:var(--plum);color:#fff;padding:40px 0 56px}
.hero .wrap{display:grid;grid-template-columns:1fr auto;gap:32px;align-items:center}
.hero h1{font-size:clamp(2rem,5vw,3.2rem);line-height:1.08;margin:0 0 12px;font-weight:900;letter-spacing:-.02em}
.hero h1 span{color:var(--sun)}
.hero p{font-size:1.1rem;max-width:36em;margin:0 0 20px;opacity:.92}
.hero img{width:220px;border-radius:50%}
.btn{display:inline-block;background:var(--sun);color:var(--plum);font-weight:800;padding:12px 20px;border-radius:999px;text-decoration:none;border:2px solid var(--sun)}
.btn:hover{background:#fff;border-color:#fff}
.btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.6)}
.btn.off{background:#eee4d3;border-color:#eee4d3;color:var(--muted);cursor:default}
main{padding:40px 0 56px}
h1,h2,h3{line-height:1.2;letter-spacing:-.01em}
h2.sec{font-size:1.6rem;margin:0 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:20px}
.card{background:var(--card);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;border:1px solid var(--line);display:flex;flex-direction:column;transition:transform .15s}
.card:hover{transform:translateY(-3px)}
.card .ph{aspect-ratio:2/3;background:#efe6d6}
.card .ph img{width:100%;height:100%;object-fit:cover}
.card .tx{padding:12px 14px 14px}
.card h3{font-size:1rem;margin:0 0 4px}
.card p{margin:0;font-size:.88rem;color:var(--muted)}
.tag{display:inline-block;font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--plum-2);margin-bottom:4px}
.tag.soon{color:#9a6b00}
.niches{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;margin-bottom:48px}
.niche{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px;text-decoration:none;color:inherit}
.niche img{width:56px;height:84px;object-fit:cover;border-radius:8px}
.niche b{display:block}.niche small{color:var(--muted)}
.crumbs{font-size:.88rem;color:var(--muted);margin-bottom:16px}.crumbs a{color:var(--muted)}
.prod{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:40px;align-items:start}
.gal .main{border-radius:16px;overflow:hidden;background:#efe6d6;aspect-ratio:2/3}
.gal .main img{width:100%;height:100%;object-fit:cover}
.thumbs{display:flex;gap:10px;margin-top:10px;flex-wrap:wrap}
.thumbs button{padding:0;border:2px solid transparent;border-radius:10px;overflow:hidden;width:72px;cursor:pointer;background:none}
.thumbs button[aria-current=true]{border-color:var(--plum)}
.info h1{font-size:clamp(1.7rem,4vw,2.4rem);margin:0 0 8px;font-weight:900}
.info .lead{font-size:1.1rem;color:var(--muted);margin:0 0 18px}
.info .cta{margin:22px 0 8px}
.info small.note{display:block;color:var(--muted);font-size:.82rem;margin-top:10px}
.art{margin-top:28px;background:#1d1a1f;border-radius:16px;padding:24px;text-align:center}
.art h2{color:#fff;font-size:.85rem;text-transform:uppercase;letter-spacing:.08em;margin:0 0 12px;font-weight:700}
.art img{margin:0 auto;max-height:340px;width:auto}
.prose{max-width:720px}.prose h1{font-size:2.2rem;margin-top:0}.prose h2{margin-top:2em}
.fill{background:#fff3c4;padding:0 4px;border-radius:4px}
footer{background:var(--plum);color:#e9dbe7;padding:28px 0;font-size:.88rem}
footer .wrap{display:flex;justify-content:space-between;gap:12px 16px;flex-wrap:wrap}footer .fn{flex-basis:100%;order:-1;font-size:.82rem}
footer a{color:#fff}
@media (max-width:760px){.hero .wrap{grid-template-columns:1fr}.hero img{width:120px;order:-1}.prod{grid-template-columns:1fr;gap:24px}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}nav.main{gap:12px}}
"""

def page(path, title, desc, body, lang="en", og_img=None, og_type="website", extra_head="", jsonld=None):
    depth = path.count("/")
    r = "../" * depth
    url = BASE + "/" + (path[:-10] if path.endswith("index.html") else path)
    og_img = og_img or (BASE + "/img/brand/share.jpg")
    verify = cfg.get("pinterest_domain_verify")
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
<meta property="og:locale" content="{lang.replace('-', '_') if '-' in lang else {'de':'de_DE','it':'it_IT','en':'en_US'}[lang]}">
<meta name="twitter:card" content="summary_large_image">
{('<meta name="p:domain_verify" content="' + e(verify) + '">') if verify else ''}
<meta name="theme-color" content="#42033f">
<link rel="icon" type="image/png" sizes="32x32" href="{r}img/brand/logo-32.png">
<link rel="apple-touch-icon" href="{r}img/brand/logo-180.png">
<link rel="stylesheet" href="{r}assets/site.css">
{extra_head}
{''.join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>' for j in (jsonld if isinstance(jsonld, list) else [jsonld])) if jsonld else ''}
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="{r}"><img src="{r}img/brand/logo-192.png" alt="" width="40" height="40">{e(BRAND)}</a>
<nav class="main" aria-label="Main"><a href="{r}#designs">Designs</a><a href="{r}#niches">Hobbies</a><a href="{r}about/">About</a><a href="{cfg['pinterest']}" rel="me noopener">Pinterest</a></nav>
</div></header>
"""
    foot = f"""<footer><div class="wrap">
<div>&copy; {datetime.date.today().year} {e(BRAND)}. Original designs, printed on demand and sold through Amazon.</div>
<div class="fn">{' &middot; '.join(f'<a href="{r}niches/{n["slug"]}/">{e(n["name"])}</a>' for n in cfg["niches"])}</div>
<div><a href="{r}about/">About</a> &middot; <a href="{r}legal/">Imprint &amp; privacy</a> &middot; <a href="{cfg['pinterest']}" rel="me noopener">Pinterest</a></div>
</div></footer>
</body></html>
"""
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(head + body.replace("{R}", r) + foot)
    return url

def card(d):
    u = ui(d["lang"])
    status = f'<span class="tag">{e(d["market"])}</span>' if d["amazon"] else f'<span class="tag soon">{e(u["soon"].format(m=d["market"]))}</span>'
    return f"""<a class="card" href="{{R}}designs/{d['slug']}/" lang="{d['lang']}">
<div class="ph"><img src="{{R}}img/{d['slug']}/1-sm.webp" alt="{e(d.get('alt') or d['name'])}" width="480" height="720" loading="lazy"></div>
<div class="tx">{status}<h3>{e(d['name'])}</h3><p>{e(d['summary'])}</p></div></a>"""

def build_pages():
    urls = []
    # home
    nh = "".join(f"""<a class="niche" href="{{R}}niches/{n['slug']}/"><img src="{{R}}img/{first(n['slug'])['slug']}/1-sm.webp" alt="" width="56" height="84" loading="lazy"><span><b>{e(n['name'])}</b><small>{count(n['slug'])} design{'s' if count(n['slug'])>1 else ''}</small></span></a>""" for n in cfg["niches"])
    live = [d for d in designs if d["amazon"]] + [d for d in designs if not d["amazon"]]
    body = f"""<section class="hero"><div class="wrap"><div>
<h1>Funny shirts for the hobbies <span>you actually live for.</span></h1>
<p>Darts league nights, Saturday airsoft, the allotment, the sauna, the last school bell. Original designs for niche hobbies and life moments, available on Amazon in the UK, Germany, Italy and the US.</p>
<a class="btn" href="#designs">See the designs</a> <a class="btn ghost" href="{cfg['pinterest']}" rel="me noopener">Follow on Pinterest</a>
</div><img src="{{R}}img/brand/logo-320.webp" alt="{e(BRAND)} logo" width="220" height="220"></div></section>
<main><div class="wrap">
<h2 class="sec" id="niches">Shop by hobby</h2><div class="niches">{nh}</div>
<h2 class="sec" id="designs">All designs</h2><div class="grid">{''.join(card(d) for d in live)}</div>
</div></main>"""
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "url": BASE + "/",
          "logo": BASE + "/img/brand/logo-512.png", "sameAs": [cfg["pinterest"]]}
    ld = [ld, {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": BASE + "/"}, itemlist(live)]
    urls.append(page("index.html", f"{BRAND} | Funny hobby shirts and jumpers",
                     "Original funny designs for darts, airsoft, gardening, ice fishing, sauna, retirement and graduation, available as shirts and jumpers on Amazon.",
                     body, jsonld=ld))
    # niches
    for n in cfg["niches"]:
        ds = [d for d in designs if d["niche"] == n["slug"]]
        body = f"""<main><div class="wrap">
<div class="crumbs"><a href="{{R}}">{e(ui(n['lang'])['home'])}</a> / {e(n['name'])}</div>
<div class="prose"><h1>{e(n['title'])}</h1><p>{e(n['intro'])}</p><p>{e(n.get('more',''))}</p></div>
<div class="grid" style="margin-top:24px">{''.join(card(d) for d in ds)}</div>
<p style="margin-top:40px"><a href="{{R}}#niches">&larr; {e(ui(n['lang'])['all'])}</a></p>
</div></main>"""
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": n["title"], "inLanguage": n["lang"],
              "breadcrumb": crumbs([("Home", BASE + "/"), (n["name"], f"{BASE}/niches/{n['slug']}/")])}
        ld = [ld, itemlist(ds)]
        urls.append(page(f"niches/{n['slug']}/index.html", n.get("seo_title") or f"{n['title']} | {BRAND}", n.get("seo_desc") or n["intro"][:158], body,
                         lang=n["lang"], og_img=f"{BASE}/img/{ds[0]['slug']}/1.jpg", jsonld=ld))
    # designs
    for d in designs:
        u = ui(d["lang"]); n = niches[d["niche"]]
        imgs = d["_imgs"]
        thumbs = "".join(f"""<button type="button" data-src="{{R}}img/{d['slug']}/{i[0]}.webp" aria-current="{'true' if k==0 else 'false'}" aria-label="Image {k+1}"><img src="{{R}}img/{d['slug']}/{i[0]}-sm.webp" alt="" width="72" height="108" loading="lazy"></button>""" for k, i in enumerate(imgs)) if len(imgs) > 1 else ""
        if d["amazon"]:
            cta = f"""<p>{e(u['available'].format(p=d['product'], m=d['market']))}</p>
<div class="cta"><a class="btn" href="{e(d['amazon'])}" rel="nofollow noopener" target="_blank">{e(u['view'].format(m=d['market']))}</a></div>
<small class="note">{e(u['note'])}</small>"""
        else:
            cta = f"""<p>{e(u['soon_long'].format(m=d['market']))}</p>
<div class="cta"><span class="btn off" aria-disabled="true">{e(u['soon'].format(m=d['market']))}</span></div>"""
        others = [x for x in designs if x["niche"] == d["niche"] and x is not d]
        if others:
            more = f"""<h2 class="sec" style="margin-top:48px">{e(u['more'].format(n=n['name']))}</h2><div class="grid">{''.join(card(x) for x in others)}</div>"""
        else:
            rest = [x for x in designs if x is not d and x["lang"].split("-")[0] == d["lang"].split("-")[0]]
            rest += [x for x in designs if x is not d and x not in rest]
            more = f"""<h2 class="sec" style="margin-top:48px">{e(u['also'])}</h2><div class="grid">{''.join(card(x) for x in rest[:4])}</div>"""
        body = f"""<main><div class="wrap">
<div class="crumbs"><a href="{{R}}">{e(u['home'])}</a> / <a href="{{R}}niches/{n['slug']}/">{e(n['name'])}</a> / {e(d['name'])}</div>
<div class="prod">
<div class="gal"><div class="main"><img id="mainimg" src="{{R}}img/{d['slug']}/1.webp" alt="{e(d.get('alt') or d['name'])}" width="800" height="1200" fetchpriority="high"></div><div class="thumbs">{thumbs}</div></div>
<div class="info"><span class="tag">{e(n['name'])}</span>
<h1>{e(d['name'])}</h1>
<p class="lead">{e(d['summary'])}</p>
{''.join(f'<p>{e(p)}</p>' for p in d['body'])}
{cta}
<div class="art"><h2>{e(u['artwork'])}</h2><img src="{{R}}img/{d['slug']}/artwork.webp" alt="{e(d['name'])} artwork" width="{d['_art'][0]}" height="{d['_art'][1]}" loading="lazy"></div>
</div></div>
{more}
</div></main>
<script>document.querySelectorAll('.thumbs button').forEach(b=>b.addEventListener('click',()=>{{document.getElementById('mainimg').src=b.dataset.src;document.querySelectorAll('.thumbs button').forEach(x=>x.setAttribute('aria-current',x===b));}}));</script>"""
        desc = d.get("seo_desc") or (d["summary"] + " " + d["body"][0])[:158]
        url = f"{BASE}/designs/{d['slug']}/"
        ld = {"@context": "https://schema.org", "@type": "WebPage", "name": d["name"], "inLanguage": d["lang"],
              "description": desc, "primaryImageOfPage": f"{BASE}/img/{d['slug']}/1.jpg",
              "breadcrumb": crumbs([("Home", BASE + "/"), (n["name"], f"{BASE}/niches/{n['slug']}/"), (d["name"], url)])}
        extra = f'<meta property="article:published_time" content="{TODAY}">\n<meta property="article:section" content="{e(n["name"])}">'
        extra += f'\n<link rel="preload" as="image" href="../../img/{d["slug"]}/1.webp" fetchpriority="high">'
        urls.append(page(f"designs/{d['slug']}/index.html", d.get("seo_title") or f"{d['name']} {d['product']} | {BRAND}", desc, body,
                         lang=d["lang"], og_img=f"{BASE}/img/{d['slug']}/1.jpg", og_type="article", extra_head=extra, jsonld=ld))
    # about
    body = f"""<main><div class="wrap prose">
<h1>About {e(BRAND)}</h1>
<p>{e(BRAND)} makes funny, original designs for the hobbies and life moments that big brands skip: the darts league, the allotment, the ice shack, the sauna, the airsoft field, the last day of school and the first day of retirement.</p>
<p>Every design starts from a real hobby and the jokes people in that hobby actually make. We write each design for its own country and language, so a German sauna joke stays German and a British allotment joke stays British.</p>
<h2>How it works</h2>
<p>The shirts and jumpers are printed on demand and sold and shipped by Amazon through its Merch on Demand programme. Each design page links straight to the product on the right Amazon store, where you choose the size and colour. Prices, delivery and returns are handled by Amazon.</p>
<h2>Follow along</h2>
<p>New designs land on <a href="{cfg['pinterest']}" rel="me noopener">Pinterest</a> first.</p>
</div></main>"""
    urls.append(page("about/index.html", f"About | {BRAND}", f"About {BRAND}: original funny designs for niche hobbies, printed on demand and sold through Amazon.", body))
    # legal
    email = cfg.get("contact_email") or ""
    em = f'<a href="mailto:{e(email)}">{e(email)}</a>' if email else '<span class="fill">[contact email to be added]</span>'
    body = f"""<main><div class="wrap prose">
<h1>Imprint &amp; privacy</h1>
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
    # 404
    page("404.html", f"Page not found | {BRAND}", "This page does not exist.",
         f"""<main><div class="wrap prose"><h1>Page not found</h1><p>That page has wandered off. <a href="{BASE}/">Back to all designs</a>.</p></div></main>""")
    return urls

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
def itemlist(ds):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/designs/{d['slug']}/", "name": d["name"]} for i, d in enumerate(ds)]}
def first(ns): return next(d for d in designs if d["niche"] == ns)
def count(ns): return sum(1 for d in designs if d["niche"] == ns)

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
