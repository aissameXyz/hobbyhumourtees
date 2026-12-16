#!/usr/bin/env python3
"""Builds the multilingual static site into docs/.

Sources: src/site.json (designs, niches, gift collections, base url),
src/i18n.json (translations), src/guides.json (articles), src/site.css,
src/images/<design>/ (1.jpg main photo, more jpgs, artwork.png).

English lives at the root, German under /de/, Italian under /it/.
Run:  pip install pillow && python3 build.py
"""
import json, os, shutil, html, datetime, copy, hashlib
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "docs")
cfg = json.load(open(os.path.join(SRC, "site.json"), encoding="utf-8"))
I18N = json.load(open(os.path.join(SRC, "i18n.json"), encoding="utf-8"))
guides = json.load(open(os.path.join(SRC, "guides.json"), encoding="utf-8"))
HUBS = json.load(open(os.path.join(SRC, "hubs.json"), encoding="utf-8"))
LASTMOD_FILE = os.path.join(SRC, "lastmod.json")
BASE = cfg["base_url"].rstrip("/")
BRAND = cfg["brand"]
PIN = cfg["pinterest"]
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year
e = html.escape

LANGS = ["en", "de", "it"]
PREFIX = {"en": "", "de": "de/", "it": "it/"}
LOCALE = {"en": "en_GB", "de": "de_DE", "it": "it_IT"}
STORE_PREF = {"en": ["co.uk", "com"], "de": ["de"], "it": ["it"]}
# product names for the optional per-product "buy" list of a design
PRODUCT_NAMES = {"en": {"sweatshirt": "Sweatshirt", "tshirt": "T-shirt", "hoodie": "Hoodie"},
                 "de": {"sweatshirt": "Sweatshirt", "tshirt": "T-Shirt", "hoodie": "Hoodie"},
                 "it": {"sweatshirt": "Felpa", "tshirt": "T-shirt", "hoodie": "Felpa con cappuccio"}}
AND = {"en": "and", "de": "und", "it": "e"}
STORE_SUB = {"co.uk": {"en": "UK & Europe delivery", "de": "Lieferung UK & Europa", "it": "Spedizione UK ed Europa"},
             "com": {"en": "US & worldwide delivery", "de": "Lieferung USA & weltweit", "it": "Spedizione USA e mondo"},
             "de": {"en": "Germany & EU delivery", "de": "Lieferung Deutschland & EU", "it": "Spedizione Germania e UE"},
             "it": {"en": "Italy & EU delivery", "de": "Lieferung Italien & EU", "it": "Spedizione Italia e UE"},
             "fr": {"en": "France & EU delivery", "de": "Lieferung Frankreich & EU", "it": "Spedizione Francia e UE"},
             "es": {"en": "Spain & EU delivery", "de": "Lieferung Spanien & EU", "it": "Spedizione Spagna e UE"}}

def _tri(cols, vertical=True):
    w = 30 / len(cols)
    return "".join(f'<rect {"x" if vertical else "y"}="{i * (w if vertical else 20 / len(cols)):.2f}" {"width" if vertical else "height"}="{(w if vertical else 20 / len(cols)) + .1:.2f}" {"height" if vertical else "width"}="{20 if vertical else 30}" fill="{c}"/>' for i, c in enumerate(cols))

def _us():
    st = "".join(f'<rect y="{i * 20 / 13:.3f}" width="30" height="{20 / 13 + .02:.3f}" fill="{"#b22234" if i % 2 == 0 else "#fff"}"/>' for i in range(13))
    stars = "".join(f'<circle cx="{1.1 + c * 2.1 + (1.05 if r % 2 else 0):.2f}" cy="{1.05 + r * 1.75:.2f}" r=".42" fill="#fff"/>' for r in range(6) for c in range(6 if r % 2 == 0 else 5))
    return st + '<rect width="12.6" height="10.77" fill="#3c3b6e"/>' + stars

FLAGS = {
    "co.uk": '<clipPath id="fuk"><rect width="30" height="20"/></clipPath><g clip-path="url(#fuk)"><rect width="30" height="20" fill="#012169"/><path d="M0,0 30,20M30,0 0,20" stroke="#fff" stroke-width="4"/><path d="M0,0 30,20M30,0 0,20" stroke="#c8102e" stroke-width="1.6"/><path d="M15,0v20M0,10h30" stroke="#fff" stroke-width="6"/><path d="M15,0v20M0,10h30" stroke="#c8102e" stroke-width="3.4"/></g>',
    "com": _us(),
    "de": _tri(["#000", "#dd0000", "#ffce00"], vertical=False),
    "it": _tri(["#009246", "#fff", "#ce2b37"]),
    "fr": _tri(["#0055a4", "#fff", "#ef4135"]),
    "es": '<rect width="30" height="20" fill="#aa151b"/><rect y="5" width="30" height="10" fill="#f1bf00"/>',
}
def flag(store):
    return f'<svg class="flag" viewBox="0 0 30 20" width="42" height="28" aria-hidden="true">{FLAGS.get(store, "")}</svg>'

PICONS = {
    "sweatshirt": '<path d="M9 4h6l2 1.2 4 3.3-1.8 13.5h-2.4L16 11v13H8V11l-.8 11H4.8L3 8.5l4-3.3z" /><path d="M8 22h8M10 4c.5 1.3 3.5 1.3 4 0"/>',
    "tshirt": '<path d="M9 3h6l6 3.5-2.2 4-2.8-1.4V21H8V9.1l-2.8 1.4L3 6.5z"/><path d="M10 3c.5 1.6 3.5 1.6 4 0"/>',
    "hoodie": '<path d="M9 5c0-3 6-3 6 0l2 .8 4 3.2-1.8 13H17V11v11H7V11l-.8 11H4.8L3 9l4-3.2z"/><path d="M10 5c0 2.5 4 2.5 4 0M11 8v3M13 8v3"/>',
}
def picon(prod):
    return f'<svg class="pi" viewBox="0 0 24 25" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">{PICONS.get(prod, "")}</svg>'

T = {
 "en": dict(view="Get it on {m}", soon="Coming soon to {m}", more="More {n} designs", also="You may also like",
   available="Available as a {p} on {m}.", buy_opt="{p} on {m}", available_multi="Available on {m}. Pick your store and style:", home="Home", artwork="The artwork", forr="Great for", read="Read the guide",
   soon_long="This design is being published on {m}. The link appears here as soon as it is live.",
   note="Sold and shipped by Amazon. Sizes, colours and prices are on the product page.",
   abroad="This design is sold on {m}. Amazon ships many items abroad: check delivery to your country at checkout.",
   nav_gifts="Gift finder", nav_designs="Designs", nav_guides="Blog", nav_about="About",
   hero_h1="Wear the hobby. <em>Get the laugh.</em>",
   hero_p="Original funny shirts and jumpers for darts nights, airsoft weekends, the allotment, the sauna, the ice shack, the last school bell and the first day of retirement.",
   cta_gift="Find a gift", cta_all="See all designs", sticker="10 designs<br>4 countries",
   finder_k="Gift finder", finder_h="Who's it for?", finder_p="Pick the person. We'll show the jokes they'll actually wear.",
   occasion_h="Or pick the occasion", design1="design", designs="designs",
   season_k="Coming up", season_h="In season now", season_p="Order a couple of weeks ahead. Amazon prints each one on demand.",
   coll_k="The collection", coll_h="All designs", coll_p="Hover (or tap) a photo to see the artwork.",
   hob_k="Browse", hob_h="By hobby", guides_k="Blog", guides_h="From the blog", guides_p="Hobby tips and honest gift ideas for the hobbies we design for.", cat_gifts="Gifts", cat_hobbies="Hobbies", other_lang="In other languages", blog_title="Blog: hobby tips and gift ideas", blog_desc="Hobby tips and honest gift ideas: darts, allotment, sauna, airsoft, retirement and graduation.", all_posts="All posts", more_posts="More from the blog",
   pin_h="New designs land on Pinterest first", pin_p="Follow along for new hobbies, seasonal drops and the photos behind each design.", pin_b="Follow on Pinterest",
   more_gifts="More gift ideas", indays="In {d} days",
   s_val=("14 Feb 2027", "Anti-Valentine's", "For everyone Cupid missed."), s_grad=("Spring 2027", "Abi & graduation", "The last school bell is coming."),
   s_ret=("All year", "Retirement 2027", "For the last day at work."), s_win=("Now", "Winter hobbies", "Darts season, first ice, sauna nights."),
   title_home=f"{BRAND} | Funny hobby shirts and gift ideas",
   desc_home="Funny shirts and jumpers for darts, airsoft, allotment, ice fishing, sauna, retirement and graduation. Find a gift by person or occasion.",
   bar="This page is also available in English.", bar_go="Switch to English",
   hub_guides="{n} guides and gift ideas", hub_gifts="Gift ideas", hub_faq="{n}: questions and answers", hub_other="More hobbies", hub_all="All {n} designs, guides and gift ideas", hub_more="More about {n}", gift_guides="Gift guides", gift_hobbies="Browse these hobbies",
   notfound="Page not found", notfound_p="That page has wandered off to the allotment.", back="Back to all designs"),
 "de": dict(view="Auf {m} ansehen", soon="Bald auf {m}", more="Mehr {n} Motive", also="Das könnte dir auch gefallen",
   available="Erhältlich als {p} auf {m}.", buy_opt="{p} auf {m}", available_multi="Erhältlich auf {m}. Wähle Shop und Modell:", home="Startseite", artwork="Das Motiv", forr="Passt zu", read="Zum Ratgeber",
   soon_long="Dieses Motiv wird gerade auf {m} veröffentlicht. Der Link erscheint hier, sobald es live ist.",
   note="Verkauf und Versand durch Amazon. Größen, Farben und Preise stehen auf der Produktseite.",
   abroad="Dieses Motiv gibt es auf {m}. Amazon liefert viele Artikel ins Ausland: Prüfe die Lieferung an der Kasse.",
   nav_gifts="Geschenkfinder", nav_designs="Motive", nav_guides="Blog", nav_about="Über uns",
   hero_h1="Trag dein Hobby. <em>Ernte die Lacher.</em>",
   hero_p="Originelle, lustige Shirts und Pullover für Dartsabende, Airsoft Wochenenden, den Schrebergarten, die Sauna, das Eisangeln, die letzte Schulglocke und den ersten Tag der Rente.",
   cta_gift="Geschenk finden", cta_all="Alle Motive", sticker="10 Motive<br>4 Länder",
   finder_k="Geschenkfinder", finder_h="Für wen ist es?", finder_p="Wähle die Person. Wir zeigen die Sprüche, die sie wirklich tragen würde.",
   occasion_h="Oder wähle den Anlass", design1="Motiv", designs="Motive",
   season_k="Demnächst", season_h="Gerade gefragt", season_p="Bestelle ein, zwei Wochen vorher. Amazon druckt jedes Stück auf Bestellung.",
   coll_k="Die Kollektion", coll_h="Alle Motive", coll_p="Fahre über ein Foto (oder tippe), um das Motiv zu sehen.",
   hob_k="Entdecken", hob_h="Nach Hobby", guides_k="Blog", guides_h="Aus dem Blog", guides_p="Hobby-Tipps und ehrliche Geschenkideen für die Hobbys, für die wir gestalten.", cat_gifts="Geschenke", cat_hobbies="Hobbys", other_lang="In anderen Sprachen", blog_title="Blog: Hobby-Tipps und Geschenkideen", blog_desc="Hobby-Tipps und ehrliche Geschenkideen: Sauna, Darts, Garten, Airsoft, Rente und Abi.", all_posts="Alle Beiträge", more_posts="Mehr aus dem Blog",
   pin_h="Neue Motive gibt es zuerst auf Pinterest", pin_p="Folge uns für neue Hobbys, saisonale Motive und die Fotos hinter jedem Design.", pin_b="Auf Pinterest folgen",
   more_gifts="Mehr Geschenkideen", indays="Noch {d} Tage",
   s_val=("14. Feb 2027", "Anti-Valentinstag", "Für alle, die Amor verfehlt hat."), s_grad=("Frühjahr 2027", "Abi 2027", "Die letzte Schulglocke kommt."),
   s_ret=("Ganzjährig", "Rentner 2027", "Für den letzten Arbeitstag."), s_win=("Jetzt", "Winter Hobbys", "Darts-Saison, erstes Eis, Saunaabende."),
   title_home=f"{BRAND} | Lustige Hobby Shirts und Geschenkideen",
   desc_home="Lustige Shirts und Pullover für Darts, Airsoft, Garten, Eisangeln, Sauna, Rente 2027 und Abi 2027. Finde ein Geschenk nach Person oder Anlass.",
   bar="Diese Seite gibt es auch auf Deutsch.", bar_go="Auf Deutsch ansehen",
   hub_guides="{n}: Ratgeber und Geschenkideen", hub_gifts="Geschenkideen", hub_faq="{n}: Fragen und Antworten", hub_other="Weitere Hobbys", hub_all="Alle {n} Motive, Ratgeber und Geschenkideen", hub_more="Mehr zum Thema {n}", gift_guides="Geschenk-Ratgeber", gift_hobbies="Diese Hobbys entdecken",
   notfound="Seite nicht gefunden", notfound_p="Diese Seite ist wohl im Schrebergarten.", back="Zu allen Motiven"),
 "it": dict(view="Vedi su {m}", soon="Presto su {m}", more="Altre grafiche {n}", also="Potrebbe piacerti anche",
   available="Disponibile come {p} su {m}.", buy_opt="{p} su {m}", available_multi="Disponibile su {m}. Scegli negozio e modello:", home="Home", artwork="La grafica", forr="Ideale per", read="Leggi la guida",
   soon_long="Questa grafica è in pubblicazione su {m}. Il link apparirà qui appena sarà online.",
   note="Venduto e spedito da Amazon. Taglie, colori e prezzi sono sulla pagina del prodotto.",
   abroad="Questa grafica è in vendita su {m}. Amazon spedisce molti articoli all'estero: controlla la consegna al checkout.",
   nav_gifts="Trova regali", nav_designs="Grafiche", nav_guides="Blog", nav_about="Chi siamo",
   hero_h1="Indossa il tuo hobby. <em>Strappa una risata.</em>",
   hero_p="Magliette e felpe originali e divertenti per le serate di freccette, il softair del weekend, l'orto, la sauna, la pesca sul ghiaccio, l'ultima campanella e il primo giorno di pensione.",
   cta_gift="Trova un regalo", cta_all="Tutte le grafiche", sticker="10 grafiche<br>4 paesi",
   finder_k="Trova regali", finder_h="Per chi è?", finder_p="Scegli la persona. Ti mostriamo le battute che indosserebbe davvero.",
   occasion_h="Oppure scegli l'occasione", design1="grafica", designs="grafiche",
   season_k="In arrivo", season_h="Di stagione", season_p="Ordina con un paio di settimane di anticipo. Amazon stampa ogni pezzo su richiesta.",
   coll_k="La collezione", coll_h="Tutte le grafiche", coll_p="Passa sopra (o tocca) una foto per vedere la grafica.",
   hob_k="Esplora", hob_h="Per hobby", guides_k="Blog", guides_h="Dal blog", guides_p="Consigli sugli hobby e idee regalo oneste per gli hobby che disegniamo.", cat_gifts="Regali", cat_hobbies="Hobby", other_lang="In altre lingue", blog_title="Blog: consigli sugli hobby e idee regalo", blog_desc="Consigli sugli hobby e idee regalo: softair, freccette, orto, sauna, pensione e maturità.", all_posts="Tutti gli articoli", more_posts="Altro dal blog",
   pin_h="Le nuove grafiche arrivano prima su Pinterest", pin_p="Seguici per nuovi hobby, uscite stagionali e le foto dietro ogni grafica.", pin_b="Seguici su Pinterest",
   more_gifts="Altre idee regalo", indays="Tra {d} giorni",
   s_val=("14 feb 2027", "Anti San Valentino", "Per tutti quelli che Cupido ha mancato."), s_grad=("Primavera 2027", "Maturità 2027", "Sta per suonare l'ultima campanella."),
   s_ret=("Tutto l'anno", "Pensione 2027", "Per l'ultimo giorno di lavoro."), s_win=("Adesso", "Hobby invernali", "Freccette, primo ghiaccio, serate in sauna."),
   title_home=f"{BRAND} | Magliette divertenti per hobby e idee regalo",
   desc_home="Magliette e felpe divertenti per freccette, softair, orto, pesca sul ghiaccio, sauna, pensione e maturità. Trova un regalo per persona o occasione.",
   bar="Questa pagina è disponibile anche in italiano.", bar_go="Vai alla versione italiana",
   hub_guides="{n}: guide e idee regalo", hub_gifts="Idee regalo", hub_faq="{n}: domande e risposte", hub_other="Altri hobby", hub_all="Tutte le grafiche, guide e idee regalo: {n}", hub_more="Altro su {n}", gift_guides="Guide ai regali", gift_hobbies="Scopri questi hobby",
   notfound="Pagina non trovata", notfound_p="Questa pagina è andata nell'orto.", back="Torna alle grafiche"),
}

ABOUT = {
 "en": ("About", "Jokes from inside the hobby.", f"{BRAND} makes funny, original designs for the hobbies and life moments big brands skip.",
   ["The darts league, the allotment, the ice shack, the sauna, the airsoft field, the last day of school and the first day of retirement. Every design starts from a real hobby and the jokes people in that hobby actually make.",
    "We write each design for its own country and language, so a German sauna joke stays German and a British allotment joke stays British."],
   "How it works", "The shirts and jumpers are printed on demand and sold and shipped by Amazon through its Merch on Demand programme. Each design page links straight to the right Amazon store, where you choose the size and colour. Prices, delivery and returns are handled by Amazon.",
   "Follow along", "New designs land on Pinterest first.",
   "About {b}: original funny designs for niche hobbies, printed on demand and sold through Amazon."),
 "de": ("Über uns", "Witze direkt aus dem Hobby.", f"{BRAND} gestaltet lustige, originelle Motive für Hobbys und Lebensmomente, die große Marken übersehen.",
   ["Die Dartsliga, der Schrebergarten, die Eisangel-Hütte, die Sauna, das Airsoft Feld, der letzte Schultag und der erste Tag der Rente. Jedes Motiv beginnt bei einem echten Hobby und den Witzen, die dort wirklich erzählt werden.",
    "Wir schreiben jedes Motiv für sein Land und seine Sprache: Ein deutscher Sauna-Witz bleibt deutsch, ein britischer Garten-Witz bleibt britisch."],
   "So funktioniert es", "Die Shirts und Pullover werden auf Bestellung gedruckt und von Amazon über das Programm Merch on Demand verkauft und versendet. Jede Motivseite führt direkt zum passenden Amazon Shop, wo du Größe und Farbe wählst. Preise, Lieferung und Rückgabe übernimmt Amazon.",
   "Folge uns", "Neue Motive gibt es zuerst auf Pinterest.",
   "Über {b}: originelle, lustige Motive für Nischen-Hobbys, auf Bestellung gedruckt und über Amazon verkauft."),
 "it": ("Chi siamo", "Battute nate dentro l'hobby.", f"{BRAND} crea grafiche originali e divertenti per gli hobby e i momenti di vita che i grandi marchi ignorano.",
   ["Il campionato di freccette, l'orto, il capanno sul ghiaccio, la sauna, il campo di softair, l'ultimo giorno di scuola e il primo giorno di pensione. Ogni grafica nasce da un hobby vero e dalle battute che chi lo pratica fa davvero.",
    "Scriviamo ogni grafica per il suo paese e la sua lingua: una battuta tedesca sulla sauna resta tedesca, una battuta inglese sull'orto resta inglese."],
   "Come funziona", "Magliette e felpe sono stampate su richiesta, vendute e spedite da Amazon tramite il programma Merch on Demand. Ogni pagina porta direttamente al negozio Amazon giusto, dove scegli taglia e colore. Prezzi, consegna e resi sono gestiti da Amazon.",
   "Seguici", "Le nuove grafiche arrivano prima su Pinterest.",
   "Chi è {b}: grafiche originali e divertenti per hobby di nicchia, stampate su richiesta e vendute su Amazon."),
}

LEGAL = {
 "en": dict(t="Terms & privacy",
   site_h="About this website", site_p=f"This website is the showcase of {BRAND}, a design label for funny, original hobby shirts. It does not sell anything itself. Every product button links to Amazon, where the products are printed on demand through Merch on Demand. Amazon is the seller of record and handles orders, payment, delivery, returns and customer service.",
   contact="Contact.", contact_p="The easiest way to reach us is a message to our Pinterest profile:",
   terms_h="Terms of use",
   terms=["You may browse and share the pages of this website for personal, non-commercial use.",
     "All designs, texts and photos on this website are original works of the label and are protected by copyright. Please do not copy, print or resell them without written permission.",
     "Product names, prices, sizes, colours and availability are set by Amazon and can change at any time. The information on the Amazon product page at the time of your order is what counts.",
     "We take care with the content of this website but cannot guarantee that it is always complete, current or free of errors. We are not responsible for the content of external websites we link to.",
     "Any purchase is a contract between you and Amazon under Amazon's own conditions of sale. These terms do not limit any rights you have under the consumer law of your country."],
   priv="Privacy", p1="This website does not use cookies, analytics, advertising trackers, social media plugins or contact forms, and it does not collect or store personal data from you. If you close the language bar, your choice is saved only in your own browser (local storage) so the bar does not come back. You can clear it at any time in your browser settings.",
   host="Hosting.", p2="The site is hosted on GitHub Pages (GitHub, Inc., USA). When you open a page, GitHub processes technical data such as your IP address in server logs to deliver the site and keep it secure. We have no access to those logs.", gh="GitHub Privacy Statement",
   search="Search engines.", p_search="We use Google Search Console to see how the site appears in Google search results. It works with aggregated search data from Google and does not place any code or cookie on this website.",
   links="Links to Amazon and Pinterest.", p3="Buttons on this site link to Amazon product pages and to Pinterest. Nothing is sent to those sites until you click. Once you follow a link, the privacy policy of that site applies. The links are plain links, not affiliate links.",
   rights="Your rights.", p4="Because this website does not collect personal data, there is nothing we hold about you. For questions about orders or your Amazon account, please contact Amazon customer service.", tm="Trademarks",
   p5=f"Amazon is a trademark of Amazon.com, Inc. or its affiliates. Pinterest is a trademark of Pinterest, Inc. {BRAND} is not affiliated with or endorsed by Amazon or Pinterest.", upd="Last updated"),
 "de": dict(t="Nutzungsbedingungen & Datenschutz",
   site_h="Über diese Website", site_p=f"Diese Website ist das Schaufenster von {BRAND}, einem Design-Label für lustige, originelle Hobby-Shirts. Hier wird nichts direkt verkauft. Jede Produktschaltfläche führt zu Amazon, wo die Produkte über Merch on Demand auf Bestellung gedruckt werden. Amazon ist Verkäufer und für Bestellung, Zahlung, Lieferung, Rückgabe und Kundenservice zuständig.",
   contact="Kontakt.", contact_p="Am einfachsten erreichst du uns über eine Nachricht an unser Pinterest Profil:",
   terms_h="Nutzungsbedingungen",
   terms=["Du darfst die Seiten dieser Website für private, nicht kommerzielle Zwecke ansehen und teilen.",
     "Alle Motive, Texte und Fotos auf dieser Website sind eigene Werke des Labels und urheberrechtlich geschützt. Bitte nicht ohne schriftliche Erlaubnis kopieren, drucken oder weiterverkaufen.",
     "Produktnamen, Preise, Größen, Farben und Verfügbarkeit legt Amazon fest. Sie können sich jederzeit ändern. Maßgeblich sind die Angaben auf der Amazon Produktseite zum Zeitpunkt deiner Bestellung.",
     "Wir erstellen die Inhalte dieser Website mit Sorgfalt, können aber nicht garantieren, dass sie immer vollständig, aktuell und fehlerfrei sind. Für Inhalte externer Websites, auf die wir verlinken, sind deren Betreiber verantwortlich.",
     "Ein Kauf ist ein Vertrag zwischen dir und Amazon zu den Verkaufsbedingungen von Amazon. Diese Bedingungen schränken deine gesetzlichen Verbraucherrechte nicht ein."],
   priv="Datenschutz", p1="Diese Website verwendet keine Cookies, keine Analyse- oder Werbe-Tracker, keine Social-Media-Plugins und keine Kontaktformulare und erhebt oder speichert keine personenbezogenen Daten von dir. Wenn du die Sprachleiste schließt, wird diese Wahl nur in deinem eigenen Browser (Local Storage) gespeichert, damit die Leiste nicht wieder erscheint. Du kannst sie jederzeit in deinen Browser-Einstellungen löschen.",
   host="Hosting.", p2="Die Website wird bei GitHub Pages (GitHub, Inc., USA) gehostet. Beim Aufruf einer Seite verarbeitet GitHub technische Daten wie deine IP-Adresse in Server-Logs, um die Seite auszuliefern und abzusichern. Wir haben keinen Zugriff auf diese Logs.", gh="Datenschutzerklärung von GitHub",
   search="Suchmaschinen.", p_search="Wir nutzen die Google Search Console, um zu sehen, wie die Website in der Google Suche erscheint. Sie arbeitet mit zusammengefassten Suchdaten von Google und bindet keinen Code und kein Cookie auf dieser Website ein.",
   links="Links zu Amazon und Pinterest.", p3="Schaltflächen auf dieser Website verlinken auf Amazon Produktseiten und auf Pinterest. Erst beim Klick wird etwas an diese Seiten übertragen. Sobald du einem Link folgst, gilt die Datenschutzerklärung der jeweiligen Seite. Es handelt sich um einfache Links, keine Affiliate-Links.",
   rights="Deine Rechte.", p4="Da diese Website keine personenbezogenen Daten erhebt, liegen uns keine Daten über dich vor. Bei Fragen zu Bestellungen oder deinem Amazon Konto wende dich bitte an den Amazon Kundenservice.", tm="Marken",
   p5=f"Amazon ist eine Marke von Amazon.com, Inc. oder verbundenen Unternehmen. Pinterest ist eine Marke von Pinterest, Inc. {BRAND} steht in keiner Verbindung zu Amazon oder Pinterest und wird von ihnen nicht unterstützt.", upd="Stand"),
 "it": dict(t="Termini e privacy",
   site_h="Questo sito", site_p=f"Questo sito è la vetrina di {BRAND}, un marchio di design per magliette divertenti e originali sugli hobby. Il sito non vende nulla direttamente. Ogni pulsante prodotto porta ad Amazon, dove i prodotti sono stampati su richiesta tramite Merch on Demand. Amazon è il venditore e gestisce ordini, pagamenti, consegne, resi e assistenza clienti.",
   contact="Contatti.", contact_p="Il modo più semplice per scriverci è un messaggio al nostro profilo Pinterest:",
   terms_h="Termini di utilizzo",
   terms=["Puoi consultare e condividere le pagine di questo sito per uso personale e non commerciale.",
     "Tutte le grafiche, i testi e le foto di questo sito sono opere originali del marchio e sono protetti dal diritto d'autore. Non copiarli, stamparli o rivenderli senza permesso scritto.",
     "Nomi dei prodotti, prezzi, taglie, colori e disponibilità sono stabiliti da Amazon e possono cambiare in qualsiasi momento. Valgono le informazioni sulla pagina prodotto di Amazon al momento dell'ordine.",
     "Curiamo con attenzione i contenuti di questo sito, ma non possiamo garantire che siano sempre completi, aggiornati e privi di errori. Non siamo responsabili dei contenuti dei siti esterni a cui rimandiamo.",
     "Ogni acquisto è un contratto tra te e Amazon secondo le condizioni di vendita di Amazon. Questi termini non limitano i diritti che ti riconosce la legge del tuo paese a tutela dei consumatori."],
   priv="Privacy", p1="Questo sito non usa cookie, strumenti di analisi, tracker pubblicitari, plugin social o moduli di contatto e non raccoglie né conserva i tuoi dati personali. Se chiudi la barra della lingua, la scelta viene salvata solo nel tuo browser (local storage) perché la barra non ricompaia. Puoi cancellarla in qualsiasi momento dalle impostazioni del browser.",
   host="Hosting.", p2="Il sito è ospitato su GitHub Pages (GitHub, Inc., USA). Quando apri una pagina, GitHub tratta dati tecnici come il tuo indirizzo IP nei log del server per fornire il sito e proteggerlo. Non abbiamo accesso a questi log.", gh="Informativa privacy di GitHub",
   search="Motori di ricerca.", p_search="Usiamo Google Search Console per vedere come il sito appare nei risultati di Google. Lavora con dati di ricerca aggregati di Google e non inserisce alcun codice o cookie in questo sito.",
   links="Link ad Amazon e Pinterest.", p3="I pulsanti di questo sito portano alle pagine prodotto di Amazon e a Pinterest. Nulla viene inviato a questi siti finché non clicchi. Quando segui un link, si applica l'informativa privacy di quel sito. Sono link semplici, non link di affiliazione.",
   rights="I tuoi diritti.", p4="Poiché questo sito non raccoglie dati personali, non conserviamo alcun dato su di te. Per domande su ordini o sul tuo account Amazon, contatta l'assistenza clienti di Amazon.", tm="Marchi",
   p5=f"Amazon è un marchio di Amazon.com, Inc. o delle sue affiliate. Pinterest è un marchio di Pinterest, Inc. {BRAND} non è affiliato né approvato da Amazon o Pinterest.", upd="Ultimo aggiornamento"),
}

MARKETS = {"amazon.co.uk": "Amazon.co.uk", "amazon.com": "Amazon.com", "amazon.de": "Amazon.de", "amazon.it": "Amazon.it", "amazon.fr": "Amazon.fr", "amazon.es": "Amazon.es"}

base_designs = cfg["designs"]
by_img = {d["img"]: d for d in base_designs}
gifts_base = cfg.get("gifts", [])

def lbase(l): return l.split("-")[0]

def localize(lang):
    """Return designs, niches, gifts with text in `lang` (falling back to the native text)."""
    ds = []
    for d in base_designs:
        x = copy.deepcopy(d)
        tr = I18N["designs"].get(d["slug"], {}).get(lang)
        if lbase(d["lang"]) != lang and tr:
            x.update(tr)
        x["_imgs"], x["_art"] = d["_imgs"], d["_art"]
        # pick store for this language
        links = dict(d.get("amazon_links", {}))
        for b in d.get("buy", []):
            links.setdefault(b["store"], b["url"])
        url, market = d["amazon"], d["market"]
        for s in STORE_PREF[lang]:
            if s in links:
                url, market = links[s], "Amazon." + s
                break
        x["_url"], x["_market"] = url, market
        ds.append(x)
    ns = []
    for n in cfg["niches"]:
        x = copy.deepcopy(n)
        tr = I18N["niches"].get(n["slug"], {}).get(lang)
        if tr and (lbase(n["lang"]) != lang or lang == "en"):
            x.update(tr)
        x["_lang"] = lang if (lbase(n["lang"]) == lang or tr) else n["lang"]
        ns.append(x)
    gs = []
    for g in gifts_base:
        x = copy.deepcopy(g)
        tr = I18N["gifts"].get(g["slug"], {}).get(lang)
        if tr: x.update(tr)
        gs.append(x)
    return ds, ns, gs

# ---------------------------------------------------------------- images
def build_images():
    for d in base_designs:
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
            if n == "1":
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
    og = Image.new("RGB", (1200, 630), (66, 3, 64))
    x = 30
    for slug in ("darts-180", "rentner-2027", "cupid-missed", "abi-2027"):
        t = Image.open(os.path.join(SRC, "images", slug, "1.jpg")).convert("RGB").resize((380, 570))
        og.paste(t, (x, 30)); x += 290
    og.save(os.path.join(bdir, "share.jpg"), quality=84)

# ---------------------------------------------------------------- page shell
PAGES = {}   # key -> {lang: (path, html_without_alternates)}

def url_of(path):
    return BASE + "/" + (path[:-10] if path.endswith("index.html") else path)

def page(key, lang, path, title, desc, body, og_img=None, og_type="website", extra_head="", jsonld=None, html_lang=None):
    depth = path.count("/")
    r = "../" * depth
    lp = r + PREFIX[lang]
    t = T[lang]
    url = url_of(path)
    og_img = og_img or (BASE + "/img/brand/share.jpg")
    verify = cfg.get("pinterest_domain_verify")
    lds = jsonld if isinstance(jsonld, list) else ([jsonld] if jsonld else [])
    head = f"""<!doctype html>
<html lang="{html_lang or lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
@@ALTERNATES@@
<meta property="og:site_name" content="{e(BRAND)}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{LOCALE[lang]}">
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
<div class="langbar" id="langbar"><div class="wrap"><span id="langmsg"></span><a id="langgo" href="#"></a><button type="button" id="langx" aria-label="Close">&times;</button></div></div>
<header class="top"><div class="wrap">
<a class="logo" href="{lp}"><img src="{r}img/brand/logo-192.png" alt="" width="36" height="36">{e(BRAND)}</a>
<nav class="main" aria-label="Main"><a href="{lp}#gifts">{t['nav_gifts']}</a><a href="{lp}#designs">{t['nav_designs']}</a><a href="{lp}blog/">{t['nav_guides']}</a><a href="{lp}about/">{t['nav_about']}</a>@@SWITCH@@</nav>
</div></header>
"""
    ds, ns, gs = localize(lang)
    nl = " &middot; ".join(f'<a href="{lp}niches/{n["slug"]}/">{e(n["name"])}</a>' for n in ns)
    gl = " &middot; ".join(f'<a href="{lp}gifts/{g["slug"]}/">{e(g["title"])}</a>' for g in gs)
    legal_t = LEGAL[lang]["t"]
    foot = f"""<footer><div class="wrap">
<div class="fn">{nl}<br>{gl}</div>
<div>&copy; {YEAR} {e(BRAND)}.</div>
<div><a href="{lp}about/">{ABOUT[lang][0]}</a> &middot; <a href="{lp}legal/">{e(legal_t)}</a> &middot; <a href="{PIN}" rel="me noopener">Pinterest</a></div>
</div></footer>
@@LANGJS@@
</body></html>
"""
    html_ = head + body.replace("{R}", r).replace("{L}", lp) + foot
    PAGES.setdefault(key, {})[lang] = (path, html_)
    return url

def finalize():
    """Write pages. Returns (url, key, alternates, lastmod); lastmod only moves when a page's HTML changes."""
    try: cache = json.load(open(LASTMOD_FILE, encoding="utf-8"))
    except (OSError, ValueError): cache = {}
    newcache = {}
    urls = []
    for key, variants in PAGES.items():
        alts = {l: url_of(p) for l, (p, _) in variants.items()}
        for lang, (path, h) in variants.items():
            depth = path.count("/"); r = "../" * depth
            alt_tags = ""
            if len(alts) > 1:
                alt_tags = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in alts.items())
                if "en" in alts: alt_tags += f'\n<link rel="alternate" hreflang="x-default" href="{alts["en"]}">'
            sw = '<span class="lang">' + "".join(
                f'<a href="{r + variants[l][0][:-10] if variants.get(l) else r + PREFIX[l]}" hreflang="{l}" lang="{l}"{" aria-current=page" if l == lang else ""}>{l.upper()}</a>'
                for l in LANGS) + "</span>"
            targets = {l: (r + variants[l][0][:-10]) if l in variants else (r + PREFIX[l]) for l in LANGS}
            js = ("<script>(function(){var cur=%s,t=%s,m=%s;try{if(localStorage.getItem('hht-lang-dismiss'))return}catch(e){}"
                  "var p=(navigator.languages||[navigator.language||'en']).map(function(x){return (x||'').slice(0,2).toLowerCase()});"
                  "var w=null;for(var i=0;i<p.length;i++){if(t[p[i]]){w=p[i];break}}if(!w||w===cur)return;"
                  "var b=document.getElementById('langbar');document.getElementById('langmsg').textContent=m[w][0];var a=document.getElementById('langgo');a.textContent=m[w][1]+' →';a.href=t[w];"
                  "b.className='langbar show';document.getElementById('langx').onclick=function(){b.className='langbar';try{localStorage.setItem('hht-lang-dismiss','1')}catch(e){}};})();</script>") % (
                json.dumps(lang), json.dumps(targets), json.dumps({l: [T[l]["bar"], T[l]["bar_go"]] for l in LANGS}, ensure_ascii=False))
            h = h.replace("@@ALTERNATES@@", alt_tags).replace("@@SWITCH@@", sw).replace("@@LANGJS@@", js)
            full = os.path.join(OUT, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            open(full, "w", encoding="utf-8").write(h)
            hsh = hashlib.sha1(h.encode("utf-8")).hexdigest()[:16]
            old = cache.get(path)
            lm = old[1] if old and old[0] == hsh else TODAY
            newcache[path] = [hsh, lm]
            if key != "404":
                urls.append((url_of(path), key, alts, lm))
    json.dump(dict(sorted(newcache.items())), open(LASTMOD_FILE, "w", encoding="utf-8"), indent=0)
    return urls

# ---------------------------------------------------------------- components
def marker(d, lang):
    if d["_url"]:
        return f'<span class="mk">{e(d["_market"])}</span>'
    return f'<span class="mk soon">{e(T[lang]["soon"].format(m=d["_market"]))}</span>'

def card(d, lang, lazy=True):
    ld = ' loading="lazy"' if lazy else ''
    return f"""<a class="card" href="{{L}}designs/{d['slug']}/">
<div class="ph">{marker(d, lang)}<img src="{{R}}img/{d['slug']}/1-sm.webp" alt="{e(d.get('alt') or d['name'])}" width="480" height="720"{ld}><img class="art" src="{{R}}img/{d['slug']}/artwork.webp" alt="" width="{d['_art'][0]}" height="{d['_art'][1]}" loading="lazy"></div>
<div class="quip">{e(d.get('quip') or d['name'])}</div><div class="nm">{e(d['name'])} &middot; {e(d['product'])}</div></a>"""

def inline_design(d, lang):
    t = T[lang]
    go = t["view"].format(m=d["_market"]) if d["_url"] else t["soon"].format(m=d["_market"])
    return f"""<a class="inline-design" href="{{L}}designs/{d['slug']}/"><img src="{{R}}img/{d['slug']}/1-sm.webp" alt="{e(d.get('alt') or d['name'])}" width="120" height="180" loading="lazy"><span><b>{e(d['name'])}</b>{e(d['summary'])}<br><span class="go">&rarr; {e(go)}</span></span></a>"""

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
def itemlist(ds, lang):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/{PREFIX[lang]}designs/{d['slug']}/", "name": d["name"]} for i, d in enumerate(ds)]}
def live_first(ds): return [d for d in ds if d["_url"]] + [d for d in ds if not d["_url"]]

ORG_ID, SITE_ID = BASE + "/#organization", BASE + "/#website"
NICHE_OF = {d["slug"]: d["niche"] for d in base_designs}
def guide_url(g): return f"{BASE}/{PREFIX[lbase(g['lang'])]}blog/{g['slug']}/"
def guide_niche(g):
    """The hobby a guide belongs to (its topic cluster), or None for multi-hobby roundups."""
    ns = {NICHE_OF[s] for s in g["designs"] if s in NICHE_OF}
    return ns.pop() if len(ns) == 1 else None
def guides_for(slugs, lang):
    """Guides featuring any of these designs, this page's language first."""
    gl = sorted((g for g in guides if set(g["designs"]) & set(slugs)), key=lambda g: g.get("date", ""), reverse=True)
    return sorted(gl, key=lambda g: lbase(g["lang"]) != lang)
def hobby_entity(slug, name):
    x = {"@type": "Thing", "name": name}
    if HUBS.get(slug, {}).get("wiki"): x["sameAs"] = HUBS[slug]["wiki"]
    return x

# ---------------------------------------------------------------- pages per language
def build_lang(lang):
    t = T[lang]; P = PREFIX[lang]; HOME = f"{BASE}/{P}"
    ds, ns, gs = localize(lang)
    dby = {d["slug"]: d for d in ds}; dimg = {d["img"]: d for d in ds}; gby = {g["slug"]: g for g in gs}; nby = {n["slug"]: n for n in ns}
    in_gift = lambda g: [d for d in ds if g["slug"] in d.get("tags", [])]
    niche_ds = lambda s: [d for d in ds if d["niche"] == s]
    lp_guides = [g for g in guides]
    def gcard(g):
        return f'<a class="gcard" href="{{R}}{PREFIX[lbase(g["lang"])]}blog/{g["slug"]}/" lang="{g["lang"]}"><img src="{{R}}img/{dimg[g["cover"]]["slug"]}/1-sm.webp" alt="" width="110" height="140" loading="lazy"><span><span class="eyebrow">{e(t["cat_" + g.get("cat", "gifts")])}<span class="gl">{lbase(g["lang"]).upper()}</span></span><h3>{e(g["title"])}</h3></span></a>'

    # ---------- home
    words = ["DARTS", "AIRSOFT", "ALLOTMENT", "SAUNA", "ICE FISHING", "ABI 2027", "RENTE 2027", "MOCK TRIAL", "CUPID MISSED"]
    mq = "".join(f"<span>{w}</span><span>&#10022;</span>" for w in words) * 2
    stack = "".join(f'<a href="{{L}}designs/{dimg[s]["slug"]}/"><img src="{{R}}img/{dimg[s]["slug"]}/1-sm.webp" alt="{e(dimg[s]["alt"])}" width="480" height="720"{" fetchpriority=\"high\"" if i == 1 else ""}></a>' for i, s in enumerate(["rentner-2027", "darts-180", "cupid-missed"]))
    def chips(group):
        out = []
        for g in gs:
            if g["group"] != group: continue
            f = dimg[g["face"]]["slug"]; c = len(in_gift(g))
            out.append(f'<a class="chip" href="{{L}}gifts/{g["slug"]}/"><img src="{{R}}img/{f}/face.webp" alt="" width="116" height="116" loading="lazy"><span>{e(g["label"])}<small>{c} {t["design1"] if c == 1 else t["designs"]}</small></span></a>')
        return "".join(out)
    seasons = [("valentines", "cupid-missed", t["s_val"], "2027-02-14"), ("graduation", "abi-2027", t["s_grad"], None),
               ("retirement", "rentner-2027", t["s_ret"], None), ("winter", "ice-fishing", t["s_win"], None)]
    sea = "".join(f"""<a class="season" href="{{L}}gifts/{g}/"><img src="{{R}}img/{dimg[img]['slug']}/1-sm.webp" alt="" width="480" height="720" loading="lazy"><div><span class="pill"{f' data-date="{dt}"' if dt else ''}>{e(s[0])}</span><h3>{e(s[1])}</h3><p>{e(s[2])}</p></div></a>""" for g, img, s, dt in seasons)
    hob = "".join(f'<a class="hobby" href="{{L}}niches/{n["slug"]}/"><img src="{{R}}img/{niche_ds(n["slug"])[0]["slug"]}/1-sm.webp" alt="" width="480" height="720" loading="lazy"><span>{e(n["name"])}</span></a>' for n in ns)
    gds = "".join(gcard(g) for g in sorted(lp_guides, key=lambda g: lbase(g["lang"]) != lang)[:6])
    days = json.dumps(t["indays"])
    body = f"""<section class="hero"><div class="wrap">
<div><span class="eyebrow">{e(BRAND)}</span>
<h1>{t['hero_h1']}</h1>
<p>{e(t['hero_p'])}</p>
<a class="btn" href="#gifts">{e(t['cta_gift'])}</a> <a class="btn ghost" href="#designs">{e(t['cta_all'])}</a></div>
<div class="stack">{stack}<span class="sticker">{t['sticker']}</span></div>
</div></section>
<div class="marquee" aria-hidden="true"><div>{mq}</div></div>
<section class="band" id="gifts"><div class="wrap">
<div class="head"><div><span class="eyebrow">{e(t['finder_k'])}</span><h2>{e(t['finder_h'])}</h2></div><p>{e(t['finder_p'])}</p></div>
<div class="finder">{chips("who")}</div>
<div class="head" style="margin-top:44px"><div><h2 style="font-size:1.6rem">{e(t['occasion_h'])}</h2></div></div>
<div class="finder">{chips("when")}</div>
</div></section>
<section class="band alt"><div class="wrap">
<div class="head"><div><span class="eyebrow">{e(t['season_k'])}</span><h2>{e(t['season_h'])}</h2></div><p>{e(t['season_p'])}</p></div>
<div class="seasons">{sea}</div>
</div></section>
<section class="band" id="designs"><div class="wrap">
<div class="head"><div><span class="eyebrow">{e(t['coll_k'])}</span><h2>{e(t['coll_h'])}</h2></div><p>{e(t['coll_p'])}</p></div>
<div class="grid">{''.join(card(d, lang) for d in live_first(ds))}</div>
</div></section>
<section class="band alt"><div class="wrap">
<div class="head"><div><span class="eyebrow">{e(t['hob_k'])}</span><h2>{e(t['hob_h'])}</h2></div></div>
<div class="hobbies">{hob}</div>
</div></section>
<section class="band" id="guides"><div class="wrap">
<div class="head"><div><span class="eyebrow">{e(t['guides_k'])}</span><h2>{e(t['guides_h'])}</h2></div><p>{e(t['guides_p'])}</p></div>
<div class="guides">{gds}</div>
<p style="margin-top:24px"><a class="btn dark" href="{{L}}blog/">{e(t['all_posts'])} &rarr;</a></p>
</div></section>
<section class="pinband"><h2>{e(t['pin_h'])}</h2><p>{e(t['pin_p'])}</p><a class="btn" href="{PIN}" rel="me noopener">{e(t['pin_b'])}</a></section>
<script>document.querySelectorAll('[data-date]').forEach(function(el){{var d=Math.ceil((new Date(el.dataset.date)-new Date())/864e5);if(d>0&&d<120)el.textContent={days}.replace('{{d}}',d);}});</script>"""
    ld = [{"@context": "https://schema.org", "@type": "Organization", "@id": ORG_ID, "name": BRAND, "url": BASE + "/", "logo": BASE + "/img/brand/logo-512.png",
           "description": cfg.get("tagline", ""), "sameAs": [PIN],
           "knowsAbout": [hobby_entity(n["slug"], n["name"]) for n in ns]},
          {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE_ID, "name": BRAND, "url": BASE + "/", "inLanguage": LANGS, "publisher": {"@id": ORG_ID}},
          itemlist(live_first(ds), lang)]
    page("home", lang, f"{P}index.html", t["title_home"], t["desc_home"], body, jsonld=ld,
         extra_head=f'<link rel="preload" as="image" href="{"../" * P.count("/")}img/im-only-here-for-the-180s/1-sm.webp">')

    # ---------- niches = topic hubs (pillar page per hobby)
    for n in ns:
        nd = niche_ds(n["slug"])
        hub_guides = guides_for([d["slug"] for d in nd], lang)
        hub_gifts = [g for g in gs if any(g["slug"] in d.get("tags", []) for d in nd)]
        faq = HUBS.get(n["slug"], {}).get("faq", {}).get(lang, [])
        sec_guides = f"""<section style="margin-top:48px"><div class="head"><h2>{e(t['hub_guides'].format(n=n['name']))}</h2></div><div class="guides">{''.join(gcard(g) for g in hub_guides)}</div></section>""" if hub_guides else ""
        sec_gifts = (f"""<section style="margin-top:40px"><h2 style="font-size:1.5rem">{e(t['hub_gifts'])}</h2><ul class="tags">"""
                     + "".join(f'<li><a href="{{L}}gifts/{g["slug"]}/">{e(g["title"])}</a></li>' for g in hub_gifts) + "</ul></section>") if hub_gifts else ""
        sec_faq = (f"""<section class="prose faq" style="margin-top:48px"><h2>{e(t['hub_faq'].format(n=n['name']))}</h2>"""
                   + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faq) + "</section>") if faq else ""
        sec_other = (f"""<section style="margin-top:40px"><h2 style="font-size:1.5rem">{e(t['hub_other'])}</h2><ul class="tags">"""
                     + "".join(f'<li><a href="{{L}}niches/{x["slug"]}/">{e(x["title"])}</a></li>' for x in ns if x is not n) + "</ul></section>")
        body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{L}}">{e(t['home'])}</a> / {e(n['name'])}</div>
<span class="eyebrow">{e(n['name'])}</span><h1>{e(n['title'])}</h1><p>{e(n['intro'])}</p></div></div>
<main><div class="wrap"><div class="grid">{''.join(card(d, lang, lazy=False) for d in nd)}</div>
<div class="prose" style="margin-top:36px"><p>{e(n.get('more', ''))}</p></div>
{sec_guides}{sec_gifts}{sec_faq}{sec_other}</div></main>"""
        u = f"{HOME}niches/{n['slug']}/"
        ndesc = n.get("seo_desc") or n["intro"][:158]
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "@id": u, "url": u, "name": n["title"], "description": ndesc, "inLanguage": lang,
               "isPartOf": {"@id": SITE_ID}, "publisher": {"@id": ORG_ID},
               "about": hobby_entity(n["slug"], n["name"]),
               "primaryImageOfPage": f"{BASE}/img/{nd[0]['slug']}/1.jpg",
               "hasPart": [{"@type": "BlogPosting", "headline": g["title"], "url": guide_url(g), "inLanguage": g["lang"]} for g in hub_guides],
               "breadcrumb": crumbs([(t["home"], HOME), (n["name"], u)])}, itemlist(nd, lang)]
        if faq:
            ld.append({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
        page(f"niche:{n['slug']}", lang, f"{P}niches/{n['slug']}/index.html", n.get("seo_title") or f"{n['title']} | {BRAND}",
             ndesc, body, og_img=f"{BASE}/img/{nd[0]['slug']}/1.jpg", jsonld=ld)

    # ---------- gift collections
    def gift_extra(gd):
        gl = guides_for([d["slug"] for d in gd], lang)[:6]
        hl = [x for x in ns if any(d["niche"] == x["slug"] for d in gd)]
        out = ""
        if gl: out += f"""<section style="margin-top:48px"><div class="head"><h2>{e(t['gift_guides'])}</h2></div><div class="guides">{''.join(gcard(x) for x in gl)}</div></section>"""
        if hl: out += (f"""<section style="margin-top:40px"><h2 style="font-size:1.5rem">{e(t['gift_hobbies'])}</h2><ul class="tags">"""
                       + "".join(f'<li><a href="{{L}}niches/{x["slug"]}/">{e(x["title"])}</a></li>' for x in hl) + "</ul></section>")
        return out
    for g in gs:
        gd = live_first(in_gift(g))
        body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{L}}">{e(t['home'])}</a> / <a href="{{L}}#gifts">{e(t['finder_k'])}</a> / {e(g['label'])}</div>
<span class="eyebrow">{e(t['finder_k'])}</span><h1>{e(g['title'])}</h1><p>{e(g['intro'])}</p></div></div>
<main><div class="wrap"><div class="grid">{''.join(card(d, lang, lazy=False) for d in gd)}</div>
{gift_extra(gd)}
<p style="margin-top:36px"><a class="btn dark" href="{{L}}#gifts">&larr; {e(t['more_gifts'])}</a></p></div></main>"""
        u = f"{HOME}gifts/{g['slug']}/"
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "@id": u, "url": u, "name": g["title"], "description": g["intro"][:158], "inLanguage": lang,
               "isPartOf": {"@id": SITE_ID}, "publisher": {"@id": ORG_ID},
               "about": [hobby_entity(x["slug"], x["name"]) for x in ns if any(d["niche"] == x["slug"] for d in gd)],
               "breadcrumb": crumbs([(t["home"], HOME), (g["label"], u)])}, itemlist(gd, lang)]
        page(f"gift:{g['slug']}", lang, f"{P}gifts/{g['slug']}/index.html", f"{g['title']} | {BRAND}", g["intro"][:158], body,
             og_img=f"{BASE}/img/{gd[0]['slug']}/1.jpg", jsonld=ld)

    # ---------- designs
    for d in ds:
        n = nby[d["niche"]]
        imgs = d["_imgs"]
        thumbs = "".join(f"""<button type="button" data-src="{{R}}img/{d['slug']}/{i[0]}.webp" aria-current="{'true' if k == 0 else 'false'}" aria-label="{k + 1}"><img src="{{R}}img/{d['slug']}/{i[0]}-sm.webp" alt="" width="74" height="111" loading="lazy"></button>""" for k, i in enumerate(imgs)) if len(imgs) > 1 else ""
        if d.get("buy"):
            pref = STORE_PREF[lang]
            buys = sorted(d["buy"], key=lambda b: pref.index(b["store"]) if b["store"] in pref else len(pref))
            stores = list(dict.fromkeys("Amazon." + b["store"] for b in buys))
            mtxt = stores[0] if len(stores) == 1 else ", ".join(stores[:-1]) + f" {AND[lang]} " + stores[-1]
            groups = {}
            for b in buys:
                groups.setdefault(b["store"], []).append(b)
            cards = []
            for k, (st, items) in enumerate(groups.items()):
                prods = "".join(f'<a class="pbtn" href="{e(b["url"])}" rel="nofollow noopener" target="_blank" aria-label="{e(t["buy_opt"].format(p=PRODUCT_NAMES[lang][b["product"]], m="Amazon." + st))}">{picon(b["product"])}<span>{e(PRODUCT_NAMES[lang][b["product"]])}</span><i aria-hidden="true">&rarr;</i></a>' for b in items)
                cards.append(f'<div class="store{" pick" if k == 0 else ""}"><div class="sh">{flag(st)}<div><b>Amazon.{e(st)}</b><small>{e(STORE_SUB.get(st, {}).get(lang, ""))}</small></div></div><div class="prods">{prods}</div></div>')
            abroad = "" if any(b["store"] in pref for b in buys) else f'<small class="note">{e(t["abroad"].format(m=mtxt))}</small>'
            cta = f"""<p>{e(t['available_multi'].format(m=mtxt))}</p>
<div class="stores">{"".join(cards)}</div>
<small class="note">{e(t['note'])}</small>{abroad}"""
        elif d["_url"]:
            abroad = ""
            store = d["_market"].split("Amazon.")[-1]
            if store not in STORE_PREF[lang]:
                abroad = f'<small class="note">{e(t["abroad"].format(m=d["_market"]))}</small>'
            cta = f"""<p>{e(t['available'].format(p=d['product'], m=d['_market']))}</p>
<div class="cta"><a class="btn" href="{e(d['_url'])}" rel="nofollow noopener" target="_blank">{e(t['view'].format(m=d['_market']))} &rarr;</a></div>
<small class="note">{e(t['note'])}</small>{abroad}"""
        else:
            cta = f"""<p>{e(t['soon_long'].format(m=d['_market']))}</p>
<div class="cta"><span class="btn off" aria-disabled="true">{e(t['soon'].format(m=d['_market']))}</span></div>"""
        tl = [f'<li><a href="{{L}}gifts/{x}/">{e(gby[x]["label"])}</a></li>' for x in d.get("tags", []) if x in gby]
        tags = f'<ul class="tags"><li><b>{e(t["forr"])}:</b></li>{"".join(tl)}</ul>' if tl else ""
        gl = [g for g in guides if d["slug"] in g["designs"]]
        hub_link = f'<p style="margin-top:18px"><a href="{{L}}niches/{n["slug"]}/"><b>{e(t["hub_all"].format(n=n["name"]))}</b> &rarr;</a></p>'
        guide_link = hub_link + "".join(f'<p style="margin-top:18px"><a href="{{R}}{PREFIX[lbase(g["lang"])]}blog/{g["slug"]}/"><b>{e(t["read"])}:</b> {e(g["title"])}</a></p>' for g in gl)
        others = [x for x in ds if x["niche"] == d["niche"] and x is not d]
        if others:
            htitle, rest = t["more"].format(n=n["name"]), others
        else:
            rest = [x for x in ds if x is not d and lbase(x["lang"]) == lbase(d["lang"])]
            rest += [x for x in ds if x is not d and x not in rest]
            htitle, rest = t["also"], rest[:4]
        more = f"""<section class="band alt" style="margin-top:56px"><div class="wrap"><div class="head"><h2>{e(htitle)}</h2></div><div class="grid">{''.join(card(x, lang) for x in rest)}</div></div></section>"""
        body = f"""<main><div class="wrap">
<div class="crumbs" style="opacity:1;color:var(--muted)"><a style="color:var(--muted)" href="{{L}}">{e(t['home'])}</a> / <a style="color:var(--muted)" href="{{L}}niches/{n['slug']}/">{e(n['name'])}</a> / {e(d['name'])}</div>
<div class="prod">
<div class="gal"><div class="main"><img id="mainimg" src="{{R}}img/{d['slug']}/1.webp" alt="{e(d.get('alt') or d['name'])}" width="800" height="1200" fetchpriority="high"></div><div class="thumbs">{thumbs}</div></div>
<div class="info"><span class="eyebrow">{e(n['name'])} &middot; {e(d['product'])}</span>
<p class="quipbig"><b>{e(d.get('quip') or d['summary'])}</b></p>
<h1 class="nm" lang="{d['lang']}">{e(d['name'])}</h1>
{''.join(f'<p>{e(p)}</p>' for p in d['body'])}
{cta}
{tags}
{guide_link}
<div class="art"><h2>{e(t['artwork'])}</h2><img src="{{R}}img/{d['slug']}/artwork.webp" alt="{e(d['name'])}" width="{d['_art'][0]}" height="{d['_art'][1]}" loading="lazy"></div>
</div></div></div></main>
{more}
<script>document.querySelectorAll('.thumbs button').forEach(function(b){{b.addEventListener('click',function(){{document.getElementById('mainimg').src=b.dataset.src;document.querySelectorAll('.thumbs button').forEach(function(x){{x.setAttribute('aria-current',x===b)}})}})}});</script>"""
        desc = d.get("seo_desc") or (d["summary"] + " " + d["body"][0])[:158]
        u = f"{HOME}designs/{d['slug']}/"
        ld = {"@context": "https://schema.org", "@type": "ItemPage", "@id": u, "url": u, "name": d.get("seo_title") or d["name"], "inLanguage": lang, "description": desc,
              "isPartOf": {"@id": SITE_ID}, "publisher": {"@id": ORG_ID},
              "primaryImageOfPage": f"{BASE}/img/{d['slug']}/1.jpg",
              "about": hobby_entity(n["slug"], n["name"]),
              "mainEntity": {"@type": "VisualArtwork", "name": d["name"], "inLanguage": d["lang"], "description": d["summary"],
                             "artform": "Print design", "artMedium": d["product"],
                             "image": [f"{BASE}/img/{d['slug']}/{i[0]}.jpg" for i in imgs], "creator": {"@id": ORG_ID},
                             "about": hobby_entity(n["slug"], n["name"]),
                             "keywords": ", ".join([n["name"], d["product"]] + [gby[x]["label"] for x in d.get("tags", []) if x in gby])},
              "breadcrumb": crumbs([(t["home"], HOME), (n["name"], f"{HOME}niches/{n['slug']}/"), (d["name"], u)])}
        rr = "../" * (P.count("/") + 2)
        extra = f'<link rel="preload" as="image" href="{rr}img/{d["slug"]}/1.webp" fetchpriority="high">'
        page(f"design:{d['slug']}", lang, f"{P}designs/{d['slug']}/index.html", d.get("seo_title") or f"{d['name']} {d['product']} | {BRAND}",
             desc, body, og_img=f"{BASE}/img/{d['slug']}/1.jpg", extra_head=extra, jsonld=ld)

    # ---------- guides written in this language
    for g in guides:
        if lbase(g["lang"]) != lang: continue
        parts = []
        for b in g["blocks"]:
            k, v = b[0], b[1]
            if k == "p": parts.append(f"<p>{e(v)}</p>")
            elif k == "h2": parts.append(f"<h2>{e(v)}</h2>")
            elif k == "h3": parts.append(f"<h3>{e(v)}</h3>")
            elif k == "ul": parts.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul>")
            elif k == "design": parts.append(inline_design(dby[v], lang))
            elif k == "a": parts.append(f'<p class="more-link"><a href="{{L}}{e(v[0])}">{e(v[1])} &rarr;</a></p>')
        cover = dimg[g["cover"]]
        gn = guide_niche(g)
        hub = nby.get(gn)
        crumb_hub = f' / <a href="{{L}}niches/{hub["slug"]}/">{e(hub["name"])}</a>' if hub else ""
        hub_more = f'<p class="more-link" style="margin-top:32px"><a href="{{L}}niches/{hub["slug"]}/">{e(t["hub_all"].format(n=hub["name"]))} &rarr;</a></p>' if hub else ""
        # related posts: same hobby first, then same language, then the rest
        rel = [x for x in guides if x is not g]
        rel.sort(key=lambda x: (guide_niche(x) != gn or gn is None, lbase(x["lang"]) != lang))
        body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{L}}">{e(t['home'])}</a> / <a href="{{L}}blog/">Blog</a>{crumb_hub}</div>
<span class="eyebrow">{e(g['kicker'])} &middot; {e(t['cat_' + g.get('cat', 'gifts')])}</span><h1>{e(g['title'])}</h1>
<p><small><time datetime="{g.get('date', TODAY)}">{g.get('date', TODAY)}</time> &middot; {e(BRAND)}</small></p></div></div>
<main><div class="wrap prose">{''.join(parts)}{hub_more}</div>
<div class="wrap" style="margin-top:48px"><div class="head"><h2>{e(t['more_posts'])}</h2></div><div class="guides">{''.join(gcard(x) for x in rel[:3])}</div></div></main>"""
        u = f"{HOME}blog/{g['slug']}/"
        gd = [dby[s_] for s_ in g["designs"] if s_ in dby]
        topics = [nby[x] for x in dict.fromkeys(d["niche"] for d in gd)]
        trail = [(t["home"], HOME), ("Blog", f"{HOME}blog/")] + ([(hub["name"], f"{HOME}niches/{hub['slug']}/")] if hub else []) + [(g["title"], u)]
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "@id": u + "#article", "url": u, "headline": g["title"], "inLanguage": g["lang"], "description": g["desc"],
               "image": f"{BASE}/img/{cover['slug']}/1.jpg", "datePublished": g.get("date", TODAY), "dateModified": g.get("updated", g.get("date", TODAY)),
               "articleSection": t["cat_" + g.get("cat", "gifts")],
               "author": {"@type": "Organization", "@id": ORG_ID, "name": BRAND, "url": BASE + "/"},
               "publisher": {"@type": "Organization", "@id": ORG_ID, "name": BRAND, "logo": {"@type": "ImageObject", "url": BASE + "/img/brand/logo-512.png"}},
               "isPartOf": {"@type": "Blog", "@id": f"{HOME}blog/#blog", "name": f"{BRAND} Blog"},
               "about": [hobby_entity(x["slug"], x["name"]) for x in topics],
               "mentions": [{"@type": "VisualArtwork", "name": d["name"], "url": f"{HOME}designs/{d['slug']}/"} for d in gd],
               "mainEntityOfPage": u},
              {"@context": "https://schema.org", **crumbs(trail)}]
        page(f"guide:{g['slug']}", lang, f"{P}blog/{g['slug']}/index.html", g["title"], g["desc"], body,
             og_img=f"{BASE}/img/{cover['slug']}/1.jpg", og_type="article", html_lang=g["lang"],
             extra_head=f'<meta property="article:published_time" content="{g.get("date", TODAY)}">' + (f'\n<meta property="article:section" content="{e(hub["name"])}">' if hub else ""), jsonld=ld)

    # ---------- blog index
    def sec(title, posts):
        return f'<h2 style="font-size:1.7rem;margin:36px 0 16px">{e(title)}</h2><div class="guides">{"".join(gcard(x) for x in posts)}</div>' if posts else ""
    own = [x for x in guides if lbase(x["lang"]) == lang]
    oth = [x for x in guides if lbase(x["lang"]) != lang]
    body = f"""<div class="phead"><div class="wrap"><div class="crumbs"><a href="{{L}}">{e(t['home'])}</a> / Blog</div>
<span class="eyebrow">Blog</span><h1>{e(t['blog_title'])}</h1><p>{e(t['guides_p'])}</p></div></div>
<main><div class="wrap">{sec(t['cat_hobbies'], [x for x in own if x.get('cat') == 'hobbies'])}{sec(t['cat_gifts'], [x for x in own if x.get('cat') != 'hobbies'])}{sec(t['other_lang'], oth)}</div></main>"""
    ld = [{"@context": "https://schema.org", "@type": "Blog", "@id": f"{HOME}blog/#blog", "name": f"{BRAND} Blog", "inLanguage": lang, "url": f"{HOME}blog/", "publisher": {"@id": ORG_ID},
           "blogPost": [{"@type": "BlogPosting", "headline": x["title"], "url": f"{BASE}/{PREFIX[lbase(x['lang'])]}blog/{x['slug']}/", "inLanguage": x["lang"]} for x in guides]}]
    page("blog", lang, f"{P}blog/index.html", f"{t['blog_title']} | {BRAND}", t["blog_desc"], body, jsonld=ld)

    # ---------- about
    a = ABOUT[lang]
    body = f"""<div class="phead"><div class="wrap"><span class="eyebrow">{e(a[0])}</span><h1>{e(a[1])}</h1><p>{e(a[2])}</p></div></div>
<main><div class="wrap prose">{''.join(f'<p>{e(p)}</p>' for p in a[3])}
<h2>{e(a[4])}</h2><p>{e(a[5])}</p><h2>{e(a[6])}</h2><p><a href="{PIN}" rel="me noopener">{e(a[7])}</a></p></div></main>"""
    page("about", lang, f"{P}about/index.html", f"{a[0]} | {BRAND}", a[8].format(b=BRAND), body)

    # ---------- legal (terms & privacy). Deliberately no personal name, address or email.
    L = LEGAL[lang]
    body = f"""<div class="phead"><div class="wrap"><h1>{e(L['t'])}</h1></div></div>
<main><div class="wrap prose">
<h2>{e(L['site_h'])}</h2><p>{e(L['site_p'])}</p>
<p><b>{e(L['contact'])}</b> {e(L['contact_p'])} <a href="{PIN}" rel="me noopener">pinterest.com/hobbyhumourtees</a></p>
<h2>{e(L['terms_h'])}</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in L['terms'])}</ul>
<h2>{e(L['priv'])}</h2><p>{e(L['p1'])}</p>
<p><b>{e(L['host'])}</b> {e(L['p2'])} <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">{e(L['gh'])}</a>.</p>
<p><b>{e(L['search'])}</b> {e(L['p_search'])}</p>
<p><b>{e(L['links'])}</b> {e(L['p3'])}</p><p><b>{e(L['rights'])}</b> {e(L['p4'])}</p>
<h2>{e(L['tm'])}</h2><p>{e(L['p5'])}</p><p><small>{e(L['upd'])}: {cfg.get('legal_updated', '2026-12-03')}</small></p>
</div></main>"""
    page("legal", lang, f"{P}legal/index.html", f"{L['t']} | {BRAND}", f"{L['t']}: {BRAND}.", body)

    # ---------- 404 (English only, at root)
    if lang == "en":
        page("404", "en", "404.html", f"{t['notfound']} | {BRAND}", t["notfound_p"],
             f"""<div class="phead"><div class="wrap"><h1>{e(t['notfound'])}</h1><p>{e(t['notfound_p'])}</p></div></div><main><div class="wrap"><a class="btn dark" href="{BASE}/">{e(t['back'])}</a></div></main>""")

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    shutil.copy(os.path.join(SRC, "site.css"), os.path.join(OUT, "assets", "site.css"))
    build_images()
    for l in LANGS: build_lang(l)
    urls = finalize()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for u, key, alts, lm in urls:
        imgs = ""
        if key.startswith("design:"):
            d = next(x for x in base_designs if x["slug"] == key[7:])
            imgs = "".join(f"<image:image><image:loc>{BASE}/img/{d['slug']}/{i[0]}.jpg</image:loc></image:image>" for i in d["_imgs"])
        al = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{a}"/>' for l, a in alts.items()) if len(alts) > 1 else ""
        sm.append(f"<url><loc>{u}</loc><lastmod>{lm}</lastmod>{al}{imgs}</url>")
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
