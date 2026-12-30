"""The gift guessing game: reads src/gifts.txt (ideas) and src/finder.json (questions and copy) and writes its page.
The guessing itself is in src/match.js, the page behaviour in src/game.js, the look in src/game.css, the icons in src/icons/."""
import json, os, re
from html import escape as e
import worlds

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
F = json.load(open(os.path.join(SRC, "finder.json"), encoding="utf-8"))
LI = {"en": 0, "de": 1, "it": 2}
WHEN = {"birthday": "birthday", "fathers": "mum", "retirement": "retire", "graduation": "graduation", "valentines": "valentine", "winter": "xmas", "baby": "newbaby"}
NICHE = {n: k for k, o in F["opts"]["what"].items() for n in o.get("t", [])}   # hobby page slug -> interest

def gifts():
    out = []
    for block in open(os.path.join(SRC, "gifts.txt"), encoding="utf-8").read().split("\n\n"):
        ls = [l for l in block.split("\n") if l and l[0] != "#"]
        if not ls: continue
        f = [x.strip() for x in ls[0].split(";")]
        assert len(ls) == 4 and len(f) == 7, "gifts.txt: " + ls[0]
        for t in f[5].split(): assert t in F["opts"]["what"], f"gifts.txt: unknown interest {t} in {f[0]}"
        for t in f[6].split(): assert t[0] in "+!" and t[1:] in F["opts"]["when"], f"gifts.txt: unknown occasion {t} in {f[0]}"
        out.append(dict(id=f[0], icon=f[1], lv=int(f[2]), age=f[3], fl=f[4], tags=f[5].split(),
                        plus=[t[1:] for t in f[6].split() if t[0] == "+"], only=[t[1:] for t in f[6].split() if t[0] == "!"],
                        text=[[x.strip() for x in l.split(" | ")] for l in ls[1:]]))
    assert len({g["id"] for g in out}) == len(out), "gifts.txt: an id is used twice"
    return out
GIFTS = gifts()

def icons():
    """Every icon the game uses, in one file."""
    names = {g["icon"] for g in GIFTS} | {o["i"] for g in F["opts"].values() for o in g.values() if "i" in o} | {"coins"}
    out = []
    for n in sorted(names):
        s = open(os.path.join(SRC, "icons", n + ".svg"), encoding="utf-8").read()
        s = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", s).replace('opacity="0.2"', 'fill="var(--duo,#ffdf43)"')
        out.append(f'<symbol id="{n}" viewBox="0 0 256 256">{s}</symbol>')
    return '<svg xmlns="http://www.w3.org/2000/svg" fill="currentColor">' + "".join(out) + "</svg>\n"

def text(g, l): return g["text"][LI[l]]

def pick_lang(x, i):
    """[en, de, it] -> one language, everywhere in a nested structure."""
    if isinstance(x, list) and len(x) == 3 and all(isinstance(v, str) for v in x): return x[i]
    if isinstance(x, dict): return {k: (v if k in ("t", "k", "i", "s", "w") and not isinstance(v, dict) else pick_lang(v, i)) for k, v in x.items()}
    return x

def data(lang, shirts, langs, words):
    """What the browser needs, in one language."""
    c = pick_lang(F, LI[lang])
    return {"lang": lang, "ui": c["ui"], "ask": c["ask"], "opts": c["opts"], "shirts": shirts, "langs": langs, "niche": NICHE, "occasion": {"retirement": "retire", "graduation": "graduation", "new-baby": "newbaby", "anti-valentines": "valentine"}, "whenOld": WHEN, "words": words,
            "gifts": [dict(id=g["id"], icon=g["icon"], lv=g["lv"], age=g["age"], fl=g["fl"], tags=g["tags"], plus=g["plus"], only=g["only"], name=text(g, lang)[0], why=text(g, lang)[1]) for g in GIFTS]}

PARCEL = """<svg class="pk" viewBox="0 0 260 270" aria-hidden="true"><ellipse class="pk-shadow" cx="130" cy="256" rx="104" ry="11" fill="#2b0d3233"/>
<defs><clipPath id="pkb"><rect x="34" y="104" width="192" height="146" rx="10"/></clipPath></defs>
<g class="pk-all"><g class="pk-gift"><circle cx="130" cy="118" r="4"/></g><g class="pk-body"><rect x="34" y="104" width="192" height="146" rx="10" fill="#f96443"/>
<path clip-path="url(#pkb)" stroke="#ff896e" stroke-width="13" d="M-20 250L130 100M20 250L170 100M60 250L210 100M100 250L250 100M140 250L290 100M180 250L330 100"/>
<path d="M112 104H148V250H112Z" fill="#ffdf43" stroke="#430d31" stroke-width="4"/>
<rect x="34" y="104" width="192" height="146" rx="10" fill="none" stroke="#430d31" stroke-width="5"/>
<g class="pk-arm l"><path d="M36 176Q4 180 8 142" fill="none" stroke="#430d31" stroke-width="7" stroke-linecap="round"/></g><g class="pk-arm r"><path d="M224 176Q256 180 252 142" fill="none" stroke="#430d31" stroke-width="7" stroke-linecap="round"/></g>
<g class="pk-eyes"><circle cx="92" cy="164" r="24" fill="#fffdf6" stroke="#430d31" stroke-width="5"/><circle cx="168" cy="164" r="24" fill="#fffdf6" stroke="#430d31" stroke-width="5"/><g class="pk-pupils" fill="#430d31"><circle cx="92" cy="164" r="11"/><circle cx="168" cy="164" r="11"/><circle cx="96" cy="160" r="3.6" fill="#fff"/><circle cx="172" cy="160" r="3.6" fill="#fff"/></g></g>
<g fill="none" stroke="#430d31" stroke-width="6" stroke-linecap="round"><g class="pk-brows"><path d="M74 130q18 -9 34 -1M152 129q18 -8 34 1"/></g><path class="pk-smile" fill="#fffdf6" d="M100 204Q130 236 160 204Z" stroke-linejoin="round"/><path class="pk-hmm" d="M112 214q18 -12 36 0"/><ellipse class="pk-oh" cx="130" cy="214" rx="12" ry="15" fill="#430d31"/></g></g>
<g class="pk-lid"><g class="pk-bow" fill="#ffdf43" stroke="#430d31" stroke-width="5" stroke-linejoin="round"><path d="M128 74C70 84 62 22 92 24C116 26 128 56 128 74Z"/><path d="M132 74C190 84 198 22 168 24C144 26 132 56 132 74Z"/><rect x="118" y="58" width="24" height="20" rx="7"/></g><rect x="20" y="74" width="220" height="38" rx="8" fill="#ff8261" stroke="#430d31" stroke-width="5"/><path d="M109 74H151V112H109Z" fill="#ffdf43" stroke="#430d31" stroke-width="4"/></g></g></svg>"""

def ideas(lang, shirt_links):
    """All ideas as plain, readable lists: for people who would rather browse, and for the game without JavaScript."""
    i, u = LI[lang], {k: v[LI[lang]] for k, v in F["ui"].items()}
    def items(gs): return "<ul>" + "".join(f"<li><b>{e(text(g, lang)[0])}</b> {e(text(g, lang)[1])}</li>" for g in gs) + "</ul>"
    out = []
    for k, o in F["opts"]["what"].items():
        gs = sorted((g for g in GIFTS if k in g["tags"]), key=lambda g: len(g["tags"]))[:7]
        ours = "".join(f'<a class="outline" href="{h}">{e(n)}</a>' for h, n in shirt_links.get(k, []))
        out.append(f'<details name="ideas"><summary><svg aria-hidden="true"><use href="{{R}}assets/gift-icons.svg#{o["i"]}"/></svg>{e(o["n"][i])}</summary>{items(gs)}<div class="actions"><a class="pill" href="#what={k}">{e(u["playfor"])}</a>{ours}</div></details>')
    gs = [g for g in GIFTS if not g["tags"] and not g["only"] and "g" in g["fl"]]
    out.append(f'<details name="ideas"><summary><svg aria-hidden="true"><use href="{{R}}assets/gift-icons.svg#gift"/></svg>{e(u["any"])}</summary>{items(gs)}</details>')
    return "".join(out)

BY = {g["id"]: g for g in GIFTS}
AGES = {"grandma": "s", "grandpa": "s", "teen": "t", "child": "k", "baby": "b"}
for _k, _p in F["people"].items():
    for _g in _p["g"]: assert AGES.get(_k, "a") in BY[_g]["age"], f"finder.json: {_g} is not for {_k}"
for _k, _p in F["moments"].items():
    for _g in _p["g"]: assert _k in BY[_g]["plus"] + BY[_g]["only"], f"finder.json: {_g} is not for {_k}"

def face(k): return f'<svg aria-hidden="true" viewBox="0 0 100 100">{worlds.face(k)}</svg>'

def starters(lang):
    """Gift ideas by person and by occasion, as text, each with a way into the game."""
    i, u = LI[lang], {k: v[LI[lang]] for k, v in F["ui"].items()}
    names = lambda p: "<ul>" + "".join(f"<li>{e(text(BY[g], lang)[0])}</li>" for g in p["g"]) + "</ul>"
    who = "".join(f'<article><a href="#who={k}" tabindex="-1" aria-hidden="true"><svg><use href="#f-{k}"/></svg></a><div><h3><a href="#who={k}">{e(p["h"][i])}</a></h3>{names(p)}</div></article>' for k, p in F["people"].items())
    when = "".join(f'<article><div><h3><a href="#when={k}">{e(p["h"][i])}</a></h3>{names(p)}</div></article>' for k, p in F["moments"].items())
    return (f'<section class="starters" id="people"><h2>{e(u["people"])}</h2><p>{e(u["peoplep"])}</p><div>{who}</div></section>',
            f'<section class="starters when" id="occasions"><h2>{e(u["moments"])}</h2><div>{when}</div></section>')

def still():
    """The parcel as a picture, smiling, for pages without the game."""
    s = re.sub(r'<path class="pk-hmm".*?/>|<ellipse class="pk-oh".*?/>', "", PARCEL)
    return s.replace('class="pk"', 'class="parcel"').replace("pkb", "pkc")

def invite(lang, faces=False):
    """The way into the game from a blog post: a short strip, or the first question itself."""
    i, u = LI[lang], {k: v[LI[lang]] for k, v in F["ui"].items()}
    if faces:
        return (f'<div class="ask-who"><h2>{e(u["ctaw"])}</h2><div>' + "".join(f'<a href="{{F}}#who={k}">{face(k)}<span>{e(o["n"][i])}</span></a>' for k, o in F["opts"]["who"].items()) + "</div></div>")
    return f'<aside class="invite">{still()}<div><h2>{e(u["ctah"])}</h2><p>{e(u["ctap"])}</p><a class="pill" href="{{F}}">{e(u["ctab"])}</a></div></aside>'

def body(lang, shirts, langs, words, shirt_links):
    i = LI[lang]; u = {k: v[i] for k, v in F["ui"].items()}
    people, occasions = starters(lang)
    scenes = {"start": "party"} | {k: o["s"] for k, o in F["opts"]["where"].items()}
    sym = "".join(f'<symbol id="s-{s}" viewBox="0 0 640 640" preserveAspectRatio="xMidYMax slice">{worlds.scene(s)}</symbol>' for s in sorted(set(scenes.values())))
    faces = "".join(f'<symbol id="f-{k}" viewBox="0 0 100 100">{worlds.face(k)}</symbol>' for k in F["opts"]["who"])
    d = json.dumps(data(lang, shirts, langs, words), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f"""<svg width="0" height="0" class="defs" aria-hidden="true">{sym}{faces}</svg>
<section class="game" id="game">
<div class="booth"><svg class="booth-scene" aria-hidden="true"><use href="#s-party"/></svg><div class="pk-box"><div class="pop" aria-hidden="true"></div>{PARCEL}</div><div class="clues" hidden><small>{e(u['peel'])}</small><div></div></div></div>
<div class="desk"><h1 class="game-name">{e(F['title'][i])}</h1><p class="race" hidden><span><b>{len(GIFTS)}</b> {e(u['running'])}</span><span class="pile" aria-hidden="true">{'<i></i>' * 36}</span></p>
<h2 class="say" tabindex="-1">{e(F['ask']['who'][i])}</h2><div class="answers"></div><noscript><p>{e(u['nojs'])}</p></noscript>
<form class="line" hidden><label for="line">{e(u['type'])}</label><div><input id="line" maxlength="140" autocomplete="off" placeholder="{e(u['ex'])}"><button class="outline">{e(u['typego'])}</button></div><p role="status"></p></form>
<div class="steps" hidden><button type="button" class="skip">{e(u['skip'])}</button><button type="button" class="now">{e(u['now'])}</button></div></div></section>
{people}<section id="ideas"><h2>{e(u['all'].format(n=len(GIFTS)))}</h2><p>{e(u['honest'])}</p><div class="shelf">{ideas(lang, shirt_links)}</div></section>{occasions}
<section class="game-faq"><h2>{e(u['faq'])}</h2>{''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in F['faq'][lang])}</section>
<div id="paper-card"><img alt="" hidden><svg hidden><use/></svg><p></p></div>
<script type="application/json" id="data">{d}</script>"""
