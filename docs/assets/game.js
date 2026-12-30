'use strict'
// The gift guessing game. Questions, copy and ideas come from #data (finder.py), the guessing from match.js.
if (document.getElementById('game')) (() => {
  const D = JSON.parse($('#data').textContent), {ui, ask, opts} = D
  const pool = [...D.shirts, ...D.gifts]
  const ctx = {lang: D.lang, group: Object.fromEntries(Object.entries(opts.what).map(([k, o]) => [k, o.w]))}
  const base = $('link[rel=stylesheet][href*="site.css"]').getAttribute('href').split('assets/')[0]
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches
  const store = D.lang !== 'en' ? D.lang : /^en-(US|CA)/.test(navigator.language) ? 'com' : 'co.uk'
  const game = $('#game'), booth = $('.booth'), desk = $('.desk'), say = $('.say'), answers = $('.answers'), pk = $('.pk'), line = $('.line')
  const STEPS = ['who', 'when', 'where', 'what', 'taste', 'space', 'budget', 'soon', 'joke']
  let a = {}, skipped = [], out = [], shown = [], q = null, count = pool.length, timer = 0, done = false

  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n }
  function use(href, cls) {
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use')
    u.setAttribute('href', href); s.setAttribute('aria-hidden', 'true'); if (cls) s.setAttribute('class', cls); s.append(u); return s
  }
  const icon = n => use(base + 'assets/gift-icons.svg#' + n)
  const button = (cls, text, go) => { const b = el('button', cls, text); b.type = 'button'; b.onclick = go; return b }
  const fill = (s, v) => s.replace(/\{\w\}/, v)

  // ---------- the parcel
  function mood(m, ms) {
    pk.dataset.mood = m
    clearTimeout(timer)
    if (ms) timer = setTimeout(() => { pk.dataset.mood = '' }, ms)
  }
  if (!calm) addEventListener('pointermove', e => {
    const r = pk.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height * .6, d = Math.hypot(x, y) || 1
    const far = Math.min(1, d / 160) * 9
    $('.pk-pupils').style.transform = `translate(${x / d * far}px,${y / d * far}px)`
  }, {passive: true})
  answers.addEventListener('pointermove', () => answers.classList.remove('still'))
  pk.onclick = () => mood('oh', 700)
  function burst() {
    if (calm) return
    const box = $('.pop')
    box.replaceChildren(...Array.from({length: 34}, (_, j) => {
      const i = el('i'); i.style.cssText = `--x:${(j * 47 % 100 - 50) * 7}px;--y:${-120 - j * 31 % 190}px;--r:${j * 77}deg;--c:${['#ffdf43', '#f96443', '#4fa3a0', '#e84a78', '#fff4d9'][j % 5]};animation-delay:${j % 6 * 30}ms`
      return i
    }))
    setTimeout(() => box.replaceChildren(), 1900)
  }

  // ---------- small things around the question
  function race(again) {
    const n = Math.max(1, Math.min(again ? pool.length : count, Guess.running(pool, a, ctx))), b = $('.race b'), from = count
    $('.race').hidden = !Object.keys(a).length || done
    $$('.pile i').forEach((x, j) => x.classList.toggle('out', j >= Math.max(1, Math.round(n / pool.length * 36))))
    count = n
    if (calm || from === n) { b.textContent = n; return }
    const t0 = performance.now()
    const tick = t => { const p = Math.min(1, Math.max(0, (t - t0) / 600)); b.textContent = Math.round(from + (count - from) * p); if (p < 1 && count === n) requestAnimationFrame(tick) }
    requestAnimationFrame(tick)
  }
  const label = k => k === 'joke' ? opts.joke[a.joke].n : opts[k][a[k]].n
  function view(v) {
    const s = use('#s-' + opts.where[v].s), u = s.firstChild
    s.setAttribute('preserveAspectRatio', 'xMidYMid slice'); s.setAttribute('viewBox', '0 ' + ({out: 150, sport: 110, sofa: 90, kitchen: 60, shed: 40}[v] || 40) + ' 640 427'); u.setAttribute('width', 640); u.setAttribute('height', 640)
    if (v === 'social') ['friend', 'colleague', 'partner'].forEach((f, j) => { const x = u.cloneNode(); x.setAttribute('href', '#f-' + f); for (const [k, n] of [['x', 40 + j * 180], ['y', 245], ['width', 210], ['height', 222]]) x.setAttribute(k, n); s.append(x) })
    return s
  }
  const pic = (k, v) => k === 'who' ? use('#f-' + v) : k === 'where' ? view(v) : k === 'budget' ? icon('coins') : icon(opts[k][v].i)
  function clues(fresh) {
    const box = $('.clues'), list = STEPS.filter(k => k in a && !(k === 'where' && a.what))
    box.hidden = !list.length
    box.lastElementChild.replaceChildren(...list.map((k, j) => {
      const b = button('clue' + (k === fresh ? ' fresh' : ''), null, () => back(k))
      b.style.setProperty('--tilt', (j * 5 % 9 - 4) + 'deg')
      b.append(pic(k, a[k]), el('span', '', label(k)))
      return b
    }))
    $('.booth-scene use').setAttribute('href', '#s-' + (a.where ? opts.where[a.where].s : 'party'))
    booth.style.setProperty('--grow', a.budget ? .72 + a.budget * .1 : .92)
  }
  function url() {
    const p = new URLSearchParams(STEPS.filter(k => k in a).map(k => [k, a[k]]))
    if (done) p.set('go', 1)
    try { history.replaceState(null, '', location.pathname + location.search + (p.size !== 0 && String(p) ? '#' + p : '')) } catch { /* a local preview may refuse */ }
  }
  function back(k) {
    delete a[k]
    if (k === 'who') { if (a.what && opts.what[a.what].w === 'kid') { delete a.what; delete a.where } }
    if (k === 'where' || k === 'what') { delete a.where; delete a.what }
    if (k !== 'budget') delete a.joke
    skipped = skipped.filter(x => x !== k && x !== 'where' && x !== 'what')
    done = false; out = []; shown = []
    turn(k === 'what' && a.who !== 'child' ? 'where' : k)
  }
  function set(k, v) {
    a[k] = v
    if (k === 'who') tidy()
    mood(['happy', 'oh', 'happy', 'hmm'][Object.keys(a).length % 4], 900)
    turn(null, k)
  }
  // An earlier answer can rule out a later one, e.g. a child who retires.
  function tidy() {
    for (const k of ['when', 'what', 'where']) if (a[k] && !choices(k).includes(a[k])) delete a[k]
    if (['child', 'baby'].includes(a.who)) delete a.where
  }

  // ---------- questions
  const NOT = {
    child: ['mum', 'valentine', 'wedding', 'home', 'retire', 'newbaby', 'graduation'], teen: ['mum', 'wedding', 'home', 'retire', 'newbaby'],
    baby: ['mum', 'valentine', 'wedding', 'home', 'retire', 'graduation', 'thanks', 'getwell'], mum: ['graduation'], dad: ['graduation'], partner: [], friend: ['mum'], sibling: ['mum'],
    grandma: ['graduation', 'newbaby'], grandpa: ['graduation', 'newbaby'], colleague: ['mum', 'valentine'], new: ['mum', 'valentine', 'retire']
  }
  function choices(k) {
    if (k === 'when') return Object.keys(opts.when).filter(v => !(NOT[a.who] || []).includes(v))
    const works = v => pool.some(g => g.tags.includes(v) && Guess.score(g, {who: a.who, when: a.when, what: v}, ctx))
    if (k === 'what') return Object.keys(opts.what).filter(v => (a.who === 'child' ? opts.what[v].w === 'kid' || v === 'football' : a.where ? opts.what[v].w === a.where : opts.what[v].w !== 'kid') && works(v))
    if (k === 'where') return Object.keys(opts.where).filter(w => Object.keys(opts.what).some(v => opts.what[v].w === w && works(v)))
    return Object.keys(opts[k])
  }
  function turn(force, fresh) {
    done = false
    game.classList.remove('done')
    q = force || Guess.next(pool, a, skipped, ctx)
    clues(fresh); race(!!force || fresh === 'line'); url()
    if (!q) return guess()
    const kid = q === 'what' && a.who === 'child'
    say.textContent = q === 'joke' ? fill(ask.joke, D.langs[Guess.foreign(pool, a, ctx)]) : ask[kid ? 'kid' : q]
    answers.className = 'answers still a-' + q
    if (q === 'budget') answers.replaceChildren(stretch())
    else answers.replaceChildren(...choices(q).map((v, j) => {
      const b = button('stamp', null, () => set(q, v))
      b.style.setProperty('--j', j)
      b.dataset.value = v
      b.append(pic(q, v), el('span', '', opts[q][v].n))
      return b
    }))
    line.hidden = !(q === 'who' && !Object.keys(a).length)
    $('.steps').hidden = q === 'who'
    $('.now').hidden = Object.keys(a).length < 3
    replay(desk)
    if (fresh || force) { say.focus({preventScroll: true}); if (desk.getBoundingClientRect().top < 0 || say.getBoundingClientRect().bottom > innerHeight) game.scrollIntoView({block: 'start'}) }
  }
  const replay = n => { n.classList.remove('in'); void n.offsetWidth; n.classList.add('in') }
  function stretch() {
    const box = el('div', 'stretch'), r = el('input'), o = el('output')
    r.type = 'range'; r.min = 1; r.max = 4; r.value = 2; r.setAttribute('aria-label', say.textContent)
    const show = () => { o.textContent = opts.budget[r.value].n; r.setAttribute('aria-valuetext', o.textContent); booth.style.setProperty('--grow', .72 + r.value * .1) }
    r.oninput = () => { show(); mood(r.value > 3 ? 'happy' : r.value < 2 ? 'hmm' : '', 900) }
    show()
    box.append(o, r, button('pill', ui.big, () => set('budget', r.value)))
    return box
  }
  $('.skip').onclick = () => { skipped.push(q); if (q === 'where') skipped.push('what'); mood('hmm', 900); turn(null, 'skip') }
  $('.now').onclick = () => { q = null; guess() }
  line.onsubmit = e => {
    e.preventDefault()
    const got = Guess.read($('#line').value, opts)
    if (!Object.keys(got).length) { $('p', line).textContent = ui.typeno; mood('hmm', 1200); return }
    a = got; skipped = []; tidy(); mood('happy', 1200); turn(null, 'line')
  }

  // ---------- guesses
  function guess(quick) {
    done = true; out = []; shown = []
    line.hidden = true; $('.steps').hidden = true; $('.race').hidden = true
    const go = () => {
      const res = Guess.pick(pool, a, ctx, out, 3, shown)
      game.classList.add('done')
      say.textContent = res.length ? ui.reveal : ui.empty
      answers.className = 'answers guesses'
      answers.replaceChildren(...res.map((r, j) => card(r, j)), tools())
      shown = res.map(r => r.g)
      mood(res.length ? 'open' : 'hmm'); if (res.length) burst()
      url(); replay(desk); say.focus({preventScroll: true}); game.scrollIntoView({block: 'start'})
    }
    if (quick || calm) return go()
    say.textContent = ui.think; answers.replaceChildren(); mood('shake')
    setTimeout(() => { if (done) go() }, 1300)
  }
  function tools() {
    const box = el('div', 'actions')
    const more = button('outline', ui.more, () => {
      const res = Guess.pick(pool, a, ctx, [...out, ...shown.map(g => g.id)], 3, [])
      if (!res.length) { more.remove(); return }
      res.forEach((r, j) => box.before(card(r, j)))
      shown.push(...res.map(r => r.g)); mood('open')
      box.previousElementSibling.previousElementSibling.scrollIntoView({block: 'nearest'})
    })
    const field = el('input'); field.readOnly = true; field.hidden = true; field.setAttribute('aria-label', 'URL')
    const share = button('outline', ui.share, async () => {
      try { await navigator.clipboard.writeText(location.href); share.textContent = ui.copied } catch { field.value = location.href; field.hidden = false; field.select() }
    })
    box.append(more, share, button('again', ui.again, () => { a = {}; skipped = []; $('#line').value = ''; count = pool.length; turn(null, 'again') }), field)
    return box
  }
  function card(r, j) {
    const g = r.g, c = el('article', 'guess-card' + (g.shirt ? ' ours' : ''))
    c.style.setProperty('--j', j)
    const top = el('div', 'gift')
    if (g.shirt) {
      const img = el('img'); img.src = base + 'img/' + g.slug + '/artwork.webp'; img.alt = ''; [img.width, img.height] = g.size
      const link = el('a', 'gift'); link.href = pageRoot() + 'designs/' + g.slug + '/'; link.style.background = g.color; link.append(img, el('b', 'sticker', ui.ours)); link.setAttribute('aria-label', g.name)
      c.append(link)
    } else { top.append(icon(g.icon)); c.append(top) }
    const copy = el('div', 'guess-copy'), h = el('h3', '', g.name)
    if (g.shirt) h.lang = g.lang
    copy.append(h, el('p', '', g.why))
    if (g.shirt && a.soon === 'today') copy.append(el('p', 'late', ui.late))
    if (r.why.length) copy.append(el('small', 'because', ui.because + ': ' + r.why.map(k => label(k)).join(' · ')))
    if (g.shirt) {
      const row = el('div', 'offers')
      const fits = g.offers.filter(o => !a.budget || {tshirt: 1, sweatshirt: 2, hoodie: 3}[o.item] <= +a.budget), near = fits.filter(o => o.store === store)
      for (const o of near.length ? near : fits) row.append(out_(o.url, `${o.label} · Amazon.${o.store} ↗`))
      copy.append(row, el('small', '', fill(ui.printed, D.langs[g.lang])))
    } else if (g.fl.includes('x')) copy.append(el('small', '', g.lv > 1 ? ui.book : ui.nobuy))
    else { if (a.soon === 'today') copy.append(el('small', '', ui.near)); copy.append(out_(`https://www.amazon.${store}/s?k=${encodeURIComponent(g.name)}`, fill(ui.find, store) + ' ↗')) }
    const verdict = el('div', 'verdict')
    verdict.append(button('pill', ui.yes, () => won(c, g)), button('', ui.has, () => swap(c, g, ui.dupe)), button('', ui.not, () => swap(c, g, ui.nope)))
    copy.append(verdict); c.append(copy)
    return c
  }
  const pageRoot = () => $('.logo').getAttribute('href')
  function out_(href, text) { const x = el('a', 'offer', text); x.href = href; x.target = '_blank'; x.rel = 'nofollow noopener'; return x }
  function swap(c, g, words) {
    out.push(g.id)
    const rest = shown.filter(x => x !== g)
    const [r] = Guess.pick(pool, a, ctx, [...out, ...rest.map(x => x.id)], 1, g.shirt ? [] : rest.concat(D.shirts.slice(0, 1)))
    say.textContent = r ? words : ui.empty
    mood(r ? 'oh' : 'hmm', 900)
    if (!r) { c.remove(); shown = rest; say.focus({preventScroll: true}); return }
    shown = [...rest, r.g]
    const n = card(r, 0); c.replaceWith(n); n.tabIndex = -1; n.focus({preventScroll: true})
  }
  function won(c, g) {
    say.textContent = ui.won; mood('open'); burst()
    for (const x of $$('.guess-card')) x.classList.toggle('winner', x === c)
    answers.classList.add('has-winner')
    if ($('.note', c)) return
    const box = el('div', 'note'), lab = el('label', '', D.words.message), t = el('textarea')
    t.rows = 3; t.maxLength = 220; t.value = g.shirt ? g.quip : g.name
    lab.append(t)
    box.append(el('strong', '', D.words.write), lab, el('small', '', D.words.privacy), button('outline', D.words.printCard, () => {
      const paper = $('#paper-card'), img = $('img', paper), svg = $('svg', paper)
      $('p', paper).textContent = t.value
      img.hidden = !g.shirt; svg.toggleAttribute('hidden', !!g.shirt)
      const print = () => { document.body.classList.add('printing'); window.print() }
      if (g.shirt) { img.src = base + 'img/' + g.slug + '/artwork.webp'; img.decode().then(print, print) } else { $('use', svg).setAttribute('href', base + 'assets/gift-icons.svg#' + g.icon); print() }
    }))
    $('.verdict', c).replaceWith(box)
    game.scrollIntoView({block: 'start'}); say.focus({preventScroll: true})
  }
  addEventListener('afterprint', () => document.body.classList.remove('printing'))

  // ---------- start, from scratch or from a link
  function restore() {
    const p = new URLSearchParams(location.hash.slice(1))
    if (location.hash === '#ideas') return false
    const old = p.get('hobby')
    if (old) { if (D.niche[old]) p.set('what', D.niche[old]); else if (D.occasion[old]) p.set('when', D.occasion[old]) }
    if (D.whenOld[p.get('when')]) p.set('when', D.whenOld[p.get('when')])
    a = {}; skipped = []
    for (const k of STEPS) if (p.get(k) && Object.hasOwn(opts[k], p.get(k))) a[k] = p.get(k)
    if (a.what) { const w = opts.what[a.what].w; if (w === 'kid') { delete a.where; a.who = 'child' } else a.where = w }
    tidy()
    if (p.get('go') && Object.keys(a).length) { q = null; clues(); guess(true); return true }
    turn(null, Object.keys(a).length ? 'link' : null)
    return true
  }
  addEventListener('hashchange', () => { if (restore()) game.scrollIntoView({block: 'start'}) })
  if (!restore()) turn()
})()
