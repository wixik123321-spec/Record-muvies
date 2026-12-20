// Персонажи-люди для мультяшных шортов «Что Если Лаб»: риг с позами (руки через IK), мимикой и движением рта.
// person(ctx, o): o = {type:'boy'|'girl'|'doctor', x, y (стопы), s, tilt, lean, bob, squash,
//   hands: {l:[x,y], r:[x,y]} — цели кистей в локальных координатах (0,0 — стопы, вверх отрицательно),
//   handShape: {l:'open'|'fist'|'thumb', r:...},
//   face: {eyes:'open'|'wide'|'closed'|'happy', look:[x,y], brows:'neutral'|'up'|'worried'|'angry'|'sly',
//          mouth:'smile'|'grin'|'o'|'open'|'frown'|'wavy'|'flat'|'smirk'|'chew', talk:0..1, cheeks:0..1, blush, sweat:0..1, bubble:0..1},
//   legs: 'stand'|'walk', phase}
const CH = (() => {
  const INK = '#160f3d', SKIN = '#ffd2ad', SKIN_D = 'rgba(190,90,60,.22)';
  const P = {
    boy: { R: 105, headY: -385, neck: -285, hip: -112, tw: 150, sh: [72, -262], L1: 78, L2: 74, aw: 30, legW: 44, legX: 30,
      shirt: '#ff7a3d', shirt2: '#ffd23f', pants: '#3b5bdb', hair: '#5b3a29', shoe: '#2b2d42' },
    girl: { R: 105, headY: -385, neck: -285, hip: -112, tw: 140, sh: [68, -262], L1: 76, L2: 72, aw: 28, legW: 36, legX: 28,
      shirt: '#8f5bff', shirt2: '#ff5fa2', pants: '#8f5bff', hair: '#2e2236', shoe: '#ff5fa2' },
    doctor: { R: 90, headY: -585, neck: -500, hip: -235, tw: 175, sh: [86, -475], L1: 112, L2: 104, aw: 34, legW: 50, legX: 36,
      shirt: '#f4f7fb', shirt2: '#7cc6ff', pants: '#41465a', hair: '#9aa0ad', shoe: '#2b2d42' },
  };
  let x;
  const ell = (cx, cy, a, b, r = 0) => { x.beginPath(); x.ellipse(cx, cy, Math.max(.1, a), Math.max(.1, b), r, 0, Math.PI * 2); };
  function fillInk(col, w) { x.fillStyle = col; x.fill(); x.lineWidth = w; x.strokeStyle = INK; x.stroke(); }
  function limb(pts, w, col) { // толстая «трубка» с контуром
    x.lineCap = 'round'; x.lineJoin = 'round';
    for (const [lw, c] of [[w + 12, INK], [w, col]]) { x.beginPath(); pts.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.lineWidth = lw; x.strokeStyle = c; x.stroke(); }
  }
  function ik(s, t, L1, L2, side) {
    let dx = t[0] - s[0], dy = t[1] - s[1], d = Math.hypot(dx, dy);
    const dm = Math.min(d, L1 + L2 - 1), k = dm / (d || 1); dx *= k; dy *= k; d = dm;
    const a = Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d || 1)))), th = Math.atan2(dy, dx);
    const c = [th + a, th - a].map(q => [s[0] + Math.cos(q) * L1, s[1] + Math.sin(q) * L1]);
    const e = c.sort((p, q) => (side * q[0] + .4 * q[1]) - (side * p[0] + .4 * p[1]))[0];
    return [e, [s[0] + dx, s[1] + dy]];
  }
  function hand(p, shape, side, col = SKIN) {
    ell(p[0], p[1], 21, 21); fillInk(col, 7);
    if (shape === 'thumb') { ell(p[0] + side * 4, p[1] - 26, 9, 15); fillInk(col, 6); }
    if (shape === 'open') { for (const a of [-.5, 0, .5]) { ell(p[0] + Math.sin(a) * 22 * side, p[1] - Math.cos(a) * 22, 6, 9, a * side); fillInk(col, 4); } ell(p[0], p[1], 18, 18); x.fillStyle = col; x.fill(); }
  }

  function face(R, f, t, type) {
    const look = f.look || [0, 0], wide = f.eyes === 'wide' ? 1.22 : 1;
    // глаза
    for (const sd of [-1, 1]) {
      const ex = sd * .36 * R, ey = .04 * R;
      if (f.eyes === 'closed') { x.beginPath(); x.arc(ex, ey + .04 * R, .16 * R, Math.PI * 1.1, Math.PI * 1.9, false); x.lineWidth = .07 * R; x.strokeStyle = INK; x.lineCap = 'round'; x.stroke(); continue; }
      if (f.eyes === 'happy') { x.beginPath(); x.arc(ex, ey + .1 * R, .15 * R, Math.PI * 1.15, Math.PI * 1.85); x.lineWidth = .08 * R; x.strokeStyle = INK; x.lineCap = 'round'; x.stroke(); continue; }
      ell(ex, ey, .19 * R * wide, .24 * R * wide); fillInk('#fff', .055 * R);
      x.save(); ell(ex, ey, .19 * R * wide, .24 * R * wide); x.clip();
      const px = ex + look[0] * .07 * R, py = ey + look[1] * .08 * R, pr = (f.eyes === 'wide' ? .1 : .12) * R;
      ell(px, py, pr, pr * 1.1); x.fillStyle = INK; x.fill();
      ell(px - pr * .35, py - pr * .45, pr * .38, pr * .38); x.fillStyle = '#fff'; x.fill();
      x.restore();
    }
    // брови
    const by = -.27 * R - (f.brows === 'up' ? .1 * R : 0) - (f.eyes === 'wide' ? .05 * R : 0);
    x.lineWidth = .075 * R; x.strokeStyle = type === 'doctor' ? '#6b6f7c' : INK; x.lineCap = 'round';
    for (const sd of [-1, 1]) {
      let i = 0, o = 0; // смещение внутреннего/внешнего конца (вверх отрицательно)
      if (f.brows === 'worried') { i = -.09 * R; o = .03 * R; }
      if (f.brows === 'angry') { i = .08 * R; o = -.04 * R; }
      if (f.brows === 'sly') { i = sd < 0 ? .05 * R : -.06 * R; o = sd < 0 ? -.03 * R : .04 * R; }
      x.beginPath(); x.moveTo(sd * .2 * R, by + i); x.quadraticCurveTo(sd * .36 * R, by - .05 * R + (i + o) / 2, sd * .52 * R, by + o); x.stroke();
    }
    // нос, щёки
    x.beginPath(); x.arc(0, .24 * R, .07 * R, .2 * Math.PI, .9 * Math.PI); x.lineWidth = .045 * R; x.strokeStyle = 'rgba(22,15,61,.55)'; x.stroke();
    if (f.blush !== false) { x.fillStyle = 'rgba(255,110,130,.38)'; ell(-.55 * R, .33 * R, .13 * R, .08 * R); x.fill(); ell(.55 * R, .33 * R, .13 * R, .08 * R); x.fill(); }
    // рот
    const my = .52 * R, talk = f.talk || 0;
    x.lineWidth = .07 * R; x.strokeStyle = INK; x.lineCap = 'round'; x.lineJoin = 'round';
    const m = talk > .04 ? 'open' : (f.mouth || 'smile');
    if (m === 'smile') { x.beginPath(); x.arc(0, my - .12 * R, .2 * R, .2 * Math.PI, .8 * Math.PI); x.stroke(); }
    else if (m === 'frown') { x.beginPath(); x.arc(0, my + .14 * R, .17 * R, 1.2 * Math.PI, 1.8 * Math.PI); x.stroke(); }
    else if (m === 'flat') { x.beginPath(); x.moveTo(-.14 * R, my); x.lineTo(.14 * R, my); x.stroke(); }
    else if (m === 'smirk') { x.beginPath(); x.moveTo(-.16 * R, my + .02 * R); x.quadraticCurveTo(.05 * R, my + .08 * R, .2 * R, my - .07 * R); x.stroke(); }
    else if (m === 'wavy') { x.beginPath(); for (let i = 0; i <= 6; i++) { const px = -.2 * R + i * .4 * R / 6, py = my + (i % 2 ? -.04 : .04) * R; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); }
    else if (m === 'chew') { const o = Math.sin(t * 14) * .05 * R; x.beginPath(); x.moveTo(-.12 * R + o, my); x.quadraticCurveTo(o, my + .05 * R, .12 * R + o, my - .01 * R); x.stroke(); }
    else if (m === 'o') { ell(0, my + .02 * R, .1 * R, .13 * R); fillInk('#5a1a2c', .06 * R); }
    else { // grin / open (речь)
      const h = m === 'grin' ? .2 * R : (.06 + .22 * Math.min(1, talk)) * R, w = m === 'grin' ? .3 * R : (.17 + .06 * Math.min(1, talk)) * R;
      x.beginPath(); x.moveTo(-w, my - .03 * R); x.quadraticCurveTo(0, my - .07 * R, w, my - .03 * R); x.quadraticCurveTo(w * .8, my + h, 0, my + h); x.quadraticCurveTo(-w * .8, my + h, -w, my - .03 * R); x.closePath();
      x.save(); x.fillStyle = '#5a1a2c'; x.fill(); x.clip();
      ell(0, my + h * 1.05, w * .6, h * .45); x.fillStyle = '#ff7a8a'; x.fill();
      x.fillStyle = '#fff'; x.fillRect(-w, my - .09 * R, w * 2, .08 * R);
      x.restore(); x.lineWidth = .06 * R; x.stroke();
    }
    if (f.cheeks) for (const sd of [-1, 1]) { ell(sd * .5 * R, .38 * R, (.12 + .2 * f.cheeks) * R, (.1 + .16 * f.cheeks) * R); x.fillStyle = SKIN; x.fill(); x.lineWidth = .045 * R; x.strokeStyle = INK; x.stroke(); }
    if (f.bubble) { const r = f.bubble * 1.15 * R; ell(0, my + .5 * r, r, r * .95); fillInk('rgba(255,111,181,.92)', .05 * R); ell(-r * .35, my + .15 * r, r * .2, r * .12, -.6); x.fillStyle = 'rgba(255,255,255,.75)'; x.fill(); }
    if (f.sweat) { x.save(); x.translate(.8 * R, -.42 * R + Math.sin(t * 6) * 4); x.scale(f.sweat, f.sweat); x.beginPath(); x.moveTo(0, -.26 * R); x.quadraticCurveTo(.18 * R, .04 * R, 0, .14 * R); x.quadraticCurveTo(-.18 * R, .04 * R, 0, -.26 * R); fillInk('#9fe0ff', .05 * R); x.restore(); }
  }

  function hairBack(p, R, type) {
    if (type === 'girl') for (const sd of [-1, 1]) { ell(sd * 1.12 * R, .12 * R, .34 * R, .42 * R, sd * .3); fillInk(p.hair, .07 * R); ell(sd * .9 * R, -.18 * R, .12 * R, .1 * R); fillInk('#ff5fa2', .05 * R); }
  }
  function hairFront(p, R, type) {
    x.lineWidth = .07 * R; x.strokeStyle = INK;
    if (type === 'boy') {
      x.beginPath(); x.moveTo(-1.01 * R, -.05 * R); x.bezierCurveTo(-1.1 * R, -1.1 * R, 1.1 * R, -1.1 * R, 1.01 * R, -.05 * R);
      for (let i = 0; i <= 6; i++) { const px = R * (.95 - i * .32), py = -R * (.52 + (i % 2) * .13); x.lineTo(px, py); }
      x.closePath(); fillInk(p.hair, .07 * R);
      x.beginPath(); x.moveTo(-.1 * R, -.95 * R); x.quadraticCurveTo(.05 * R, -1.35 * R, .35 * R, -1.22 * R); x.quadraticCurveTo(.15 * R, -1.1 * R, .2 * R, -.9 * R); fillInk(p.hair, .06 * R);
    } else if (type === 'girl') {
      x.beginPath(); x.moveTo(-1.03 * R, .15 * R); x.bezierCurveTo(-1.15 * R, -1.15 * R, 1.15 * R, -1.15 * R, 1.03 * R, .15 * R);
      x.quadraticCurveTo(.75 * R, -.3 * R, .2 * R, -.42 * R); x.quadraticCurveTo(-.1 * R, -.2 * R, -.35 * R, -.4 * R); x.quadraticCurveTo(-.8 * R, -.35 * R, -1.03 * R, .15 * R);
      fillInk(p.hair, .07 * R);
    } else {
      for (const sd of [-1, 1]) { ell(sd * .88 * R, -.25 * R, .25 * R, .38 * R, sd * -.3); fillInk(p.hair, .06 * R); }
      x.beginPath(); x.arc(0, -.05 * R, 1.0 * R, Math.PI * 1.18, Math.PI * 1.82); x.lineWidth = .05 * R; x.strokeStyle = 'rgba(22,15,61,.25)'; x.stroke();
    }
  }
  function glasses(R) { x.lineWidth = .06 * R; x.strokeStyle = INK; for (const sd of [-1, 1]) { ell(sd * .36 * R, .04 * R, .27 * R, .25 * R); x.stroke(); } x.beginPath(); x.moveTo(-.09 * R, .02 * R); x.lineTo(.09 * R, .02 * R); x.stroke(); }

  function person(ctx, o, t) {
    x = ctx; const p = P[o.type], R = p.R, f = o.face || {};
    x.save(); x.translate(o.x, o.y + (o.bob || 0)); x.scale(o.s * (o.flip || 1), o.s * (1 - (o.squash || 0))); x.rotate(o.lean || 0);
    // тень
    ell(0, 6, 120, 20); x.fillStyle = 'rgba(22,15,61,.18)'; x.fill();
    // ноги
    for (const sd of [-1, 1]) {
      const ph = o.legs === 'walk' ? Math.sin((o.phase || 0) + (sd > 0 ? Math.PI : 0)) : 0;
      const fx = sd * p.legX + ph * 26, fy = -18 + Math.max(0, -ph) * -14;
      limb([[sd * p.legX * .8, p.hip + 10], [fx, fy]], p.legW, o.type === 'girl' ? SKIN : p.pants);
      ell(fx + sd * 10, fy + 8, 40, 20); fillInk(p.shoe, 7);
    }
    // туловище
    x.beginPath();
    if (o.type === 'girl') { x.moveTo(-p.tw / 2, p.neck + 25); x.quadraticCurveTo(0, p.neck - 8, p.tw / 2, p.neck + 25); x.lineTo(p.tw / 2 + 38, p.hip + 30); x.quadraticCurveTo(0, p.hip + 48, -p.tw / 2 - 38, p.hip + 30); x.closePath(); }
    else { x.roundRect(-p.tw / 2, p.neck, p.tw, p.hip - p.neck + 18, [40, 40, 24, 24]); }
    fillInk(p.shirt, 8);
    x.save(); x.clip();
    if (o.type === 'boy') { x.fillStyle = p.shirt2; x.fillRect(-p.tw, p.neck + 70, p.tw * 2, 24); x.fillStyle = p.pants; x.fillRect(-p.tw, p.hip - 22, p.tw * 2, 60); }
    if (o.type === 'girl') { x.fillStyle = p.shirt2; x.fillRect(-p.tw, p.hip + 10, p.tw * 2, 14); }
    if (o.type === 'doctor') { x.fillStyle = p.shirt2; x.beginPath(); x.moveTo(-30, p.neck); x.lineTo(30, p.neck); x.lineTo(0, p.neck + 90); x.fill(); }
    x.fillStyle = 'rgba(22,15,61,.12)'; x.fillRect(p.tw * .18, p.neck, p.tw, 400);
    x.restore();
    if (o.type === 'doctor') { // халат до колен, стетоскоп
      x.beginPath(); x.moveTo(-p.tw / 2 - 6, p.hip - 10); x.lineTo(-p.tw / 2 - 14, p.hip + 120); x.lineTo(-8, p.hip + 120); x.lineTo(-8, p.hip); x.moveTo(p.tw / 2 + 6, p.hip - 10); x.lineTo(p.tw / 2 + 14, p.hip + 120); x.lineTo(8, p.hip + 120); x.lineTo(8, p.hip);
      x.fillStyle = p.shirt; x.fill(); x.lineWidth = 7; x.strokeStyle = INK; x.stroke();
      x.beginPath(); x.moveTo(-40, p.neck + 10); x.quadraticCurveTo(-55, p.neck + 140, 0, p.neck + 150); x.quadraticCurveTo(50, p.neck + 140, 40, p.neck + 10); x.lineWidth = 7; x.strokeStyle = '#2b2d42'; x.stroke();
      ell(0, p.neck + 155, 16, 16); fillInk('#c9d1dc', 5);
    }
    // руки (IK к целям кистей); armsFront — рисовать руки поверх головы (ладони на щеках и т.п.)
    const hs = o.hands || {}, shp = o.handShape || {};
    const arms = () => { for (const [k, sd] of [['l', -1], ['r', 1]]) {
      const s = [sd * p.sh[0], p.sh[1]], tg = hs[k] || [sd * (p.sh[0] + 24), p.sh[1] + p.L1 + p.L2 - 10];
      const [e, h] = ik(s, tg, p.L1, p.L2, sd);
      limb([s, e, h], p.aw, o.type === 'doctor' ? p.shirt : (o.type === 'girl' ? SKIN : p.shirt));
      if (o.type === 'boy') limb([s, [s[0] + (e[0] - s[0]) * .55, s[1] + (e[1] - s[1]) * .55]], p.aw + 4, p.shirt);
      hand(h, shp[k], sd);
      if (o.props && o.props[k]) o.props[k](x, h);
    } };
    if (!o.armsFront) arms();
    // голова
    x.save(); x.translate(0, p.headY); x.rotate(o.tilt || 0);
    hairBack(p, R, o.type);
    for (const sd of [-1, 1]) { ell(sd * .98 * R, .08 * R, .2 * R, .24 * R); fillInk(SKIN, .06 * R); }
    ell(0, 0, R, R * .98); fillInk(SKIN, .07 * R);
    x.save(); ell(0, 0, R, R * .98); x.clip(); x.beginPath(); x.arc(0, 0, R * 1.1, 0, Math.PI * 2); x.arc(-.22 * R, -.24 * R, R * 1.06, 0, Math.PI * 2, true); x.fillStyle = SKIN_D; x.fill('evenodd'); x.restore();
    face(R, f, t, o.type);
    hairFront(p, R, o.type);
    if (o.type === 'doctor') glasses(R);
    x.restore();
    if (o.armsFront) arms();
    x.restore();
  }
  return { person, INK, SKIN, P };
})();
