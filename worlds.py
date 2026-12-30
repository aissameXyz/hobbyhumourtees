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
    "hearts": '<g class="mist">' + _rep(16, lambda j: f'<path fill="#ff7699" transform="translate({j * 179 % 640} {j * 75 % 640}) rotate({22 if j % 2 else -22})" d="M0 0C-45-50-75 0 0 50C75 0 45-50 0 0"/>') + '</g>',
}

def stage(sky, theme):
    """The square illustrated backdrop on inner pages."""
    return f'<svg viewBox="0 0 640 640" aria-hidden="true" class="backdrop"><defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset=".69" stop-color="#fff4d9"/></linearGradient></defs><rect height="640" width="640" fill="url(#wash)"/>{SCENES[theme]}<ellipse cx="320" cy="589" rx="204" ry="21" fill="#2b0d322e"/></svg>'
