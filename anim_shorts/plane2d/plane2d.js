// 2D-самолёт «Из доски — в самолёт» (вид сбоку, ретро-плакат) + небо и земля с параллаксом.
// Общие мелочи (R, fillS, circ, line, mixHex, hh, tree2, spring, wheel2, dropIn, crate, smokePuffs) — из ../motor2d/car2d.js.
// Локальные координаты самолёта: x вперёд, y вверх отрицательный, 0 — низ колёс; верх доски — BT.
const BT = -156, PEXT = 290, RED = '#e8452c', RED_D = '#b82f22', CREAM = '#fff1cf', YEL = '#ffc93c', TEAL = '#1f8a8f', STEEL = '#8f98a8';
const poly = pts => { x.beginPath(); pts.forEach((p, i) => i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.closePath(); };
const rpoly = (pts, r) => { x.beginPath(); const n = pts.length; for (let i = 0; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n], o = pts[(i + n - 1) % n]; const m = i === 0 ? [(o[0] + p[0]) / 2, (o[1] + p[1]) / 2] : null; if (m) x.moveTo(m[0], m[1]); x.arcTo(p[0], p[1], q[0], q[1], r); } x.closePath(); };
const pick = (a, i) => a[((Math.floor(i) % a.length) + a.length) % a.length];

// ---------- небо ----------
// ev: grey 0..1 (в облаке/тишина), high 0..1 (стратосфера), gold 0..1 (закат), sea 0..1
function sky2(ev, t) {
  let top = '#35b3d6', bot = '#fff0c9';
  top = mixHex(top, '#1b2f86', ev.high); bot = mixHex(bot, '#a9dcf5', ev.high);
  top = mixHex(top, '#f2745f', ev.gold); bot = mixHex(bot, '#ffe08a', ev.gold);
  top = mixHex(top, '#8c98a8', ev.grey); bot = mixHex(bot, '#ccd3db', ev.grey);
  const g = x.createLinearGradient(0, 0, 0, 1300); g.addColorStop(0, top); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, W, H);
  // лучи ретро-плаката
  x.save(); x.translate(760, 620); x.rotate(t * .03); x.fillStyle = `rgba(255,255,255,${.13 * (1 - ev.grey * .8)})`; for (let i = 0; i < 14; i++) { x.rotate(TAU / 14); x.beginPath(); x.moveTo(0, 0); x.lineTo(1900, -190); x.lineTo(1900, 190); x.closePath(); x.fill(); } x.restore();
  if (ev.high > .3) for (let i = 0; i < 40; i++) { circ(hh(i) * W, hh(i + 9) * 760, 1.5 + hh(i + 3) * 2.6); x.fillStyle = `rgba(255,255,255,${ev.high * (.5 + .5 * Math.sin(t * 3 + i))})`; x.fill(); }
  if (ev.grey < .6) { circ(760, 620, 86 * (1 - ev.high * .3)); x.fillStyle = mixHex('#fff7dd', '#fff3b0', ev.gold); x.globalAlpha = 1 - ev.grey * 1.6; x.fill(); x.globalAlpha = 1; }
}
function cloud2(px, py, s, col, sh) { x.save(); x.translate(px, py); x.scale(s, s);
  const B = [[-95, 0, 46], [-40, -34, 62], [36, -44, 72], [102, -6, 50], [10, 6, 60]];
  x.fillStyle = sh; for (const [a, b, r] of B) { circ(a, b + 9, r); x.fill(); } R(-140, 0, 290, 58, 29); x.fill();
  x.fillStyle = col; for (const [a, b, r] of B) { circ(a, b - 3, r - 5); x.fill(); } R(-132, -6, 274, 46, 23); x.fill(); x.restore(); }
// облака-параллакс: scroll — пройденный путь (px), rise — вертикальный сдвиг
function clouds2(scroll, rise, ev, layer, n = 6) {
  const sp = layer ? 1.25 : .35, sz = layer ? 1.25 : .7, col = mixHex(mixHex('#ffffff', '#fff0d8', ev.gold), '#dfe4ea', ev.grey), sh = mixHex(mixHex('#d5ecf3', '#ffc9a0', ev.gold), '#b9c2cc', ev.grey), span = W + 700;
  for (let i = 0; i < n; i++) { const u = ((hh(i + layer * 40) * span + i * span / n - scroll * sp * (.8 + hh(i) * .4)) % span + span) % span - 350, v = ((hh(i * 3 + 7 + layer * 9) * 1500 + rise * sp) % 1500 + 1500) % 1500 - 100;
    if (layer && v > 420 && v < 1250) continue; cloud2(u, v, sz * (.7 + hh(i + 5) * .6), col, sh); }
}
// земля далеко внизу: горизонт + полосы полей, уезжают назад; hor — y горизонта на экране, sc — крупность (больше = ниже летим)
const FIELD = ['#9ccb4f', '#e9c95a', '#7ab648', '#c8d85c', '#5fa24a', '#f0dc86', '#86bf55'];
function farLand(hor, sc, scroll, ev) {
  if (hor > H) return; const N = 9, d = H - hor + 60; x.fillStyle = mixHex('#7fb7a5', '#8c98a8', ev.grey); x.beginPath(); x.moveTo(-10, hor + 4);
  for (let u = -10; u <= W + 10; u += 30) { const w = u + scroll * .04; x.lineTo(u, hor - (22 + 18 * Math.sin(w * .008) + 12 * Math.sin(w * .021 + 1)) * (.6 + sc * .6)); } x.lineTo(W + 10, hor + 30); x.closePath(); x.fill();
  for (let i = 0; i < N; i++) { const a = Math.pow(i / N, 1.7), b = Math.pow((i + 1) / N, 1.7), y0 = hor + d * a, y1 = hor + d * b, w = (70 + 420 * b) * (.6 + sc * .8), s = scroll * (.08 + .9 * b) * (.35 + sc * .5), k0 = Math.floor(s / w) - 1;
    for (let k = k0; k * w - s < W + w; k++) { const X = k * w - s, SK = u => (u - 540) * .3 * (b - a), sk = SK(X + w / 2); poly([[X, y0], [X + w + 1, y0], [X + w + 2 + SK(X + w), y1 + 1], [X + SK(X), y1 + 1]]); x.fillStyle = mixHex(pick(FIELD, k * 3 + i * 5), '#aab3bd', ev.grey); x.fill();
      const r = hh(k * 7 + i * 31); if (i > 1) { x.strokeStyle = 'rgba(60,90,30,.18)'; x.lineWidth = 2 + i * .6; for (let j = 1; j < 5; j++) { x.beginPath(); x.moveTo(X + w * j / 5, y0); x.lineTo(X + w * j / 5 + sk, y1); x.stroke(); } }
      if (r > .62) for (let j = 0; j < 3; j++) { const q = (.2 + b) * (.6 + sc * .6); circ(X + w * (.2 + j * .22), y0 + (y1 - y0) * .5, 15 * q); x.fillStyle = mixHex('#3f8f45', '#8c98a8', ev.grey); x.fill(); }
      else if (r < .2) { const q = (.25 + b) * (.6 + sc * .6), hx = X + w * .5, hy = y0 + (y1 - y0) * .6; x.fillStyle = '#fff6e0'; x.fillRect(hx - 16 * q, hy - 18 * q, 32 * q, 20 * q); poly([[hx - 21 * q, hy - 18 * q], [hx, hy - 36 * q], [hx + 21 * q, hy - 18 * q]]); x.fillStyle = RED; x.fill(); } } }
}
function sea2(hor, scroll, t) { const g = x.createLinearGradient(0, hor, 0, H); g.addColorStop(0, '#ffd99a'); g.addColorStop(.12, '#39b6c4'); g.addColorStop(1, '#137b93'); x.fillStyle = g; x.fillRect(0, hor, W, H - hor);
  x.strokeStyle = 'rgba(255,255,255,.6)'; x.lineCap = 'round'; for (let i = 0; i < 46; i++) { const b = hh(i), y = hor + 26 + b * b * (H - hor), k = .3 + b, u = ((hh(i + 5) * 1400 - scroll * k * .8) % 1400 + 1400) % 1400 - 160; x.lineWidth = 3 + 5 * b; x.beginPath(); x.moveTo(u, y); x.quadraticCurveTo(u + 34 * k, y - 11 * k, u + 70 * k, y); x.quadraticCurveTo(u + 104 * k, y + 9 * k, u + 140 * k, y); x.stroke(); }
  for (let i = 0; i < 3; i++) { const k = .5 + i * .35, y = hor + 60 + i * 190, u = ((i * 620 + 760 - scroll * k * .8) % 1900 + 1900) % 1900 - 360; x.save(); x.translate(u, y); x.scale(k * 1.25, k * 1.25); x.beginPath(); x.ellipse(0, 0, 150, 26, 0, 0, TAU); fillS('#ffe3a1', 6); x.beginPath(); x.ellipse(-10, -10, 96, 22, 0, Math.PI, 0); fillS('#7ab648', 5);
    for (const [px, h, l] of [[-30, 120, -.16], [34, 90, .2]]) { x.save(); x.translate(px, -14); x.rotate(l); line(0, 0, 0, -h, 14); line(0, 0, 0, -h, 7, '#a8692f'); x.translate(0, -h); for (let j = 0; j < 5; j++) { const a = -Math.PI * (.02 + j * .24); x.beginPath(); x.moveTo(0, 0); x.quadraticCurveTo(Math.cos(a) * 40, Math.sin(a) * 46 - 8, Math.cos(a) * 74, Math.sin(a) * 50 + 24); x.quadraticCurveTo(Math.cos(a) * 34, Math.sin(a) * 26 + 6, 0, 0); fillS('#3f9b4e', 4); } x.restore(); } x.restore(); } }
// земля в мировых координатах (GY), для кадров на земле
function land2(cx, z, runway) { const a = cx - 640 / z - 60, b = cx + 640 / z + 60;
  x.fillStyle = '#8fc54e'; x.fillRect(a, GY - 8, b - a, 1400); x.fillStyle = '#7ab648'; x.fillRect(a, GY + 96, b - a, 1300); x.fillStyle = '#6aa53f'; x.fillRect(a, GY + 250, b - a, 1200);
  if (runway) { x.fillStyle = '#5b6070'; x.fillRect(a, GY - 14, b - a, 66); line(a, GY - 14, b, GY - 14, 7); line(a, GY + 52, b, GY + 52, 7); x.fillStyle = '#fff'; for (let u = Math.floor(a / 170) * 170; u < b; u += 170) x.fillRect(u, GY + 12, 90, 12); }
  else { x.fillStyle = '#e2b878'; x.fillRect(a, GY - 10, b - a, 54); line(a, GY - 10, b, GY - 10, 7); line(a, GY + 44, b, GY + 44, 6); x.fillStyle = 'rgba(120,80,40,.28)'; for (let u = Math.floor(a / 80) * 80; u < b; u += 80) { const k = hh(u / 80); R(u + k * 30, GY + 4 + k * 24, 16 + k * 16, 6, 3); x.fill(); } }
  for (let u = Math.floor(a / 150) * 150; u < b; u += 150) { const k = hh(u / 150 + 4), y = GY + 120 + k * 210; x.strokeStyle = '#a9d86a'; x.lineWidth = 6; x.beginPath(); for (let j = 0; j < 4; j++) { x.moveTo(u + k * 80 + j * 11, y); x.lineTo(u + k * 80 - 12 + j * 9, y - 28); } x.stroke(); if (k > .5) for (let j = 0; j < 3; j++) { circ(u + 20 + j * 34, y + 30 + j * 14, 8); x.fillStyle = pick(['#ff7a5c', '#ffffff', YEL], j + u / 150); x.fill(); } } }
function hangar(px, label, col = TEAL) { x.save(); x.translate(px, GY - 10);
  x.beginPath(); x.moveTo(-250, 0); x.lineTo(-250, -210); x.quadraticCurveTo(0, -430, 250, -210); x.lineTo(250, 0); x.closePath(); fillS(col, 8);
  x.save(); x.clip(); x.strokeStyle = 'rgba(255,255,255,.16)'; x.lineWidth = 14; for (let i = -5; i < 6; i++) { x.beginPath(); x.moveTo(i * 50, 0); x.lineTo(i * 50, -420); x.stroke(); } x.restore();
  R(-165, -200, 330, 200, 8); fillS('#2a2350', 7); R(-165, -200, 60, 200, 4); fillS(CREAM, 6); R(105, -200, 60, 200, 4); fillS(CREAM, 6);
  R(-170, -290, 340, 66, 12); fillS(CREAM, 6); x.font = '900 42px Rubik'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = INK; x.fillText(label, 0, -254); x.restore(); }
function windsock(px, t) { x.save(); x.translate(px, GY - 10); line(0, 0, 0, -330, 14); line(0, 0, 0, -330, 7, '#fff'); x.translate(0, -318); x.rotate(.12 + Math.sin(t * 4) * .07); for (let i = 0; i < 5; i++) { poly([[i * 34, -26 + i * 2.6], [i * 34 + 35, -23.4 + i * 2.6], [i * 34 + 35, 23.4 - i * 2.6], [i * 34, 26 - i * 2.6]]); fillS(i % 2 ? '#fff' : RED, 5); } x.restore(); }
function mountain2(px, base, h, w, near) { x.save(); x.translate(px, base); const P = [[-w, 0], [-w * .62, -h * .42], [-w * .45, -h * .5], [-w * .12, -h], [w * .08, -h * .93], [w * .4, -h * .46], [w * .6, -h * .5], [w, 0]];
  poly(P); fillS(near ? '#6d7892' : '#93a5b5', near ? 9 : 1); x.save(); poly(P); x.clip(); x.fillStyle = 'rgba(29,19,64,.18)'; poly([[-w * .02, -h * 1.05], [w * 1.1, 0], [w * .1, 0], [-w * .1, -h * .5]]); x.fill();
  x.fillStyle = '#ffffff'; x.beginPath(); x.moveTo(-w * .5, -h * 1.1); x.lineTo(-w * .3, -h * .72); x.lineTo(-w * .2, -h * .63); x.lineTo(-w * .12, -h * .74); x.lineTo(-w * .03, -h * .6); x.lineTo(w * .06, -h * .72); x.lineTo(w * .16, -h * .62); x.lineTo(w * .5, -h * 1.1); x.closePath(); x.fill(); x.restore(); x.restore(); }

// ---------- самолёт ----------
function prop2(px, py, len, spin, rpm) { x.save(); x.translate(px, py);
  if (rpm > .35) { x.beginPath(); x.ellipse(4, 0, 15, len, 0, 0, TAU); x.fillStyle = 'rgba(255,241,207,.6)'; x.fill(); x.lineWidth = 4; x.strokeStyle = 'rgba(29,19,64,.35)'; x.stroke(); }
  const L = len * Math.cos(spin), a = rpm > .35 ? .75 : 1; x.globalAlpha = a; for (const s of [1, -1]) { const l = L * s; if (Math.abs(l) < 6) continue; x.beginPath(); x.moveTo(-4, 0); x.quadraticCurveTo(-16, l * .6, 0, l); x.quadraticCurveTo(18, l * .6, 10, 0); x.closePath(); fillS('#c98a4a', 5); if (Math.abs(l) > 40) { line(-3, l * .84, 9, l * .84, 9, YEL); } } x.globalAlpha = 1;
  x.beginPath(); x.moveTo(-8, -20); x.quadraticCurveTo(34, -16, 34, 0); x.quadraticCurveTo(34, 16, -8, 20); x.closePath(); fillS(RED, 6); x.restore(); }
function engine2(px, py, s, spin, rpm, len, smoke) { x.save(); x.translate(px, py); x.scale(s, s); R(-52, -98, 104, 98, 9); fillS('#4a4f5c'); for (let i = 0; i < 4; i++) line(-40, -76 + i * 18, 40, -76 + i * 18, 4, '#9aa3b5'); R(-56, -112, 112, 26, 9); fillS('#ff8a1f', 6); R(50, -62, 18, 24, 3); fillS(STEEL, 5); x.restore(); prop2(px + 72 * s, py - 50 * s, len, spin, rpm); }
function tank2(px, py, s, rot = 0) { x.save(); x.translate(px, py); x.rotate(rot); x.scale(s, s); R(-58, -26, 116, 52, 26); fillS('#ff8a1f', 6); line(-26, -24, -26, 24, 6, CREAM); line(26, -24, 26, 24, 6, CREAM); x.beginPath(); x.moveTo(0, -17); x.quadraticCurveTo(15, 4, 0, 14); x.quadraticCurveTo(-15, 4, 0, -17); fillS(CREAM, 4); x.restore(); }
// K: доли частей 0..1; o: {spin, rpm, rp2 (вторые моторы крутятся), gearUp, susp, elev, ail, rudder, ext, hatch, wflex, tk (баки: 0..1 прилёт), air}
function drawPlane(K, o, t, people) {
  const e = PEXT * (o.ext || 0), T0 = BT - (o.bodyUp || 0), tw = K.nose || 0, hull = K.hull || 0;
  x.save(); x.translate(0, BT - BT);
  const gu = o.gearUp || 0, wk = K.wheels || 0, spr = K.springs || 0, WX = [70, -128 - e * .55];
  // дальнее крыло
  if (K.wings > 0) dropIn(K.wings, () => { poly([[48, T0 + 2], [-96, T0 + 2], [-118, T0 - 62], [-8, T0 - 66]]); fillS('#e9d6a8', 6); poly([[-8, T0 - 66], [-118, T0 - 62], [-112, T0 - 46], [2, T0 - 50]]); fillS(RED_D, 5); });
  if (tw > .3) prop2(168, T0 - 60, 78 * E.out(seg(tw, .3, 1)), (o.spin || 0) + .8, o.rp2 || 0);
  // хвост: дальний стабилизатор
  if (K.tail > 0) dropIn(K.tail, () => { poly([[-250 - e, T0 + 2], [-330 - e, T0 + 2], [-342 - e, T0 - 26], [-288 - e, T0 - 28]]); fillS('#e9d6a8', 5); });
  // колёса и стойки
  if (wk > 0) for (const [i, wx0] of WX.entries()) { const wx = mix(wx0, i ? wx0 : 14, E.io(gu)); const k = E.back(seg(wk, i * .25, i * .25 + .7)); if (k <= .02) continue; const cy = mix(-43, T0 - 16, E.io(gu)), sq = spr > .5 ? (o.susp || 0) * 22 : 0;
    if (gu < .95) { if (spr < .5) { line(wx, T0 + 14, wx, cy, 18); line(wx, T0 + 14, wx, cy, 9, STEEL); } else spring(wx, T0 + 22 + sq, cy - 34); }
    x.save(); x.translate(wx, cy); x.scale(k * .93, k * .93); wheel2(0, 0, o.roll || 0); x.restore(); }
  // доска
  if (hull < 1) { R(-330 - e, T0, 520 + e - (tw > .5 ? 60 : 0), 17, 6); fillS(WOOD, 6); x.strokeStyle = 'rgba(120,70,30,.45)'; x.lineWidth = 3; for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(-300 - e + i * 76, T0 + 8); x.lineTo(-262 - e + i * 76, T0 + 8); x.stroke(); } }
  // киль
  if (K.tail > 0) dropIn(K.tail, () => { rpoly([[-236 - e, T0 + 4], [-334 - e, T0 + 4], [-372 - e, T0 - 146], [-318 - e, T0 - 146]], 12); fillS(RED); line(-262 - e, T0 - 26, -334 - e, T0 - 118, 7, CREAM);
    if (K.rud > 0) { x.save(); x.translate(-334 - e, T0 + 4); x.rotate((o.rudder || 0) * .25); x.globalAlpha = cl(K.rud * 2); rpoly([[2, 0], [-30, 0], [-68, -148], [-36, -148]], 9); fillS(YEL, 6); x.restore(); x.globalAlpha = 1; } });
  // сиденье, фюзеляж: зад и пассажиры
  if (K.seat > 0 && hull < .6) dropIn(K.seat, () => { R(-125, T0 - 58, 92, 60, 6); fillS(WOOD_D); line(-120, T0 - 28, -38, T0 - 28, 3, 'rgba(90,50,20,.5)'); });
  if (K.seats > 0) dropIn(K.seats, () => { for (const sx of [-248, -392]) { R(sx - 78, T0 - 66, 104, 70, 12); fillS(TEAL, 6); R(sx - 92, T0 - 156, 28, 160, 12); fillS(TEAL, 6); } });
  if (hull > .6) { R(-128, T0 - 62, 100, 66, 12); fillS(TEAL, 6); R(-140, T0 - 156, 26, 160, 12); fillS(TEAL, 6); }
  // воздух в герметичной кабине
  if (o.air > 0) { x.save(); x.globalAlpha = o.air * .5; canopyPath(T0, e); x.fillStyle = '#7fe0ff'; x.fill(); x.restore(); for (let i = 0; i < 9; i++) { const ph = (t * .5 + hh(i)) % 1; circ(-140 + hh(i + 3) * 190, T0 - 80 - ph * 170, 5 + hh(i) * 6); x.fillStyle = `rgba(255,255,255,${.8 * o.air * Math.sin(ph * Math.PI)})`; x.fill(); } }
  if (people) people('back');
  if (people) people('pilot');
  if (K.rud > 0) dropIn(K.rud, () => { x.save(); x.translate(40, T0 + 2); x.rotate(-.24 + (o.stick || 0) * -.32); line(0, 0, -6, -104, 13); line(0, 0, -6, -104, 6, STEEL); circ(-7, -110, 14); fillS(RED, 5); x.restore(); });
  if (people) people('hands');
  // мотор в носу → носовой обтекатель
  if (tw < .5) engine2(mix(140, 140, tw), T0, 1 - tw * .6, o.spin || 0, o.rpm || 0, 112 * (1 - tw));
  // ванна кабины
  if (K.cabin > 0) dropIn(K.cabin, () => { x.beginPath(); x.moveTo(84, T0 - 66); x.lineTo(-196 - e, T0 - 66); x.quadraticCurveTo(-214 - e, T0 + 10, -168 - e, T0 + 36); x.lineTo(60, T0 + 36); x.quadraticCurveTo(92, T0 + 30, 84, T0 - 66); x.closePath(); fillS(RED); line(70, T0 - 38, -190 - e, T0 - 38, 9, CREAM); });
  if (tw > .3) dropIn(seg(tw, .3, 1), () => { x.beginPath(); x.moveTo(78, T0 - 70); x.quadraticCurveTo(200, T0 - 74, 252, T0 - 14); x.quadraticCurveTo(262, T0 + 6, 236, T0 + 18); x.quadraticCurveTo(170, T0 + 38, 60, T0 + 36); x.lineTo(78, T0 - 70); x.closePath(); fillS(RED); line(84, T0 - 38, 214, T0 - 30, 9, CREAM); circ(226, T0 - 8, 9); x.fillStyle = CREAM; x.fill(); });
  // закрытый фюзеляж
  if (hull > 0) dropIn(hull, () => { x.beginPath(); x.moveTo(-160 - e, T0 - 214); x.quadraticCurveTo(-190 - e, T0 - 140, -346 - e, T0 - 42); x.lineTo(-350 - e, T0 + 6); x.quadraticCurveTo(-260 - e, T0 + 30, -166 - e, T0 + 36); x.lineTo(-160 - e, T0 - 214); x.closePath(); fillS(CREAM); x.save(); x.clip(); x.fillStyle = RED; x.fillRect(-420 - e, T0 - 24, 300, 90); x.fillStyle = 'rgba(29,19,64,.10)'; x.fillRect(-420 - e, T0 - 62, 300, 38); x.restore(); line(-340 - e, T0 - 26, -166 - e, T0 - 26, 6);
    if (K.cargo > 0) { x.save(); x.globalAlpha = cl(K.cargo * 2); const hx = -266 - e, hy = T0 - 22; R(hx - 44, hy - 34, 88, 56, 8); fillS(o.hatch > .05 ? '#2a2350' : YEL, 6); if (o.hatch > .05) { x.save(); x.translate(hx - 44, hy + 22); x.rotate(o.hatch * 1.5 - .02); R(0, -4, 88, 9, 4); fillS(YEL, 5); x.restore(); } else { R(hx - 12, hy - 20, 24, 8, 4); x.fillStyle = INK; x.fill(); } x.restore(); } });
  // киль поверх обтекателя
  if (hull > .5 && K.tail >= 1) { rpoly([[-248 - e, T0 - 74], [-334 - e, T0 - 40], [-372 - e, T0 - 176], [-318 - e, T0 - 176]], 12); fillS(RED); line(-268 - e, T0 - 88, -340 - e, T0 - 150, 7, CREAM); x.save(); x.translate(-334 - e, T0 - 36); x.rotate((o.rudder || 0) * .25); rpoly([[2, -2], [-28, 6], [-68, -142], [-36, -140]], 9); fillS(YEL, 6); x.restore(); }
  // стекло
  if (K.canopy > 0) dropIn(K.canopy, () => { canopyPath(T0, e); x.fillStyle = 'rgba(180,236,255,.2)'; x.fill(); x.lineWidth = 12; x.strokeStyle = INK; x.stroke(); x.lineWidth = 5; x.strokeStyle = CREAM; x.stroke();
    x.lineCap = 'round'; x.lineWidth = 9; x.strokeStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.moveTo(26, T0 - 214); x.quadraticCurveTo(52, T0 - 180, 60, T0 - 130); x.stroke();
    if (e > 30) for (const rx of [-172, -318]) { line(rx, T0 - 268, rx, T0 - 70, 12); line(rx, T0 - 268, rx, T0 - 70, 5, CREAM); } });
  // ближнее крыло, баки, моторы
  if (K.wings > 0) dropIn(K.wings, () => { const fx = o.wflex || 0, tipY = T0 + 74 + fx, L = [[62, T0 + 14], [-112, T0 + 14], [-196, tipY], [-58, tipY + 4]]; rpoly(L, 14); fillS(CREAM); x.save(); rpoly(L, 14); x.clip(); poly([[-40, T0 + 60 + fx * .7], [-190, T0 + 56 + fx * .7], [-230, tipY + 30], [-60, tipY + 30]]); x.fillStyle = RED; x.fill(); x.strokeStyle = 'rgba(180,120,50,.5)'; x.lineWidth = 4; for (let i = 1; i < 4; i++) { const u = i / 4; x.beginPath(); x.moveTo(mix(-112, -196, u), mix(T0 + 14, tipY, u)); x.lineTo(mix(62, -58, u), mix(T0 + 14, tipY, u)); x.stroke(); } x.restore(); rpoly(L, 14); x.lineWidth = 7; x.strokeStyle = INK; x.stroke();
    if (K.rud > 0) { x.save(); x.globalAlpha = cl(K.rud * 2); x.translate(0, (o.ail || 0) * 12); rpoly([[-140, T0 + 32], [-162, T0 + 32], [-222, tipY - 2], [-196, tipY]], 6); fillS(YEL, 5); x.restore(); } });
  if (o.tk !== undefined && o.tk > 0) { const kk = E.io(cl(o.tk)); const px = mix(-420, -56, kk), py = mix(T0 - 330, T0 + 40, kk) - Math.sin(kk * Math.PI) * 60; if (o.tk < 1.6) { x.save(); if (o.tk >= 1) x.globalAlpha = 1 - seg(o.tk, 1.25, 1.6); tank2(px, py, mix(.95, .62, kk), .12 * (1 - kk)); x.restore(); } }
  if (K.tanks > .9) { x.save(); x.translate(-60, T0 + 38); x.beginPath(); x.moveTo(0, -13); x.quadraticCurveTo(13, 4, 0, 12); x.quadraticCurveTo(-13, 4, 0, -13); fillS('#ff8a1f', 4); x.restore(); }
  if (tw > 0) dropIn(tw, () => { R(-46, T0 + 6, 96, 30, 10); fillS('#c9ccd6', 5); engine2(6, T0 + 60, .74, o.spin || 0, o.rp2 || 0, 86); });
  // ближний стабилизатор
  if (K.tail > 0) dropIn(K.tail, () => { const yy = T0 + (hull > .5 ? -8 : 8); rpoly([[-238 - e, yy], [-330 - e, yy], [-372 - e, yy + 42], [-306 - e, yy + 44]], 9); fillS(CREAM, 6); if (K.rud > 0) { x.save(); x.translate(-330 - e, yy); x.rotate((o.elev || 0) * .5); x.globalAlpha = cl(K.rud * 2); rpoly([[4, -2], [-22, 0], [-66, 40], [-40, 43]], 7); fillS(YEL, 5); x.restore(); } });
  if (K.trim > 0 && K.trim < 1) sparkleAt(20, T0 - 40, K.trim, 160);
  x.restore();
}
function canopyPath(T0, e) { x.beginPath(); x.moveTo(82, T0 - 66); x.bezierCurveTo(74, T0 - 210, 10, T0 - 282, -62, T0 - 284); x.lineTo(-84 - e, T0 - 284); x.bezierCurveTo(-150 - e, T0 - 282, -190 - e, T0 - 200, -194 - e, T0 - 66); x.closePath(); }
// вид сверху (для «ручку вбок»)
function topPlane(px, py, ang, s, bank, spin) { x.save(); x.translate(px, py); x.rotate(ang); x.scale(s, s); const b = 1 - Math.abs(bank) * .22;
  x.save(); x.translate(-40, 60); x.globalAlpha = .22; x.fillStyle = INK; R(-26, -190 * b, 74, 380 * b, 20); x.fill(); R(-190, -20, 320, 44, 20); x.fill(); x.restore();
  x.save(); x.scale(1, b); rpoly([[46, 0], [30, -200], [-34, -200], [-44, 0], [-34, 200], [30, 200]], 18); fillS(CREAM); for (const sd of [-1, 1]) { R(-34, sd * 200 - (sd > 0 ? 46 : 0), 64, 46, 10); fillS(RED, 6); R(-52, sd * 150 - 34, 22, 68, 6); fillS(YEL, 5); } x.restore();
  R(-196, -20, 330, 40, 12); fillS(WOOD); rpoly([[-150, 0], [-158, -78], [-200, -78], [-206, 0], [-200, 78], [-158, 78]], 10); fillS(CREAM, 6); R(-216, -72, 18, 144, 6); fillS(YEL, 5); R(-206, -8, 70, 16, 6); fillS(RED, 5);
  R(76, -36, 74, 72, 10); fillS('#4a4f5c'); for (let i = 0; i < 3; i++) line(88, -20 + i * 20, 138, -20 + i * 20, 4, '#9aa3b5'); x.beginPath(); x.ellipse(168, 0, 9, 104, 0, 0, TAU); x.fillStyle = 'rgba(255,241,207,.7)'; x.fill(); circ(166, 0, 15); fillS(RED, 5);
  circ(-4, 0, 38); fillS('#6b3f23', 6); circ(6, 0, 26); x.fillStyle = '#7d4b2a'; x.fill(); x.restore(); }
