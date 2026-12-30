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

