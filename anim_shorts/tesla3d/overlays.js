// 2D-слой поверх 3D: заставки глав, «полароиды» с фото, плашки года, подписи-стрелки, штампы, баннеры, газеты, счётчики, плёнка.
const YEL = '#ffd23f', PINK = '#ff5fa2', TEAL = '#2ec4b6';
const BUF = document.createElement('canvas'); BUF.width = W; BUF.height = H; const bx = BUF.getContext('2d');
const GRAIN = document.createElement('canvas'); GRAIN.width = 512; GRAIN.height = 512;
{ const g = GRAIN.getContext('2d'), id = g.createImageData(512, 512); for (let i = 0; i < id.data.length; i += 4) { const v = hh(i * .37) * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }
const VIG = document.createElement('canvas'); VIG.width = W; VIG.height = H;
{ const g = VIG.getContext('2d'), r = g.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * 1.0); r.addColorStop(0, 'rgba(40,20,0,0)'); r.addColorStop(1, 'rgba(40,20,0,.55)'); g.fillStyle = r; g.fillRect(0, 0, W, H); }
const ease = E.io, eo = E.out, eb = E.back;
function shade(g, blur = 30, oy = 12, a = .45) { g.shadowColor = `rgba(10,5,30,${a})`; g.shadowBlur = blur; g.shadowOffsetY = oy; }
function noShade(g) { g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0; }
// плёнка для воспоминаний: тёплая виньетка + зерно + лёгкое мерцание
function filmLook(t, k = 1) { if (k <= 0) return; x.save(); x.globalAlpha = .75 * k; x.drawImage(VIG, 0, 0); x.globalCompositeOperation = 'overlay'; x.globalAlpha = .07 * k;
  const ox = Math.floor(hh(Math.floor(t * 24)) * 512), oy = Math.floor(hh(Math.floor(t * 24) + 3) * 512); for (let i = -1; i < 4; i++) for (let j = -1; j < 3; j++) x.drawImage(GRAIN, i * 512 - ox, j * 512 - oy);
  x.globalCompositeOperation = 'source-over'; x.globalAlpha = .025 * k * (1 + Math.sin(t * 40)); x.fillStyle = '#fff4d6'; x.fillRect(0, 0, W, H); x.restore(); }
// плашка года/места в углу
function yearBadge(s, lt, d) { const kin = eo(seg(lt, .15, .6)), kout = seg(lt, d - .5, d - .1), k = kin * (1 - kout); if (k <= 0) return;
  x.save(); x.font = '900 46px Rubik'; const w = x.measureText(s).width + 70, px = 60 - (1 - k) * (w + 80), py = 56;
  shade(x, 20, 8, .35); x.fillStyle = INK; rrect(x, px, py, w, 74, 22); x.fill(); noShade(x); x.fillStyle = YEL; rrect(x, px, py, 14, 74, [22, 0, 0, 22]); x.fill();
  x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText(s, px + 40, py + 39); x.restore(); }
// «полароид» с настоящим фото: выезжает сбоку с наклоном
function polaroid(id, cap, lt, d, a = .2, b = .92, side = 1) {
  const img = PHI[id]; if (!img) return; const t0 = d * a, t1 = d * b, kin = eb(seg(lt, t0, t0 + .55)), kout = E.in(seg(lt, t1 - .45, t1)); if (kin <= 0 || kout >= 1) return;
  const ar = img.width / img.height, ph = 440, pw = Math.min(560, ph * ar), ih = pw / ar, fw = pw + 40, fh = ih + 130;
  const cx = side > 0 ? W - fw / 2 - 90 : fw / 2 + 90, cy = H / 2 + 20, off = (1 - kin) * (side > 0 ? 1 : -1) * (fw + 200) + kout * (side > 0 ? 1 : -1) * (fw + 260);
  x.save(); x.translate(cx + off, cy + kout * 60); x.rotate((side > 0 ? 1 : -1) * (.06 + Math.sin(lt * .7) * .012) + (1 - kin) * .3 * side);
  shade(x, 40, 18, .5); x.fillStyle = '#fbf8f0'; x.fillRect(-fw / 2, -fh / 2, fw, fh); noShade(x);
  x.drawImage(img, -pw / 2, -fh / 2 + 20, pw, ih); x.strokeStyle = 'rgba(0,0,0,.25)'; x.lineWidth = 2; x.strokeRect(-pw / 2, -fh / 2 + 20, pw, ih);
  x.fillStyle = 'rgba(255,210,63,.75)'; x.save(); x.translate(0, -fh / 2 - 4); x.rotate(-.04); x.fillRect(-70, -18, 140, 36); x.restore();
  x.font = '700 50px Caveat'; x.fillStyle = INK; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(cap, 0, fh / 2 - 58); x.restore(); }
// подпись со стрелкой к 3D-точке
function tag(s, wp, lt, a = 0, col = YEL, dx = 0, dy = -150) { const k = eb(seg(lt, a, a + .45)); if (k <= 0) return; const p = wp.clone().project(camera); if (p.z > 1) return;
  x.font = '900 52px Rubik'; const w = x.measureText(s).width + 56, sx = (p.x + 1) / 2 * W, sy = (1 - p.y) / 2 * H;
  const tx = Math.min(W - w / 2 - 30, Math.max(w / 2 + 30, sx + dx)), ty = Math.min(H - 70, Math.max(70, sy + dy)); x.save(); x.globalAlpha = cl(k);
  x.strokeStyle = INK; x.lineWidth = 10; x.lineCap = 'round'; x.beginPath(); x.moveTo(sx, sy); x.lineTo(mix(sx, tx, k), mix(sy, ty, k) + 30); x.stroke(); x.strokeStyle = '#fff'; x.lineWidth = 5; x.stroke();
  x.fillStyle = '#fff'; x.beginPath(); x.arc(sx, sy, 9, 0, TAU); x.fill(); x.strokeStyle = INK; x.lineWidth = 4; x.stroke();
  x.font = '900 52px Rubik'; x.translate(tx, ty); x.scale(k, k); shade(x, 18, 8, .35); x.fillStyle = col; rrect(x, -w / 2, -38, w, 76, 24); x.fill(); noShade(x);
  x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); x.fillStyle = INK; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(s, 0, 3); x.restore(); }
// крупная цифра/надпись по центру-снизу (с «выпрыгиванием»)
function bigText(s, sub, lt, d, a = .2, pos = [W / 2, H * .78], col = YEL, fs = 150) { const k = eb(seg(lt, a, a + .5)), ko = seg(lt, d - .45, d - .05); if (k <= 0 || ko >= 1) return;
  x.save(); x.translate(pos[0], pos[1]); x.scale(k * (1 - ko * .3), k * (1 - ko * .3)); x.globalAlpha = 1 - ko; x.rotate(-.03);
  txt(x, s, 0, 0, fs, col, { stroke: fs * .16, sc: INK }); if (sub) txt(x, sub, 0, fs * .72, fs * .36, '#fff', { stroke: fs * .09, sc: INK }); x.restore(); }
// счётчик «от → до»
function counter(a0, a1, unit, lt, d, a = .25, b = .75) { const k = E.io(seg(lt, d * a, d * b)), v = Math.round(mix(a0, a1, k)); bigText(String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + (k >= 1 && a1 > 1000 ? '+' : ''), unit, lt, d, d * a - .3); }
// штамп «МИФ»
function stamp(s, lt, a, col = '#e63946') { const k = seg(lt, a, a + .25); if (k <= 0) return; const sc = mix(2.4, 1, E.out(k)); x.save(); x.translate(W * .72, H * .42); x.rotate(-.22); x.scale(sc, sc); x.globalAlpha = cl(k * 1.6);
  x.font = '900 200px Rubik'; const w = x.measureText(s).width + 120; x.lineWidth = 22; x.strokeStyle = col; rrect(x, -w / 2, -130, w, 260, 30); x.stroke(); txt(x, s, 0, 10, 200, col, { w: 900 }); x.restore(); }
// предупреждающий баннер (полосы + текст)
function banner(s, lt, d) { const k = eb(seg(lt, .0, .45)), ko = E.in(seg(lt, d - .4, d)); if (k <= 0 || ko >= 1) return; const bh = 230, y0 = H / 2 - bh / 2;
  x.save(); x.translate(0, (1 - k) * 600 + ko * -700); x.rotate(-.04); shade(x, 40, 16, .5); x.fillStyle = YEL; x.fillRect(-100, y0, W + 200, bh); noShade(x);
  x.save(); x.beginPath(); x.rect(-100, y0, W + 200, 34); x.rect(-100, y0 + bh - 34, W + 200, 34); x.clip(); x.fillStyle = INK; x.fillRect(-100, y0, W + 200, bh);
  x.fillStyle = YEL; for (let i = -4; i < 40; i++) { x.beginPath(); x.moveTo(i * 70 + (lt * 120 % 70), y0); x.lineTo(i * 70 + 35 + (lt * 120 % 70), y0); x.lineTo(i * 70 - 35 + (lt * 120 % 70), y0 + bh); x.lineTo(i * 70 - 70 + (lt * 120 % 70), y0 + bh); x.fill(); } x.restore();
  const wob = 1 + Math.sin(lt * 9) * .02; x.translate(W / 2, H / 2 + 6); x.scale(wob, wob); txt(x, '⚠ ' + s + ' ⚠', 0, 0, 112, '#e63946', { stroke: 18, sc: INK }); x.restore(); }
// газетные заголовки, влетающие с вращением
const NEWS = [['ОПАСНО!', 'ПЕРЕМЕННЫЙ ТОК'], ['УЖАС НА УЛИЦАХ', 'ПРОВОДА-УБИЙЦЫ?'], ['БЕРЕГИТЕСЬ!', 'ВЫСОКОЕ НАПРЯЖЕНИЕ']];
const NEWS_CV = NEWS.map(([a, b], i) => { const c = document.createElement('canvas'); c.width = 900; c.height = 600; const g = c.getContext('2d'); g.fillStyle = '#f2ecdc'; g.fillRect(0, 0, 900, 600);
  g.fillStyle = INK; g.font = '900 54px Rubik'; g.textAlign = 'center'; g.fillText('ВЕЧЕРНИЙ ВЕСТНИК', 450, 80); g.fillRect(40, 100, 820, 8); g.fillRect(40, 116, 820, 3);
  txt(g, a, 450, 220, 110, '#c0392b', { w: 900 }); txt(g, b, 450, 330, 64, INK, { w: 900 }); g.fillStyle = 'rgba(29,19,64,.35)'; for (let r = 0; r < 6; r++) for (let cc = 0; cc < 3; cc++) g.fillRect(50 + cc * 280, 390 + r * 32, 250, 12); return c; });
function news(lt, d) { NEWS_CV.forEach((c, i) => { const a = d * (.08 + i * .25), k = seg(lt, a, a + .6), ko = seg(lt, d - .4, d); if (k <= 0 || ko >= 1) return; const ke = E.out(k);
  x.save(); x.translate(W * (.3 + i * .2), H * (.45 + (i % 2) * .08)); x.rotate((1 - ke) * 9 + (i - 1) * .12); x.scale(ke * .9, ke * .9); x.globalAlpha = 1 - ko; shade(x, 40, 18, .5); x.drawImage(c, -450, -300); x.restore(); }); }
// цитата
function quote(s, who, lt, d) { const k = eo(seg(lt, .2, .8)), ko = seg(lt, d - .4, d); if (k <= 0 || ko >= 1) return; x.save(); x.globalAlpha = (1 - ko); const pw = 1500, ph = 330, px = W / 2 - pw / 2, py = H - ph - 70 + (1 - k) * 80;
  shade(x, 40, 16, .45); x.fillStyle = 'rgba(29,19,64,.93)'; rrect(x, px, py, pw, ph, 40); x.fill(); noShade(x); txt(x, '«', px + 80, py + 90, 200, YEL, { w: 900 });
  const lines = s.split('\n'); x.font = '800 60px Rubik'; const mw = Math.max(...lines.map(l => x.measureText(l).width)), fs = Math.min(60, 60 * (pw - 290) / mw), cx = px + 200 + (pw - 260) / 2;
  lines.forEach((ln, i) => txt(x, ln, cx, py + 95 + i * 76, fs, '#fff', { w: 800 })); txt(x, '— ' + who, cx, py + ph - 52, 46, YEL, { w: 700 }); x.restore(); }
// всплывающее «+1» у доски
function scorePop(s, lt, a, col) { const k = seg(lt, a, a + 1.6); if (k <= 0 || k >= 1) return; const ke = eb(cl(k * 3)); x.save(); x.translate(W * .5, H * .3 - k * 90); x.scale(ke, ke); x.globalAlpha = 1 - seg(k, .7, 1);
  txt(x, s, 0, 0, 120, col, { stroke: 20, sc: INK }); x.restore(); }
// мысленный «пузырь» с текстом
function bubbleTxt(s, px, py, lt, a) { const k = eb(seg(lt, a, a + .4)); if (k <= 0) return; x.save(); x.translate(px, py); x.scale(k, k); shade(x, 20, 8, .35); x.fillStyle = '#fff';
  x.font = '900 64px Rubik'; const w = x.measureText(s).width + 80; rrect(x, -w / 2, -60, w, 120, 60); x.fill(); noShade(x); x.lineWidth = 7; x.strokeStyle = INK; x.stroke();
  for (const [a2, b2, r] of [[-w * .2, 90, 18], [-w * .28, 135, 11]]) { x.beginPath(); x.arc(a2, b2, r, 0, TAU); x.fillStyle = '#fff'; x.fill(); x.stroke(); }
  x.fillStyle = INK; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(s, 0, 4); x.restore(); }
// ---------- заставки глав ----------
function sunburst(g, cx, cy, t, c1, c2) { g.fillStyle = c1; g.fillRect(0, 0, W, H); g.save(); g.translate(cx, cy); g.rotate(t * .15); g.fillStyle = c2;
  for (let i = 0; i < 18; i++) { g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 2400, i * TAU / 18, i * TAU / 18 + TAU / 36); g.closePath(); g.fill(); } g.restore();
  const r = g.createRadialGradient(cx, cy, 100, cx, cy, 1300); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(10,5,30,.55)'); g.fillStyle = r; g.fillRect(0, 0, W, H); }
function boltPath(g, x0, y0, s) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 - 40 * s, y0 + 120 * s); g.lineTo(x0 + 5 * s, y0 + 120 * s); g.lineTo(x0 - 30 * s, y0 + 250 * s); g.lineTo(x0 + 70 * s, y0 + 95 * s); g.lineTo(x0 + 22 * s, y0 + 95 * s); g.lineTo(x0 + 55 * s, y0); g.closePath(); }
function portrait(g, id, cx, cy, r, k, ring) { const img = PHI[id]; if (!img || k <= 0) return; g.save(); g.translate(cx, cy); g.scale(k, k); shade(g, 40, 16, .5); g.fillStyle = ring; g.beginPath(); g.arc(0, 0, r + 18, 0, TAU); g.fill(); noShade(g);
  g.beginPath(); g.arc(0, 0, r, 0, TAU); g.clip(); const s = Math.max(2 * r / img.width, 2 * r / img.height) * 1.05; g.filter = 'grayscale(1) contrast(1.1)'; g.drawImage(img, -img.width * s / 2, -img.height * s / 2.6, img.width * s, img.height * s); g.filter = 'none'; g.restore(); }
const CARD_LOOK = { '0': ['#1d1340', '#2a1f5a', ['edison', 'tesla']], '0b': ['#3d63d8', '#3557c4', ['edison']], '1': ['#8b5cf6', '#7c4fe6', ['tesla']], '2': ['#2ec4b6', '#27b0a3', []],
  '3': ['#e63946', '#d0303d', ['westing']], '4': ['#ff8a2a', '#f07a1a', ['colorado']], '5': ['#1d1340', '#2a1f5a', ['edison', 'tesla']], end: ['#1d1340', '#2a1f5a', []] };
function drawCard(c, t) {
  const lt = t - c.t0, d = c.t1 - c.t0, L = CARD_LOOK[c.id] || CARD_LOOK['1'];
  sunburst(x, W / 2, H / 2, t, L[0], L[1]);
  const kT = eb(seg(lt, .25, .8)), kS = eo(seg(lt, .55, 1.05));
  // токи: синусоида (переменный) и прямая (постоянный) бегут по низу
  x.save(); x.lineWidth = 10; x.lineCap = 'round'; x.strokeStyle = 'rgba(255,210,63,.55)'; x.beginPath(); for (let i = 0; i <= 96; i++) { const px = i * 20, py = H - 120 + Math.sin(i * .35 - t * 6) * 34; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke();
  x.strokeStyle = 'rgba(106,200,255,.55)'; x.setLineDash([60, 40]); x.lineDashOffset = -t * 300; x.beginPath(); x.moveTo(0, 120); x.lineTo(W, 120); x.stroke(); x.restore();
  const ph = L[2]; if (ph.length === 2) { portrait(x, ph[0], W * .5 + 690, H * .5, 175, eb(seg(lt, .5, 1.0)), '#bfe3ff'); portrait(x, ph[1], W * .5 - 690, H * .5, 175, eb(seg(lt, .6, 1.1)), '#ffe8a0');
    txt(x, 'ЭДИСОН', W * .5 + 690, H * .5 + 245, 54, '#bfe3ff', { stroke: 12, sc: INK }); txt(x, 'ТЕСЛА', W * .5 - 690, H * .5 + 245, 54, '#ffe8a0', { stroke: 12, sc: INK }); }
  else if (ph.length === 1) portrait(x, ph[0], W * .5, H * .5 - 300, 120, eb(seg(lt, .45, .95)), '#fff');
  x.font = '900 128px Rubik'; const tw = Math.min(1500, x.measureText(c.id === '0' ? c.title : c.sub).width);
  for (const s of [-1, 1]) { x.save(); x.translate(W / 2 + s * (ph.length === 2 ? 110 : tw / 2 + 110), ph.length === 2 ? H / 2 - 360 : H / 2 - 120); x.scale(kT, kT); x.rotate(s * .15 + Math.sin(t * 3) * .05); boltPath(x, 0, 0, .9); x.fillStyle = YEL; x.fill(); x.lineWidth = 10; x.strokeStyle = INK; x.stroke(); x.restore(); }
  const ty = ph.length === 1 ? H / 2 + 20 : H / 2 - 30;
  if (c.id === '0' || c.id === 'end') { x.save(); x.translate(W / 2, ty); x.scale(kT, kT); txt(x, c.title, 0, 0, c.id === 'end' ? 120 : 136, '#fff', { stroke: 26, sc: INK }); x.restore();
    x.save(); x.globalAlpha = kS; txt(x, c.sub, W / 2, ty + 130 + (1 - kS) * 40, 70, YEL, { stroke: 16, sc: INK }); x.restore(); }
  else { x.save(); x.globalAlpha = kS; txt(x, c.title, W / 2, ty - 115 - (1 - kS) * 30, 64, YEL, { stroke: 14, sc: INK }); x.restore();
    x.save(); x.translate(W / 2, ty + 20); x.scale(kT, kT); const fs = ph.length === 2 ? 88 : (c.sub.length > 20 ? 104 : 128); txt(x, c.sub, 0, 0, fs, '#fff', { stroke: 24, sc: INK }); x.restore(); }
}
// маска заставки: шторка-диагональ с жёлтой полосой; k: 0 — нет, 1 — полностью закрыто; dir — откуда
function cardWipe(k, out) { // рисует полосу на краю шторки, возвращает путь-клип
  const s = W + H * .6, e = mix(-H * .6, W + H * .3, k); return { e, s }; }
function wipePath(g, e, rev) { g.beginPath(); if (!rev) { g.moveTo(-200, 0); g.lineTo(e + H * .3, 0); g.lineTo(e - H * .3, H); g.lineTo(-200, H); } else { g.moveTo(W + 200, 0); g.lineTo(e + H * .3, 0); g.lineTo(e - H * .3, H); g.lineTo(W + 200, H); } g.closePath(); }
function wipeBand(g, e) { g.save(); g.lineWidth = 46; g.strokeStyle = YEL; g.beginPath(); g.moveTo(e + H * .3, -10); g.lineTo(e - H * .3, H + 10); g.stroke(); g.lineWidth = 12; g.strokeStyle = INK;
  g.beginPath(); g.moveTo(e + H * .3 + 29, -10); g.lineTo(e - H * .3 + 29, H + 10); g.stroke(); g.beginPath(); g.moveTo(e + H * .3 - 29, -10); g.lineTo(e - H * .3 - 29, H + 10); g.stroke(); g.restore(); }
