// The gift finder's guessing. No page code in here, so it also runs in Node (see README).
// gift: {id, lv, age, fl, tags, plus, only}   shirt: {id, shirt:true, tags, whens, lang, offers:[{store,item,url}]}
const Guess = (() => {
  const AGE = {mum:'as', dad:'as', partner:'a', friend:'a', sibling:'a', colleague:'a', new:'a', grandma:'s', grandpa:'s', teen:'t', child:'k', baby:'b'}
  const DISTANT = ['colleague', 'new']
  const LV = {tshirt:1, sweatshirt:2, hoodie:3}
  const any = (a, b) => a.some(x => b.includes(x))
  const age = a => AGE[a.who] || 'as'

  // null = impossible for this person. Otherwise points and the clues that earned them.
  function score(g, a, ctx) {
    const why = []
    let n = 0
    const hit = (k, p) => { n += p; why.push(k) }
    if (g.shirt) {
      if (['child', 'baby'].includes(a.who)) return null
      if (g.for && a.who && !g.for.includes(a.who)) return null // "Airsoft Papa" is for dads
      if (g.lang !== ctx.lang && a.joke !== 'yes') return null
      if (a.budget && !g.offers.some(o => LV[o.item] <= +a.budget)) return null
      if (g.tags.includes(a.what)) hit('what', 10)
      if (g.whens.includes(a.when) && !(a.when === 'valentine' && a.who === 'partner')) hit('when', 9)
      if (!why.length) return null
      if (a.taste === 'f') hit('taste', 3)
      return {n, why}
    }
    const born = a.when === 'newbaby' && [...g.plus, ...g.only].includes('newbaby')
    if (!born && ![...age(a)].some(c => g.age.includes(c))) return null
    if (g.only.length && !g.only.includes(a.when)) return null
    if (a.budget && g.lv > +a.budget) return null
    if (a.soon === 'today') { if (g.fl.includes('w')) return null; n += g.fl.includes('d') ? 1.5 : 0 }
    if (DISTANT.includes(a.who) && g.fl.includes('n')) return null
    const inGroup = g.tags.some(t => ctx.group[t] === a.where)
    if (a.what) { if (g.tags.includes(a.what)) hit('what', 10); else if (g.tags.length && !g.fl.includes('g')) n -= 4 }
    else if (a.where && inGroup) hit('where', 6)
    if (g.only.includes(a.when)) hit('when', 8); else if (g.plus.includes(a.when)) hit('when', 5)
    if (g.fl.includes('g')) n += a.what || a.where ? 1 : 5
    if (a.taste) { if (g.fl.includes(a.taste)) hit('taste', 4); else n -= 1 }
    if (a.space === 'full') { if (g.fl.includes('c')) hit('space', 4); else n -= 4 }
    if (a.budget) { const d = +a.budget - g.lv; if (!d) hit('budget', 2); else n -= d * (g.fl.includes('x') ? .7 : 1.4) }
    if (DISTANT.includes(a.who) && g.fl.includes('s') && a.when !== 'retire') n -= 5
    if (a.who === 'baby' || a.who === 'child') n += g.age.length < 3 ? 3 : 0
    return {n, why}
  }

  // Same answers, same order: a shared link shows the same guesses.
  const seed = s => { let h = 7; for (const c of s) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h % 997 / 997 }

  function rank(gifts, a, ctx, out = []) {
    const key = JSON.stringify([a.who, a.when, a.what])
    return gifts.filter(g => !out.includes(g.id)).map(g => ({g, ...score(g, a, ctx)})).filter(r => r.why)
      .map(r => ({...r, n: r.n + seed(r.g.id + key) * .9})).sort((x, y) => y.n - x.n)
  }

  // Up to `count` guesses: one of our shirts first if one fits, then the best gifts, not three of a kind.
  function pick(gifts, a, ctx, out = [], count = 3, shown = []) {
    const all = rank(gifts, a, ctx, out)
    const res = []
    const shirt = all.find(r => r.g.shirt)
    if (shirt && !shown.some(g => g.shirt)) res.push(shirt)
    const rest = all.filter(r => !r.g.shirt)
    const best = rest.length ? rest[0].n : 0
    for (const strict of [true, false]) for (const r of rest) {
      if (res.length >= count) break
      const have = [...shown, ...res.map(x => x.g)]
      if (have.includes(r.g) || r.n < best - (strict ? 9 : 14)) continue
      if (strict && have.some(g => g.icon === r.g.icon)) continue
      if (strict && a.soon !== 'today' && r.g.fl.includes('x') && have.some(g => !g.shirt && g.fl.includes('x'))) continue
      res.push(r)
    }
    return res
  }

  // How many ideas could still win.
  function running(gifts, a, ctx) {
    const all = rank(gifts, a, ctx)
    const known = Object.keys(a).length
    if (!known) return gifts.length
    const best = Math.max(...all.map(r => r.n))
    return all.filter(r => r.g.shirt || r.n > best - Math.max(5, 17 - 2 * known)).length
  }

  const H = p => p <= 0 || p >= 1 ? 0 : -p * Math.log2(p) - (1 - p) * Math.log2(1 - p)

  // The next question, or null when another answer would not change much.
  function next(gifts, a, asked, ctx) {
    const open = k => !(k in a) && !asked.includes(k)
    if (open('who')) return 'who'
    if (open('when')) return 'when'
    if (a.who === 'child') { if (open('what')) return 'what' }
    else if (a.who !== 'baby' && open('what')) {
      if (open('where')) return 'where'
      if (a.where) return 'what'
    }
    const top = rank(gifts, a, ctx).filter(r => !r.g.shirt).slice(0, 24).map(r => r.g)
    const share = f => top.filter(f).length / (top.length || 1)
    const gain = {
      taste: ['f', 's', 'p', 'l'].reduce((n, f) => n + H(share(g => g.fl.includes(f))), 0) / 2.4,
      space: H(share(g => g.fl.includes('c'))) * .9,
      budget: Math.max(H(share(g => g.lv > 1)), H(share(g => g.lv > 2))),
      soon: .5
    }
    const best = Object.keys(gain).filter(k => open(k) && gain[k] > .3).sort((x, y) => gain[y] - gain[x])[0]
    if (best) return best
    if (open('joke') && foreign(gifts, a, ctx)) return 'joke'
    return null
  }

  // A shirt that fits, but is printed in another language than the page.
  function foreign(gifts, a, ctx) {
    if (rank(gifts, a, ctx).some(r => r.g.shirt)) return null
    const r = rank(gifts, {...a, joke: 'yes'}, ctx).find(r => r.g.shirt)
    return r ? r.g.lang : null
  }

  // "My dad, birthday, loves fishing, 30" -> {who, when, what, budget}
  function read(text, opts) {
    const a = {}
    let s = ' ' + text.toLowerCase() + ' '
    const find = g => {
      let win = null
      for (const [k, o] of Object.entries(opts[g])) {
        if (!o.k) continue
        const m = s.match(new RegExp('(?:^|[^\\p{L}\\d])(' + o.k + ')(?![\\p{L}\\d])', 'u'))
        if (m && (!win || m[1].length > win.m.length)) win = {k, m: m[1]}
      }
      if (win) { a[g] = win.k; s = s.replace(win.m, ' ') }
    }
    const old = s.match(/\b(\d{1,2})\s*(?:years?|yrs?|yo|y\/o|jahre?|j\.|anni)/)
    if (old) { s = s.replace(old[0], ' '); const y = +old[1]; if (y < 2) a.who = 'baby'; else if (y < 12) a.who = 'child'; else if (y < 18) a.who = 'teen' }
    const full = s
    find('when')
    if (!a.who) { find('who'); if (!a.who) { const rest = s; s = full; find('who'); s = rest } }
    for (const g of ['what', 'taste', 'space', 'soon']) find(g)
    if (!a.what) find('where')
    const money = s.match(/\b(\d{1,4})\b/)
    if (money) { const m = +money[1]; a.budget = String(m <= 20 ? 1 : m <= 40 ? 2 : m <= 80 ? 3 : 4) }
    if (a.what) { const w = opts.what[a.what].w; if (w !== 'kid') a.where = w }
    return a
  }

  return {score, rank, pick, running, next, foreign, read}
})()
if (typeof module !== 'undefined') module.exports = Guess
