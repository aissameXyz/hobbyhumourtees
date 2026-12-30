'use strict'
const $=(s,root=document)=>root.querySelector(s)
const $$=(s,root=document)=>Array.from(root.querySelectorAll(s))
$('#locale').onchange=e=>{location.href=e.target.value+location.hash}
$('.menu').onclick=e=>e.currentTarget.setAttribute('aria-expanded',$('nav').classList.toggle('open'))
$('nav').onclick=()=>{$('nav').classList.remove('open');$('.menu').setAttribute('aria-expanded','false')}

if($('.show')){
  let pos=0,start
  const slides=$$('.slide'),reel=$('.reel')
  function show(j){
    pos=(j+slides.length)%slides.length
    $('.show').replaceChildren(slides[pos].content.cloneNode(true))
    $$('[data-design]').forEach((b,n)=>{
      b.setAttribute('aria-pressed',n===pos)
      if(n===pos) reel.scrollLeft=b.offsetLeft-(reel.clientWidth-b.offsetWidth)/2
    })
  }
  $('.next').onclick=()=>show(pos+1)
  $('.prev').onclick=()=>show(pos-1)
  reel.onclick=e=>{const b=e.target.closest('[data-design]');if(b)show(+b.dataset.design)}
  $('.show').ontouchstart=e=>start=e.touches[0].clientX
  $('.show').ontouchend=e=>{
    const dx=start-e.changedTouches[0].clientX
    if(Math.abs(dx)>42){e.preventDefault();show(pos+Math.sign(dx))}
  }
  $('.picker').onkeydown=e=>{
    if(['ArrowLeft','ArrowRight'].includes(e.key)){
      e.preventDefault()
      show(pos+(e.key==='ArrowLeft'?-1:1))
      $('[data-design][aria-pressed=true]').focus({preventScroll:true})
    }
  }
}
for(const a of $$('.thumbs a'))a.onclick=e=>{
  if(e.ctrlKey||e.metaKey||e.shiftKey)return
  e.preventDefault()
  $('.photo img').src=a.href
  $('.photo img').alt=$('img',a).alt
  $$('.thumbs a').forEach(el=>el.setAttribute('aria-current',el===a))
}

if($('#clues'))initFinder()
function initFinder(){
  const {data,opts,w}=JSON.parse($('#data').textContent)
  const form=$('#clues'),results=$('#results'),picks=$('#picks')
  const buttons=$$('[data-group]'),selects=$$('select',form)
  const answers={},drafts=new Map()
  const clean=()=>new URLSearchParams(answers).toString()
  const writeURL=()=>{
    const hash=clean()
    try { history.replaceState(null,'',location.pathname+location.search+(hash?'#'+hash:'')) }
    catch { /* Local previews may deny history updates. */ }
  }
  function sync(){
    for(const b of buttons)b.setAttribute('aria-pressed',answers[b.dataset.group]===b.dataset.value)
    for(const s of selects)s.value=answers[s.name]||''
    const result=shortlist(data,answers)
    const hasClues=!!clean()
    const message=!result.count?w.no:!result.picks.length?w.none:result.partial?w.partial:''
    $('output',form).textContent=message||(hasClues ? w.fits+' · '+result.picks.length : '')
    $('.tag').textContent=hasClues?String(result.picks.length):'?'
    $('.parcel').classList.toggle('opened',hasClues)
    $('.local-warning').hidden=true
    $('.share').textContent=w.share
    $('input',results).hidden=true
    results.hidden=!hasClues
    picks.replaceChildren()
    $('p[role=status]',results).textContent=message
    for(const pick of result.picks){
      const card=$('#ideas [data-key="'+pick.key+'"]').cloneNode(true)
      const matches=document.createElement('strong')
      matches.className='reason'
      matches.textContent=w.match+' · '+[...pick.hits,...['store','item','language'].filter(k=>answers[k])].map(k=>opts[k][answers[k]]).join(' · ')
      $('.idea-copy',card).prepend(matches)
      for(const a of $$('.offer',card))if(!pick.offers.some(o=>o.url===a.href))a.remove()
      $('.result-tools',card).hidden=false
      const note=$('textarea',card)
      if(drafts.has(pick.key))note.value=drafts.get(pick.key)
      note.oninput=()=>drafts.set(pick.key,note.value)
      $('.print-note',card).onclick=()=>{
        $('#paper-card img').src=$('img',card).src
        $('#paper-card p').textContent=$('textarea',card).value
        document.body.classList.add('printing')
        const img=$('#paper-card img')
        const print=()=>window.print()
        if(img.decode)img.decode().then(print,print)
        else print()
      }
      picks.append(card)
    }
  }
  window.addEventListener('afterprint',()=>document.body.classList.remove('printing'))
  function change(k,v){
    if(v)answers[k]=v
    else delete answers[k]
    sync()
    writeURL()
  }
  function scrollToForm(){
    form.scrollIntoView({block:'start'})
    buttons[0].focus({preventScroll:true})
  }
  function reveal(){
    results.focus({preventScroll:true})
    results.scrollIntoView({block:'start'})
  }
  function restore(){
    const hash=new URLSearchParams(location.hash.slice(1))
    for(const [k,options] of Object.entries(opts)){
      delete answers[k]
      const v=hash.get(k)
      if(v && Object.hasOwn(options,v))answers[k]=v
    }
    $('#limits').open=selects.some(s=>answers[s.name])
    sync()
    if(clean())reveal()
    else if(location.hash==='#ideas')$('#ideas').scrollIntoView()
  }
  form.hidden=false
  for(const b of buttons)b.onclick=()=>{
    const {group,value}=b.dataset
    change(group,answers[group]===value?'':value)
  }
  for(const button of $$('[data-guess]'))button.onclick=()=>{
    const p=data.find(d=>d.key===button.dataset.guess)
    answers.hobby=p.hobby
    answers.mood=p.mood
    $('.guess').open=false
    sync();writeURL();reveal()
  }
  for(const s of selects)s.onchange=()=>change(s.name,s.value)
  for(const a of $$('.shortcuts a'))a.onclick=e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey)return
    e.preventDefault()
    if(a.hash===location.hash)restore()
    else location.hash=a.hash
  }
  form.onsubmit=e=>{
    e.preventDefault()
    if(!clean()){
      $('#ideas').scrollIntoView()
      return
    }
    reveal()
  }
  for(const b of $$('.reset'))b.onclick=e=>{
    e.preventDefault()
    for(const k of Object.keys(answers))delete answers[k]
    drafts.clear()
    $('#paper-card p').textContent=''
    $('#limits').open=false
    sync();writeURL();scrollToForm()
  }
  $('.edit').onclick=scrollToForm
  $('.share').onclick=async()=>{
    const url=location.href.split('#')[0]+'#'+clean()
    const field=$('input',results)
    try{
      if(location.protocol==='file:'){ $('.local-warning').hidden=false;return }
      await navigator.clipboard.writeText(url)
      $('.share').textContent=w.copied
    }catch{
      field.value=url;field.hidden=false;field.select()
    }
  }
  window.addEventListener('hashchange',restore)
  restore()
}
