// Персонажи v2 для мультшортов «Что Если Лаб»: Тёма, Аня, профессор Пробиркин, баба Зина, Колбик.
// CH2.draw(ctx, o, t): o = {who, x, y (стопы), s, flip(±1), turn(-1..1 поворот головы/корпуса), lean, tilt, bob, squash,
//   hands:{l:[x,y], r:[x,y]} (цели кистей, локально: 0,0 — стопы, вверх отрицательно), hs:{l,r} — форма кисти
//   ('open'|'fist'|'point'|'thumb'|'wave'|'hold'), feet:{l:[x,y], r:[x,y]}, hair (раскачка волос),
//   face:{eyes:'open'|'closed'|'happy'|'wide'|'half'|'angry'|'sad', look:[x,y], brows:'neutral'|'up'|'worried'|'angry'|'sly'|'sad',
//         mouth: виземы 'rest'|'M'|'A'|'O'|'U'|'E'|'F'|'C' или 'smile'|'grin'|'frown'|'wavy'|'o'|'chew'|'tongue', open:0..1,
//         cheeks:0..1, blush:0..1, sweat:0..1, tears:0..1, bubble:0..1}, props:{l:fn(ctx,hand,ang), r:...}, behind: fn}
const CH2 = (() => {
  const INK = '#1d1340', TAU = Math.PI * 2, LW = 7;
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  let x;
  const ell = (cx, cy, a, b, r = 0) => { x.beginPath(); x.ellipse(cx, cy, Math.max(.1, a), Math.max(.1, b), r, 0, TAU); };
  const stroke = (w = LW, c = INK) => { x.lineWidth = w; x.strokeStyle = c; x.lineJoin = 'round'; x.lineCap = 'round'; x.stroke(); };
  const fill = c => { x.fillStyle = c; x.fill(); };
  const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const dk = (h, k = .24) => { const a = hx(h), b = [70, 30, 110]; return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(',')})`; };
  const lt = (h, k = .4) => `rgb(${hx(h).map(v => Math.round(v + (255 - v) * k)).join(',')})`;
  // заливка с мягкой тенью (свет сверху-слева): path() строит контур
  function solid(path, base, sh = true, off = [-12, -14], w = LW) {
    x.save(); path(); fill(sh ? dk(base) : base);
    if (sh) { x.clip(); x.translate(off[0], off[1]); path(); fill(base); }
    x.restore(); if (w) { path(); stroke(w); }
  }
  function ik(s, tg, L1, L2, bend) {
    let dx = tg[0] - s[0], dy = tg[1] - s[1], d = Math.hypot(dx, dy);
    const dm = Math.max(Math.abs(L1 - L2) + 2, Math.min(d, L1 + L2 - .5)), k = dm / (d || 1); dx *= k; dy *= k; d = dm;
    const a = Math.acos(cl((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)), th = Math.atan2(dy, dx);
    const c = [th + a, th - a].map(q => [s[0] + Math.cos(q) * L1, s[1] + Math.sin(q) * L1]);
    const sc = p => (p[0] - s[0]) * bend[0] + (p[1] - s[1]) * bend[1];
    return [sc(c[0]) >= sc(c[1]) ? c[0] : c[1], [s[0] + dx, s[1] + dy]];
  }
  function limb(pts, ws, col, shadeIt = true) {
    x.lineCap = 'round';
    for (const pass of [0, 1, 2]) for (let i = 0; i < pts.length - 1; i++) {
      const [a, b] = [pts[i], pts[i + 1]];
      if (pass === 2) { // тень вдоль нижне-правой стороны
        if (!shadeIt) continue;
        let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const L = Math.hypot(nx, ny) || 1; nx /= L; ny /= L;
        if (nx + ny < 0) { nx = -nx; ny = -ny; }
        const o = ws[i] * .27; x.beginPath(); x.moveTo(a[0] + nx * o, a[1] + ny * o); x.lineTo(b[0] + nx * o, b[1] + ny * o);
        x.lineWidth = ws[i] * .42; x.strokeStyle = dk(col, .2); x.stroke(); continue;
      }
      x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]);
      x.lineWidth = ws[i] + (pass ? 0 : LW * 2); x.strokeStyle = pass ? col : INK; x.stroke();
    }
  }
  // кисть: рисуется в системе предплечья (+x — к пальцам)
  function hand(h, e, shape, side, skin, r) {
    const a = Math.atan2(h[1] - e[1], h[0] - e[0]);
    x.save(); x.translate(h[0], h[1]); x.rotate(a); x.scale(1, side);
    const caps = [], blobs = [];
    const cap = (x0, y0, ang, len, w) => caps.push([x0, y0, x0 + Math.cos(ang) * len, y0 + Math.sin(ang) * len, w]);
    const up = (-Math.PI / 2 - a) * side; // «вверх» на экране в локальной системе
    if (shape === 'open' || shape === 'wave') {
      blobs.push([r * .55, 0, r * .72, r * .68]);
      [-.5, -.17, .17, .5].forEach((q, i) => cap(r * .9, q * r * 1.05, q * .9, r * (i === 1 || i === 2 ? .78 : .62), r * .36));
      cap(r * .45, -r * .55, -1.35, r * .55, r * .38);
    } else {
      blobs.push([r * .5, 0, r * .7, r * .66]);
      if (shape === 'point') cap(r * .85, -r * .28, 0, r * 1.05, r * .34);
      if (shape === 'thumb') cap(r * .45, 0, up, r * .95, r * .4);
      else cap(r * .3, -r * .5, -.25, r * .62, r * .36);
    }
    for (const pass of [0, 1]) {
      const col = pass ? skin : INK, add = pass ? 0 : LW * 1.7;
      for (const b of blobs) { ell(b[0], b[1], b[2] + add / 2, b[3] + add / 2); fill(col); }
      for (const c of caps) { x.beginPath(); x.moveTo(c[0], c[1]); x.lineTo(c[2], c[3]); x.lineCap = 'round'; x.lineWidth = c[4] + add; x.strokeStyle = col; x.stroke(); }
    }
    if (shape === 'fist' || shape === 'thumb' || shape === 'point' || shape === 'hold') { x.lineWidth = 3.5; x.strokeStyle = 'rgba(29,19,64,.55)'; for (const q of [-.3, .05, .38]) { x.beginPath(); x.moveTo(r * .9, q * r); x.lineTo(r * 1.12, q * r); x.stroke(); } }
    x.restore();
    return a;
  }
  function shoe(f, sd, col, dir, big = 1) {
    x.save(); x.translate(f[0], f[1]); x.scale(big, big);
    const d = cl(dir, -1, 1), cx = d * 16;
    solid(() => { x.beginPath(); x.moveTo(cx - 34 + d * 6, 0); x.quadraticCurveTo(cx - 40, -30, cx - 8, -34); x.quadraticCurveTo(cx + 26 + d * 14, -32, cx + 36 + d * 10, -6); x.quadraticCurveTo(cx + 38 + d * 8, 4, cx + 24, 4); x.lineTo(cx - 30, 4); x.closePath(); }, col, true, [-6, -8]);
    x.beginPath(); x.moveTo(cx - 32, -2); x.lineTo(cx + 34 + d * 8, -2); x.lineWidth = 7; x.strokeStyle = '#ffffff'; x.stroke();
    x.restore();
  }

  // ---------- лица ----------
  const BROWS = { neutral: [[0, 0], [0, 0]], up: [[.9, 0], [.9, 0]], worried: [[.6, -.7], [.6, -.7]], angry: [[-.2, .8], [-.2, .8]],
    sly: [[-.3, .4], [.7, -.2]], sad: [[.3, -.5], [.3, -.5]] };
  function eyes(p, f, R, fx, turn) {
    const kind = f.eyes || 'open', look = f.look || [0, 0];
    for (const sd of [-1, 1]) {
      const far = sd * turn < 0 ? 1 - Math.abs(turn) * .25 : 1;
      const ex = fx + sd * .36 * R * (1 - Math.abs(turn) * .2), ey = .02 * R, rx = .2 * R * far * (kind === 'wide' ? 1.12 : 1), ry = .25 * R * (kind === 'wide' ? 1.15 : 1);
      if (kind === 'closed' || kind === 'happy') {
        x.beginPath();
        if (kind === 'closed') { x.moveTo(ex - rx, ey + .03 * R); x.quadraticCurveTo(ex, ey + .12 * R, ex + rx, ey + .03 * R); }
        else { x.moveTo(ex - rx, ey + .08 * R); x.quadraticCurveTo(ex, ey - .14 * R, ex + rx, ey + .08 * R); }
        stroke(.07 * R);
        if (p.lashes) for (const k of [-1, 0]) { x.beginPath(); x.moveTo(ex + sd * rx * .9 + k * 0, ey + .04 * R); x.lineTo(ex + sd * (rx + .08 * R), ey - .02 * R + k * .05 * R); stroke(.035 * R); }
        continue;
      }
      ell(ex, ey, rx, ry); fill('#ffffff');
      x.save(); ell(ex, ey, rx, ry); x.clip();
      const ir = (kind === 'wide' ? .11 : .135) * R, ix = ex + look[0] * .08 * R + turn * .04 * R, iy = ey + look[1] * .09 * R + .02 * R;
      ell(ix, iy, ir * far, ir * 1.08); fill(p.iris || '#5b3a29');
      ell(ix, iy, ir * .55 * far, ir * .6); fill(INK);
      ell(ix - ir * .35, iy - ir * .4, ir * .32, ir * .32); fill('#ffffff'); ell(ix + ir * .35, iy + ir * .35, ir * .14, ir * .14); fill('#ffffff');
      // веки
      let lid = f.lid != null ? f.lid : kind === 'half' ? .45 : 0, tilt = 0;
      if (kind === 'angry') { lid = .38; tilt = -sd * .9; } if (kind === 'sad') { lid = .35; tilt = sd * .9; }
      if (lid > 0) {
        x.beginPath(); const y0 = ey - ry + 2 * ry * lid;
        x.moveTo(ex - rx - 5, ey - ry - 5); x.lineTo(ex + rx + 5, ey - ry - 5); x.lineTo(ex + rx + 5, y0 + tilt * rx * .5 * -1); x.lineTo(ex - rx - 5, y0 + tilt * rx * .5); x.closePath(); fill(p.skin);
        x.beginPath(); x.moveTo(ex - rx - 5, y0 + tilt * rx * .5); x.lineTo(ex + rx + 5, y0 - tilt * rx * .5); stroke(.06 * R);
      }
      x.restore();
      ell(ex, ey, rx, ry); stroke(.05 * R);
      if (p.lashes) { for (const k of [0, 1]) { x.beginPath(); const a0 = -Math.PI / 2 + sd * (1.0 + k * .35); x.moveTo(ex + Math.cos(a0) * rx, ey + Math.sin(a0) * ry); x.lineTo(ex + Math.cos(a0) * (rx + .1 * R), ey + Math.sin(a0) * (ry + .06 * R)); stroke(.04 * R); } }
    }
    // брови
    const b = typeof f.brows === 'object' ? f.brows : BROWS[f.brows || 'neutral'] || BROWS.neutral;
    for (const sd of [-1, 1]) {
      const [rs, ang] = b[sd < 0 ? 0 : 1], bx = fx + sd * .36 * R * (1 - Math.abs(turn) * .2), by = -.3 * R - rs * .1 * R - (f.eyes === 'wide' ? .05 * R : 0);
      const inY = by + ang * .07 * R, outY = by - ang * .05 * R;
      x.beginPath(); x.moveTo(bx - sd * .13 * R, inY); x.quadraticCurveTo(bx, by - .05 * R, bx + sd * .15 * R, outY);
      if (p.bushy) { stroke(.13 * R, INK); stroke(.09 * R, p.hair); } else stroke(.075 * R, p.brow || INK);
    }
  }
  function mouth(p, f, R, mx, my, t) {
    let m = f.mouth || 'rest'; const o = cl(f.open == null ? .6 : f.open, 0, 1.2), w0 = .2 * R;
    const cav = (w, h, teethTop = true, teethBot = false, tongue = true) => {
      x.beginPath(); x.moveTo(mx - w, my); x.quadraticCurveTo(mx, my - h * .25, mx + w, my); x.quadraticCurveTo(mx + w * .85, my + h, mx, my + h); x.quadraticCurveTo(mx - w * .85, my + h, mx - w, my); x.closePath();
      x.save(); fill('#6b1f3a'); x.clip();
      if (tongue) { ell(mx, my + h * 1.0, w * .62, h * .42); fill('#ff7d8e'); }
      if (teethTop) { x.fillStyle = '#ffffff'; x.fillRect(mx - w, my - h * .3, w * 2, h * .3 + .05 * R); }
      if (teethBot) { x.fillStyle = '#ffffff'; x.fillRect(mx - w, my + h - .05 * R, w * 2, .08 * R); }
      x.restore(); x.lineWidth = .055 * R; x.strokeStyle = INK; x.lineJoin = 'round'; x.stroke();
    };
    x.lineCap = 'round';
    if (m === 'rest') { x.beginPath(); x.moveTo(mx - w0 * .8, my); x.quadraticCurveTo(mx, my + .09 * R, mx + w0 * .8, my); stroke(.06 * R); }
    else if (m === 'smile') { x.beginPath(); x.moveTo(mx - w0 * 1.2, my - .03 * R); x.quadraticCurveTo(mx, my + .2 * R, mx + w0 * 1.2, my - .03 * R); stroke(.065 * R); }
    else if (m === 'M') { x.beginPath(); x.moveTo(mx - w0 * .7, my + .02 * R); x.quadraticCurveTo(mx, my + .04 * R, mx + w0 * .7, my + .02 * R); stroke(.07 * R); }
    else if (m === 'A') cav(w0 * 1.0, (.12 + .2 * o) * R);
    else if (m === 'E') cav(w0 * 1.25, (.07 + .1 * o) * R, true, true, false);
    else if (m === 'C') cav(w0 * .95, (.06 + .08 * o) * R, true, true, false);
    else if (m === 'O') { ell(mx, my + .06 * R, w0 * .55, (.08 + .1 * o) * R); fill('#6b1f3a'); stroke(.055 * R); }
    else if (m === 'U') { ell(mx, my + .05 * R, w0 * .38, .08 * R); fill('#6b1f3a'); stroke(.065 * R); }
    else if (m === 'F') { x.beginPath(); x.moveTo(mx - w0 * .8, my); x.quadraticCurveTo(mx, my + .07 * R, mx + w0 * .8, my); stroke(.06 * R); x.fillStyle = '#fff'; x.fillRect(mx - w0 * .45, my - .02 * R, w0 * .9, .06 * R); x.strokeRect(mx - w0 * .45, my - .02 * R, w0 * .9, .06 * R); }
    else if (m === 'grin') cav(w0 * 1.5, .24 * R, true, false, true);
    else if (m === 'frown') { x.beginPath(); x.moveTo(mx - w0, my + .08 * R); x.quadraticCurveTo(mx, my - .08 * R, mx + w0, my + .08 * R); stroke(.065 * R); }
    else if (m === 'wavy') { x.beginPath(); for (let i = 0; i <= 6; i++) { const px = mx - w0 + i * w0 / 3, py = my + (i % 2 ? -.035 : .035) * R; i ? x.lineTo(px, py) : x.moveTo(px, py); } stroke(.06 * R); }
    else if (m === 'o') { ell(mx, my + .05 * R, .07 * R, .09 * R); fill('#6b1f3a'); stroke(.055 * R); }
    else if (m === 'chew') { const q = Math.sin(t * 14) * .04 * R; x.beginPath(); x.moveTo(mx - w0 * .7 + q, my); x.quadraticCurveTo(mx + q, my + .06 * R + q * .5, mx + w0 * .7 + q, my - .01 * R); stroke(.065 * R); }
    else if (m === 'tongue') { x.beginPath(); x.moveTo(mx - w0, my); x.quadraticCurveTo(mx, my + .12 * R, mx + w0, my); stroke(.06 * R); ell(mx + .05 * R, my + .09 * R, .08 * R, .07 * R); fill('#ff7d8e'); stroke(.045 * R); }
  }
  function faceExtras(p, f, R, fx, t) {
    if (f.blush !== 0) { const k = f.blush == null ? .45 : f.blush; x.fillStyle = `rgba(255,105,130,${.45 * k + .1})`; for (const sd of [-1, 1]) { ell(fx + sd * .56 * R, .3 * R, .14 * R, .085 * R); x.fill(); } }
    if (p.freckles) { x.fillStyle = 'rgba(150,80,40,.55)'; for (const sd of [-1, 1]) for (const [dx, dy] of [[.48, .2], [.58, .24], [.53, .3]]) { ell(fx + sd * dx * R, dy * R, .022 * R, .022 * R); x.fill(); } }
    if (f.cheeks) for (const sd of [-1, 1]) { ell(fx + sd * .5 * R, .36 * R, (.1 + .22 * f.cheeks) * R, (.08 + .17 * f.cheeks) * R); fill(p.skin); stroke(.045 * R); }
    if (f.sweat) { x.save(); x.translate(fx + .78 * R, -.45 * R + Math.sin(t * 6) * 4); x.scale(f.sweat, f.sweat); x.beginPath(); x.moveTo(0, -.24 * R); x.quadraticCurveTo(.17 * R, .04 * R, 0, .13 * R); x.quadraticCurveTo(-.17 * R, .04 * R, 0, -.24 * R); fill('#8fd8ff'); stroke(.04 * R); x.restore(); }
    if (f.tears) for (const sd of [-1, 1]) { const k = (t * 1.5 + (sd > 0 ? .5 : 0)) % 1; ell(fx + sd * .4 * R, .2 * R + k * .4 * R, .05 * R, .07 * R); x.globalAlpha = f.tears * (1 - k); fill('#8fd8ff'); x.globalAlpha = 1; }
  }
  function nose(p, R, nx) {
    if (p.bigNose) { ell(nx, .17 * R, .15 * R, .13 * R); fill(dk(p.skin, .12)); stroke(.045 * R); ell(nx - .05 * R, .12 * R, .04 * R, .03 * R); fill('rgba(255,255,255,.6)'); return; }
    x.beginPath(); x.moveTo(nx - .05 * R, .2 * R); x.quadraticCurveTo(nx, .26 * R, nx + .06 * R, .19 * R); stroke(.045 * R, 'rgba(29,19,64,.7)');
  }

  // ---------- персонажи ----------
  const C = {
    tema: { R: 112, headY: -418, neckY: -300, hipY: -150, tw: 136, bw: 150, sh: [64, -276], L1: 72, L2: 68, aw: 32, legX: 34, L3: 76, L4: 75, lw: 40, hr: 24,
      skin: '#ffd2ad', hair: '#7a4527', top: '#ff7b31', top2: '#ffd23f', bottom: '#3d63d8', shoe: '#e63946', iris: '#7a4a2b', freckles: true, sleeve: 'long' },
    anya: { R: 110, headY: -412, neckY: -298, hipY: -150, tw: 122, bw: 128, sh: [60, -274], L1: 70, L2: 66, aw: 27, legX: 28, L3: 76, L4: 75, lw: 32, hr: 22,
      skin: '#f8cfae', hair: '#3a2347', top: '#ffd23f', top2: '#a26bff', bottom: '#a26bff', shoe: '#ff5fa2', iris: '#2f9e6e', lashes: true, sleeve: 'short' },
    prof: { R: 96, headY: -645, neckY: -548, hipY: -300, tw: 178, bw: 206, sh: [88, -520], L1: 118, L2: 110, aw: 38, legX: 42, L3: 152, L4: 149, lw: 46, hr: 26,
      skin: '#f2c29b', hair: '#eef1f7', top: '#f4f7fb', top2: '#6db3ff', bottom: '#7a5a46', shoe: '#3a2a22', iris: '#3b6fb6', bushy: true, bigNose: true, sleeve: 'long', egg: 1.1 },
    zina: { R: 98, headY: -600, neckY: -508, hipY: -288, tw: 190, bw: 236, sh: [94, -482], L1: 108, L2: 102, aw: 40, legX: 40, L3: 140, L4: 149, lw: 40, hr: 25,
      skin: '#f6c7a7', hair: '#c9ccd6', top: '#d6456a', top2: '#ffe08a', bottom: '#2f4a8a', shoe: '#8e5bb5', iris: '#5b4636', sleeve: 'long', brow: '#8d8f99' },
    kolbik: { R: 100, skin: '#ffffff', iris: '#2b6cb0', liquid: '#34d1c4' },
  };

  function headShape(p) { const R = p.R, e = p.egg || 1; return () => { x.beginPath(); x.ellipse(0, -(e - 1) * R * .6, R, R * .97 * e, 0, 0, TAU); }; }

  function hairBack(p, who, R, t, o) {
    if (p.hairB) p.hairB(x, p, R, t, o);
    if (who === 'anya') { // два хвостика
      for (const sd of [-1, 1]) {
        const sw = (o.hair || 0) * sd + Math.sin(t * 3.1 + sd) * .06;
        x.save(); x.translate(sd * .92 * R, -.42 * R); x.rotate(sd * .5 + sw);
        solid(() => { x.beginPath(); x.moveTo(0, -.12 * R); x.bezierCurveTo(sd * .5 * R, -.25 * R, sd * .72 * R, .55 * R, sd * .25 * R, .95 * R); x.bezierCurveTo(sd * .1 * R, .55 * R, -sd * .05 * R, .2 * R, 0, -.12 * R); }, p.hair, true, [-sd * 6, -6]);
        ell(0, -.02 * R, .13 * R, .1 * R); fill('#ff5fa2'); stroke(5);
        x.restore();
      }
    }
    if (who === 'zina') { // платок сзади и узел
      const back = () => { x.beginPath(); x.ellipse(0, -.08 * R, 1.17 * R, 1.13 * R, 0, Math.PI * .92, Math.PI * 2.08);
        x.quadraticCurveTo(1.2 * R, .55 * R, .55 * R, 1.02 * R); x.quadraticCurveTo(0, 1.18 * R, -.55 * R, 1.02 * R); x.quadraticCurveTo(-1.2 * R, .55 * R, -1.16 * R, .2 * R); x.closePath(); };
      solid(back, '#ff8a5b', true);
      x.save(); back(); x.clip(); x.fillStyle = 'rgba(255,255,255,.85)';
      for (let i = 0; i < 40; i++) { ell(-1.2 * R + (i % 8) * .32 * R + (Math.floor(i / 8) % 2) * .16 * R, -1.1 * R + Math.floor(i / 8) * .5 * R, .055 * R, .055 * R); x.fill(); } x.restore();
    }
  }
  function ears(p, R, turn) {
    for (const sd of [-1, 1]) {
      if (sd * turn < -.45) continue;
      const ex = sd * .97 * R * (1 - Math.abs(turn) * .12) + turn * .08 * R;
      solid(() => ell(ex, .1 * R, .19 * R, .24 * R), p.skin, true, [-4, -4], .055 * R);
      ell(ex + sd * .02 * R, .1 * R, .08 * R, .12 * R); fill(dk(p.skin, .18));
    }
  }
  function hairFront(p, who, R, t, o, fx) {
    const hs = fx * .45;
    if (p.hairF) return p.hairF(x, p, R, t, o, fx, hs);
    if (who === 'tema') {
      solid(() => {
        x.beginPath(); x.moveTo(-1.02 * R + hs, .05 * R);
        x.bezierCurveTo(-1.14 * R + hs, -1.4 * R, 1.14 * R + hs, -1.4 * R, 1.02 * R + hs, .05 * R);
        const pts = [[.92, -.32], [.78, -.5], [.6, -.36], [.4, -.6], [.18, -.4], [-.02, -.62], [-.25, -.42], [-.45, -.6], [-.66, -.38], [-.82, -.52], [-.95, -.25]];
        for (const [px, py] of pts) x.lineTo(px * R + hs * (1 + py), py * R);
        x.closePath();
      }, p.hair, true, [-8, -12]);
      // хохолок
      const sw = Math.sin(t * 4) * .08 + (o.hair || 0);
      x.save(); x.translate(.1 * R + hs, -.95 * R); x.rotate(sw);
      solid(() => { x.beginPath(); x.moveTo(-.12 * R, .02 * R); x.quadraticCurveTo(-.05 * R, -.42 * R, .32 * R, -.36 * R); x.quadraticCurveTo(.08 * R, -.25 * R, .14 * R, .04 * R); x.closePath(); }, p.hair, false);
      x.restore();
      x.strokeStyle = 'rgba(255,255,255,.28)'; x.lineWidth = .05 * R; x.beginPath(); x.arc(-.25 * R + hs, -.35 * R, .55 * R, -2.4, -1.7); x.stroke();
    } else if (who === 'anya') {
      solid(() => {
        x.beginPath(); x.moveTo(-1.03 * R + hs, .18 * R);
        x.bezierCurveTo(-1.16 * R + hs, -1.42 * R, 1.16 * R + hs, -1.42 * R, 1.03 * R + hs, .18 * R);
        x.quadraticCurveTo(.92 * R + hs, -.25 * R, .55 * R + hs, -.42 * R);
        x.quadraticCurveTo(.1 * R + hs, -.62 * R, -.45 * R + hs, -.3 * R);
        x.quadraticCurveTo(-.2 * R + hs, -.52 * R, -.7 * R + hs, -.4 * R);
        x.quadraticCurveTo(-.98 * R + hs, -.25 * R, -1.03 * R + hs, .18 * R); x.closePath();
      }, p.hair, true, [-8, -12]);
      x.strokeStyle = 'rgba(255,255,255,.25)'; x.lineWidth = .05 * R; x.beginPath(); x.arc(-.2 * R + hs, -.3 * R, .6 * R, -2.5, -1.75); x.stroke();
      // заколка-звёздочка
      x.save(); x.translate(.62 * R + hs, -.55 * R); x.rotate(.3); x.beginPath();
      for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? .07 * R : .16 * R; x.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
      x.closePath(); fill('#ffd23f'); stroke(5); x.restore();
    } else if (who === 'prof') {
      ell(-.32 * R + hs, -.62 * R, .28 * R, .13 * R, -.5); fill('rgba(255,255,255,.55)');
      for (const sd of [-1, 1]) {
        const bob = Math.sin(t * 3 + sd) * .03 * R;
        for (const [dx, dy, r] of [[.98, -.15, .26], [1.08, -.48, .24], [.86, -.72, .2], [1.12, .12, .2]])
          solid(() => ell(sd * dx * R + hs * .6, dy * R + bob, r * R, r * R), p.hair, true, [-5, -6], .05 * R);
      }
      // усы
      solid(() => { x.beginPath(); x.moveTo(fx, .3 * R); x.bezierCurveTo(fx + .2 * R, .2 * R, fx + .48 * R, .26 * R, fx + .5 * R, .42 * R); x.bezierCurveTo(fx + .35 * R, .38 * R, fx + .15 * R, .44 * R, fx, .38 * R);
        x.bezierCurveTo(fx - .15 * R, .44 * R, fx - .35 * R, .38 * R, fx - .5 * R, .42 * R); x.bezierCurveTo(fx - .48 * R, .26 * R, fx - .2 * R, .2 * R, fx, .3 * R); x.closePath(); }, p.hair, true, [-4, -5], .05 * R);
    } else if (who === 'zina') {
      // седая чёлка и передний край платка
      solid(() => { x.beginPath(); x.moveTo(-.78 * R + hs, -.35 * R); x.quadraticCurveTo(-.3 * R + hs, -.62 * R, .05 * R + hs, -.48 * R); x.quadraticCurveTo(.4 * R + hs, -.65 * R, .8 * R + hs, -.35 * R); x.lineTo(.8 * R + hs, -.7 * R); x.lineTo(-.78 * R + hs, -.7 * R); x.closePath(); }, p.hair, false, 0, .05 * R);
      const rim = () => { x.beginPath(); x.ellipse(hs * .3, -.08 * R, 1.17 * R, 1.13 * R, 0, Math.PI * 1.02, Math.PI * 1.98); x.ellipse(hs * .5, -.02 * R, .9 * R, .82 * R, 0, Math.PI * 1.96, Math.PI * 1.04, true); x.closePath(); };
      solid(rim, '#ff8a5b', true, [-6, -10]);
      x.save(); rim(); x.clip(); x.fillStyle = 'rgba(255,255,255,.85)';
      for (let i = 0; i < 9; i++) { ell(-R + i * .25 * R + hs * .3, -.75 * R + (i % 2) * .22 * R, .06 * R, .06 * R); x.fill(); } x.restore();
      // узел под подбородком
      for (const sd of [-1, 1]) { x.save(); x.translate(sd * .12 * R, 1.0 * R); x.rotate(sd * .5); solid(() => ell(sd * .12 * R, .12 * R, .1 * R, .2 * R), '#ff8a5b', true, [-3, -3], .05 * R); x.restore(); }
      solid(() => ell(0, .98 * R, .13 * R, .1 * R), '#ff8a5b', true, [-3, -3], .05 * R);
    }
  }
  function glasses(R, fx, turn, small) {
    for (const sd of [-1, 1]) { ell(fx + sd * .36 * R * (1 - Math.abs(turn) * .2), .03 * R, (small ? .25 : .28) * R, (small ? .22 : .27) * R); x.fillStyle = 'rgba(200,235,255,.18)'; x.fill(); stroke(.055 * R); }
    x.beginPath(); x.moveTo(fx - .1 * R, .0 * R); x.quadraticCurveTo(fx, -.05 * R, fx + .1 * R, .0 * R); stroke(.05 * R);
  }


  function beanie(p, R, col, dy, fx) {
    x.save(); x.translate(fx * .3, dy || 0);
    const dome = () => { x.beginPath(); x.moveTo(-1.06 * R, -.32 * R); x.bezierCurveTo(-1.12 * R, -1.42 * R, 1.12 * R, -1.42 * R, 1.06 * R, -.32 * R); x.closePath(); };
    solid(dome, col, true, [-8, -10]);
    x.save(); dome(); x.clip(); x.strokeStyle = dk(col, .2); x.lineWidth = .07 * R; for (let i = -4; i <= 4; i++) { x.beginPath(); x.moveTo(i * .24 * R, -.3 * R); x.lineTo(i * .2 * R, -1.3 * R); x.stroke(); } x.restore();
    solid(() => { x.beginPath(); x.roundRect(-1.12 * R, -.52 * R, 2.24 * R, .3 * R, .14 * R); }, '#ffffff', true, [-4, -5]);
    solid(() => ell(0, -1.2 * R, .2 * R, .2 * R), lt(col, .35), true, [-4, -4]);
    x.restore();
  }
  function scarf(p, col, turn, t) {
    const tY = p.neckY, w = p.tw * .62, zx = turn * p.tw * .15;
    solid(() => { x.beginPath(); x.ellipse(zx, tY + 6, w, 30, 0, 0, TAU); }, col, true, [-5, -6]);
    const sw = Math.sin(t * 3) * 6;
    solid(() => { x.beginPath(); x.moveTo(zx + w * .35, tY + 18); x.lineTo(zx + w * .75, tY + 18); x.lineTo(zx + w * .7 + sw, tY + 120); x.lineTo(zx + w * .38 + sw, tY + 118); x.closePath(); }, col, true, [-4, -5]);
    x.save(); x.beginPath(); x.moveTo(zx + w * .35, tY + 18); x.lineTo(zx + w * .75, tY + 18); x.lineTo(zx + w * .7 + sw, tY + 120); x.lineTo(zx + w * .38 + sw, tY + 118); x.closePath(); x.clip();
    x.fillStyle = '#ffffff'; for (const yy of [50, 80]) x.fillRect(zx + w * .3, tY + yy, w * .6, 10); x.restore();
  }
  function torso(p, who, turn, t) {
    const tY = p.neckY, bY = p.hipY + 18, tw = p.tw / 2, bw = p.bw / 2, zx = turn * tw * .3;
    const path = () => { x.beginPath(); x.moveTo(-tw + 10, tY); x.quadraticCurveTo(0, tY - 14, tw - 10, tY); x.quadraticCurveTo(tw + 12, tY + 4, tw + 6, tY + 42);
      x.lineTo(bw, bY - 24); x.quadraticCurveTo(bw + 2, bY, bw - 24, bY); x.lineTo(-bw + 24, bY); x.quadraticCurveTo(-bw - 2, bY, -bw, bY - 24); x.lineTo(-tw - 6, tY + 42); x.quadraticCurveTo(-tw - 12, tY + 4, -tw + 10, tY); x.closePath(); };
    if (p.torsoF) p.torsoF(x, p, path, { tY, bY, tw, bw, zx, turn, t });
    else if (who === 'tema') {
      solid(path, p.top);
      x.save(); path(); x.clip();
      x.fillStyle = dk(p.top, .3); x.fillRect(-bw - 10, bY - 26, bw * 2 + 20, 30); // резинка худи
      x.beginPath(); x.roundRect(-58 + zx, bY - 92, 116, 58, 18); fill(dk(p.top, .14)); stroke(5); // карман
      x.restore();
      ell(zx * .5, tY + 4, tw * .72, 30); fill(dk(p.top, .32)); stroke(6); // капюшон-воротник
      for (const sd of [-1, 1]) { x.beginPath(); x.moveTo(zx + sd * 16, tY + 22); x.lineTo(zx + sd * 20 + Math.sin(t * 3 + sd) * 3, tY + 82); stroke(6, '#ffffff'); ell(zx + sd * 20 + Math.sin(t * 3 + sd) * 3, tY + 88, 7, 9); fill(p.top2); stroke(4); }
    } else if (who === 'anya') {
      solid(path, p.top);
      // сарафан: нагрудник + юбка
      const skirt = () => { x.beginPath(); x.moveTo(-bw + 6, p.hipY - 40); x.lineTo(bw - 6, p.hipY - 40); x.quadraticCurveTo(bw + 30, p.hipY + 30, bw + 38, p.hipY + 62); x.quadraticCurveTo(0, p.hipY + 80, -bw - 38, p.hipY + 62); x.quadraticCurveTo(-bw - 30, p.hipY + 30, -bw + 6, p.hipY - 40); x.closePath(); };
      solid(() => { x.beginPath(); x.roundRect(-44 + zx, tY + 40, 88, 80, 14); }, p.top2, true, [-6, -6], 6);
      for (const sd of [-1, 1]) { x.beginPath(); x.moveTo(zx + sd * 36, tY + 44); x.lineTo(zx + sd * 50, tY + 2); stroke(18, INK); stroke(10, p.top2); ell(zx + sd * 36, tY + 50, 7, 7); fill('#ffd23f'); stroke(3); }
      solid(skirt, p.top2, true, [-8, -10]);
      x.save(); skirt(); x.clip(); x.strokeStyle = dk(p.top2, .25); x.lineWidth = 5; for (const k of [-.5, 0, .5]) { x.beginPath(); x.moveTo(k * bw * .7 + zx * .5, p.hipY - 20); x.lineTo(k * bw * 1.15, p.hipY + 70); x.stroke(); } x.restore();
      // сердечко на нагруднике
      x.save(); x.translate(zx, tY + 80); x.beginPath(); x.moveTo(0, 14); x.bezierCurveTo(-26, -4, -12, -22, 0, -8); x.bezierCurveTo(12, -22, 26, -4, 0, 14); fill('#ff5fa2'); stroke(4); x.restore();
    } else if (who === 'prof') {
      solid(path, p.top2); // рубашка
      // галстук-бабочка
      x.save(); x.translate(zx, tY + 18); for (const sd of [-1, 1]) { x.beginPath(); x.moveTo(0, 0); x.lineTo(sd * 30, -14); x.lineTo(sd * 30, 14); x.closePath(); fill(p.bow || '#e63946'); stroke(5); } ell(0, 0, 9, 9); fill(p.bowc || '#c92a37'); stroke(4); x.restore();
      // халат: две полы
      for (const sd of [-1, 1]) {
        const pan = () => { x.beginPath(); x.moveTo(sd * 30 + zx, tY - 2); x.quadraticCurveTo(sd * (tw + 14), tY - 4, sd * (tw + 12), tY + 46); x.lineTo(sd * (bw + 16), p.hipY + 150); x.lineTo(sd * 18 + zx, p.hipY + 150); x.lineTo(sd * 26 + zx, tY + 120); x.closePath(); };
        solid(pan, p.top, true, [-sd * 8 - 4, -10]);
      }
      // карман с ручками
      x.beginPath(); x.roundRect(-tw * .72 + zx, tY + 120, 54, 46, 8); fill('#e9eef6'); stroke(5);
      for (const [dx, col] of [[10, '#e63946'], [22, '#3d63d8']]) { x.beginPath(); x.moveTo(-tw * .72 + zx + dx, tY + 122); x.lineTo(-tw * .72 + zx + dx, tY + 96); stroke(9, INK); stroke(5, col); }
    } else if (who === 'zina') {
      // юбка в горошек
      const skirt = () => { x.beginPath(); x.moveTo(-bw + 10, p.hipY - 30); x.lineTo(bw - 10, p.hipY - 30); x.quadraticCurveTo(bw + 18, p.hipY + 60, bw + 16, p.hipY + 140); x.quadraticCurveTo(0, p.hipY + 156, -bw - 16, p.hipY + 140); x.quadraticCurveTo(-bw - 18, p.hipY + 60, -bw + 10, p.hipY - 30); x.closePath(); };
      solid(skirt, p.bottom, true, [-8, -10]);
      x.save(); skirt(); x.clip(); x.fillStyle = 'rgba(255,255,255,.8)'; for (let i = 0; i < 24; i++) { ell(-bw + (i % 6) * bw * .42 + (Math.floor(i / 6) % 2) * 20, p.hipY - 10 + Math.floor(i / 6) * 40, 7, 7); x.fill(); } x.restore();
      solid(path, p.top);
      // фартук
      solid(() => { x.beginPath(); x.roundRect(-bw * .5 + zx, p.hipY - 50, bw, 170, [10, 10, 30, 30]); }, '#fff4dc', true, [-6, -8], 6);
      x.beginPath(); x.roundRect(-bw * .28 + zx, p.hipY + 30, bw * .56, 44, 10); stroke(5); x.fillStyle = '#ffd6e0'; x.fill(); stroke(5);
      // воротничок и пуговицы
      for (const sd of [-1, 1]) { x.beginPath(); x.moveTo(zx, tY + 6); x.quadraticCurveTo(zx + sd * 50, tY - 2, zx + sd * 56, tY + 30); x.quadraticCurveTo(zx + sd * 30, tY + 40, zx, tY + 6); fill('#ffffff'); stroke(5); }
      for (let i = 0; i < 3; i++) { ell(zx, tY + 60 + i * 34, 8, 8); fill(p.top2); stroke(4); }
    }
  }

  function legs(p, who, o, turn, t) {
    const fe = o.feet || {};
    for (const [k, sd] of [['l', -1], ['r', 1]]) {
      const hip = [sd * p.legX, p.hipY], tg = fe[k] || [sd * p.legX * 1.05, 0];
      const [kn, ft] = ik(hip, tg, p.L3, p.L4, [turn * 2 + sd * .5 + (o.flip || 1) * .01, -.05]);
      if (who === 'anya') { limb([hip, kn, ft], [p.lw, p.lw * .92], p.skin); limb([[kn[0] + (ft[0] - kn[0]) * .45, kn[1] + (ft[1] - kn[1]) * .45], ft], [p.lw * .98], '#ffffff', false); }
      else if (who === 'zina') { limb([hip, kn, ft], [p.lw, p.lw * .9], '#e9b48f'); }
      else limb([hip, kn, p.hairF ? [ft[0], ft[1] - 24] : ft], [p.lw, p.lw * .9], p.bottom);
      if (who === 'tema') { limb([[ft[0], ft[1] - 14], ft], [p.lw * .95], dk(p.bottom, .25), false); }
      shoe(ft, sd, p.shoe, turn * 1.2 + sd * .35, p.shoeK || (who === 'prof' || who === 'zina' ? 1.25 : 1));
      if (who === 'zina') { ell(ft[0] + (turn * 1.2 + sd * .35) * 20 + 14, ft[1] - 34, 13, 11); fill('#ffd6e0'); stroke(4); }
    }
  }

  function arms(p, who, o, turn, t, which) {
    const hs = o.hands || {}, shp = o.hs || {}, out = {};
    for (const [k, sd] of [['l', -1], ['r', 1]]) {
      if (which && which !== k) continue;
      const s = [sd * p.sh[0] + turn * 8, p.sh[1]], tg = hs[k] || [sd * (p.sh[0] + 22) + turn * 10, p.sh[1] + p.L1 + p.L2 - 8];
      const [e, h] = ik(s, tg, p.L1, p.L2, [sd, .6]);
      if (p.sleeve === 'short') { limb([s, e, h], [p.aw, p.aw * .9], p.skin); limb([s, [s[0] + (e[0] - s[0]) * .7, s[1] + (e[1] - s[1]) * .7]], [p.aw + 8], p.top); }
      else {
        const col = who === 'prof' ? p.top : p.top;
        limb([s, e, h], [p.aw, p.aw * .92], col);
        const cuff = [h[0] - (h[0] - e[0]) * .2, h[1] - (h[1] - e[1]) * .2];
        limb([cuff, [h[0] - (h[0] - e[0]) * .05, h[1] - (h[1] - e[1]) * .05]], [p.aw * 1.02], p.cuff || (who === 'tema' ? p.top2 : dk(col, .15)), false);
      }
      const a = hand(h, e, shp[k] || 'open', sd, p.skin, p.hr);
      if (o.props && o.props[k]) o.props[k](x, h, a);
      out[k] = h;
    }
    return out;
  }

  function head(p, who, o, t) {
    const R = p.R, f = o.face || {}, turn = o.turn || 0, fx = turn * R * .3;
    x.save(); x.translate(0, p.headY); x.rotate(o.tilt || 0);
    hairBack(p, who, R, t, o);
    if (who !== 'zina') ears(p, R, turn);
    solid(headShape(p), p.skin, true, [-14, -16], .07 * R);
    faceExtras(p, f, R, fx, t);
    eyes(p, f, R, fx, turn);
    nose(p, R, fx * 1.35);
    mouth(p, f, R, fx * 1.15, (who === 'prof' ? .5 : .5) * R, t);
    if (f.bubble) { const r = f.bubble * R; ell(fx * 1.15, .5 * R + .55 * r, r, r * .95); fill('rgba(255,111,181,.93)'); stroke(.05 * R); ell(fx * 1.15 - r * .35, .5 * R + .2 * r, r * .2, r * .12, -.6); fill('rgba(255,255,255,.7)'); }
    hairFront(p, who, R, t, o, fx);
    if (o.beanie) beanie(p, R, o.beanie, o.beanieY, fx);
    if (who === 'prof') glasses(R, fx, turn, false);
    if (who === 'zina') glasses(R, fx, turn, true);
    if (p.extraF) p.extraF(x, p, R, t, o, fx, turn);
    x.restore();
  }

  function flask(p, o, t) { // Колбик
    const f = o.face || {}, turn = o.turn || 0, R = 100, fx = turn * 30, lean = (o.lean || 0) + (o.slosh || 0);
    const by = -175, br = 118;
    // ножки
    const fe = o.feet || {};
    for (const [k, sd] of [['l', -1], ['r', 1]]) { const hp = [sd * 40, by + br - 20], tg = fe[k] || [sd * 46, 0]; const [kn, ft] = ik(hp, tg, 32, 32, [sd, 0]); limb([hp, kn, ft], [12, 12], INK, false); shoe(ft, sd, '#3d63d8', turn + sd * .35, .9); }
    const bulb = () => { x.beginPath(); x.moveTo(-34, by - br + 14); x.lineTo(-34, by - br - 60); x.lineTo(34, by - br - 60); x.lineTo(34, by - br + 14); x.arc(0, by, br, -Math.PI / 2 + .29, Math.PI * 1.5 - .29); x.closePath(); };
    x.save(); bulb(); x.fillStyle = 'rgba(214,242,255,.95)'; x.fill(); x.clip();
    const lv = by - 10, wob = Math.sin(t * 5) * 6;
    x.save(); x.translate(0, lv); x.rotate(-lean * .8); x.beginPath(); x.moveTo(-200, wob); for (let i = -200; i <= 200; i += 20) x.lineTo(i, Math.sin(i * .04 + t * 4) * 5 + wob * i / 200); x.lineTo(200, 300); x.lineTo(-200, 300); x.closePath(); fill(p.liquid); x.restore();
    x.fillStyle = dk(p.liquid, .25); ell(40, by + 60, 90, 50); x.fill();
    for (let i = 0; i < 7; i++) { const ph = (t * .5 + i / 7) % 1; ell(-60 + (i * 37) % 120, by + 100 - ph * 100, 6 + (i % 3) * 3, 6 + (i % 3) * 3); x.fillStyle = 'rgba(255,255,255,.6)'; x.fill(); }
    x.restore();
    bulb(); stroke(8);
    x.beginPath(); x.arc(0, by, br - 22, -2.6, -1.9); stroke(10, 'rgba(255,255,255,.85)');
    // горлышко-ободок и пробка
    x.beginPath(); x.roundRect(-44, by - br - 74, 88, 22, 10); fill('#e8f6ff'); stroke(7);
    solid(() => { x.beginPath(); x.roundRect(-30, by - br - 118, 60, 48, 10); }, '#c98b55', true, [-5, -6]);
    // ручки
    const hs = o.hands || {}, shp = o.hs || {};
    for (const [k, sd] of [['l', -1], ['r', 1]]) {
      const s = [sd * (br - 8), by + 10], tg = hs[k] || [sd * (br + 40), by + 90];
      const [e, h] = ik(s, tg, 55, 55, [sd, .6]); limb([s, e, h], [12, 12], INK, false);
      const a = hand(h, e, shp[k] || 'open', sd, '#ffffff', 22); if (o.props && o.props[k]) o.props[k](x, h, a);
    }
    // лицо
    x.save(); x.translate(0, by - 30);
    eyes({ ...p, skin: 'rgba(214,242,255,1)' }, f, R * .95, fx, turn);
    mouth(p, f, R * .95, fx * 1.15, .55 * R, t);
    if (f.blush !== 0) { x.fillStyle = 'rgba(255,105,130,.45)'; for (const sd of [-1, 1]) { ell(fx + sd * .6 * R, .32 * R, .13 * R, .08 * R); x.fill(); } }
    x.restore();
  }

  function draw(ctx, o, t) {
    x = ctx; const who = o.who, p = C[who], turn = o.turn || 0;
    x.save(); x.translate(o.x, o.y + (o.bob || 0));
    if (!o.noShadow) { ell(0, 4, who === 'zina' ? 150 : who === 'prof' ? 130 : 110, 20); x.fillStyle = 'rgba(29,19,64,.18)'; x.fill(); }
    x.scale(o.s * (o.flip || 1) * (1 + (o.squash || 0) * .6), o.s * (1 - (o.squash || 0))); x.rotate(o.lean || 0);
    if (o.behind) o.behind(x);
    if (who === 'kolbik') { flask(p, o, t); x.restore(); return; }
    legs(p, who, o, turn, t);
    if (who === 'prof' || who === 'zina') { /* юбка/халат рисуются в torso поверх ног */ }
    const front = o.armsFront || {};
    if (!front.l) arms(p, who, o, turn, t, 'l');
    if (!front.r) arms(p, who, o, turn, t, 'r');
    torso(p, who, turn, t);
    if (o.scarf) scarf(p, o.scarf, turn, t);
    head(p, who, o, t);
    if (front.l) arms(p, who, o, turn, t, 'l');
    if (front.r) arms(p, who, o, turn, t, 'r');
    x.restore();
  }


  function mouthPos(o) {
    const p = C[o.who], sq = o.squash || 0, turn = o.turn || 0;
    let m = new DOMMatrix().translate(o.x, o.y + (o.bob || 0)).scale(o.s * (o.flip || 1) * (1 + sq * .6), o.s * (1 - sq)).rotate((o.lean || 0) * 180 / Math.PI);
    if (o.who === 'kolbik') m = m.translate(0, -205); else m = m.translate(0, p.headY).rotate((o.tilt || 0) * 180 / Math.PI);
    const R = o.who === 'kolbik' ? 95 : p.R, q = m.transformPoint({ x: turn * R * .3 * 1.15, y: (o.who === 'kolbik' ? .55 : .52) * R + (o.who === 'kolbik' ? 0 : 0) });
    return [q.x, q.y];
  }
  // ---------- липсинк: слова [{w,s,e}] + огибающая (30 к/с) → {mouth, open} ----------
  const VIS = { 'а': 'A', 'я': 'A', 'о': 'O', 'ё': 'O', 'у': 'U', 'ю': 'U', 'и': 'E', 'ы': 'E', 'е': 'E', 'э': 'E', 'м': 'M', 'б': 'M', 'п': 'M', 'в': 'F', 'ф': 'F' };
  function lips(words, env, tt) {
    const e = env && env.length ? env[Math.max(0, Math.min(env.length - 1, Math.floor(tt * 30)))] || 0 : .6;
    const w = words.find(w => tt >= w.s - .03 && tt < w.e + .03);
    if (!w || e < .06) return null;
    const L = [...w.w.toLowerCase().replace(/[^а-яё]/g, '')]; if (!L.length) return null;
    const wt = L.map(c => 'аяоёуюиыеэ'.includes(c) ? 2 : 1), tot = wt.reduce((a, b) => a + b, 0);
    let acc = 0; const pos = cl((tt - w.s) / Math.max(.05, w.e - w.s), 0, .999) * tot;
    for (let i = 0; i < L.length; i++) { acc += wt[i]; if (pos < acc) return { mouth: VIS[L[i]] || 'C', open: cl(e * 1.1, .15, 1.1) }; }
    return { mouth: 'C', open: e };
  }
  const blink = (t, seed = 0) => ((t + seed * 1.37) % 3.4) < .12;
  function walk(ph, stride = 34, lift = 22, legX = 34) { // цели стоп для шага
    const f = sd => { const q = ph + (sd > 0 ? Math.PI : 0); return [sd * legX * 1.05 + Math.sin(q) * stride, -Math.max(0, Math.cos(q)) * lift]; };
    return { feet: { l: f(-1), r: f(1) }, bob: -Math.abs(Math.sin(ph)) * 8 };
  }
  // C[имя] = {..., hairB, hairF, torsoF, extraF} — новый герой своими функциями рисования (см. double2d/duo.js); G — кисти рига
  const G = { ell, stroke, fill, dk, lt, solid, limb, glasses, cl };
  return { draw, lips, blink, walk, mouthPos, C, INK, G };
})();
