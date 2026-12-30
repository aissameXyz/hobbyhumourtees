/* Hobby & Humour Tees: motion. Every page works without this file. No tracking, no storage. */
(function () {
'use strict';
var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
var BASE = document.currentScript.src.replace(/site\.js.*$/, ''), LANG = document.documentElement.lang.slice(0, 2);
var calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
var INK = '#2b0a2a', CREAM = '#fff3d9';
var rnd = function (a, b) { return a + Math.random() * (b - a); }, lerp = function (a, b, t) { return a + (b - a) * t; };
var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
var out = function (t) { return 1 - Math.pow(1 - t, 3); }, back = function (t) { var c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };

/* countdown days */
var DAYS = document.body.dataset.days || '{d}';
$$('[data-date]').forEach(function (el) { var d = Math.ceil((new Date(el.dataset.date) - new Date()) / 864e5); if (d > 0 && d < 200) el.textContent = DAYS.replace('{d}', d); });

/* ---------------------------------------------------------------- sprites and drawing */
var SPR = {};
function sprite(n) { if (!SPR[n]) { SPR[n] = new Image(); SPR[n].src = BASE + 'fx/' + n + '.webp'; } return SPR[n]; }
var NEED = { mud: ['pizza', 'boot'], mugs: ['goggles'], cupid: ['arrow'], bell: ['bell'], fish: ['flag'], objection: ['objection'] };
function pic(c, n, w) { var i = sprite(n); if (i.naturalWidth) { var h = w * i.naturalHeight / i.naturalWidth; c.drawImage(i, -w / 2, -h / 2, w, h); } }
function shape(c, fill, line, w) { c.lineJoin = c.lineCap = 'round'; if (line) { c.strokeStyle = line; c.lineWidth = w; c.stroke(); } if (fill) { c.fillStyle = fill; c.fill(); } }
function poly(c, p) { c.beginPath(); p.forEach(function (q, i) { c[i ? 'lineTo' : 'moveTo'](q[0], q[1]); }); c.closePath(); }

/* tip at 0,0, flying from the lower right */
function drawDart(c, s) {
  c.save(); c.scale(s, s); c.rotate(.62);
  function body(l, w) {
    poly(c, [[0, 0], [46, -4], [46, 4]]); shape(c, '#dfe3df', l, w);
    c.beginPath(); c.roundRect(44, -10, 62, 20, 7); shape(c, CREAM, l, w);
    poly(c, [[104, -5], [150, -5], [150, 5], [104, 5]]); shape(c, '#0d3b26', l, w);
    poly(c, [[142, 0], [172, -34], [224, -38], [240, 0], [224, 38], [172, 34]]); shape(c, '#ee4f12', l, w);
  }
  body(CREAM, 13); body(INK, 4.5);
  c.strokeStyle = INK; c.lineWidth = 3.5; [58, 70, 82, 94].forEach(function (x) { c.beginPath(); c.moveTo(x, -9); c.lineTo(x, 9); c.stroke(); });
  poly(c, [[148, 0], [222, -5], [222, 5]]); shape(c, CREAM); c.restore();
}
function drawFish(c, s, flip) {
  c.save(); c.scale(s * (flip ? -1 : 1), s);
  function b() { c.beginPath(); c.moveTo(-70, 0); c.quadraticCurveTo(-10, -52, 62, -4); c.quadraticCurveTo(70, 0, 62, 6); c.quadraticCurveTo(-10, 48, -70, 0); c.closePath(); }
  function t() { poly(c, [[-60, 0], [-104, -32], [-92, 0], [-104, 32]]); }
  t(); shape(c, 0, CREAM, 16); b(); shape(c, 0, CREAM, 16);
  t(); shape(c, '#c93f12', INK, 6); b(); shape(c, '#f26a2b', INK, 6);
  c.save(); b(); c.clip(); c.fillStyle = CREAM; c.beginPath(); c.ellipse(4, 34, 66, 22, 0, 0, 7); c.fill();
  c.strokeStyle = INK; c.lineWidth = 5; [-34, -16, 2].forEach(function (x) { c.beginPath(); c.moveTo(x, -40); c.quadraticCurveTo(x + 9, -22, x, -8); c.stroke(); }); c.restore();
  c.fillStyle = '#fff'; c.beginPath(); c.arc(40, -7, 8, 0, 7); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(42, -7, 4, 0, 7); c.fill(); c.restore();
}
function drawMug(c, s, col) {
  c.save(); c.scale(s, s);
  function h() { c.beginPath(); c.ellipse(36, 2, 19, 21, 0, 0, 7); }
  function b() { c.beginPath(); c.roundRect(-36, -36, 68, 74, [4, 4, 13, 13]); }
  h(); c.strokeStyle = CREAM; c.lineWidth = 24; c.stroke(); b(); shape(c, 0, CREAM, 17);
  h(); c.strokeStyle = INK; c.lineWidth = 17; c.stroke(); h(); c.strokeStyle = col; c.lineWidth = 7; c.stroke();
  b(); shape(c, col, INK, 6); c.fillStyle = CREAM; c.fillRect(-33, -33, 62, 9);
  c.strokeStyle = CREAM; c.lineWidth = 5; c.beginPath(); c.moveTo(-22, -10); c.lineTo(-22, 22); c.stroke(); c.restore();
}
function drawPage(c, s, label) {
  c.save(); c.scale(s, s); c.beginPath(); c.roundRect(-46, -52, 92, 104, 6); shape(c, CREAM, INK, 6);
  c.fillStyle = '#f4510b'; c.fillRect(-43, -49, 86, 26); c.fillStyle = INK; [-22, 22].forEach(function (x) { c.beginPath(); c.arc(x, -36, 5, 0, 7); c.fill(); });
  c.font = '34px Display'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(label, 0, 16); c.restore();
}
function drawSheet(c, s, seed) {
  c.save(); c.scale(s, s); c.beginPath(); c.roundRect(-34, -44, 68, 88, 4); shape(c, '#fff', INK, 5);
  c.strokeStyle = seed > .5 ? '#d81b10' : INK; c.lineWidth = 4; [-24, -10, 4, 18].forEach(function (y, i) { c.beginPath(); c.moveTo(-22, y); c.lineTo(i === 3 ? 4 : 22, y); c.stroke(); }); c.restore();
}
function blob(r) { var n = 15, p = []; for (var i = 0; i < n; i++) p.push(r * (i % 2 ? rnd(.55, .78) : rnd(.95, 1.35))); return { p: p, r: r, d: [0, 1, 2, 3, 4].map(function () { return [rnd(0, 6.28), rnd(1.5, 2.1), rnd(.07, .17)]; }), w: rnd(-.3, .3) * r, l: rnd(1, 2.4) * r }; }
function drawBlob(c, b, drip) {
  var n = b.p.length, pt = b.p.map(function (r, i) { var a = i / n * 6.283; return [Math.cos(a) * r, Math.sin(a) * r]; });
  function path() { c.beginPath(); for (var i = 0; i < n; i++) { var p = pt[i], q = pt[(i + 1) % n], m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; if (!i) { var o = pt[n - 1]; c.moveTo((o[0] + p[0]) / 2, (o[1] + p[1]) / 2); } c.quadraticCurveTo(p[0], p[1], m[0], m[1]); } c.closePath(); }
  function all(col, g) {
    path(); shape(c, col, g ? col : 0, g); c.strokeStyle = col; c.lineWidth = b.r * .24 + g; c.lineCap = 'round'; c.beginPath(); c.moveTo(b.w, 0); c.lineTo(b.w, b.r * .5 + b.l * drip); c.stroke();
    b.d.forEach(function (d) { c.beginPath(); c.arc(Math.cos(d[0]) * d[1] * b.r, Math.sin(d[0]) * d[1] * b.r, d[2] * b.r + g / 2, 0, 7); c.fillStyle = col; c.fill(); });
  }
  all('#1d0f04', 10); all('#7a4a14', 0); c.strokeStyle = '#b77a2a'; c.lineWidth = b.r * .09; c.beginPath(); c.arc(0, 0, b.r * .52, 3.5, 4.7); c.stroke();
}

/* ---------------------------------------------------------------- stage: two canvases around the content */
function Stage(host) {
  var S = this, back_ = document.createElement('canvas'), front = document.createElement('canvas');
  back_.className = 'fx fxb'; front.className = 'fx'; back_.setAttribute('aria-hidden', 'true'); front.setAttribute('aria-hidden', 'true');
  host.insertBefore(back_, host.firstChild); host.appendChild(front);
  var cb = back_.getContext('2d'), cf = front.getContext('2d'), dpr = Math.min(2, devicePixelRatio || 1), run = 0, last = 0;
  S.host = host; S.ents = []; S.timers = [];
  S.size = function () { S.w = host.clientWidth; S.h = host.clientHeight; [back_, front].forEach(function (c) { c.width = S.w * dpr; c.height = S.h * dpr; }); S.floor = S.h - ($('.picks', host) ? $('.picks', host).offsetHeight : 0); S.k = clamp(S.w / 1300, .55, 1.15); kick(); };
  function frame(now) {
    var dt = Math.min(.034, (now - last) / 1000 || .016); last = now;
    [cb, cf].forEach(function (c) { c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, S.w, S.h); });
    var busy = false;
    S.ents = S.ents.filter(function (e) {
      if (now < e.t0) { busy = true; return true; }
      var c = e.behind ? cb : cf, t = (now - e.t0) / 1000; c.save(); var r = e.draw(c, t, dt); c.restore();
      if (r === 'gone') return false; if (r !== 'still') busy = true; return true;
    });
    if (busy) requestAnimationFrame(frame); else run = 0;
  }
  function kick() { if (!run) { run = 1; last = performance.now(); requestAnimationFrame(frame); } }
  S.add = function (draw, delay, behind) { var e = { draw: draw, t0: performance.now() + (delay || 0), behind: behind }; S.ents.push(e); kick(); return e; };
  S.later = function (f, ms) { S.timers.push(setTimeout(f, ms)); };
  S.clear = function () { S.ents = []; S.timers.forEach(clearTimeout); S.timers = []; S.n = 0; kick(); };
  /* tidy up: whatever landed on the text goes away again */
  S.tidy = function (ms) { clearTimeout(S.tt); S.tt = setTimeout(function () { var old = S.ents.filter(function (e) { return !e.behind; }); if (!old.length) return; front.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 420 }).onfinish = function () { S.ents = S.ents.filter(function (e) { return old.indexOf(e) < 0; }); S.n = 0; kick(); }; }, ms); };
  S.kick = kick; S.n = 0; S.size(); addEventListener('resize', S.size);
}
/* a thing that falls, bounces and comes to rest (or leaves) */
function thing(S, o) {
  var x = o.x, y = o.y, vx = o.vx || 0, vy = o.vy || 0, a = o.a || 0, va = o.va || 0, rest = 0;
  S.add(function (c, t, dt) {
    if (rest < .3) {
      vy += (o.g || 2300) * dt; if (o.air) { vy = Math.min(vy, o.air); x += Math.sin(t * 3.2 + o.x) * 70 * dt; } x += vx * dt; y += vy * dt; a += va * dt;
      if (o.r && y > S.floor - o.r) { y = S.floor - o.r; if (Math.abs(vy) < 130) { rest += dt; vy = 0; vx *= .8; var u = Math.round(a / (o.flat || 1e-3)) * (o.flat || 1e-3); a = lerp(a, u, .25); va = 0; } else { vy *= -.46; vx *= .7; va *= -.6; } }
    }
    if (y > S.h + 220) return 'gone'; if (o.life && t > o.life) return 'gone';
    c.translate(x, y); c.rotate(a); if (o.air) c.scale(.25 + .75 * Math.abs(Math.cos(t * 2.1 + o.x)), 1); o.paint(c); return rest >= .3 ? 'still' : 0;
  }, o.delay);
}
function shake(el, px) { if (el && el.animate) el.animate([0, 1, -1, .7, -.5, .2, 0].map(function (k, i) { return { transform: 'translate(' + k * px + 'px,' + (i % 2 ? -k : k) * px * .6 + 'px)' }; }), { duration: 340 }); }
function spot(S, sel) { var h = $(sel, S.host), r = h && h.getBoundingClientRect(), o = S.host.getBoundingClientRect(); return r ? { x: r.left - o.left, y: r.top - o.top, w: r.width, h: r.height } : { x: 0, y: 0, w: S.w, h: S.h }; }
function letters(S) { return $$('.ch', S.host); }

/* ---------------------------------------------------------------- one scene per hobby: start() plays once, tap() answers the visitor */
var FX = {
  darts: {
    start: function (S) { var L = letters(S).filter(function (e) { return e.textContent.trim().length; }), o = S.host.getBoundingClientRect(); [.3, .62, .93].forEach(function (f, i) { S.later(function () { var e = L[Math.floor(L.length * f)]; if (!e) return; var r = e.getBoundingClientRect(); o = S.host.getBoundingClientRect(); FX.darts.tap(S, r.left - o.left + r.width * .5, r.top - o.top + r.height * .45); }, i * 380); }); S.later(function () { if (S.n === 3) { S.ents.forEach(function (e) { if (e.dart) e.drop = performance.now(); }); S.n = 0; setTimeout(function () { S.kick(); }, 0); } }, 4600); },
    tap: function (S, x, y) {
      if (S.n >= 3) { S.ents.forEach(function (e) { if (e.dart) e.drop = performance.now(); }); S.n = 0; }
      S.n++; var hit = 0, n = S.n, fall = 0, tilt = rnd(-.22, .22), e = S.add(function (c, t, dt) {
        var k = clamp(t / .24, 0, 1); if (k < 1) { var q = k * k * (3 - 2 * k); c.translate(lerp(x + 760, x, q), lerp(y + 560, y, q) - Math.sin(q * 3.14) * 120); c.rotate(tilt); drawDart(c, S.k * lerp(2.5, 1, q)); return; }
        if (!hit) { hit = 1; bump(S, x, y, 130); if (n === 3) score(S, x, y); }
        if (e.drop) { fall += dt; c.translate(x + fall * 60, y + fall * fall * 1900); c.rotate(tilt + fall * 2.4); drawDart(c, S.k); return y + fall * fall * 1900 > S.h + 260 ? 'gone' : 0; }
        c.translate(x, y); c.rotate(tilt + Math.sin((t - .24) * 60) * .16 * Math.exp(-(t - .24) * 9)); drawDart(c, S.k); return t > .9 ? 'still' : 0;
      }); e.dart = 1;
    }
  },
  steam: {
    start: function (S) { for (var i = 0; i < 9; i++) ribbon(S, S.w * (i + .5) / 9 + rnd(-30, 30), S.floor + 60, rnd(0, 900), 1); wave(S, 14, 2); },
    tap: function (S, x, y) { for (var i = -1; i < 2; i++) ribbon(S, x + i * 52 * S.k, y + 70, (i + 1) * 110, .8); wave(S, 7, 1); }
  },
  mud: {
    start: function (S) { [[.44, .2], [.6, .9], [.53, .66], [.9, .22], [.36, .97]].forEach(function (p, i) { S.later(function () { splat(S, S.w * p[0], S.floor * p[1], rnd(34, 64)); }, i * 230); }); S.later(function () { slice(S, S.w * .56, -80); }, 1250); },
    tap: function (S, x, y) { S.n++; if (S.n % 3 === 0) slice(S, x, y); else if (S.n % 3 === 2) print_(S, x, y); else splat(S, x, y, rnd(38, 70)); }
  },
  mugs: {
    start: function (S) { [[.48, 0], [.56, 1], [.63, 2], [.52, 1]].forEach(function (p, i) { S.later(function () { FX.mugs.drop(S, S.w * p[0], -60, p[1]); }, i * 210); }); },
    drop: function (S, x, y, k) { thing(S, { x: x, y: y, vx: rnd(-60, 60), a: rnd(-.5, .5), va: rnd(-4, 4), flat: 6.283, r: (k === 2 ? 46 : 38) * S.k * 1.2, paint: function (c) { if (k === 2) pic(c, 'goggles', 190 * S.k); else drawMug(c, S.k * 1.2, k ? '#4d9ad6' : '#f5a417'); } }); },
    tap: function (S, x, y) { S.n++; if (S.ents.length > 14) S.ents.shift(); FX.mugs.drop(S, x, y, S.n % 3); }
  },
  beans: {
    start: function (S) { S.w < 860 ? [[.05, .3], [.95, .42]] : [[.5, .46], [.56, .8], [.985, .72], [.62, .3]].forEach(function (p, i) { vine(S, S.w * p[0], S.floor, S.floor * p[1], i * 170, true); }); },
    tap: function (S, x, y) { vine(S, x, S.floor, Math.max(60, S.floor - y), 0, false); if (S.ents.length > 14) S.ents.splice(5, 1); }
  },
  fish: {
    start: function (S) { S.add(function (c, t) { var k = back(clamp(t / .6, 0, 1)); c.translate(S.w * .47, S.floor + 130 * (1 - k) * 2); c.rotate(Math.sin(t * 7) * .1 * Math.exp(-t * 1.1)); c.fillStyle = INK; c.fillRect(-5, -150 * S.k, 10, 170 * S.k); c.translate(92 * S.k, -140 * S.k); pic(c, 'flag', 200 * S.k); return t > 4 ? 'still' : 0; }, 150, true);
      [[.1, 0], [.4, 380], [.62, 700], [.28, 1100], [.52, 1500]].forEach(function (p, i) { jump(S, S.w * p[0], S.floor + 30, i % 2 ? -1 : 1, p[1], rnd(.75, 1.1)); }); },
    tap: function (S, x, y) { hole(S, x, y); jump(S, x, y, x > S.w / 2 ? -1 : 1, 130, 1, y); }
  },
  days: {
    start: function (S) { var f = spot(S, '.fig'), cx = f.x + f.w * .5, r = Math.min(f.w * .62, S.floor * .46); S.add(function (c, t) { var k = out(clamp(t / 1.9, 0, 1)); c.translate(cx, lerp(S.floor + r, S.floor * .5, k)); [[r, INK], [r - 9, CREAM], [r - 24, '#ff9a3d']].forEach(function (q) { c.beginPath(); c.arc(0, 0, q[0], 0, 7); c.fillStyle = q[1]; c.fill(); }); return k === 1 ? 'still' : 0; }, 0, true);
      for (var i = 0; i < 8; i++) page_(S, S.w * rnd(.02, .62), -80 - i * 20, i * 260);
      letters(S).forEach(function (e, i) { e.animate([{ transform: 'none' }, { transform: 'rotate(-9deg) translateY(4%)' }, { transform: 'none' }], { duration: 2600, delay: 700 + i * 40, easing: 'ease-in-out' }); }); },
    tap: function (S, x, y) { page_(S, x, y, 0); page_(S, x + 40, y - 30, 90); }
  },
  bell: {
    start: function (S) { var x = S.w * (S.w < 860 ? .84 : .5), y = 110 * S.k; S.add(function (c, t) { if (t > 3) return 'gone'; var k = t < .35 ? back(t / .35) : t > 2.6 ? 1 - (t - 2.6) / .4 : 1, r = t < 2.2 ? Math.sin(t * 58) * .09 : 0; c.translate(x, y - (1 - k) * 300); c.rotate(r); pic(c, 'bell', 170 * S.k); }, 0); rings(S, x, y, 350); rings(S, x, y, 1150); S.later(function () { letters(S).forEach(function (e) { e.animate([0, 1, -1, 1, -1, 1, 0].map(function (k) { return { transform: 'translateX(' + k * 4 + 'px) rotate(' + k * 1.5 + 'deg)' }; }), { duration: 110, iterations: 12 }); }); }, 350); for (var i = 0; i < 16; i++) sheet(S, S.w * rnd(.05, .95), S.floor + 60, 500 + i * 70); },
    tap: function (S, x, y) { rings(S, x, y, 0); for (var i = 0; i < 5; i++) sheet(S, x, y, i * 30, 1); }
  },
  objection: {
    start: function (S) { var f = spot(S, '.fig'); slam(S, S.w < 860 ? S.w * .72 : f.x + f.w * .02, S.floor * (S.w < 860 ? .52 : .3), 300, -.12, 3.4); slam(S, S.w < 860 ? S.w * .24 : f.x + f.w * .92, S.floor * .82, 900, .1, 2.6); },
    tap: function (S, x, y) { slam(S, x, y, 0, rnd(-.25, .25), 2.6); }
  },
  cupid: {
    start: function (S) { fly(S, -340, S.floor * .5, S.w * .5, S.floor * .42, 100); fly(S, -340, S.floor * .85, S.w * .46, S.floor * .8, 1500); },
    tap: function (S, x, y) { fly(S, x < S.w / 2 ? S.w + 340 : -340, y + rnd(-120, 120), x, y, 0); }
  }
};
function bump(S, x, y, rad) { var o = S.host.getBoundingClientRect(); letters(S).forEach(function (e) { var r = e.getBoundingClientRect(), dx = r.left + r.width / 2 - o.left - x, dy = r.top + r.height / 2 - o.top - y, d = Math.hypot(dx, dy); if (d < rad) { var f = (1 - d / rad) * 16, n = d || 1; e.animate([{ transform: 'none' }, { transform: 'translate(' + dx / n * f + 'px,' + dy / n * f + 'px) rotate(' + (dx > 0 ? f : -f) * .7 + 'deg)' }, { transform: 'none' }], { duration: 480, easing: 'cubic-bezier(.2,1.8,.4,1)' }); } }); }
/* three darts, 26 points: every pub player's usual */
function score(S, x, y) { x = clamp(x + 90, 60, S.w - 90); y = Math.max(80, y - 40); S.add(function (c, t) { if (t > 2.2) return 'gone'; var k = back(clamp(t / .3, 0, 1)); c.globalAlpha = t > 1.9 ? (2.2 - t) / .3 : 1; c.translate(x, y - t * 14); c.rotate(-.08); c.scale(k, k); c.font = 86 * S.k + 'px Display'; c.textAlign = 'center'; c.lineJoin = 'round'; c.strokeStyle = CREAM; c.lineWidth = 18; c.strokeText('26', 0, 0); c.fillStyle = '#ee4f12'; c.fillText('26', 0, 0); }, 120); }
function wave(S, px, times) { letters(S).forEach(function (e, i) { e.animate([{ transform: 'none' }, { transform: 'translateY(' + -px + 'px) skewX(6deg)' }, { transform: 'translateY(' + px * .5 + 'px) skewX(-6deg)' }, { transform: 'none' }], { duration: 1500, delay: i * 60, iterations: times, easing: 'ease-in-out' }); }); }
function ribbon(S, x, y, delay, size) {
  var h = rnd(150, 260) * S.k * size, ph = rnd(0, 6), sp = rnd(190, 290), w = rnd(20, 36) * S.k * size;
  S.add(function (c, t) {
    var yy = y - t * sp; if (yy < -h || t > 4) return 'gone'; c.translate(x, yy); c.globalAlpha = clamp(t * 3, 0, 1) * clamp((4 - t) * 1.5, 0, 1) * .94;
    var L = [], R = []; for (var i = 0; i <= 14; i++) { var u = i / 14, sx = Math.sin(u * 5.2 + ph + t * 2.4) * 30 * S.k, ww = Math.sin(u * 3.14) * w; L.push([sx - ww, u * h]); R.unshift([sx + ww, u * h]); }
    var p = L.concat(R); c.beginPath(); p.forEach(function (q, i) { var n = p[(i + 1) % p.length], m = [(q[0] + n[0]) / 2, (q[1] + n[1]) / 2]; if (!i) c.moveTo(m[0], m[1]); else c.quadraticCurveTo(q[0], q[1], m[0], m[1]); }); c.closePath(); shape(c, CREAM, INK, 5);
  }, delay);
}
function splat(S, x, y, r) { var b = blob(r * S.k * 1.1), hit = 0; S.add(function (c, t) { if (!hit) { hit = 1; bump(S, x, y, 170); } if (t > 6) return 'gone'; var k = t < .1 ? lerp(.3, 1.2, t / .1) : lerp(1.2, 1, clamp((t - .1) / .1, 0, 1)); c.translate(x, y + Math.max(0, t - 5) * 900 * Math.max(0, t - 5)); c.scale(k, k); drawBlob(c, b, out(clamp((t - .2) / 2.4, 0, 1))); }); }
function slice(S, x, y) { thing(S, { x: x, y: y, vx: rnd(-50, 50), vy: -200, va: rnd(-3, 3), flat: 6.283, r: 58 * S.k, paint: function (c) { pic(c, 'pizza', 170 * S.k); } }); }
function print_(S, x, y) { var a = rnd(-.5, .5), hit = 0; S.add(function (c, t) { if (!hit && t > .12) { hit = 1; shake(S.host, 7); } if (t > 6) return 'gone'; var k = lerp(2.4, 1, clamp(t / .13, 0, 1)); c.globalAlpha = clamp((6 - t) * 2, 0, 1); c.translate(x, y); c.rotate(a); c.scale(k, k); pic(c, 'boot', 200 * S.k); }); }
function vine(S, x, y, h, delay, behind) {
  var n = Math.max(3, Math.round(h / 58)), amp = 24 * S.k, dir = x < S.w * .5 ? 1 : -1, ph = rnd(0, 6), px = function (u) { return x + Math.sin(u * 7 + ph) * amp - Math.sin(ph) * amp + (x < 40 || x > S.w - 40 ? dir * 30 * u : 0); };
  S.add(function (c, t) {
    var g = out(clamp(t / (.6 + h / 520), 0, 1)), i, u;
    function stem() { c.beginPath(); for (i = 0; i <= 40 * g; i++) { u = i / 40; c[i ? 'lineTo' : 'moveTo'](px(u), y - u * h); } }
    stem(); c.lineCap = 'round'; c.strokeStyle = INK; c.lineWidth = 17 * S.k; c.stroke(); stem(); c.strokeStyle = '#2f7d32'; c.lineWidth = 8 * S.k; c.stroke();
    for (i = 1; i <= n; i++) { u = i / (n + .4); var k = back(clamp((g - u) * 7, 0, 1)); if (k <= 0) continue; var s = i % 2 ? 1 : -1; c.save(); c.translate(px(u), y - u * h); c.scale(k * S.k * s, k * S.k); c.rotate(-.35 + Math.sin(t * 5 + i) * .12 * Math.exp(-t * .8));
      if (i % 4 === 3) { c.beginPath(); c.arc(30, 14, 21, 0, 7); shape(c, '#dd3a1c', INK, 6); c.fillStyle = CREAM; c.beginPath(); c.arc(23, 7, 5, 0, 7); c.fill(); poly(c, [[30, -4], [14, -13], [28, -10], [32, -20], [36, -9], [48, -10]]); shape(c, '#2f7d32', INK, 4); }
      else { c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(14, -38, 58, -42, 78, -12); c.bezierCurveTo(56, 16, 20, 20, 0, 0); c.closePath(); shape(c, i % 4 ? '#4fae4b' : '#7cc443', INK, 6); c.beginPath(); c.moveTo(6, -1); c.quadraticCurveTo(34, -18, 62, -13); c.strokeStyle = INK; c.lineWidth = 3.5; c.stroke(); }
      c.restore(); }
    return g === 1 && t > 4 ? 'still' : 0;
  }, delay, behind);
}
function jump(S, x, y, dir, delay, size, stop) { var vy = -rnd(980, 1180) * Math.sqrt(S.k), vx = dir * rnd(130, 230), done; S.add(function (c, t) { var yy = y + vy * t + 1050 * t * t; if (t > .3 && yy > (stop || S.floor) + 60) return 'gone'; if (t < .02 && !done) { done = 1; drops(S, x, y); } if (stop) { c.beginPath(); c.rect(0, 0, S.w, stop + 6); c.clip(); } c.translate(x + vx * t, yy); c.rotate(Math.atan2(vy + 2100 * t, vx * dir) * dir * .85); drawFish(c, size * S.k, dir < 0); }, delay); }
function drops(S, x, y) { for (var i = 0; i < 9; i++) (function (r) { thing(S, { x: x, y: y - 10, vx: rnd(-260, 260), vy: rnd(-720, -300), g: 1900, life: .9, paint: function (c) { c.beginPath(); c.arc(0, 0, r, 0, 7); shape(c, '#fff', INK, 5); } }); })(rnd(5, 11) * S.k); }
function hole(S, x, y) { S.add(function (c, t) { if (t > 2) return 'gone'; var k = t < 1.6 ? back(clamp(t / .25, 0, 1)) : 1 - (t - 1.6) / .4; c.translate(x, y); c.scale(S.k * Math.max(0, k), S.k * Math.max(0, k)); [[112, 38, INK], [106, 33, CREAM], [97, 27, '#6fc3ee'], [80, 19, INK]].forEach(function (q) { c.beginPath(); c.ellipse(0, 0, q[0], q[1], 0, 0, 7); c.fillStyle = q[2]; c.fill(); }); }); }
var SAT = { en: 'SAT', de: 'SA', it: 'SAB' }[LANG] || 'SAT';
function page_(S, x, y, delay) { thing(S, { x: x, y: y, delay: delay, air: rnd(150, 230), a: rnd(-.4, .4), va: rnd(-.7, .7), paint: function (c) { drawPage(c, S.k * 1.05, SAT); } }); }
function sheet(S, x, y, delay, near) { var z = Math.random(); S.later(function () { thing(S, { x: x, y: y, vx: rnd(-240, 240), vy: near ? rnd(-900, -500) : -Math.sqrt(2 * 1500 * S.floor * rnd(.45, .95)), g: 1500, a: rnd(-1, 1), va: rnd(-4, 4), paint: function (c) { drawSheet(c, S.k * .9, z); } }); }, delay); }
function rings(S, x, y, delay) { S.add(function (c, t) { if (t > .9) return 'gone'; for (var i = 0; i < 3; i++) { var u = t * 1.5 - i * .16; if (u <= 0 || u >= 1) continue; c.globalAlpha = 1 - u; c.strokeStyle = '#d81b10'; c.lineWidth = 13 * S.k; c.lineCap = 'round'; [-.75, 2.39].forEach(function (a) { c.beginPath(); c.arc(x, y, (90 + u * 190) * S.k, a, a + 1.5); c.stroke(); }); } }, delay); }
function slam(S, x, y, delay, a, life) { var hit = 0; S.add(function (c, t) { if (t > life + .7) return 'gone'; var k = lerp(3.4, 1, clamp(t / .15, 0, 1)), f = Math.max(0, t - life); if (!hit && t > .15) { hit = 1; shake(S.host, 12); bump(S, x, y, 260); } c.globalAlpha = clamp(t / .06, 0, 1); c.translate(x, y + f * f * 2600); c.rotate(a + f * .8); c.scale(k, k); pic(c, 'objection', 340 * S.k); }, delay); }
/* aims for the heart, always misses */
function fly(S, x0, y0, tx, ty, delay) {
  var d = x0 < tx ? 1 : -1, w = 230 * S.k, R = 105 * S.k, ax = tx - d * 130 * S.k, T = 2.1;
  function at(u) { if (u < .4) { var q = u / .4; return [lerp(x0, ax, q), lerp(y0, ty + R * .5, q) - Math.sin(q * 3.14) * 40]; } if (u < .72) { var g = (u - .4) / .32 * 6.283; return [ax + d * Math.sin(g) * R, ty + R * .5 - R + Math.cos(g) * R]; } var v = (u - .72) / .28; return [ax + d * v * (S.w * .75 + 400), ty + R * .5 - v * v * S.floor * .8]; }
  S.add(function (c, t) { var u = t / T; if (u > 1) return 'gone'; var p = at(u), q = at(Math.min(1, u + .008)), a = Math.atan2(q[1] - p[1], q[0] - p[0]); c.translate(p[0], p[1]); c.rotate(a); if (Math.cos(a) < 0 && d < 0) c.scale(1, -1); pic(c, 'arrow', w); }, delay);
  S.later(function () { bump(S, tx, ty, 200); }, delay + T * 420);
}

/* ---------------------------------------------------------------- letters */
function split(el) {
  var txt = el.textContent; el.textContent = ''; var sr = document.createElement('span'), vis = document.createElement('span'); sr.className = 'sr'; sr.textContent = txt; vis.setAttribute('aria-hidden', 'true'); vis.className = 'vis';
  txt.split(/( +)/).forEach(function (w) { if (!w.trim()) { vis.appendChild(document.createTextNode(' ')); return; } var b = document.createElement('span'); b.className = 'wd'; w.split('').forEach(function (l) { var s = document.createElement('span'); s.className = 'ch'; s.textContent = l; b.appendChild(s); }); vis.appendChild(b); });
  el.appendChild(sr); el.appendChild(vis);
}
var ENTER = {
  drop: function (i) { return [{ transform: 'translateY(-130%) rotate(' + (i % 2 ? 24 : -24) + 'deg)', opacity: 0 }, { transform: 'none', opacity: 1 }]; },
  rise: function (i) { return [{ transform: 'translateY(90%) scaleY(.3)', opacity: 0 }, { transform: 'none', opacity: 1 }]; },
  spin: function (i) { return [{ transform: 'scale(0) rotate(' + (i % 2 ? 120 : -120) + 'deg)', opacity: 0 }, { transform: 'none', opacity: 1 }]; },
  slam: function (i) { return [{ transform: 'scale(2.6)', opacity: 0 }, { transform: 'none', opacity: 1 }]; }
}, HOW = { darts: 'slam', steam: 'rise', mud: 'drop', mugs: 'drop', beans: 'rise', fish: 'rise', days: 'rise', bell: 'spin', objection: 'slam', cupid: 'spin' };
function enter(list, kind, delay) { list.forEach(function (e, i) { e.animate(ENTER[kind](i), { duration: 460, delay: delay + i * 24, easing: 'cubic-bezier(.2,1.5,.4,1)', fill: 'backwards' }); }); return delay + list.length * 24 + 300; }

function tappable(S, get) {
  S.host.addEventListener('click', function (ev) { if (ev.target.closest('a,button,input,summary') || String(getSelection())) return; var o = S.host.getBoundingClientRect(), f = FX[get()]; if (f) { f.tap(S, ev.clientX - o.left, ev.clientY - o.top); S.tidy(6500); } });
  S.host.classList.add('tap');
}
function ready(n, f) { var l = (NEED[n] || []).map(function (s) { var i = sprite(s); return i.decode ? i.decode().catch(function () {}) : 0; }); Promise.all(l).then(f); }

/* ---------------------------------------------------------------- home hero */
var hero = $('#hero');
if (hero) (function () {
  var ps = $$('#picks a'), i = 0, n = 0, h1 = $('#say'), ex = $('#excuse'), see = $('#see'), btn = $('#another'), fig = $('#fig'), strip = $('#picks'), ask = $('#ask'), wipe = $('#wipe'), S = calm ? null : new Stage(hero);
  function fit() { h1.style.fontSize = ''; if (innerWidth <= 860) return; var box = h1.closest('.wrap'), tx = h1.parentNode, z = Math.min(innerWidth * .088, 150); for (; z > 40; z -= 3) { h1.style.fontSize = z + 'px'; if (tx.scrollHeight <= box.clientHeight && h1.scrollWidth <= h1.clientWidth) break; } }
  function play(first) {
    var fx = ps[i].dataset.fx, t = enter(letters(S), HOW[fx] || 'drop', first ? 520 : 200);
    ask.animate([{ transform: 'scale(0) rotate(-14deg)' }, { transform: 'none' }], { duration: 380, delay: first ? 60 : 0, easing: 'cubic-bezier(.2,1.7,.4,1)', fill: 'backwards' });
    var me = n; ready(fx, function () { S.later(function () { if (me === n && FX[fx]) { FX[fx].start(S); S.tidy(8500); } }, t); });
  }
  if (S) { split($('#sorry')); split(ex); }
  fit();
  function put(k) {
    var a = ps[k], img = $('img', fig); i = k; img.src = a.dataset.src; img.alt = a.dataset.alt; ask.textContent = a.dataset.ask; ex.textContent = a.dataset.x; h1.className = a.dataset.x.length > 20 ? 'long' : ''; see.href = a.href;
    if (S) split(ex); fit(); document.body.style.setProperty('--world', a.dataset.c);
    ps.forEach(function (p, j) { if (j === k) p.setAttribute('aria-current', 'true'); else p.removeAttribute('aria-current'); });
    if (strip.scrollWidth > strip.clientWidth) strip.scrollTo({ left: a.offsetLeft - strip.clientWidth / 2 + a.offsetWidth / 2, behavior: calm ? 'auto' : 'smooth' });
  }
  function go(k, from) {
    var me = ++n, im = new Image(); im.src = ps[k].dataset.src;
    (im.decode ? im.decode() : Promise.resolve()).catch(function () {}).then(function () {
      if (me !== n) return; if (!S) return put(k);
      S.clear(); var o = hero.getBoundingClientRect(), r = from.getBoundingClientRect(), x = r.left + r.width / 2 - o.left, y = r.top + r.height / 2 - o.top, R = Math.hypot(Math.max(x, o.width - x), Math.max(y, o.height - y));
      wipe.style.background = ps[k].dataset.c;
      $('img', fig).animate([{}, { transform: 'translate(-50%,105%) rotate(' + rnd(-9, 9) + 'deg)' }], { duration: 230, easing: 'ease-in', fill: 'forwards' }).id = 'out';
      wipe.animate([{ clipPath: 'circle(0 at ' + x + 'px ' + y + 'px)' }, { clipPath: 'circle(' + R + 'px at ' + x + 'px ' + y + 'px)' }], { duration: 520, easing: 'cubic-bezier(.5,0,.2,1)' }).onfinish = function () { if (me === n) document.body.classList.remove('wiping'); };
      document.body.classList.add('wiping');
      setTimeout(function () {
        if (me !== n) return; put(k); var img = $('img', fig); img.getAnimations().forEach(function (a) { a.cancel(); });
        img.animate([{ transform: 'translate(-50%,100%)' }, { transform: 'translate(-50%,0)' }], { duration: 560, easing: 'cubic-bezier(.2,1.35,.4,1)' }); play();
      }, 260);
    });
  }
  ps.forEach(function (a, k) { a.addEventListener('click', function (ev) { if (ev.metaKey || ev.ctrlKey || ev.shiftKey || k === i) return; ev.preventDefault(); go(k, a); }); });
  btn.hidden = false; btn.addEventListener('click', function () { go((i + 1) % ps.length, btn); });
  addEventListener('resize', fit); if (document.fonts) document.fonts.ready.then(function () { fit(); if (S) S.size(); });
  if (!S) return;
  $('#hint').hidden = false; tappable(S, function () { return ps[i].dataset.fx; }); play(true);
  $('img', fig).animate([{ transform: 'translate(-50%,100%)' }, { transform: 'translate(-50%,0)' }], { duration: 700, easing: 'cubic-bezier(.2,1.35,.4,1)' });
  if (matchMedia('(hover:hover)').matches) hero.addEventListener('pointermove', function (ev) { var x = ev.clientX / innerWidth - .5, y = ev.clientY / innerHeight - .5; fig.style.transform = 'translate(' + x * -26 + 'px,' + Math.max(0, y * 14) + 'px) rotate(' + x * 2.2 + 'deg)'; });
})();

/* ---------------------------------------------------------------- washing line gift finder */
var line = $('#line');
if (line) (function () {
  var list = $('.pegs', line), wears = $$('.wear', line), links = $$('.for a[data-g]'), more = $('#linego'), rope = $('path', line), st = wears.map(function () { return { a: 0, v: 0 }; }), run = 0, lastY = scrollY, lastX = 0;
  function sag() { var on = wears.filter(function (w) { return !w.hidden; }), W = Math.max(list.scrollWidth, line.clientWidth), D = 46; rope.parentNode.setAttribute('width', W); rope.setAttribute('d', 'M0 14Q' + W / 2 + ' ' + (14 + D * 2) + ' ' + W + ' 14'); on.forEach(function (w) { var u = (w.offsetLeft + w.offsetWidth / 2) / W; w.style.marginTop = 4 * D * u * (1 - u) + 'px'; }); }
  function tick() {
    var y = scrollY, x = list.scrollLeft, push = clamp((y - lastY) * .05 + (x - lastX) * .22, -5, 5), busy = 0; lastY = y; lastX = x;
    wears.forEach(function (w, i) { var s = st[i]; s.v += push * (1 + (i % 3) * .25) - s.a * .035 - s.v * .035; s.a = clamp(s.a + s.v, -34, 34); if (Math.abs(s.a) + Math.abs(s.v) > .05) busy = 1; w.firstElementChild.style.transform = 'rotate(' + s.a.toFixed(2) + 'deg)'; });
    if (busy || push) requestAnimationFrame(tick); else run = 0;
  }
  function kick() { if (!run && !calm) { run = 1; lastY = scrollY; lastX = list.scrollLeft; requestAnimationFrame(tick); } }
  function pick(a) {
    var g = a.dataset.g, was = wears.map(function (w) { return w.hidden ? null : w.getBoundingClientRect().left; });
    links.forEach(function (l) { if (l === a) l.setAttribute('aria-current', 'true'); else l.removeAttribute('aria-current'); });
    wears.forEach(function (w) { w.hidden = (' ' + w.dataset.tags + ' ').indexOf(' ' + g + ' ') < 0; }); list.scrollLeft = 0; sag();
    more.href = a.href; more.textContent = a.dataset.t; more.hidden = false;
    if (!calm) { var k = 0; wears.forEach(function (w, i) { if (w.hidden) return; var to = w.getBoundingClientRect().left; w.animate(was[i] === null ? [{ transform: 'translateY(-130%)' }, { transform: 'none' }] : [{ transform: 'translateX(' + (was[i] - to) + 'px)' }, { transform: 'none' }], { duration: 620, delay: k * 70, easing: 'cubic-bezier(.2,1.3,.4,1)', fill: 'backwards' }); st[i].v += (k++ % 2 ? 1 : -1) * 4; }); kick(); }
  }
  links.forEach(function (a) { a.addEventListener('click', function (ev) { if (ev.metaKey || ev.ctrlKey || ev.shiftKey || a.hasAttribute('aria-current')) return; ev.preventDefault(); pick(a); }); });
  wears.forEach(function (w, i) { w.addEventListener('pointerenter', function (ev) { st[i].v += ev.movementX > 0 ? 3 : -3; kick(); }); });
  sag(); addEventListener('resize', sag); addEventListener('load', sag); addEventListener('scroll', kick, { passive: true }); list.addEventListener('scroll', kick, { passive: true });
})();

if (calm) return;
document.documentElement.classList.add('js');

/* ---------------------------------------------------------------- page headers and design pages */
$$('.phead[data-fx],main.dp[data-fx]').forEach(function (h) {
  var fx = h.dataset.fx, S = new Stage(h), t = $('h1', h.classList.contains('phead') ? h : null) && h.classList.contains('phead') ? $('h1', h) : $('.quipbig', h);
  if (t) { split(t); } var d = t ? enter(letters(S), HOW[fx] || 'drop', 60) : 200;
  var p = $('.fig .person', h); if (p) p.animate([{ transform: 'translate(-50%,100%)' }, { transform: 'translate(-50%,0)' }], { duration: 650, easing: 'cubic-bezier(.2,1.35,.4,1)' });
  tappable(S, function () { return fx; }); if (h.classList.contains('phead') && !h.classList.contains('post')) ready(fx, function () { S.later(function () { if (FX[fx]) { FX[fx].start(S); S.tidy(8500); } }, Math.min(d, 1300)); });
});

/* ---------------------------------------------------------------- reveal, ticker, crowd */
var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target); } }); }, { threshold: .18 });
$$('.tile,.gcard,.crew').forEach(function (e) { io.observe(e); });
$$('.crew .person').forEach(function (p, i) { p.style.setProperty('--i', i); p.addEventListener('pointerenter', function () { p.animate([{ transform: 'none' }, { transform: 'translateY(-16%)' }, { transform: 'none' }], { duration: 480, easing: 'cubic-bezier(.3,.6,.4,1)' }); }); });
var tick = $$('.ticker p'); if (tick.length) { var move = function () { var r = tick[0].parentNode.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; var k = (innerHeight - r.top) * .55; tick.forEach(function (p, i) { p.style.transform = 'translateX(' + (i % 2 ? k - innerWidth * .9 : -k) + 'px)'; }); }; addEventListener('scroll', move, { passive: true }); move(); }
$$('.tile').forEach(function (a) { a.addEventListener('click', function () { var p = $('.pic', a); if (p) p.style.viewTransitionName = 'shot'; }); });
addEventListener('pageshow', function () { $$('.tile .pic').forEach(function (p) { p.style.viewTransitionName = ''; }); });

/* ---------------------------------------------------------------- hobby names that fall in a heap */
var heap = $('#heap');
if (heap) (function () {
  var lib = new IntersectionObserver(function (es) { if (!es[0].isIntersecting) return; lib.disconnect(); var s = document.createElement('script'); s.src = BASE + 'matter.min.js'; s.onload = start; document.head.appendChild(s); }, { rootMargin: '300px' }); lib.observe(heap);
  function start() {
    var M = window.Matter, eng = M.Engine.create({ enableSleeping: true }), W = eng.world, els = $$('a,img', heap), cls = heap.classList.add('loose'), box = els.map(function (e) { return [e.offsetWidth, e.offsetHeight]; }), seen = false, on = false, items = [], walls = [], w, h, last;
    eng.gravity.y = 1.15;
    function room() { w = heap.clientWidth; h = heap.clientHeight; M.Composite.remove(W, walls); var o = { isStatic: true, friction: .9 }; walls = [M.Bodies.rectangle(w / 2, h + 50, w * 3, 100, o), M.Bodies.rectangle(-50, 0, 100, h * 6, o), M.Bodies.rectangle(w + 50, 0, 100, h * 6, o)]; M.Composite.add(W, walls); items.forEach(function (b) { M.Sleeping.set(b, false); if (b.position.x > w) M.Body.setPosition(b, { x: w - 80, y: 0 }); }); }
    room(); addEventListener('resize', function () { if (heap.clientWidth !== w) { room(); wake(); } });
    els.forEach(function (e, i) { var s = box[i], b = M.Bodies.rectangle(clamp(w * ((i * .37 + .16) % 1), s[0] / 2 + 6, Math.max(s[0] / 2 + 6, w - s[0] / 2 - 6)), -80 - i * 125, s[0], s[1], { angle: rnd(-.35, .35), restitution: .28, friction: .7, density: .002, chamfer: { radius: 3 } }); b.el = e; b.s = s; items.push(b); });
    M.Composite.add(W, items); paint();
    function paint() { items.forEach(function (b) { b.el.style.transform = 'translate(' + (b.position.x - b.s[0] / 2).toFixed(1) + 'px,' + (b.position.y - b.s[1] / 2).toFixed(1) + 'px) rotate(' + b.angle.toFixed(3) + 'rad)'; }); }
    function loop(now) { if (!on) return; M.Engine.update(eng, clamp(now - last, 8, 20)); last = now; paint(); if (!grab && items.every(function (b) { return b.isSleeping; })) { on = false; return; } requestAnimationFrame(loop); }
    function wake() { if (on || !seen) return; on = true; last = performance.now(); requestAnimationFrame(loop); }
    new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen) wake(); else on = false; }, { threshold: .15 }).observe(heap);
    var grab = null, from, moved;
    function pos(ev) { var r = heap.getBoundingClientRect(); return { x: ev.clientX - r.left, y: ev.clientY - r.top }; }
    heap.addEventListener('dragstart', function (ev) { ev.preventDefault(); });
    heap.addEventListener('pointerdown', function (ev) { if (ev.pointerType === 'touch' || ev.button) return; var p = pos(ev), b = M.Query.point(items, p)[0]; moved = false; if (!b) return; from = p; M.Sleeping.set(b, false); grab = M.Constraint.create({ pointA: p, bodyB: b, pointB: { x: p.x - b.position.x, y: p.y - b.position.y }, stiffness: .16, damping: .12, length: 0 }); M.Composite.add(W, grab); wake(); });
    addEventListener('pointermove', function (ev) { if (!grab) return; var p = pos(ev); if (Math.hypot(p.x - from.x, p.y - from.y) > 6) moved = true; items.forEach(function (b) { M.Sleeping.set(b, false); }); grab.pointA = p; });
    addEventListener('pointerup', function () { if (grab) { M.Composite.remove(W, grab); grab = null; } });
    heap.addEventListener('click', function (ev) { if (moved) { ev.preventDefault(); moved = false; return; } if (ev.target.closest('a')) return; items.forEach(function (b) { M.Sleeping.set(b, false); M.Body.setVelocity(b, { x: rnd(-7, 7), y: rnd(-19, -9) }); M.Body.setAngularVelocity(b, rnd(-.12, .12)); }); wake(); });
  }
})();
})();
