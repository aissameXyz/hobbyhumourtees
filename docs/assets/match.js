// The same matcher runs in the browser and the build tests.
function shortlist(products, answers) {
  const weights = {hobby: 8, when: 4, who: 2, mood: 1}
  const clues = Object.keys(weights).filter(k => answers[k])
  const eligible = []
  for (const p of products) {
    if (answers.language && p.lang.split('-')[0] !== answers.language) continue
    const offers = p.offers.filter(o =>
      (!answers.store || o.store === answers.store) &&
      (!answers.item || o.item === answers.item))
    if (!offers.length) continue
    const hits = clues.filter(k => [p[k]].flat().includes(answers[k]))
    eligible.push({key:p.key, offers, hits, score:hits.reduce((n,k)=>n+weights[k],0)})
  }
  const ranked = eligible.filter(r => !clues.length || r.score).sort((a,b)=>b.score-a.score)
  const exact = ranked.filter(r => r.hits.length === clues.length)
  return {count:eligible.length, partial:!exact.length && !!ranked.length, picks:(exact.length ? exact : ranked).slice(0,3)}
}
if (typeof module !== 'undefined') module.exports = shortlist
