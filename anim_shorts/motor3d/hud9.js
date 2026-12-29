// 2D-надписи шорта поверх 3D (холст x): субтитры по словам диктора, плашки, комикс-слова, карточки, конфетти, шестерёнки, капли.
let D = null;
window.setData = d => { D = d; CH = null; };
window.setWords = () => {};
const S = id => D.items[id].s, Ee = id => D.items[id].e;
// время слова диктора по регулярке, не раньше реплики id; d — запасная задержка от начала реплики
const NWA = (rx, id, d = 0) => { const a = S(id); const w = D.cap.find(w => w.s >= a - .05 && w.s <= Ee(id) + .05 && rx.test(w.w.toLowerCase())); return w ? w.s : a + d; };
function comic(s, px, py, size, k, rot = -.1, col = '#ffd23f') {
  if (k <= 0) return; const sc = E.back(cl(k));
  x.save(); x.translate(px, py); x.rotate(rot); x.scale(sc, sc); x.font = `900 ${size}px Rubik`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round';
  x.lineWidth = size * .24; x.strokeStyle = INK; x.strokeText(s, 0, 0); x.fillStyle = col; x.fillText(s, 0, 0); x.restore();
}
function chip(s, px, py, k, bg = '#fff', fg = INK, size = 54, rot = -.03) {
  if (k <= 0) return; const sc = E.back(cl(k));
  x.save(); x.translate(px, py); x.rotate(rot); x.scale(sc, sc); x.font = `900 ${size}px Rubik`; x.textAlign = 'center'; x.textBaseline = 'middle';
  const w = x.measureText(s).width + size * 1.1, h = size * 1.6;
  x.beginPath(); x.roundRect(-w / 2 + 8, -h / 2 + 10, w, h, h / 2); x.fillStyle = INK; x.fill();
  x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, h / 2); x.fillStyle = bg; x.fill(); x.lineWidth = 7; x.strokeStyle = INK; x.stroke();
  x.fillStyle = fg; x.fillText(s, 0, 4); x.restore();
}
function cross(px, py, r, k) { if (k <= 0) return; x.save(); x.translate(px, py); x.scale(E.back(cl(k)), E.back(cl(k))); x.lineCap = 'round';
  for (const a of [1, -1]) { x.beginPath(); x.moveTo(-r, -r * a); x.lineTo(r, r * a); x.lineWidth = 40; x.strokeStyle = INK; x.stroke(); x.lineWidth = 24; x.strokeStyle = '#ff3b5c'; x.stroke(); } x.restore(); }
function check(px, py, r, k) { if (k <= 0) return; x.save(); x.translate(px, py); x.scale(E.back(cl(k)), E.back(cl(k))); x.lineCap = 'round'; x.lineJoin = 'round';
  x.beginPath(); x.moveTo(-r, 0); x.lineTo(-r * .3, r * .7); x.lineTo(r, -r * .7); x.lineWidth = 40; x.strokeStyle = INK; x.stroke(); x.lineWidth = 24; x.strokeStyle = '#2ec27e'; x.stroke(); x.restore(); }
function ring(p, k, col = '#ff3b5c', r = 60) { if (k <= 0) return; x.save(); x.translate(p.x, p.y); x.scale(E.back(cl(k)), E.back(cl(k))); x.beginPath(); x.arc(0, 0, r, 0, TAU);
  x.lineWidth = 16; x.strokeStyle = INK; x.stroke(); x.lineWidth = 8; x.strokeStyle = col; x.stroke(); x.restore(); }
function warn(k) { if (k <= 0) return; const s = E.back(cl(k)); x.save(); x.translate(540, 420); x.rotate(-.04); x.scale(s, s);
  x.beginPath(); x.roundRect(-470 + 12, -150 + 14, 940, 300, 46); x.fillStyle = INK; x.fill(); x.beginPath(); x.roundRect(-470, -150, 940, 300, 46); x.fillStyle = '#ff3b5c'; x.fill(); x.lineWidth = 10; x.strokeStyle = INK; x.stroke();
  x.beginPath(); x.roundRect(-450, -130, 900, 260, 34); x.lineWidth = 6; x.strokeStyle = '#ffffff'; x.setLineDash([22, 14]); x.stroke(); x.setLineDash([]);
  x.font = '900 86px Rubik'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.lineWidth = 16; x.strokeStyle = INK;
  for (const [s2, y] of [['НЕ ПОВТОРЯЙТЕ', -50], ['ЭТО ДОМА!', 58]]) { x.strokeText(s2, 0, y); x.fillStyle = y < 0 ? '#ffffff' : '#ffd23f'; x.fillText(s2, 0, y); } x.restore(); }
function card3(l1, l2, k, y = 380) { if (k <= 0) return; const s = E.back(cl(k)); x.save(); x.translate(540, y); x.rotate(-.03); x.scale(s, s);
  x.beginPath(); x.roundRect(-470 + 12, -140 + 14, 940, 280, 46); x.fillStyle = INK; x.fill(); x.beginPath(); x.roundRect(-470, -140, 940, 280, 46); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 10; x.strokeStyle = INK; x.stroke();
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = INK; x.font = '900 92px Rubik'; x.fillText(l1, 0, -48);
  x.font = '900 68px Rubik'; let fs = 68; while (x.measureText(l2).width > 880 && fs > 40) { fs -= 2; x.font = `900 ${fs}px Rubik`; } x.fillStyle = '#e63946'; x.fillText(l2, 0, 52); x.restore(); }
const CONF = Array.from({ length: 80 }, (_, i) => ({ x: hh(i + 700) * 1080, v: 420 + hh(i + 701) * 500, w: hh(i + 702) * 6, d: hh(i + 703) * .5, c: ['#ff3b5c', '#ffd23f', '#3d8bff', '#2ec27e', '#ff7ac8'][i % 5] }));
function confetti(t, t0) { for (const f of CONF) { const tt = t - t0 - f.d; if (tt < 0) continue; const yy = -30 + tt * f.v; if (yy > H) continue;
  x.save(); x.translate(f.x + Math.sin(t * 3 + f.w) * 30, yy); x.rotate(t * 5 + f.w); x.fillStyle = f.c; x.fillRect(-13, -7, 26, 14); x.restore(); } }
// шестерёнка: зубцы n, радиус r, угол a
function gear2d(px, py, r, n, a, col) { x.save(); x.translate(px, py); x.rotate(a); x.beginPath();
  for (let i = 0; i < n * 2; i++) { const rr = i % 2 ? r : r * 1.16, a0 = i / (n * 2) * TAU, a1 = (i + 1) / (n * 2) * TAU; x.lineTo(Math.cos(a0) * rr, Math.sin(a0) * rr); x.lineTo(Math.cos(a1) * rr, Math.sin(a1) * rr); }
  x.closePath(); x.fillStyle = col; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke(); x.beginPath(); x.arc(0, 0, r * .28, 0, TAU); x.fillStyle = '#fff'; x.fill(); x.stroke(); x.restore(); }
// «маленькая ведёт большую»: медленнее, но сильнее
function gearPanel(px, py, t, k) { if (k <= 0) return; const s = E.back(cl(k)); x.save(); x.translate(px, py); x.scale(s, s);
  x.beginPath(); x.roundRect(-300 + 10, -190 + 12, 600, 380, 40); x.fillStyle = INK; x.fill(); x.beginPath(); x.roundRect(-300, -190, 600, 380, 40); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  const a = t * 4; gear2d(-130, -10, 62, 9, a, '#ff7a1a'); gear2d(98, -10, 118, 17, -a * 9 / 17 + .18, '#3d63d8');
  x.font = '900 40px Rubik'; x.textAlign = 'center'; x.fillStyle = INK; x.fillText('МОТОР', -130, 140); x.fillText('КОЛЁСА', 98, 150); x.restore(); }
// капли на стекле (экранные) и чистые сектора от дворников: wipeA(t) — угол дворника 0..1
const DROPS = Array.from({ length: 140 }, (_, i) => ({ x: 80 + hh(i + 300) * 920, y: 300 + hh(i + 301) * 1100, r: 10 + hh(i + 302) * 26, d: hh(i + 303) }));
function rainGlass(t, amount, wiped) { // wiped(px,py) → время последнего протирания в этой точке
  for (const dp of DROPS) { if (dp.d > amount) continue; const age = t - wiped(dp.x, dp.y), k = cl(age * 1.4 - dp.d * .4); if (k <= 0) continue; const r = dp.r * k;
    x.save(); x.globalAlpha = .8; x.beginPath(); x.ellipse(dp.x, dp.y + (age % 3) * 8, r * .8, r, 0, 0, TAU); x.fillStyle = 'rgba(200,230,255,.55)'; x.fill(); x.lineWidth = 3; x.strokeStyle = 'rgba(29,19,64,.45)'; x.stroke();
    x.beginPath(); x.arc(dp.x - r * .3, dp.y - r * .35 + (age % 3) * 8, r * .22, 0, TAU); x.fillStyle = 'rgba(255,255,255,.9)'; x.fill(); x.restore(); }
}
// спидометр
function speedo(px, py, v, k) { if (k <= 0) return; const s = E.back(cl(k)); x.save(); x.translate(px, py); x.scale(s, s);
  x.beginPath(); x.arc(0, 0, 130, Math.PI, 0); x.lineTo(130, 30); x.lineTo(-130, 30); x.closePath(); x.fillStyle = '#fff'; x.fill(); x.lineWidth = 9; x.strokeStyle = INK; x.stroke();
  for (let i = 0; i <= 8; i++) { const a = Math.PI + i / 8 * Math.PI; x.beginPath(); x.moveTo(Math.cos(a) * 100, Math.sin(a) * 100); x.lineTo(Math.cos(a) * 118, Math.sin(a) * 118); x.lineWidth = 6; x.strokeStyle = i > 5 ? '#ff3b5c' : INK; x.stroke(); }
  const a = Math.PI + cl(v) * Math.PI; x.beginPath(); x.moveTo(0, 0); x.lineTo(Math.cos(a) * 96, Math.sin(a) * 96); x.lineWidth = 12; x.strokeStyle = '#ff3b5c'; x.lineCap = 'round'; x.stroke();
  x.beginPath(); x.arc(0, 0, 16, 0, TAU); x.fillStyle = INK; x.fill(); x.restore(); }
// полосы скорости
function speedLines(t, k) { if (k <= 0) return; x.save(); x.globalAlpha = .55 * k; x.strokeStyle = '#ffffff'; x.lineCap = 'round';
  for (let i = 0; i < 26; i++) { const y = 200 + hh(i + 40) * 1300, ph = (t * (2.5 + hh(i + 41) * 2) + hh(i + 42)) % 1, len = 120 + hh(i + 43) * 220;
    x.lineWidth = 6 + hh(i) * 6; x.beginPath(); x.moveTo(1180 - ph * 1500, y); x.lineTo(1180 - ph * 1500 + len, y); x.stroke(); } x.restore(); }
// субтитры диктора: по 3 слова, активное слово — жёлтым, выделенные (*…*) — жёлтым всегда
let CH = null;
function captions(t) {
  if (!D) return;
  if (!CH) { CH = []; let cur = []; D.cap.forEach((w, i) => { const nx = D.cap[i + 1]; cur.push(w); if (cur.length === 3 || /[.!?,:—…]$/.test(w.w) || !nx || nx.line !== w.line || nx.s - w.e > .35) { CH.push(cur); cur = []; } }); }
  const cc = CH.find(c => t >= c[0].s - .08 && t < c[c.length - 1].e + .3); if (!cc) return;
  const txt = cc.map(w => w.w.toUpperCase()); let fs = 90, sp, wd, tot;
  x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.textBaseline = 'middle'; x.textAlign = 'left'; x.lineJoin = 'round';
  for (;;) { x.font = `900 ${fs}px Rubik`; sp = x.measureText(' ').width + fs * .35; wd = txt.map(s => x.measureText(s).width); tot = wd.reduce((a, b) => a + b, 0) + sp * (txt.length - 1); if (tot < 960 || fs < 56) break; fs -= 4; }
  const k = cl((t - cc[0].s + .08) / .16), py = 1640; let px = 540 - tot / 2;
  x.translate(540, py); x.scale(.85 + .15 * E.back(k), .85 + .15 * E.back(k)); x.translate(-540, -py);
  txt.forEach((s, i) => { const w = cc[i], nx = cc[i + 1], on = t >= w.s - .03, act = on && t < (nx ? nx.s - .03 : w.e + .25);
    x.lineWidth = fs * .22; x.strokeStyle = INK; x.strokeText(s, px, py);
    x.fillStyle = act ? '#ffd23f' : (w.hl ? '#ffd23f' : '#ffffff'); if (!on) x.fillStyle = 'rgba(255,255,255,.6)'; x.fillText(s, px, py); px += wd[i] + sp; });
  x.restore();
}
