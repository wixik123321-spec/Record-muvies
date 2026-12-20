// Общий набор для мульт-сцен «Что Если Лаб» (вынесено из lick/scene.html): камера, надписи, двор, снег, реквизит, субтитры.
const c = document.getElementById('out'), x = c.getContext('2d'), INK = CH2.INK;
let D = null;
window.setData = d => { D = d; };
window.setWords = (w, d) => {};
const S = id => D.items[id].s, Ee = id => D.items[id].e;
const NW = (rx, def, key = 's') => { const w = D.cap.find(w => w.who === 'narr' && rx.test(w.w.toLowerCase())); return w ? w[key] : def; };
const NWA = (rx, after, def) => { const w = D.cap.find(w => w.who === 'narr' && w.s >= after - .05 && rx.test(w.w.toLowerCase())); return w ? w.s : def; };
const LW = (id, k) => S(id) + D.lines[id].words[Math.min(k, D.lines[id].words.length - 1)].s;
const COL = { narr: '#ffd23f', tema: '#ff9a3d', anya: '#ff7ac8', prof: '#7cc6ff', zina: '#ff8a5b', kolbik: '#3fe0cf' };
const NAME = { tema: 'ТЁМА', anya: 'АНЯ', prof: 'ПРОФЕССОР', zina: 'БАБА ЗИНА', kolbik: 'КОЛБИК' };
const GROUND = 1450, POLE = 640, POLE_W = 34;
function speak(id, t) {
  const L = D.lines[id]; if (!L) return { lp: null, e: 0 };
  const tt = t - S(id), on = tt > -.05 && tt < Ee(id) - S(id) + .05;
  return { lp: on ? CH2.lips(L.words, L.env, tt) : null, e: on ? (L.env[Math.floor(tt * 30)] || 0) : 0 };
}
function face(base, id, t, seed) {
  const f = { ...base }; const sp = id ? speak(id, t) : { lp: null };
  if (sp.lp) { f.mouth = sp.lp.mouth; f.open = sp.lp.open; }
  if (CH2.blink(t, seed) && !['happy', 'closed'].includes(f.eyes)) f.eyes = 'closed';
  return f;
}
// ---------- камера ----------
function cam(z, cx, cy) { x.translate(540, 900); x.scale(z, z); x.translate(-cx, -cy); }
function lerpCam(a, b, k) { return [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)]; }
function W2S(p) { return x.getTransform().transformPoint({ x: p[0], y: p[1] }); }

// ---------- общие элементы ----------
function comic(txt, px, py, size, k, rot = -.1, col = '#ffd23f') {
  if (k <= 0) return; const s = E.back(cl(k));
  x.save(); x.translate(px, py); x.rotate(rot); x.scale(s, s); x.font = `900 ${size}px Rubik`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round';
  x.lineWidth = size * .24; x.strokeStyle = INK; x.strokeText(txt, 0, 0); x.fillStyle = col; x.fillText(txt, 0, 0); x.restore();
}
function chip(txt, px, py, k, bg = '#fff', fg = INK, size = 54, rot = -.03) {
  if (k <= 0) return; const s = E.back(cl(k));
  x.save(); x.translate(px, py); x.rotate(rot); x.scale(s, s); x.font = `900 ${size}px Rubik`; x.textAlign = 'center'; x.textBaseline = 'middle';
  const w = x.measureText(txt).width + size * 1.1, h = size * 1.6;
  x.beginPath(); x.roundRect(-w / 2 + 8, -h / 2 + 10, w, h, h / 2); x.fillStyle = INK; x.fill();
  x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, h / 2); x.fillStyle = bg; x.fill(); x.lineWidth = 7; x.strokeStyle = INK; x.stroke();
  x.fillStyle = fg; x.fillText(txt, 0, 4); x.restore();
}
function thermo(px, py, s, val, txt, col, k) {
  if (k <= 0) return; const sc = E.back(cl(k)) * s;
  x.save(); x.translate(px, py); x.scale(sc, sc);
  x.beginPath(); x.roundRect(-26, -170, 52, 200, 26); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  x.beginPath(); x.arc(0, 50, 44, 0, TAU); x.fillStyle = col; x.fill(); x.stroke();
  x.fillStyle = col; x.beginPath(); x.roundRect(-12, -150 + (1 - val) * 150, 24, 200 - (1 - val) * 150, 12); x.fill();
  for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(26, -140 + i * 34); x.lineTo(44, -140 + i * 34); x.lineWidth = 6; x.stroke(); }
  x.font = '900 64px Rubik'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.lineWidth = 16; x.strokeStyle = INK; x.lineJoin = 'round'; x.strokeText(txt, 64, -60); x.fillStyle = '#fff'; x.fillText(txt, 64, -60);
  x.restore();
}
function cross(px, py, r, k) { if (k <= 0) return; x.save(); x.translate(px, py); x.scale(E.back(k), E.back(k)); x.lineCap = 'round'; for (const a of [1, -1]) { x.beginPath(); x.moveTo(-r, -r * a); x.lineTo(r, r * a); x.lineWidth = 40; x.strokeStyle = INK; x.stroke(); x.lineWidth = 24; x.strokeStyle = '#ff3b5c'; x.stroke(); } x.restore(); }
function check(px, py, r, k) { if (k <= 0) return; x.save(); x.translate(px, py); x.scale(E.back(k), E.back(k)); x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(-r, 0); x.lineTo(-r * .3, r * .7); x.lineTo(r, -r * .7); x.lineWidth = 40; x.strokeStyle = INK; x.stroke(); x.lineWidth = 24; x.strokeStyle = '#2ec27e'; x.stroke(); x.restore(); }
function puffs(m, t, t0, warm) { // пар изо рта
  for (let i = 0; i < 4; i++) { const ph = ((t - t0) * 1.6 + i / 4) % 1; if (t - t0 < i * .15) continue;
    x.save(); x.globalAlpha = (1 - ph) * .75; x.beginPath(); x.arc(m[0] + 30 + ph * 90, m[1] - 10 - ph * 70, 14 + ph * 30, 0, TAU); x.fillStyle = warm ? '#ffd0a8' : '#ffffff'; x.fill(); x.restore(); }
}
const RS = rng(11), FLAKES = Array.from({ length: 70 }, () => ({ x: RS() * 1300, y: RS() * 2000, r: 3 + RS() * 7, v: 40 + RS() * 70, w: RS() * 6 }));
function snow(t, amt = 1) { x.fillStyle = 'rgba(255,255,255,.85)'; for (const f of FLAKES.slice(0, Math.floor(70 * amt))) { const yy = (f.y + t * f.v) % 2000 - 40, xx = (f.x + Math.sin(t * .8 + f.w) * 30) % 1160 - 40; x.beginPath(); x.arc(xx, yy, f.r, 0, TAU); x.fill(); } }
function yard(t, zinaWin, noSwing) {
  let g = x.createLinearGradient(0, -400, 0, 1400); g.addColorStop(0, '#8fd3ff'); g.addColorStop(1, '#e8f6ff'); x.fillStyle = g; x.fillRect(-600, -600, 2400, 3200);
  x.fillStyle = 'rgba(255,255,255,.7)'; x.beginPath(); x.arc(860, 180, 70, 0, TAU); x.fill();
  // дома
  for (const [hx, hw, hh, col] of [[-200, 360, 760, '#ffb8a6'], [170, 300, 560, '#c9dcff'], [760, 420, 900, '#ffe1a8']]) {
    x.fillStyle = col; x.fillRect(hx, 1250 - hh, hw, hh); x.lineWidth = 8; x.strokeStyle = INK; x.strokeRect(hx, 1250 - hh, hw, hh);
    x.fillStyle = '#ffffff'; x.fillRect(hx - 10, 1250 - hh - 26, hw + 20, 30); x.strokeRect(hx - 10, 1250 - hh - 26, hw + 20, 30);
    for (let wy = 1250 - hh + 60; wy < 1150; wy += 130) for (let wx = hx + 40; wx < hx + hw - 70; wx += 110) { x.fillStyle = '#5a6fbf'; x.fillRect(wx, wy, 64, 80); x.strokeRect(wx, wy, 64, 80); x.fillStyle = 'rgba(255,255,255,.35)'; x.fillRect(wx + 6, wy + 6, 18, 30); }
  }
  // окно бабы Зины (большое, справа)
  const wx = 860, wy = 560; x.fillStyle = zinaWin ? '#ffe9a8' : '#5a6fbf'; x.fillRect(wx, wy, 180, 200); x.lineWidth = 9; x.strokeStyle = INK; x.strokeRect(wx, wy, 180, 200);
  if (zinaWin) zinaWin(wx, wy);
  x.beginPath(); x.moveTo(wx + 90, wy); x.lineTo(wx + 90, wy + 200); x.moveTo(wx, wy + 90); x.lineTo(wx + 180, wy + 90); x.lineWidth = 9; x.stroke();
  x.fillStyle = '#ffffff'; x.fillRect(wx - 16, wy + 196, 212, 22); x.strokeRect(wx - 16, wy + 196, 212, 22);
  // ёлки
  for (const [tx, ts] of [[90, 1], [-30, .8], [1050, .9]]) { x.save(); x.translate(tx, 1330); x.scale(ts, ts);
    x.fillStyle = '#8d5a3b'; x.fillRect(-16, -60, 32, 70); for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(-140 + i * 25, -40 - i * 110); x.lineTo(0, -230 - i * 110); x.lineTo(140 - i * 25, -40 - i * 110); x.closePath(); x.fillStyle = '#2f9e6e'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
      x.beginPath(); x.moveTo(-90 + i * 20, -120 - i * 110); x.lineTo(0, -230 - i * 110); x.lineTo(90 - i * 20, -120 - i * 110); x.quadraticCurveTo(0, -95 - i * 110, -90 + i * 20, -120 - i * 110); x.fillStyle = '#fff'; x.fill(); } x.restore(); }
  // снег-земля
  g = x.createLinearGradient(0, 1250, 0, 2000); g.addColorStop(0, '#ffffff'); g.addColorStop(1, '#cfe3ff'); x.fillStyle = g;
  x.beginPath(); x.moveTo(-600, 1300); x.quadraticCurveTo(300, 1230, 700, 1290); x.quadraticCurveTo(1100, 1340, 1800, 1270); x.lineTo(1800, 2600); x.lineTo(-600, 2600); x.closePath(); x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  x.fillStyle = 'rgba(120,160,230,.18)'; for (let i = 0; i < 9; i++) { x.beginPath(); x.ellipse(-200 + i * 190, 1520 + (i % 3) * 90, 90, 16, 0, 0, TAU); x.fill(); }
  // качели: железная рама
  if (noSwing) return;
  const top = 640;
  for (const px of [POLE, 1040]) { metalPost(px, top, GROUND + 10, t); }
  x.beginPath(); x.roundRect(POLE - 10, top - 26, 1040 - POLE + 20, 40, 18); x.fillStyle = '#8fa3c4'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  for (const sx of [790, 890]) { x.beginPath(); x.moveTo(sx, top + 14); x.lineTo(sx + Math.sin(t * 1.3) * 10, 1170); x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); }
  x.beginPath(); x.roundRect(760 + Math.sin(t * 1.3) * 10, 1160, 160, 30, 10); x.fillStyle = '#ff5fa2'; x.fill(); x.lineWidth = 7; x.stroke();
  x.fillStyle = '#ffffff'; x.beginPath(); x.roundRect(POLE - 14, top - 44, 1040 - POLE + 28, 24, 12); x.fill();
}
function metalPost(px, y0, y1, t) {
  x.beginPath(); x.roundRect(px - POLE_W / 2, y0, POLE_W, y1 - y0, 12);
  const g = x.createLinearGradient(px - POLE_W / 2, 0, px + POLE_W / 2, 0); g.addColorStop(0, '#c9d6ea'); g.addColorStop(.35, '#9fb3d1'); g.addColorStop(1, '#5f7396');
  x.fillStyle = g; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  x.fillStyle = 'rgba(255,255,255,.75)'; for (let i = 0; i < 6; i++) { x.beginPath(); x.arc(px - 6 + (i % 2) * 8, y0 + 80 + i * 120, 5, 0, TAU); x.fill(); }
  x.fillStyle = '#ffffff'; x.beginPath(); x.ellipse(px, y0 + 4, 24, 10, 0, 0, TAU); x.fill();
}
function sparkleAt(px, py, k, sz = 50) { if (k <= 0 || k >= 1) return; x.save(); x.translate(px, py); x.rotate(k * 2); x.scale(E.out(k) * (1.4 - k * .6), E.out(k) * (1.4 - k * .6)); x.globalAlpha = 1 - k * .6; x.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? sz * .3 : sz; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.fillStyle = '#e8fbff'; x.fill(); x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); x.restore(); }
function kettle(ctx, h, a, tilt, store) {
  ctx.save(); ctx.translate(h[0], h[1] + 30); ctx.rotate(tilt);
  ctx.beginPath(); ctx.ellipse(0, 40, 70, 60, 0, 0, TAU); ctx.fillStyle = '#e63946'; ctx.fill(); ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,.85)'; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.arc(-40 + i * 20, 30 + (i % 2) * 18, 6, 0, TAU); ctx.fill(); }
  ctx.beginPath(); ctx.moveTo(55, 30); ctx.quadraticCurveTo(110, 20, 125, -20); ctx.lineTo(135, -14); ctx.quadraticCurveTo(120, 40, 60, 60); ctx.closePath(); ctx.fillStyle = '#e63946'; ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -10, 44, Math.PI * 1.1, Math.PI * 1.9); ctx.lineWidth = 12; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 6; ctx.strokeStyle = '#ffd23f'; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(0, -18, 30, 9, 0, 0, TAU); ctx.fillStyle = '#c92a37'; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
  if (store) { const p = ctx.getTransform().transformPoint({ x: 130, y: -18 }); store.spout = [p.x, p.y]; }
  ctx.restore();
}
function magnifier(ctx, h, a, store) {
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(-.6);
  ctx.beginPath(); ctx.roundRect(-10, 0, 20, 70, 8); ctx.fillStyle = '#8d5a3b'; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -60, 62, 0, TAU); ctx.fillStyle = 'rgba(200,240,255,.55)'; ctx.fill(); ctx.lineWidth = 16; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 9; ctx.strokeStyle = '#ffd23f'; ctx.stroke();
  ctx.beginPath(); ctx.arc(-14, -76, 26, 3.5, 4.6); ctx.lineWidth = 8; ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.stroke();
  if (store) { const p = ctx.getTransform().transformPoint({ x: 0, y: -60 }); store.lens = [p.x, p.y]; }
  ctx.restore();
}
function mixc(a, b, k) { const A = [1, 3, 5].map(i => parseInt(a.slice(i, i + 2), 16)), B = [1, 3, 5].map(i => parseInt(b.slice(i, i + 2), 16)); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * cl(k))).join(',')})`; }
// ---------- субтитры (диктор + персонажи) ----------
function captions(t) {
  if (!D) return;
  const ws = D.cap, ch = []; let cur = [];
  ws.forEach((w, i) => { const nx = ws[i + 1]; cur.push(w); if (cur.length === 3 || /[.!?,:—]$/.test(w.w) || !nx || nx.line !== w.line || nx.s - w.e > .35) { ch.push(cur); cur = []; } });
  const cc = ch.find(c => t >= c[0].s - .08 && t < c[c.length - 1].e + .3); if (!cc) return;
  const who = cc[0].who, txt = cc.map(w => w.w.toUpperCase()); let fs = 90, sp, wd, tot;
  x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.textBaseline = 'middle'; x.textAlign = 'left'; x.lineJoin = 'round';
  for (;;) { x.font = `900 ${fs}px Rubik`; sp = x.measureText(' ').width + fs * .35; wd = txt.map(s => x.measureText(s).width); tot = wd.reduce((a, b) => a + b, 0) + sp * (txt.length - 1); if (tot < 960 || fs < 56) break; fs -= 4; }
  const py = 1700; let px = 540 - tot / 2;
  if (who !== 'narr') chip(NAME[who], 540, py - 105, 1, COL[who], INK, 36, 0);
  txt.forEach((s, i) => { const w = cc[i], nx = cc[i + 1], on = t >= w.s - .03, act = on && t < (nx ? nx.s - .03 : w.e + .25);
    x.lineWidth = fs * .22; x.strokeStyle = INK; x.strokeText(s, px, py);
    x.fillStyle = act ? COL[who] : (w.hl ? '#ffd23f' : '#ffffff'); if (!on) x.fillStyle = 'rgba(255,255,255,.6)'; x.fillText(s, px, py); px += wd[i] + sp; });
  x.restore();
}
function card(px, py, title, col, k, t, metal, show) {
  if (k <= 0) return; const s = E.back(cl(k));
  x.save(); x.translate(px, py); x.scale(s, s);
  x.beginPath(); x.roundRect(-230 + 10, -230 + 12, 460, 460, 36); x.fillStyle = INK; x.fill();
  x.beginPath(); x.roundRect(-230, -230, 460, 460, 36); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  x.font = '900 52px Rubik'; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = INK; x.fillText(title, 0, -165);
  x.beginPath(); x.roundRect(-160, -130, 320, 130, 20); x.fillStyle = col; x.fill(); x.lineWidth = 7; x.stroke();
  if (!metal) { x.strokeStyle = 'rgba(110,60,20,.5)'; x.lineWidth = 5; for (let i = 0; i < 4; i++) { x.beginPath(); x.moveTo(-150, -90 + i * 32); x.bezierCurveTo(-60, -110 + i * 32, 40, -70 + i * 32, 150, -90 + i * 32); x.stroke(); } }
  else { x.fillStyle = 'rgba(255,255,255,.5)'; x.fillRect(-150, -110, 300, 18); }
  // стрелки тепла: дерево — медленно и мало, железо — быстро и много
  const n = metal ? 4 : 1, sp = metal ? 1.8 : .35;
  if (show) for (let i = 0; i < n; i++) { const ph = (t * sp + i / n) % 1; x.save(); x.globalAlpha = Math.sin(Math.PI * ph); x.translate(-90 + i * 60 + (metal ? 0 : 90), mix(110, 0, ph));
    x.beginPath(); x.moveTo(0, 30); x.lineTo(0, -10); x.lineWidth = 14; x.strokeStyle = INK; x.stroke(); x.lineWidth = 7; x.strokeStyle = '#ff5a36'; x.stroke();
    x.beginPath(); x.moveTo(-16, -6); x.lineTo(0, -28); x.lineTo(16, -6); x.closePath(); x.fillStyle = '#ff5a36'; x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke(); x.restore(); }
  x.font = '900 36px Rubik'; x.fillStyle = metal ? '#e63946' : '#2ec27e'; x.fillText('ТЕПЛО УХОДИТ', 0, 150); x.font = '900 46px Rubik'; x.fillText(metal ? 'БЫСТРО' : 'МЕДЛЕННО', 0, 200);
  x.restore();
}
function arrowL() { x.beginPath(); x.moveTo(150, -30); x.lineTo(-60, -30); x.lineTo(-60, -80); x.lineTo(-170, 0); x.lineTo(-60, 80); x.lineTo(-60, 30); x.lineTo(150, 30); x.closePath(); x.fillStyle = '#ffffff'; x.fill(); x.lineWidth = 10; x.strokeStyle = INK; x.stroke(); }
function bandage() { x.beginPath(); x.roundRect(-110, -36, 220, 72, 36); x.fillStyle = '#ffd6a5'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke(); x.beginPath(); x.roundRect(-40, -30, 80, 60, 10); x.fillStyle = '#ffeacc'; x.fill(); x.lineWidth = 5; x.stroke(); x.fillStyle = 'rgba(160,100,40,.5)'; for (let i = 0; i < 6; i++) { x.beginPath(); x.arc(-25 + (i % 3) * 25, -12 + Math.floor(i / 3) * 24, 4, 0, TAU); x.fill(); } }
// кружка с чаем (пар)
function mug(ctx, px, py, s, t, col = '#3d8bff') {
  ctx.save(); ctx.translate(px, py); ctx.scale(s, s);
  ctx.beginPath(); ctx.arc(62, 10, 30, -1.3, 1.3); ctx.lineWidth = 16; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 7; ctx.strokeStyle = col; ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-55, -50, 115, 110, 16); ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(-40, -38, 16, 80);
  ctx.beginPath(); ctx.ellipse(2, -50, 57, 12, 0, 0, TAU); ctx.fillStyle = '#b5651d'; ctx.fill(); ctx.lineWidth = 6; ctx.stroke();
  for (let i = 0; i < 3; i++) { const ph = (t * .9 + i / 3) % 1; ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * ph) * .8; ctx.beginPath();
    for (let k = 0; k <= 8; k++) ctx.lineTo(-25 + i * 25 + Math.sin(k * .9 + t * 3 + i) * 10, -70 - k * 12 - ph * 40); ctx.lineWidth = 8; ctx.strokeStyle = '#ffffff'; ctx.stroke(); ctx.restore(); }
  ctx.restore();
}
// рамка «пузырь-мысль»
function thought(px, py, w, h, k, draw) {
  if (k <= 0) return; const s = E.back(cl(k)); x.save(); x.translate(px, py); x.scale(s, s);
  for (const [bx, by, r] of [[-w * .32, h * .62, 18], [-w * .4, h * .78, 11]]) { x.beginPath(); x.arc(bx, by, r, 0, TAU); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); }
  x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, 60); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  x.save(); x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, 60); x.clip(); draw(); x.restore(); x.restore();
}
function bg(c1, c2) { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, c1); g.addColorStop(1, c2); x.fillStyle = g; x.fillRect(0, 0, W, H); }
// драйвер: shots = [[t0, fn], ...]; iris = {to: fn, from: fn, store} — переход ирисом из лупы
function runScene(shots, iris) {
  window.renderFrame = t => {
    x.setTransform(1, 0, 0, 1, 0, 0); if (!D) return; if (window.PRE) window.PRE();
    const L = shots(); let i = 0; while (i + 1 < L.length && t >= L[i + 1][0]) i++;
    const [t0, fn] = L[i], k = seg(t, t0, t0 + .18);
    if (iris && fn === iris.to && t < t0 + .5) {
      iris.from(t); const r = E.in(seg(t, t0, t0 + .5)) * 1600, c0 = iris.store.lens || [540, 900];
      x.save(); x.beginPath(); x.arc(c0[0], c0[1], Math.max(1, r), 0, TAU); x.clip(); fn(t); x.restore();
      x.beginPath(); x.arc(c0[0], c0[1], Math.max(1, r), 0, TAU); x.lineWidth = 16; x.strokeStyle = INK; x.stroke();
    } else {
      x.save(); const z = 1 + .05 * (1 - E.out(k)); x.translate(540, 960); x.scale(z, z); x.translate(-540, -960); fn(t); x.restore();
      if (k < 1 && i > 0) { x.fillStyle = `rgba(255,255,255,${.5 * (1 - k)})`; x.fillRect(0, 0, W, H); }
    }
    captions(t);
  };
}
function titleCard(l1, l2, k, y = 330, fs = 70) {
  if (k <= 0) return; x.save(); x.translate(540, y); x.scale(E.back(k), E.back(k)); x.rotate(-.03); x.beginPath(); x.roundRect(-450, -120, 900, 240, 44); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 10; x.strokeStyle = INK; x.stroke();
  x.font = `900 ${fs}px Rubik`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = INK; x.fillText(l1, 0, -42); x.fillStyle = '#3d8bff'; x.fillText(l2, 0, 42); x.restore();
}
document.fonts.load('900 100px Rubik', 'АБВ 123').then(() => { window.READY = true; });