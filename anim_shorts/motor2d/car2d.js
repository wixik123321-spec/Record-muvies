// 2D-мир «Строим машину» (вид сбоку): дорога, мастерская, забор, кочки, стог, горка, дача + машина по частям.
// Мир: y вниз, земля GY. Машина: локальные координаты, x вперёд, y вверх отрицательный, начало — земля под передней осью минус 130.
const hh = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const GY = 1400, FENCE_X = 1400, TREE_X = 2350, BUMPS = [3150, 3330, 3510, 3690], HAY_X = 6750, HILL = [8500, 9100, 9500, 10100], HH = 230;
const ANYA_X = 13350, DACHA_X = 14500;
const WR = 46, WBF = 130, EXT = 230;
const WOOD = '#e0a35e', WOOD_D = '#b97a3e', WOOD_B = '#a8692f';
const ss = k => k * k * (3 - 2 * k);
function hillH(wx) { const [a, b, c, d] = HILL; if (wx <= a || wx >= d) return 0; return wx < b ? HH * ss((wx - a) / (b - a)) : wx < c ? HH : HH * (1 - ss((wx - c) / (d - c))); }
function bumpH(wx) { let h = 0; for (const c of BUMPS) { const d = Math.abs(wx - c); if (d < 60) h = Math.max(h, 26 * Math.cos(d / 60 * Math.PI / 2)); } return h; }
const gY = wx => GY - hillH(wx) - bumpH(wx);
const R = (px, py, w, h, r) => { x.beginPath(); x.roundRect(px, py, w, h, r); };
const fillS = (c, lw = 7) => { x.fillStyle = c; x.fill(); x.lineWidth = lw; x.strokeStyle = INK; x.lineJoin = 'round'; x.stroke(); };
const circ = (px, py, r) => { x.beginPath(); x.arc(px, py, Math.max(.1, r), 0, TAU); };
const line = (a, b, c, d, w, col = INK) => { x.beginPath(); x.moveTo(a, b); x.lineTo(c, d); x.lineWidth = w; x.strokeStyle = col; x.lineCap = 'round'; x.stroke(); };
const hx3 = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mixHex = (a, b, k) => { const A = hx3(a), B = hx3(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * cl(k)).toString(16).padStart(2, '0')).join(''); };

// ---------- фон ----------
function sky(ev, t) {
  const top = mixHex(mixHex(mixHex('#4fb4ff', '#6f7f99', ev.grey), '#101a4a', ev.night), '#5fa8ff', ev.gold * .5);
  const bot = mixHex(mixHex(mixHex('#e3f6ff', '#b9c4d4', ev.grey), '#33407a', ev.night), '#ffe7b0', ev.gold);
  const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, top); g.addColorStop(.62, bot); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, W, H);
  if (ev.night > .5) { x.fillStyle = `rgba(255,255,255,${ev.night})`; for (let i = 0; i < 70; i++) { circ(hh(i) * W, hh(i + 9) * 900, 1.5 + hh(i + 3) * 2.5); x.fill(); } circ(860, 260, 50); x.fillStyle = `rgba(255,248,214,${ev.night})`; x.fill(); }
}
// слои с параллаксом рисуются в мировых координатах: смещение на долю камеры
function backdrop(cx, cy, z, ev) {
  const vx0 = cx - 540 / z - 100, vx1 = cx + 540 / z + 100;
  // облака
  const cc = mixHex(mixHex('#ffffff', '#8a94a8', ev.grey), '#2a3360', ev.night);
  for (let i = 0; i < 40; i++) { const wx = i * 900 - 2000 + cx * .8, wy = GY - 900 - hh(i) * 300; if (wx < vx0 - 300 || wx > vx1 + 300) continue;
    x.fillStyle = cc; for (let j = 0; j < 4; j++) { circ(wx + j * 70 - 100, wy + Math.sin(j * 2 + i) * 18, 55 + hh(i * 4 + j) * 30); x.fill(); } }
  // дальние холмы
  const hc = mixHex(mixHex('#9fd98a', '#7f9a86', ev.grey), '#1f3050', ev.night);
  x.beginPath(); x.moveTo(vx0, GY + 400); for (let wx = vx0; wx <= vx1 + 40; wx += 40) { const u = wx - cx * .6; x.lineTo(wx, GY - 230 - 90 * Math.sin(u * .0021) - 50 * Math.sin(u * .0057 + 1)); }
  x.lineTo(vx1 + 40, GY + 400); x.closePath(); x.fillStyle = hc; x.fill();
  const hc2 = mixHex(mixHex('#7cc95a', '#6a8a6e', ev.grey), '#18283f', ev.night);
  x.beginPath(); x.moveTo(vx0, GY + 400); for (let wx = vx0; wx <= vx1 + 40; wx += 40) { const u = wx - cx * .35; x.lineTo(wx, GY - 120 - 60 * Math.sin(u * .0033 + 2) - 30 * Math.sin(u * .009)); }
  x.lineTo(vx1 + 40, GY + 400); x.closePath(); x.fillStyle = hc2; x.fill();
}
function tree2(px, py, s, col = '#3fa34d') { x.save(); x.translate(px, py); x.scale(s, s);
  R(-16, -150, 32, 150, 8); fillS('#8a5a33', 6);
  for (const [a, b, r] of [[0, -230, 95], [-70, -170, 70], [70, -175, 72]]) { circ(a, b, r); fillS(col, 6); }
  circ(-25, -260, 30); x.fillStyle = 'rgba(255,255,255,.18)'; x.fill(); x.restore(); }
function ground(cx, z, ev) {
  const vx0 = cx - 540 / z - 100, vx1 = cx + 540 / z + 100, dirt = mixHex(mixHex('#d9b27a', '#a08a6a', ev.grey), '#3a3550', ev.night), grass = mixHex(mixHex('#6cc04a', '#5a8a4a', ev.grey), '#1d3a35', ev.night);
  // трава (под дорогой и впереди)
  x.beginPath(); x.moveTo(vx0, gY(vx0) - 6); for (let wx = vx0; wx <= vx1; wx += 20) x.lineTo(wx, gY(wx) - 6); x.lineTo(vx1, GY + 900); x.lineTo(vx0, GY + 900); x.closePath(); x.fillStyle = grass; x.fill();
  // дорога-полоса
  x.beginPath(); x.moveTo(vx0, gY(vx0) - 10); for (let wx = vx0; wx <= vx1; wx += 20) x.lineTo(wx, gY(wx) - 10); for (let wx = vx1; wx >= vx0; wx -= 20) x.lineTo(wx, gY(wx) + 46); x.closePath();
  x.fillStyle = dirt; x.fill(); x.lineWidth = 6; x.strokeStyle = INK; x.stroke();
  x.fillStyle = 'rgba(120,80,40,.25)'; for (let wx = Math.floor(vx0 / 70) * 70; wx < vx1; wx += 70) { const k = hh(wx / 70); R(wx + k * 30, gY(wx) + 8 + k * 26, 16 + k * 14, 6, 3); x.fill(); }
  // передняя трава (тёмная полоса и кустики)
  x.fillStyle = mixHex(grass, '#1d1340', .12); x.fillRect(vx0, GY + 130, vx1 - vx0, 900);
  for (let wx = Math.floor(vx0 / 120) * 120; wx < vx1; wx += 120) { const k = hh(wx / 120 + 5); x.beginPath(); for (let j = 0; j < 5; j++) { const bx = wx + k * 60 + j * 9; x.moveTo(bx, gY(wx) + 60 + k * 50); x.lineTo(bx - 8 + j * 4, gY(wx) + 30 + k * 50); }
    x.lineWidth = 5; x.strokeStyle = mixHex(grass, '#ffffff', .2); x.stroke(); }
  // передний план: кусты и цветы (ниже дороги)
  const bush = mixHex(grass, '#1d1340', .25), fl = ['#ff7ac8', '#ffd23f', '#ffffff', '#ff5a4e'];
  for (let wx = Math.floor(vx0 / 230) * 230; wx < vx1 + 230; wx += 230) { const k = hh(wx / 230 + 11), by = GY + 330 + k * 160, bx = wx + k * 90;
    for (let j = 0; j < 3; j++) { circ(bx + j * 46 - 46, by - (j === 1 ? 30 : 0), 48 + hh(wx + j) * 14); x.fillStyle = bush; x.fill(); }
    for (let j = 0; j < 4; j++) { const fx = bx - 60 + hh(wx + j * 7) * 130, fy = by - 40 - hh(wx + j * 5) * 30; circ(fx, fy, 9); x.fillStyle = fl[(j + Math.floor(k * 4)) % 4]; x.fill(); circ(fx, fy, 3.5); x.fillStyle = '#ffd23f'; x.fill(); } }
}
// столбики вдоль дороги
function posts(cx, z) { const vx0 = cx - 540 / z - 100, vx1 = cx + 540 / z + 100;
  for (let wx = Math.floor(vx0 / 520) * 520; wx < vx1; wx += 520) { if (Math.abs(wx - FENCE_X) < 200 || Math.abs(wx - HAY_X) < 300) continue; const y = gY(wx) - 12;
    R(wx - 9, y - 80, 18, 80, 4); fillS('#ffffff', 5); R(wx - 9, y - 80, 18, 18, 4); fillS('#e63946', 5); } }
function shed(px) { const y = GY - 10; x.save(); x.translate(px, y);
  R(-200, -320, 400, 320, 6); fillS(WOOD); x.strokeStyle = 'rgba(120,70,30,.4)'; x.lineWidth = 4; for (let i = 1; i < 8; i++) { x.beginPath(); x.moveTo(-200, -i * 40); x.lineTo(200, -i * 40); x.stroke(); }
  x.beginPath(); x.moveTo(-235, -310); x.lineTo(0, -450); x.lineTo(235, -310); x.closePath(); fillS('#e63946');
  R(-70, -210, 140, 210, 6); fillS('#3a2a40'); R(-150, -290, 300, 56, 12); fillS('#fff4d6', 6);
  x.font = '900 40px Rubik'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = INK; x.fillText('МАСТЕРСКАЯ', 0, -261);
  // верстак
  R(220, -110, 170, 14, 4); fillS(WOOD_D, 5); line(235, -96, 235, 0, 10, INK); line(375, -96, 375, 0, 10, INK);
  R(250, -140, 50, 30, 5); fillS('#e63946', 5); line(320, -125, 370, -118, 9, '#9aa3b5');
  x.restore(); }
function fence(px, hit) { const y = GY - 10;
  for (let i = 0; i < 7; i++) { const zx = i * 34 - 100, a = hit > 0 ? E.out(hit) : 0, r = hh(i);
    x.save(); x.translate(px + zx * .25 + a * (120 + r * 260), y - a * Math.sin(a * Math.PI) * (160 + r * 200)); x.rotate(a * (r - .3) * 5);
    R(-14, -150, 28, 150, 4); fillS(WOOD, 6); x.beginPath(); x.moveTo(-14, -150); x.lineTo(0, -172); x.lineTo(14, -150); fillS(WOOD, 6); x.restore(); }
  if (hit < .2) { R(px - 40, y - 120, 80, 18, 4); fillS(WOOD_D, 5); R(px - 40, y - 60, 80, 18, 4); fillS(WOOD_D, 5); }
  // боковые пролёты остаются
  for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) { const bx = px + sd * (130 + i * 60); R(bx - 12, y - 150 + 40, 24, 110, 4); fillS(WOOD, 5); } }
function hay(px, burst) { const y = GY - 6; x.save(); x.translate(px, y);
  x.beginPath(); x.moveTo(-260, 0); x.bezierCurveTo(-260, -260, -120, -330, 0, -330); x.bezierCurveTo(120, -330, 260, -260, 260, 0); x.closePath(); fillS('#f2c94c');
  x.strokeStyle = 'rgba(180,130,20,.55)'; x.lineWidth = 5; for (let i = 0; i < 26; i++) { const a = -2.6 + hh(i) * 2.2, rr = 80 + hh(i + 1) * 160; x.beginPath(); x.moveTo(Math.cos(a) * rr, Math.sin(a) * rr * 1.1); x.lineTo(Math.cos(a) * rr + 30, Math.sin(a) * rr * 1.1 - 12); x.stroke(); }
  if (burst > 0 && burst < 1) for (let i = 0; i < 40; i++) { const a = -Math.PI * hh(i + 50), sp = 200 + hh(i + 51) * 380; x.save(); x.translate(-200 + Math.cos(a) * sp * burst, -150 + Math.sin(a) * sp * burst + burst * burst * 300); x.rotate(burst * 9 * hh(i));
    line(-22, 0, 22, 0, 6, '#f2c94c'); x.restore(); }
  x.restore(); }
function dacha(px) { const y = GY - 10; x.save(); x.translate(px, y);
  R(-260, -340, 520, 340, 6); fillS('#fff0c8'); x.beginPath(); x.moveTo(-300, -330); x.lineTo(0, -520); x.lineTo(300, -330); x.closePath(); fillS('#3d63d8');
  for (const wx of [-160, 100]) { R(wx, -260, 110, 100, 8); fillS('#8fd3ff', 6); line(wx + 55, -260, wx + 55, -160, 5); line(wx, -210, wx + 110, -210, 5); }
  R(-40, -190, 90, 190, 6); fillS('#8a5a33'); R(-110, -380, 220, 60, 14); fillS('#fff4d6', 6);
  x.font = '900 44px Rubik'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = INK; x.fillText('ДАЧА', 0, -348);
  for (let i = 0; i < 16; i++) { const fx = -420 + i * 56; if (fx > -280 && fx < 280) continue; R(fx, -110, 22, 110, 6); fillS('#ffffff', 5); }
  x.restore(); }
function hillBody(cx, z, ev) { /* холм входит в ground() через gY */ }
function crate(px, py, s) { x.save(); x.translate(px, py); x.scale(s, s);
  R(-46, -34, 92, 34, 5); fillS(WOOD_D, 5);
  for (let i = 0; i < 4; i++) { const sx = -33 + i * 22; line(sx, -34, sx, -60, 5, '#2e8b57'); for (const d of [-1, 1]) { x.beginPath(); x.ellipse(sx + d * 9, -62, 11, 6, d * .5, 0, TAU); fillS('#56c35a', 3.5); } }
  x.restore(); }
function smokePuffs(px, py, t, n, sz, col, dir = -1, rise = 1) {
  for (let i = 0; i < n; i++) { const ph = (t * .9 + i / n) % 1; const r = sz * (.35 + ph * .9);
    x.globalAlpha = Math.sin(ph * Math.PI) * .8; circ(px + dir * ph * 120 * sz / 40 + Math.sin(i * 3 + t * 2) * 6, py - ph * 140 * rise * sz / 40, r); x.fillStyle = col; x.fill(); }
  x.globalAlpha = 1; }

// ---------- машина ----------
// st: k для частей (0..1), o: {spin, bounce, steer, ext, glow(brake), lights, lever, run (мотор работает), pedal}
function wheel2(px, py, spin, steer = 0, far = false) {
  x.save(); x.translate(px, py); x.scale(Math.max(.25, Math.cos(steer)), 1);
  circ(0, 0, WR); fillS(far ? '#14102a' : '#2b2b36', 7); circ(0, 0, 24); fillS(far ? '#b08a2a' : '#ffd23f', 5);
  x.rotate(spin); for (let i = 0; i < 3; i++) { x.save(); x.rotate(i * Math.PI / 3); R(-23, -4, 46, 8, 3); x.fillStyle = far ? '#8a2a33' : '#e63946'; x.fill(); x.restore(); }
  circ(0, 0, 6); x.fillStyle = INK; x.fill(); x.restore(); }
function dropIn(k, fn) { if (k <= 0) return; x.save(); const kk = cl(k); x.translate(0, -(1 - E.out(kk)) * 260); const sq = kk < 1 ? 1 + Math.sin(seg(kk, .7, 1) * Math.PI) * .08 : 1; x.scale(1 / sq, sq); fn(); x.restore(); }
function spring(px, y0, y1) { const n = 7, w = 16; x.beginPath(); x.moveTo(px, y0); for (let i = 1; i <= n * 2; i++) x.lineTo(px + (i % 2 ? w : -w), y0 + (y1 - y0) * i / (n * 2)); x.lineTo(px, y1);
  x.lineWidth = 13; x.strokeStyle = INK; x.lineJoin = 'round'; x.stroke(); x.lineWidth = 7; x.strokeStyle = '#ffd23f'; x.stroke(); }
// поза машины на дороге: передняя ось на px + WBF
function carPose(px, ext) { const wbR = WBF + EXT * ext, xf = px + WBF, xr = px - wbR, yf = gY(xf), yr = gY(xr);
  return { x: px, y: yr + (yf - yr) * wbR / (WBF + wbR), ang: Math.atan2(yf - yr, WBF + wbR), wbR }; }
// главная функция рисования машины: drawPeople(layer) рисует людей в локальных координатах кузова
function drawCar(pose, st, o, t, people) {
  const ext = o.ext || 0, rx = -WBF - EXT * ext, lift = 34 * cl(st.springs || 0), B = -(lift) + (o.bounce || 0), rear = -190 - EXT * ext;
  x.save(); x.translate(pose.x, pose.y); x.rotate(pose.ang); if (o.depth) { x.scale(1 - .18 * o.depth, 1 - .18 * o.depth); }
  const wk = st.wheels || 0, wkk = i => seg(wk, i * .2, i * .2 + .5);
  // дальние колёса (чуть выше и левее — глубина)
  if (wk > 0) { for (const [i, wx] of [[2, WBF], [3, rx]]) { const k = wkk(i); if (k <= 0) continue; x.save(); x.translate(wx + 14, -WR - 12); x.scale(E.back(k) * .95, E.back(k) * .95); wheel2(0, 0, o.spin || 0, wx > 0 ? (o.steer || 0) : 0, true); x.restore(); } }
  // выхлоп под днищем
  if (st.exhaust > 0) dropIn(st.exhaust, () => { x.save(); x.translate(0, B); const ey = -86;
    line(118, -112, 118, ey, 12); line(118, ey, rear - 6, ey, 12); line(118, ey, rear - 6, ey, 6, '#6b6f7c'); line(118, -112, 118, ey, 6, '#6b6f7c');
    R(-80, ey - 16, 110, 32, 14); fillS('#9aa3b5', 6); x.restore(); });
  // подвеска: бруски или пружины
  for (const wx of [WBF, rx]) { if (wk < .3) break;
    if ((st.springs || 0) < .5) { R(wx - 10, -98 + B - 0, 20, 52, 4); fillS(WOOD_B, 5); }
    else spring(wx, -WR - 34, -112 + B + 14); }
  // кузов
  x.save(); x.translate(0, B);
  // доска (+ удлинение)
  R(rear, -112, 190 - rear, 16, 6); fillS(WOOD, 6); x.strokeStyle = 'rgba(120,70,30,.45)'; x.lineWidth = 3; for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(rear + 30 + i * 60, -104); x.lineTo(rear + 70 + i * 60, -104); x.stroke(); }
  // багажник
  if (st.trunk > 0) dropIn(st.trunk, () => { R(rear + 4, -196, 76, 84, 6); fillS(WOOD_D); x.save(); x.translate(rear + 80, -196); x.rotate(-(o.lid || 0) * 1.9); R(-80, -10, 82, 12, 4); fillS(WOOD_B, 5); x.restore();
    if (o.crates) for (let i = 0; i < o.crates; i++) crate(rear + 42, -196 - i * 0, .62); });
  // задний диван
  if (st.bench > 0) dropIn(st.bench, () => { R(rear + 92, -168, 100, 56, 12); fillS('#3d63d8'); R(rear + 84, -250, 22, 140, 8); fillS('#3d63d8'); });
  if (people) people('back');
  // ящик-сиденье, коробка передач
  if (st.seat > 0) dropIn(st.seat, () => { R(-125, -170, 92, 58, 5); fillS(WOOD_D); line(-120, -141, -38, -141, 3, 'rgba(90,50,20,.5)'); });
  if (st.gear > 0) dropIn(st.gear, () => { R(-22, -152, 56, 40, 8); fillS('#9aa3b5', 6); for (let i = 0; i < 3; i++) line(-14 + i * 18, -146, -14 + i * 18, -118, 3, 'rgba(29,19,64,.35)'); });
  // педаль
  if (st.brakes > 0) dropIn(st.brakes, () => { x.save(); x.translate(40, -112); x.rotate(-.5 + (o.pedal || 0) * .45); R(-6, -40, 12, 40, 4); fillS('#e63946', 5); x.restore(); });
  if (people) people('driver');
  // ремень поверх Тёмы
  if (st.belt > 0) dropIn(st.belt, () => { const dx = o.lurch || 0; line(-86 + dx, -300, -48 + dx, -180, 20); line(-86 + dx, -300, -48 + dx, -180, 12, '#e63946'); R(-66 + dx, -246, 18, 22, 4); fillS('#d9dde6', 4); });
  // рычаг передач
  if (st.gear > 0) dropIn(st.gear, () => { x.save(); x.translate(-4, -150); x.rotate(-.25 + (o.lever || 0) * .55); line(0, 0, 0, -88, 10); circ(0, -92, 15); fillS('#e63946', 5); x.restore(); });
  // мотор
  x.save(); x.translate(0, 0);
  R(60, -210, 112, 98, 8); fillS('#4a4f5c'); for (let i = 0; i < 4; i++) line(72, -188 + i * 18, 160, -188 + i * 18, 4, '#9aa3b5');
  R(56, -222, 120, 24, 8); fillS('#ff7a1a', 6);
  x.save(); x.translate(116, -160); x.rotate(o.run ? t * 30 : 0); circ(0, 0, 26); fillS('#9aa3b5', 5); R(-20, -4, 40, 8, 3); x.fillStyle = INK; x.fill(); x.restore();
  x.restore();
  // труба над мотором (пока нет выхлопной)
  if ((st.stack ?? 1) > .01) { x.save(); x.globalAlpha = cl(st.stack ?? 1); line(130, -222, 118, -282, 16); line(130, -222, 118, -282, 8, '#4a4f5c'); x.restore(); }
  // фара
  if (st.lights > 0) dropIn(st.lights, () => { circ(176, -168, 20); fillS('#9aa3b5', 6); circ(180, -168, 12); x.fillStyle = o.lights ? '#fff6c8' : '#e8f4ff'; x.fill(); });
  // руль
  if (st.steer > 0) dropIn(st.steer, () => { line(62, -130, 16, -232, 10); x.save(); x.translate(16, -234); x.rotate(-.35); x.scale(.32, 1); x.rotate(o.steerW || 0); circ(0, 0, 40); x.lineWidth = 22; x.strokeStyle = INK; x.stroke(); x.lineWidth = 10; x.strokeStyle = '#2b2b36'; x.stroke(); x.restore(); });
  if (people) people('hands');
  // крыша и стекло
  if (st.roof > 0) dropIn(st.roof, () => { line(66, -224, 44, -420, 12); line(-205, -112, -205, -420, 12); if (ext > .5) line(rear + 90, -112, rear + 90, -420, 12);
    R(Math.min(-225, ext > .5 ? rear + 70 : -225), -436, (ext > .5 ? 80 - rear - 70 : 305), 24, 10); fillS('#ffffff', 6);
    x.save(); x.clip(); for (let i = -10; i < 20; i++) { x.fillStyle = i % 2 ? '#ff5a4e' : '#fff4d6'; x.fillRect(-500 + i * 40, -440, 40, 30); } x.restore(); R(Math.min(-225, ext > .5 ? rear + 70 : -225), -436, (ext > .5 ? 80 - rear - 70 : 305), 24, 10); x.lineWidth = 6; x.strokeStyle = INK; x.stroke();
    if (o.glass !== false) { x.beginPath(); x.moveTo(70, -226); x.lineTo(96, -226); x.lineTo(70, -414); x.lineTo(48, -414); x.closePath(); x.fillStyle = 'rgba(170,225,255,.55)'; x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke();
      line(80, -260, 66, -360, 5, 'rgba(255,255,255,.85)'); } });
  if (st.wipers > 0) dropIn(st.wipers, () => { x.save(); x.translate(84, -232); x.rotate(-.12 - (o.wipe || 0) * .5); line(0, 0, -16, -90, 6); x.restore(); });
  // кузов-финал
  if (st.shell > 0) { const k = st.shell; x.save(); x.globalAlpha = 1;
    const pan = (i, fn) => { const kk = seg(k, i * .12, i * .12 + .45); if (kk > 0) dropIn(kk, fn); };
    pan(0, () => { x.beginPath(); x.moveTo(rear - 6, -100); x.lineTo(rear - 6, -214); x.quadraticCurveTo(rear - 6, -226, rear + 8, -226); x.lineTo(-30, -226); x.lineTo(-30, -112); x.lineTo(rear - 6, -100); x.closePath(); fillS('#e63946'); line(rear + 4, -200, -36, -200, 8, '#fff4d6'); });
    pan(1, () => { x.beginPath(); x.moveTo(-34, -112); x.lineTo(-34, -226); x.lineTo(58, -226); x.lineTo(58, -112); x.closePath(); fillS('#e63946'); line(-28, -200, 54, -200, 8, '#fff4d6'); R(0, -190, 30, 8, 4); x.fillStyle = INK; x.fill(); });
    pan(2, () => { x.beginPath(); x.moveTo(56, -112); x.lineTo(56, -232); x.quadraticCurveTo(140, -240, 196, -214); x.lineTo(196, -104); x.closePath(); fillS('#e63946'); line(64, -206, 190, -200, 8, '#fff4d6'); R(190, -206, 14, 90, 6); fillS('#d9dde6', 5);
      if (st.lights > 0) { circ(178, -176, 18); fillS('#9aa3b5', 5); circ(182, -176, 11); x.fillStyle = o.lights ? '#fff6c8' : '#e8f4ff'; x.fill(); } });
    pan(3, () => { for (const wx of [WBF, rx]) { x.beginPath(); x.arc(wx, -WR, WR + 18, Math.PI, 0); x.lineWidth = 22; x.strokeStyle = INK; x.stroke(); x.lineWidth = 12; x.strokeStyle = '#b8222f'; x.stroke(); } });
    x.restore(); }
  x.restore(); // кузов
  // ближние колёса и колодки
  for (const [i, wx] of [[0, WBF], [1, rx]]) { const k = wkk(i); if (k <= 0) continue; x.save(); x.translate(wx, -WR); x.scale(E.back(k), E.back(k)); wheel2(0, 0, o.spin || 0, i === 0 ? (o.steer || 0) : 0); x.restore();
    if (st.brakes > 0) dropIn(st.brakes, () => { x.save(); x.translate(wx - 34, -WR - 34 + B * .3); x.rotate(.7); R(-16, -9, 32, 18, 5); fillS(o.glow ? '#ff9a3d' : '#e63946', 5); x.restore(); }); }
  x.restore();
}
