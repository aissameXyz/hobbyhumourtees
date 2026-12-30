"""The illustrated worlds behind the prints: the home landscape and one stage per theme.

Every design names a theme (src/site.json, "theme"). To add a theme, add an entry to SCENES:
background scenery in a 640 x 640 SVG that keeps the middle clear for the transparent print.
"""
from math import sin

PALM = '<path fill="currentColor" d="M0 0 Q100 100 62 380 L125 380 Q140 125 0 0M0 0Q-120 -42 -219 123Q-178 82 -148 77L-145 53L-141 74Q-100 47 -66 43L-62 24L-59 41Z M0 0Q-60 -128 -260 -52L-169 -45L-166 -62L-156 -42L-80 -22L-82 -38L-73 -21Z M0 0Q-31 -120 98 -172L55 -111L40 -116L48 -102Z M0 0Q-106 -43 -125 -170Q-25 -134 0 0 M0 0Q-88 13 -76 186L-45 119L-53 98L-40 111L-16 58L-27 52L-13 48Z M0 0Q84 -73 201 21Z"/>'

def _rep(n, fn):
    return "".join(fn(j) for j in range(n))

def landscape(sky, theme):
    """The wide scenery of the home page (1280 x 600)."""
    beach, winter, love = theme == "beach", theme == "lake", theme == "hearts"
    land = "#ffcf86" if beach else "#effaff" if winter else "#fe819c" if love else "#98bf63"
    front = "#ffb568" if beach else "#c4e5ef" if winter else "#e84a78" if love else "#659843"
    sea = "#31b8ba" if beach else "#80b9e1" if winter else "#ff9bac" if love else "#62ac85"
    shore = "M0 416H1280" if beach else "M0 426Q250 312 560 416T980 366T1280 333"
    ripples = _rep(38, lambda j: f'<ellipse cx="{j * 217 % 1280}" cy="{425 + j * 13 % 85}" rx="{6 + j % 5 * 7}" ry="2"/>')
    specks = _rep(48, lambda j: f'<ellipse cx="{j * 129 % 1280}" cy="{544 + j * 31 % 55}" rx="{1 + j % 4}" ry="1.7"/>')
    palms = f'<g color="#197e73" transform="translate(1200 261) rotate(4) scale(.78)">{PALM}</g><g color="#115d53" transform="translate(73 514) scale(-.6 .6)">{PALM}</g>' if beach else ""
    return f"""<svg class="land" viewBox="0 0 1280 600" preserveAspectRatio="none" aria-hidden="true">
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset=".78" stop-color="#fff4d3"/></linearGradient>
<path id="cloud" d="M0 55Q4 27 45 34C54 -11 125 -13 138 32Q178 19 187 55Z"/></defs>
<rect width="1280" height="600" fill="url(#sky)"/>
<g fill="#fffced" class="clouds"><use href="#cloud" x="-93" y="55"/><use href="#cloud" x="491" y="84"/><use href="#cloud" x="1090" y="148"/><use href="#cloud" transform="translate(527 280) scale(.57)"/></g>
<g class="birds" fill="none" stroke="#46233b" stroke-width="4" stroke-linecap="round"><path d="M650 118q20 -4 31 11q5 -16 25 -20M616 171q15 -1 22 11q8 -11 21 -10M705 65q12 -1 18 9q5 -11 17 -12"/></g>
<path fill="{sea}" d="{shore}V600H0Z"/>
<g fill="#ffffff99" class="ripples">{ripples}</g>
<path fill="{land}" stroke="#fff4d9" stroke-width="9" d="M-8 499Q207 477 346 525T685 502Q924 415 1290 500V615H-8Z"/>
<path fill="{front}" d="M0 538Q245 493 415 600H0ZM780 600Q1111 484 1280 539V600Z"/>
{palms}<g fill="#fff4d9">{specks}</g>
</svg>"""

# Prints with their own movement. The cut-out masks in site.css follow the pixels of these exact
# prints, so never reuse a number for another design; a new design simply gets "plain".
MOVES = {"rentner-2027": 6, "ice-fishing": 4, "cupid-missed": 9, "darts-180": 0, "allotment": 3}

def illustration(img, src, size):
    i = MOVES.get(img, "plain")
    pic = f'<img src="{src}" alt="" width="{size[0]}" height="{size[1]}">'
    layers = {6: '<div class="sunlight"></div>', 3: '<div class="steam"><i></i><i></i><i></i></div>',
              4: _rep(17, lambda j: f'<i class="snow" style="left:{j * 9 - 22}%;animation-delay:-{j * .37:.2f}s">•</i>'),
              9: '<div class="hearts">♡　♡　♡</div>'}.get(i, "")
    return f'<div class="art art{i}">{layers}{pic}{pic if i in (6, 9) else pic * 3 if i == 0 else ""}</div>'

def _forest(x, y, s):
    return f'<g transform="translate({x} {y}) scale({s})" fill="#245848"><path d="M0 0l-40 78h16l-35 60h20l-37 61h152l-37-61h20l-35-60h16Z"/><path d="M-6 190h12v38H-6Z"/></g>'

_HILLS = '<path fill="#82ab73" d="M0 330L160 123 285 302 400 86 640 332V640H0Z"/><path fill="#518464" d="M0 428Q215 264 640 375V640H0Z"/>'
_WOOD = _rep(9, lambda j: f'<rect x="{j * 80 - 36}" y="-10" width="77" height="670" rx="8" fill="{"#d58456" if j % 2 else "#f2ac70"}"/>')

SCENES = {
    "beach": f'<path fill="#38bbb8" d="M0 417H640V640H0Z"/><path d="M0 532Q270 423 650 517V640H0Z" fill="#ffcd83" stroke="#fff8dc" stroke-width="10"/><g color="#16665a" transform="translate(589 233) scale(.7)">{PALM}</g><g color="#208677" transform="translate(63 414) scale(-.6 .6)">{PALM}</g>',
    "pub": '<rect width="640" height="640" fill="#194230"/><g stroke="#ffeead" opacity=".28" fill="none">'
           + _rep(6, lambda j: f'<circle cx="320" cy="320" r="{200 + j * 30}" stroke-width="{3 if j % 2 else 10}"/>')
           + _rep(20, lambda j: f'<path d="M320 0V320" transform="rotate({j * 18 + 9} 320 320)"/>')
           + '</g><path d="M0 590H640V640H0Z" fill="#985237"/>',
    "lake": f'<path d="M0 329L140 102 228 211 350 19 660 358V640H0Z" fill="#82a6cb"/><path d="M140 102l-49 80 50-19 50 5ZM350 19l-60 95 62-28 77 22Z" fill="white"/>{_forest(42, 168, .93)}{_forest(585, 182, .85)}<path fill="#dff6ff" d="M0 347Q300 300 640 349V640H0Z"/><path d="M20 447H130M490 493H620M25 525H184" stroke="#8acde1" stroke-width="6"/>',
    "garden": '<path d="M0 389Q250 160 640 379V640H0Z" fill="#7fa24d"/><g stroke="#fff2ca" stroke-width="25"><path d="M0 410H640M0 521H640"/>'
              + _rep(12, lambda j: f'<path d="M{16 + j * 56} 365v264"/>') + '</g>'
              + _rep(12, lambda j: f'<g transform="translate({20 + 55 * j} {535 + 30 * sin(j):.1f})"><path d="M0 130V0q-55-40 0 24Q60-28 0 8" stroke="#2b6d38" fill="#479043" stroke-width="6"/><circle cy="40" r="25" fill="#e75330"/></g>'),
    "trail": _HILLS + _rep(10, lambda j: _forest(73 * j, 252 + j % 3 * 37, .82)) + '<path fill="#d29960" d="M0 485H640V640H0Z"/><path fill="#945435" d="M0 550Q130 469 211 539T640 518V640H0Z"/>',
    "camp": f'<circle cx="519" cy="135" r="87" fill="#ffa23a"/>{_HILLS}{_forest(45, 136, 1.6)}{_forest(589, 203, 1.4)}<path fill="#df9f48" d="M335 583L512 386 640 583Z"/><path fill="#523431" d="M472 583L512 386 600 583Z"/>',
    "cedar": _WOOD + '<path d="M0 427H640V640H0Z" fill="#a64924"/><path stroke="#ffbf86" stroke-width="26" d="M0 451H640M0 491H640M0 531H640M0 571H640M0 611H640"/><g class="mist" fill="none" stroke="#fff5dd" stroke-width="18" opacity=".62">'
             + _rep(5, lambda j: f'<path d="M{45 + j * 132} 370q-55-78 0-152t0-150"/>') + '</g>',
    "bell": '<rect width="640" height="640" fill="#234d53"/><g stroke="#f7f2ce" opacity=".17">' + _rep(17, lambda j: f'<path d="M0 {40 * j}h640M{40 * j} 0v640"/>') + '</g><g class="confetti">'
            + _rep(62, lambda j: f'<rect width="9" height="24" fill="{("#ffa297", "#faf1ba", "#89d0e6")[j % 3]}" transform="translate({j * 187 % 640} {j * 57 % 640}) rotate({j * 27})"/>') + '</g>',
    "court": '<rect width="640" height="640" fill="#83452f"/>'
             + _rep(12, lambda j: f'<g transform="translate({j * 55} 0)"><rect width="50" height="540" rx="7" fill="{("#542838", "#21484a", "#a05232")[j % 3]}"/><path stroke="#ecba64" stroke-width="7" d="M0 96H50M0 117H50M0 458H50M0 479H50"/></g>')
             + '<path d="M0 548H640" stroke="#e6a667" stroke-width="14"/>',
    "padel": '<rect width="640" height="640" fill="#2f6fb7"/><g stroke="#d9efff" stroke-width="5" fill="#ffffff1c">' + _rep(5, lambda j: f'<rect x="{j * 140 - 30}" y="-10" width="140" height="330"/>')
             + '</g><path d="M0 320H640V640H0Z" fill="#2a5da8"/><g stroke="#fff" stroke-width="8"><path d="M0 330H640M0 480H640M320 480V640"/></g><g fill="#d8ee4a" stroke="#fff" stroke-width="3"><circle cx="74" cy="560" r="21"/><circle cx="574" cy="410" r="17"/><circle cx="548" cy="586" r="24"/></g>',
    "sea": '<circle cx="520" cy="150" r="64" fill="#fff6d8"/><path d="M0 330H640V640H0Z" fill="#3f93ab"/><path d="M0 330L90 268 190 330ZM470 330L600 250 700 330Z" fill="#6d8fa1"/><g class="mist" fill="none" stroke="#dff4f6" stroke-width="7" stroke-linecap="round">'
           + _rep(16, lambda j: f'<path d="M{j * 173 % 600} {372 + j * 47 % 170}q22 -16 44 0t44 0"/>') + '</g><path d="M0 560Q300 500 640 572V640H0Z" fill="#e9d9b4"/>',
    "meadow": '<circle cx="110" cy="120" r="62" fill="#ffc93a"/><path d="M0 330Q190 230 380 320T640 290V640H0Z" fill="#a9cc62"/><path d="M0 430Q280 350 640 450V640H0Z" fill="#7bae48"/>'
              + _rep(26, lambda j: f'<g transform="translate({j * 151 % 640} {440 + j * 67 % 180})"><path d="M0 0v34" stroke="#3f7a33" stroke-width="5"/>' + _rep(5, lambda k: f'<circle cx="0" cy="-10" r="8" fill="{("#fff", "#ff9fb0", "#b79bf0")[j % 3]}" transform="rotate({k * 72})"/>') + '<circle r="7" fill="#ffc93a"/></g>'),
    "night": '<rect width="640" height="640" fill="#1d2b57"/><path d="M560 66a62 62 0 1 0 26 96a52 52 0 0 1 -26 -96" fill="#fff2c4"/><g fill="#fff2c4">' + _rep(34, lambda j: f'<circle cx="{j * 197 % 640}" cy="{j * 83 % 300}" r="{1.5 + j % 3}"/>')
             + f'</g>{_forest(60, 176, .9)}{_forest(150, 214, .7)}{_forest(598, 190, .85)}<path d="M0 380H640V560H0Z" fill="#34508f"/><g class="mist" stroke="#fff2c4" stroke-width="5" opacity=".6"><path d="M470 410H610M500 436H590M520 462H575M40 440H130M70 500H190"/></g><path d="M0 540Q300 490 640 556V640H0Z" fill="#2c4a35"/>',
    "bistro": '<rect width="640" height="640" fill="#7d2f2b"/><path d="M0 0H640V96H0Z" fill="#f6e3bd"/>' + _rep(8, lambda j: f'<path d="M{j * 80} 0h80v96a40 34 0 0 1 -80 0Z" fill="{"#f6e3bd" if j % 2 else "#b8403a"}"/>')
              + '<path d="M40 180H600V430H40Z" fill="#ffd58a" stroke="#52201d" stroke-width="16"/><path d="M226 180V430M414 180V430" stroke="#52201d" stroke-width="12"/><g><path d="M0 500H640V640H0Z" fill="#fff2da"/>'
              + _rep(48, lambda j: f'<rect x="{j % 16 * 40}" y="{500 + j // 16 * 47}" width="40" height="47" fill="#c8413c" opacity="{(j + j // 16) % 2 * .85}"/>') + '</g>',
    "fair": '<rect width="640" height="640" fill="#2b3f78"/><g fill="#3a5196">' + _rep(12, lambda j: f'<path d="M320 320L290 -160H350Z" transform="rotate({j * 30} 320 320)"/>')
            + '</g><path d="M0 52Q320 150 640 52" fill="none" stroke="#fff2da" stroke-width="5"/>' + _rep(11, lambda j: f'<path d="M{24 + j * 56} {62 + 44 * sin((j + .5) * .286):.0f}h38l-19 46Z" fill="{("#e2405c", "#fff2da", "#ffd65a")[j % 3]}"/>') + '<path d="M0 588H640V640H0Z" fill="#8a4b34"/>',
    "fuses": '<rect width="640" height="640" fill="#35636b"/><rect x="26" y="26" width="588" height="588" rx="18" fill="#8fb4b4" stroke="#1e4249" stroke-width="12"/>'
             + _rep(3, lambda r: f'<path d="M50 {118 + r * 200}H590" stroke="#a7b8b8" stroke-width="22"/>' + _rep(9, lambda j: f'<g transform="translate({56 + j * 60} {64 + r * 200})"><rect width="48" height="112" rx="5" fill="#b9d2d0" stroke="#6f9596" stroke-width="4"/><rect x="14" y="{34 if (j + r) % 4 else 54}" width="20" height="26" rx="3" fill="{"#1e4249" if (j + r) % 4 else "#e2483d"}"/></g>')),
    "chess": '<rect width="640" height="640" fill="#f3c74f"/>' + _rep(80, lambda j: f'<rect x="{j % 8 * 80}" y="{j // 8 * 80}" width="80" height="80" fill="#1d2f57" opacity="{(j + j // 8) % 2}"/>' if j < 64 else ""),
    "jigsaw": '<rect width="640" height="640" fill="#e0873f"/>' + _rep(16, lambda j: f'<g transform="translate({j % 4 * 160} {j // 4 * 160})"><path d="M0 0H60c-14 -34 54 -34 40 0H160V60c34 -14 34 54 0 40V160H100c14 34 -54 34 -40 0H0V100c-34 14 -34 -54 0 -40Z" fill="{("#f0a65a", "#f6bd7a")[(j + j // 4) % 2]}" stroke="#9a4d1c" stroke-width="4"/></g>' if j != 7 else ""),
    "arena": '<rect width="640" height="640" fill="#24525e"/>' + _rep(60, lambda j: f'<circle cx="{j * 61 % 640}" cy="{40 + j // 11 * 34}" r="15" fill="{("#ffd98e", "#f0725c", "#8fd0c4", "#fff2da")[j * 7 % 4]}" opacity=".75"/>')
             + '<path d="M0 250H640V300H0Z" fill="#fff2da"/><path d="M0 300H640V640H0Z" fill="#f1a65c"/><g fill="none" stroke="#fff" stroke-width="8"><path d="M-40 640Q320 240 680 640"/><path d="M-160 640Q320 80 800 640" stroke-dasharray="34 26"/></g>',
    "theatre": '<rect width="640" height="640" fill="#5a1626"/><path d="M320 -40L70 640H570Z" fill="#ffe9b0" opacity=".45"/>' + _rep(5, lambda j: f'<path d="M{j * 34 - 6} 0h36q-20 300 {-8 - j * 6} 600h-34Z" fill="{"#c92f3c" if j % 2 else "#a51f30"}"/><path d="M{646 - j * 34} 0h-36q20 300 {8 + j * 6} 600h34Z" fill="{"#c92f3c" if j % 2 else "#a51f30"}"/>')
               + _rep(8, lambda j: f'<path d="M{j * 80} 0h80v44a40 36 0 0 1 -80 0Z" fill="{"#d23a46" if j % 2 else "#b3263a"}" stroke="#ffcf5e" stroke-width="5"/>') + '<path d="M0 584H640V640H0Z" fill="#9a5a33"/>',
    "party": '<path d="M0 470H640V640H0Z" fill="#c9583f"/><path d="M0 470H640V486H0Z" fill="#fff2da"/><path d="M0 60Q160 170 320 70T640 60" fill="none" stroke="#284b4d" stroke-width="5"/><g stroke="#284b4d" stroke-width="3">'
             + _rep(12, lambda j: f'<circle cx="{26 + j * 53}" cy="{98 + 24 * sin(j * 1.05):.0f}" r="13" fill="{("#ff8d5c", "#ffd65a", "#6fc3b2", "#f2718a")[j % 4]}"/>') + '</g><g class="confetti">'
             + _rep(40, lambda j: f'<rect width="8" height="18" rx="3" fill="{("#e2583f", "#ffd65a", "#4aa694")[j % 3]}" transform="translate({j * 187 % 640} {150 + j * 57 % 300}) rotate({j * 27})"/>') + '</g>',
    "hearts": '<g class="mist">' + _rep(16, lambda j: f'<path fill="#ff7699" transform="translate({j * 179 % 640} {j * 75 % 640}) rotate({22 if j % 2 else -22})" d="M0 0C-45-50-75 0 0 50C75 0 45-50 0 0"/>') + '</g>',
}

def stage(sky, theme):
    """The square illustrated backdrop on inner pages."""
    return f'<svg viewBox="0 0 640 640" aria-hidden="true" class="backdrop"><defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset=".69" stop-color="#fff4d9"/></linearGradient></defs><rect height="640" width="640" fill="url(#wash)"/>{SCENES[theme]}<ellipse cx="320" cy="589" rx="204" ry="21" fill="#2b0d322e"/></svg>'
