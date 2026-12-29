// Короткие кисти для 2D-сцен (подключать после common.js, chars2.js, kit.js)
const GOLD = '#ffc83d', MINT = '#4df0c8', RED = '#ff5964', PAPER = '#fff6e2', SKY = '#7cc6ff', VIO = '#8a6bff', ORG = '#ff8a3d', PINK = '#ff7ac8';
const hh = i => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
const rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); };
const ci = (a, b, r) => { x.beginPath(); x.arc(a, b, Math.max(.1, r), 0, TAU); };
const el = (a, b, w, h, q = 0) => { x.beginPath(); x.ellipse(a, b, Math.max(.1, w), Math.max(.1, h), q, 0, TAU); };
const fl = (col, lw = 7, oc = INK) => { x.fillStyle = col; x.fill(); if (lw) { x.lineWidth = lw; x.strokeStyle = oc; x.lineJoin = 'round'; x.stroke(); } };
const pl = (pts, col, lw = 7, oc = INK) => { x.beginPath(); pts.forEach((p, i) => i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.closePath(); fl(col, lw, oc); };
const ln = (pts, w, col) => { x.beginPath(); pts.forEach((p, i) => i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.lineWidth = w; x.strokeStyle = col; x.lineCap = 'round'; x.lineJoin = 'round'; x.stroke(); };
const lo = (pts, w, col, k = 12) => { ln(pts, w + k, INK); ln(pts, w, col); };
const at = (px, py, rot, s, fn) => { x.save(); x.translate(px, py); if (rot) x.rotate(rot); if (s !== 1) x.scale(s, s); fn(); x.restore(); };
const tx = (s, a, b, size, col, al = 'center', out = 0, oc = INK) => { x.font = `900 ${size}px Rubik`; x.textAlign = al; x.textBaseline = 'middle'; x.lineJoin = 'round'; if (out) { x.lineWidth = out; x.strokeStyle = oc; x.strokeText(s, a, b); } x.fillStyle = col; x.fillText(s, a, b); };
const tw = (s, size) => { x.font = `900 ${size}px Rubik`; return x.measureText(s).width; };
const grad = (y0, y1, ...cs) => { const g = x.createLinearGradient(0, y0, 0, y1); cs.forEach((c, i) => g.addColorStop(i / (cs.length - 1), c)); return g; };
const glow = (a, b, r, c0) => { const g = x.createRadialGradient(a, b, 0, a, b, r); g.addColorStop(0, c0); g.addColorStop(1, c0.replace(/[\d.]+\)$/, '0)')); x.fillStyle = g; x.fillRect(a - r, b - r, r * 2, r * 2); };
const star4 = (a, b, r, col = '#fff') => { x.beginPath(); for (let i = 0; i < 8; i++) { const q = i * Math.PI / 4, k = i % 2 ? r * .22 : r; x.lineTo(a + Math.cos(q) * k, b + Math.sin(q) * k); } x.closePath(); x.fillStyle = col; x.fill(); };
const note = (a, b, s, col, rot = 0) => at(a, b, rot, s, () => { ln([[14, 0], [14, -62], [44, -50]], 18, INK); ln([[14, 0], [14, -62], [44, -50]], 8, col); el(0, 2, 18, 13, -.35); fl(col, 6); });
const heart = (a, b, s, col, lw = 7) => at(a, b, 0, s, () => { x.beginPath(); x.moveTo(0, 40); x.bezierCurveTo(-70, -10, -40, -62, 0, -26); x.bezierCurveTo(40, -62, 70, -10, 0, 40); x.closePath(); fl(col, lw); });
const stamp = (s, a, b, size, k, col = RED, rot = -.14) => { if (k <= 0) return; if (window.EV) EV('stamp', s, k); const z = 1 + 1.6 * (1 - E.out(cl(k))); at(a, b, rot, z, () => { x.globalAlpha = cl(k * 2); const w = tw(s, size) + size * .9, h = size * 1.55; rr(-w / 2, -h / 2, w, h, size * .22); x.fillStyle = 'rgba(255,246,226,.94)'; x.fill(); x.lineWidth = size * .13; x.strokeStyle = col; x.stroke(); tx(s, 0, size * .04, size, col); x.globalAlpha = 1; }); };
// звуковые дуги: src → растущие кольца; clip(x0,x1) отсекает стенами
function rings(a, b, t, n, r0, v, col, lw = 10, amp = 1, a0 = 0, a1 = TAU) { for (let i = 0; i < n; i++) { const q = ((t * v + i / n) % 1 + 1) % 1; x.globalAlpha = (1 - q) * amp; x.beginPath(); x.arc(a, b, 30 + q * r0, a0, a1); x.lineWidth = lw * (1 - q * .5); x.strokeStyle = col; x.lineCap = 'round'; x.stroke(); } x.globalAlpha = 1; }
const tag = (s, a, b, size, k, bg = PAPER, fg = INK, rot = 0) => { if (k <= 0) return; if (window.EV) EV('tag', s, k); at(a, b, rot, E.back(cl(k)), () => { const w = tw(s, size) + size * 1.05, h = size * 1.6; rr(-w / 2 + size * .08, -h / 2 + size * .16, w, h, h * .32); x.fillStyle = INK; x.fill(); rr(-w / 2, -h / 2, w, h, h * .32); fl(bg, size * .12); tx(s, 0, size * .05, size, fg); }); };
