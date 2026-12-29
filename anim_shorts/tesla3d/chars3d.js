// Персонажи v3 (3D): настоящие глаза (яблоко + радужка + зрачок + блик + веки), рот — декаль-атлас на «заплатке»
// сферы головы (поэтому рот физически не может выйти за пределы лица), брови, жесты, липсинк по огибающей звука.
const SKIN = 0xffd2b0;
// ---------- текстура глаза: полюс сферы = центр зрачка ----------
const EYE_TEX = {};
function eyeTex(iris, dark) {
  const k = iris + '_' + dark; if (EYE_TEX[k]) return EYE_TEX[k];
  return EYE_TEX[k] = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#fbfcff'; g.fillRect(0, 0, w, h);
    const IR = h * 46 / 180, PU = h * 21 / 180;
    const gr = g.createLinearGradient(0, 0, 0, IR); gr.addColorStop(0, iris); gr.addColorStop(.55, iris); gr.addColorStop(1, dark);
    g.fillStyle = gr; g.fillRect(0, 0, w, IR);
    g.globalAlpha = .22; g.strokeStyle = '#ffffff'; g.lineWidth = 3; for (let i = 0; i < 48; i++) { const xx = i * w / 48 + 4; g.beginPath(); g.moveTo(xx, PU); g.lineTo(xx + 3, IR * .86); g.stroke(); }
    g.globalAlpha = .35; g.strokeStyle = dark; for (let i = 0; i < 48; i++) { const xx = i * w / 48 + 9; g.beginPath(); g.moveTo(xx, PU + 6); g.lineTo(xx - 2, IR * .8); g.stroke(); } g.globalAlpha = 1;
    g.fillStyle = '#1a1030'; g.fillRect(0, IR - h * 4 / 180, w, h * 4 / 180);
    g.fillStyle = '#0d0818'; g.fillRect(0, 0, w, PU);
    const sh = g.createLinearGradient(0, IR, 0, h * .62); sh.addColorStop(0, 'rgba(140,150,200,0)'); sh.addColorStop(1, 'rgba(140,150,200,.18)'); g.fillStyle = sh; g.fillRect(0, IR, w, h * .62 - IR);
  });
}
// ---------- атлас ртов 4×4: ячейка = развёртка «заплатки» лица (с румянцем по краям) ----------
const MCW = 300, MCH = 180, MOUTHS = ['neutral', 'smile', 'grin', 'frown', 'talkS', 'talkM', 'talkL', 'O', 'E', 'laugh', 'wow', 'smirk', 'sadO', 'shout', 'mbp', 'grimace'];
const MOUTH_ATLAS = {};
function mouthAtlas(blush, lip) {
  const k = blush + lip; if (MOUTH_ATLAS[k]) return MOUTH_ATLAS[k];
  return MOUTH_ATLAS[k] = canvasTex(MCW * 4, MCH * 4, (g) => {
    g.clearRect(0, 0, MCW * 4, MCH * 4);
    MOUTHS.forEach((name, i) => { g.save(); g.translate((i % 4) * MCW, Math.floor(i / 4) * MCH); g.beginPath(); g.rect(0, 0, MCW, MCH); g.clip(); drawMouth(g, name, blush, lip); g.restore(); });
  });
}
function drawMouth(g, name, blush, lip) {
  const cx = MCW / 2, cy = MCH * .52;
  if (blush) for (const s of [-1, 1]) { const bx = cx + s * 112, by = MCH * .36, r = 34; const rg = g.createRadialGradient(bx, by, 2, bx, by, r);
    rg.addColorStop(0, blush); rg.addColorStop(1, 'rgba(255,120,140,0)'); g.fillStyle = rg; g.beginPath(); g.ellipse(bx, by, r * 1.2, r * .8, 0, 0, TAU); g.fill(); }
  g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = INK;
  const closed = (w, c, asym = 0) => { g.lineWidth = 7; g.beginPath(); g.moveTo(cx - w, cy - c); g.quadraticCurveTo(cx, cy + c * 1.3, cx + w, cy - c - asym); g.stroke();
    if (c > 6) { g.lineWidth = 5; for (const s of [-1, 1]) { const ex = cx + s * w, ey = cy - c - (s > 0 ? asym : 0); g.beginPath(); g.moveTo(ex - s * 5, ey - 7); g.quadraticCurveTo(ex + s * 4, ey - 1, ex - s * 2, ey + 6); g.stroke(); } } };
  const open = (w, o, c, teeth = 0, tongue = 0, low = 0) => {
    const path = () => { g.beginPath(); g.moveTo(cx - w, cy - c); g.quadraticCurveTo(cx, cy - c - o * .18 + c * .6, cx + w, cy - c); g.quadraticCurveTo(cx + w * .55, cy + o + c * .7, cx, cy + o + c * .9); g.quadraticCurveTo(cx - w * .55, cy + o + c * .7, cx - w, cy - c); g.closePath(); };
    path(); g.fillStyle = '#4a0f22'; g.fill(); g.save(); path(); g.clip();
    if (tongue) { g.fillStyle = '#ff6f8a'; g.beginPath(); g.ellipse(cx, cy + o * .95 + c * .6, w * .55, o * .42, 0, 0, TAU); g.fill(); }
    if (teeth) { g.fillStyle = '#ffffff'; g.fillRect(cx - w, cy - c - 12, w * 2, 12 + o * .3 + c * .3); }
    if (low) { g.fillStyle = '#ffffff'; g.fillRect(cx - w, cy + o * .62 + c * .5, w * 2, o); }
    g.restore(); path(); g.lineWidth = 6.5; g.stroke();
    if (lip) { g.globalAlpha = .55; g.strokeStyle = lip; g.lineWidth = 4; g.beginPath(); g.moveTo(cx - w * .5, cy + o + c * .9 + 7); g.quadraticCurveTo(cx, cy + o + c * .9 + 11, cx + w * .5, cy + o + c * .9 + 7); g.stroke(); g.globalAlpha = 1; g.strokeStyle = INK; }
  };
  const round = (rx, ry, tongue) => { g.beginPath(); g.ellipse(cx, cy + ry * .35, rx, ry, 0, 0, TAU); g.fillStyle = '#4a0f22'; g.fill();
    if (tongue) { g.save(); g.clip(); g.fillStyle = '#ff6f8a'; g.beginPath(); g.ellipse(cx, cy + ry * 1.1, rx * .8, ry * .55, 0, 0, TAU); g.fill(); g.restore(); }
    g.beginPath(); g.ellipse(cx, cy + ry * .35, rx, ry, 0, 0, TAU); g.lineWidth = 6.5; g.stroke(); };
  switch (name) {
    case 'neutral': closed(30, 1); break;
    case 'smile': closed(42, 11); break;
    case 'grin': open(60, 34, 15, 1, 1); break;
    case 'frown': closed(34, -10); break;
    case 'talkS': open(32, 12, 3, 1, 0); break;
    case 'talkM': open(38, 24, 4, 1, 1); break;
    case 'talkL': open(44, 38, 4, 1, 1); break;
    case 'O': round(18, 22, 0); break;
    case 'E': open(50, 15, 7, 1, 0, 1); break;
    case 'laugh': open(54, 30, 14, 1, 1); break;
    case 'wow': round(26, 32, 1); break;
    case 'smirk': closed(36, 3, 14); break;
    case 'sadO': open(34, 20, -9, 0, 1); break;
    case 'shout': open(58, 52, 6, 1, 1); break;
    case 'mbp': g.lineWidth = 9; g.beginPath(); g.moveTo(cx - 26, cy); g.quadraticCurveTo(cx, cy + 4, cx + 26, cy); g.stroke(); break;
    case 'grimace': open(50, 20, -1, 1, 0, 1); g.lineWidth = 3; g.beginPath(); g.moveTo(cx - 46, cy + 9); g.lineTo(cx + 46, cy + 9); g.stroke(); break;
  }
}
// эмоция → (рот в покое, рты речи [малый, средний, большой]), брови, веки
const EMO = {
  happy: { rest: 'smile', talk: ['talkS', 'laugh', 'grin'], brow: [.05, 0], lidU: -1.05, lidL: .75 },
  talk: { rest: 'smile', talk: ['talkS', 'talkM', 'talkL'], brow: [0, 0], lidU: -1.0, lidL: 1.05 },
  smug: { rest: 'smirk', talk: ['talkS', 'talkM', 'E'], brow: [.02, .5], lidU: -.38, lidL: .85 },
  angry: { rest: 'frown', talk: ['talkS', 'grimace', 'shout'], brow: [-.05, -1], lidU: -.62, lidL: .9 },
  surprised: { rest: 'wow', talk: ['O', 'talkM', 'wow'], brow: [.13, .3], lidU: -1.35, lidL: 1.25 },
  scared: { rest: 'grimace', talk: ['talkS', 'talkM', 'shout'], brow: [.08, .9], lidU: -1.3, lidL: 1.15 },
  sad: { rest: 'frown', talk: ['talkS', 'sadO', 'sadO'], brow: [.02, .95], lidU: -.62, lidL: 1.0 },
  think: { rest: 'mbp', talk: ['talkS', 'talkM', 'talkL'], brow: [.04, -.35], lidU: -.75, lidL: .95 },
  shout: { rest: 'grin', talk: ['talkM', 'shout', 'shout'], brow: [.1, .2], lidU: -1.25, lidL: 1.1 },
  sleep: { rest: 'neutral', talk: ['talkS', 'talkS', 'talkM'], brow: [0, 0], lidU: .35, lidL: -.2 },
};
// ---------- голова ----------
function makeHead(par, o) {
  const H0 = grp(par), R = o.headR, U = grp(H0); U.scale.setScalar(R);  // U — голова в единичных координатах
  const skin = M(o.skin || SKIN), sk = o.skull || [1.02, 1, .97];
  const skull = mesh(new THREE.SphereGeometry(1, 48, 32), skin, [0, 0, 0], U, { scale: sk, ol: .045 });
  // уши, нос
  if (!o.noEars) for (const s of [1, -1]) mesh(new THREE.SphereGeometry(.24, 16, 12), skin, [s * .98, -.05, -.02], U, { scale: [.42, 1, .72], ol: .04 });
  mesh(new THREE.SphereGeometry(o.noseR || .13, 20, 14), M(o.noseCol || 0xf7b993), [0, o.noseY ?? -.1, .97], U, { scale: o.noseS || [1, .85, .8], ol: .03 });
  // рот-декаль: заплатка сферы, φ = π/2 ± .8, θ = 1.5…2.4 (лицо ниже глаз)
  const atlas = mouthAtlas(o.blush ?? 'rgba(255,120,140,.42)', o.lip || null).clone(); atlas.needsUpdate = true; atlas.repeat.set(.25, .25);
  const mm = MB(0xffffff, { map: atlas, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const mouth = mesh(new THREE.SphereGeometry(1.004, 48, 24, Math.PI / 2 - .8, 1.6, 1.5, .9), mm, [0, 0, 0], skull, { ol: 0, cast: false, recv: false, rot: [o.mouthTilt || 0, 0, 0] }); mouth.renderOrder = 2;
  // глаза
  const er = o.eyeR || .26, eyes = [];
  for (const s of [1, -1]) {
    const sock = grp(U, [s * (o.eyeX || .37), o.eyeY ?? .12, o.eyeZ || .79], [0, s * .32, 0]);
    const eg = new THREE.SphereGeometry(er, 40, 28); eg.rotateX(Math.PI / 2);
    const ball = mesh(eg, MB(0xffffff, { map: eyeTex(o.iris || '#7a4a2a', o.irisD || '#3b2112') }), [0, 0, 0], sock, { ol: .035, cast: false });
    const hl = MB(0xffffff); mesh(new THREE.SphereGeometry(er * .17, 12, 8), hl, [-er * .34, er * .4, er * .9], sock, { ol: 0, cast: false, scale: [1, 1, .4] });
    mesh(new THREE.SphereGeometry(er * .08, 10, 6), hl, [er * .28, -er * .22, er * .97], sock, { ol: 0, cast: false, scale: [1, 1, .4] });
    const lidM = M(o.lidCol || o.skin || SKIN, { side: THREE.DoubleSide });
    const up = grp(sock), lo = grp(sock);
    mesh(new THREE.SphereGeometry(er * 1.09, 36, 14, 0, TAU, 0, Math.PI / 2), lidM, [0, 0, 0], up, { ol: 0, cast: false });
    const lash = mesh(new THREE.TorusGeometry(er * 1.09, er * (o.lash ? .11 : .075), 6, 28, Math.PI), MB(0x1d1340), [0, 0, 0], up, { ol: 0, cast: false, rot: [Math.PI / 2, 0, 0] });
    if (o.lash) for (let j = 0; j < 3; j++) { const a = (s > 0 ? .25 : Math.PI - .25) + (s > 0 ? 1 : -1) * j * .22, c = mesh(new THREE.ConeGeometry(er * .07, er * .42, 6), MB(0x1d1340), [Math.cos(a) * er * 1.12, .02, Math.sin(a) * er * 1.12], up, { ol: 0, cast: false });
      c.rotation.set(Math.PI / 2 - .5, 0, -(Math.cos(a)) * 1.2); }
    mesh(new THREE.SphereGeometry(er * 1.075, 36, 14, 0, TAU, Math.PI / 2, Math.PI / 2), lidM, [0, 0, 0], lo, { ol: 0, cast: false });
    mesh(new THREE.TorusGeometry(er * 1.075, er * .035, 5, 24, Math.PI), MB(0x6b4a5a), [0, 0, 0], lo, { ol: 0, cast: false, rot: [Math.PI / 2, 0, 0] });
    eyes.push({ sock, ball, up, lo, s });
  }
  // брови: дуга-трубка
  const brows = [];
  for (const s of [1, -1]) {
    const bx = s * (o.eyeX || .37), by = (o.eyeY ?? .12) + er + (o.browUp || .14), bz = sk[2] * Math.sqrt(Math.max(.05, 1 - (bx / sk[0]) ** 2 - (by / sk[1]) ** 2)) + .07;
    const bg = grp(U, [bx, by, Math.max(bz, (o.eyeZ || .79) + er * .35)], [0, s * .34, 0]);
    const cur = new THREE.CatmullRomCurve3([V(-.19, -.02, 0), V(0, .035, .02), V(.19, -.02, 0)]);
    const bm = M(o.browCol || o.hair || 0x4a2c1a);
    mesh(new THREE.TubeGeometry(cur, 12, o.browT || .052, 8), bm, [0, 0, 0], bg, { ol: .025, cast: false });
    for (const e of [-.19, .19]) mesh(new THREE.SphereGeometry(o.browT || .052, 8, 6), bm, [e, -.02, 0], bg, { ol: 0, cast: false });
    brows.push({ g: bg, s, y0: bg.position.y });
  }
  return { H0, U, R, skull, mouth, atlas, eyes, brows, er };
}
// ---------- рука: плечо → локоть → кисть-«варежка» (без отдельных пальцев) ----------
function makeArm(par, o, s, mat) {
  const sh = grp(par, [s * o.shX, o.shY, 0]), up = mesh(new THREE.CapsuleGeometry(o.armR, o.upL - o.armR * 2, 6, 12), mat, [0, -o.upL / 2, 0], sh, { ol: o.olW });
  const el = grp(sh, [0, -o.upL, 0]); mesh(new THREE.CapsuleGeometry(o.armR * .92, o.loL - o.armR * 2, 6, 12), o.sleeveFull ? mat : M(o.skin || SKIN), [0, -o.loL / 2, 0], el, { ol: o.olW });
  if (o.cuff) mesh(new THREE.CylinderGeometry(o.armR * 1.15, o.armR * 1.15, .03, 12), M(o.cuff), [0, -o.loL + .02, 0], el, { ol: .006 });
  const hand = grp(el, [0, -o.loL, 0]), hm = M(o.glove || o.skin || SKIN);
  mesh(new THREE.SphereGeometry(o.handR, 16, 12), hm, [0, -o.handR * .8, o.handR * .1], hand, { scale: [.9, 1.05, .62], ol: o.olW * .8 });
  mesh(new THREE.CapsuleGeometry(o.handR * .27, o.handR * .5, 4, 8), hm, [s * -o.handR * .62, -o.handR * .5, o.handR * .35], hand, { rot: [0.4, 0, s * .8], ol: o.olW * .7 });
  return { sh, el, hand, s };
}
function makeLeg(par, o, s, mat, shoe) {
  const hip = grp(par, [s * o.legX, 0, 0]); mesh(new THREE.CapsuleGeometry(o.legR, o.thL - o.legR * 2, 6, 12), mat, [0, -o.thL / 2, 0], hip, { ol: o.olW });
  const kn = grp(hip, [0, -o.thL, 0]); mesh(new THREE.CapsuleGeometry(o.legR * .9, o.shL - o.legR * 2, 6, 12), o.shinMat || mat, [0, -o.shL / 2, 0], kn, { ol: o.olW });
  const ft = grp(kn, [0, -o.shL, 0]); const sm = M(shoe);
  mesh(new THREE.SphereGeometry(o.legR * 1.45, 16, 10), sm, [0, -o.legR * .55, o.legR * .9], ft, { scale: [1, .62, 1.6], ol: o.olW });
  if (o.sole) mesh(new THREE.CylinderGeometry(o.legR * 1.4, o.legR * 1.45, o.legR * .32, 16), M(o.sole), [0, -o.legR * 1.2, o.legR * .9], ft, { scale: [1, 1, 1.55], ol: o.olW * .7 });
  return { hip, kn, ft, s };
}
// ---------- персонаж ----------
function makeChar(kind) {
  const P = CHAR_DEF[kind], o = Object.assign({ olW: .012, skin: SKIN }, P), root = new THREE.Group(); root.name = kind;
  const body = grp(root, [0, o.hipY, 0]);  // таз
  const top = M(o.top), bot = M(o.bottom);
  const legs = [1, -1].map(s => makeLeg(body, o, s, o.legMat ? M(o.legMat) : bot, o.shoe));
  const chest = grp(body, [0, 0, 0]);
  o.torso(chest, o, top, bot);
  const neck = grp(chest, [0, o.neckY, 0]); mesh(new THREE.CylinderGeometry(o.neckR, o.neckR * 1.1, .12, 12), M(o.skin), [0, .02, 0], neck, { ol: o.olW * .6 });
  const head = makeHead(neck, o); head.H0.position.y = o.headY;
  o.hairFn && o.hairFn(head.U, o, head);
  const arms = [1, -1].map(s => makeArm(chest, o, s, M(o.sleeve || o.top)));
  o.extra && o.extra(root, chest, head, o);
  root.userData = { kind, o, body, chest, neck, head, arms, legs, props: {} };
  root.traverse(m => { if (m.isMesh && m.material === INKM) m.castShadow = false; });
  return root;
}
// --- части одежды ---
const SUIT_TEX = {};
function suitTex(col, shirt, tie, lapel, kind) {
  const k = [col, shirt, tie, lapel, kind].join(); if (SUIT_TEX[k]) return SUIT_TEX[k];
  const t = canvasTex(512, 512, (g, w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h); const c = w / 2;
    if (kind !== 'plain') { g.fillStyle = shirt; g.beginPath(); g.moveTo(c - 44, 0); g.lineTo(c + 44, 0); g.lineTo(c, h * .5); g.closePath(); g.fill();
      if (tie) { g.fillStyle = tie; if (kind === 'bow') { g.beginPath(); g.moveTo(c, 22); g.lineTo(c - 26, 8); g.lineTo(c - 26, 40); g.closePath(); g.moveTo(c, 22); g.lineTo(c + 26, 8); g.lineTo(c + 26, 40); g.closePath(); g.fill(); g.beginPath(); g.arc(c, 24, 8, 0, TAU); g.fill(); }
        else { g.beginPath(); g.moveTo(c - 9, 14); g.lineTo(c + 9, 14); g.lineTo(c + 13, h * .4); g.lineTo(c, h * .46); g.lineTo(c - 13, h * .4); g.closePath(); g.fill(); } }
      g.fillStyle = lapel; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(c + s * 44, 0); g.lineTo(c + s * 70, 0); g.lineTo(c + s * 40, h * .2); g.lineTo(c + s * 6, h * .52); g.lineTo(c, h * .5); g.closePath(); g.fill(); }
      g.strokeStyle = 'rgba(20,14,40,.55)'; g.lineWidth = 4; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(c + s * 44, 0); g.lineTo(c, h * .5); g.stroke(); }
      g.fillStyle = '#1d1340'; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(c, h * (.58 + i * .1), 8, 0, TAU); g.fill(); }
      g.strokeStyle = 'rgba(20,14,40,.35)'; g.lineWidth = 5; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(c + s * 52, h * .72); g.lineTo(c + s * 100, h * .72); g.stroke(); } } });
  t.wrapS = THREE.RepeatWrapping; t.offset.x = .5; return SUIT_TEX[k] = t;
}
function suitTorso(ch, o, col, shirt, tie, lapel, kind, sc = 1) {
  const m = M(0xffffff, { map: suitTex('#' + new THREE.Color(col).getHexString(), shirt, tie, lapel, kind) });
  const pr = [[0, -.12], [.2, -.12], [.215, .05], [.235, .3], [.25, .46], [.24, .56], [.16, .64], [.07, .67], [0, .67]].map(([a, b]) => [a * sc, b * (o.torsoH || 1)]);
  return lathe(pr, m, ch, [0, 0, 0], { ol: o.olW, seg: 48, scale: [1, 1, .72] });
}
function torsoCapsule(ch, o, top, w, h, y, d = .85) { return mesh(new THREE.CapsuleGeometry(w, h, 8, 20), top, [0, y, 0], ch, { scale: [1, 1, d], ol: o.olW }); }
const CHAR_DEF = {
  tema: { kid: 1, hipY: .5, headY: .29, headR: .235, neckY: .44, neckR: .06, shX: .2, shY: .4, armR: .052, upL: .2, loL: .19, handR: .065, legX: .085, legR: .062, thL: .24, shL: .21,
    top: 0xff8a2a, bottom: 0x2f5fd0, shoe: 0xe63946, sole: 0xffffff, hair: 0x6b3e1f, iris: '#8a5a2b', irisD: '#3e2412', cuff: 0xffc94a,
    torso(ch, o, top) { torsoCapsule(ch, o, top, .2, .2, .22, .82); mesh(new THREE.TorusGeometry(.13, .05, 8, 18), top, [0, .41, -.03], ch, { rot: [Math.PI / 2 + .25, 0, 0], ol: o.olW });
      mesh(new THREE.BoxGeometry(.22, .1, .05), M(0xe2701c), [0, .14, .17], ch, { ol: .008 });
      for (const s of [1, -1]) { mesh(new THREE.CylinderGeometry(.008, .008, .14, 6), MB(0xffffff), [s * .045, .33, .19], ch, { ol: 0 }); mesh(new THREE.SphereGeometry(.016, 8, 6), M(0xffd23f), [s * .045, .255, .19], ch, { ol: .004 }); }
      mesh(new THREE.CylinderGeometry(.19, .2, .1, 20), M(0x2f5fd0), [0, .02, 0], ch, { ol: o.olW }); },
    hairFn(U, o) { const hm = M(o.hair); const cap = mesh(new THREE.SphereGeometry(1.07, 40, 20, 0, TAU, 0, 1.2), hm, [0, .02, 0], U, { ol: .04, rot: [-.28, 0, 0] });
      mesh(new THREE.SphereGeometry(1.055, 32, 20, Math.PI + .25, Math.PI - .5, .3, 1.6), hm, [0, 0, 0], U, { ol: .04 });
      for (let i = -3; i <= 3; i++) { const a = Math.PI / 2 + i * .2, th = .93 + Math.abs(i) * .05; const c = mesh(new THREE.ConeGeometry(.16, .4, 8), hm, [Math.cos(a) * -Math.sin(th) * 1.0, Math.cos(th) * 1.02 - .02, Math.sin(a) * Math.sin(th) * 1.0], U, { ol: .03 });
        c.rotation.set(Math.PI - .55 - Math.abs(i) * .06, 0, i * .12); }
      for (const s of [1, -1]) mesh(new THREE.ConeGeometry(.14, .34, 8), hm, [s * .93, .25, .1], U, { rot: [Math.PI, 0, s * -.3], ol: .03 });
      const t1 = mesh(new THREE.ConeGeometry(.12, .5, 8), hm, [.08, 1.15, -.05], U, { rot: [-.7, 0, -.5], ol: .03 }); mesh(new THREE.ConeGeometry(.09, .32, 8), hm, [.25, 1.28, -.25], U, { rot: [-1.6, 0, -.8], ol: .03 }); } },
  anya: { kid: 1, hipY: .49, headY: .29, headR: .23, neckY: .43, neckR: .055, shX: .185, shY: .39, armR: .048, upL: .19, loL: .18, handR: .062, legX: .08, legR: .056, thL: .23, shL: .21,
    top: 0xffd23f, bottom: 0x8b5cf6, shoe: 0xff6fa8, sole: 0xffffff, hair: 0x2a1b2e, iris: '#2fae7a', irisD: '#11563a', lash: 1, legMat: 0xffffff, blush: 'rgba(255,110,140,.5)',
    torso(ch, o, top, bot) { torsoCapsule(ch, o, top, .175, .2, .24, .82);
      lathe([[0, .2], [.14, .2], [.19, .1], [.3, -.12], [.29, -.15], [0, -.15]], bot, ch, [0, 0, 0], { ol: o.olW });
      mesh(new THREE.BoxGeometry(.2, .17, .05), bot, [0, .27, .145], ch, { ol: .008 });
      for (const s of [1, -1]) mesh(new THREE.BoxGeometry(.035, .2, .03), bot, [s * .085, .38, .1], ch, { rot: [-.5, 0, 0], ol: .006 });
      const hs = new THREE.Shape(); hs.moveTo(0, -.03); hs.bezierCurveTo(-.06, .01, -.035, .055, 0, .03); hs.bezierCurveTo(.035, .055, .06, .01, 0, -.03);
      mesh(new THREE.ExtrudeGeometry(hs, { depth: .01, bevelEnabled: false }), M(0xff4f8b), [0, .26, .172], ch, { ol: .004 }); },
    hairFn(U, o) { const hm = M(o.hair); mesh(new THREE.SphereGeometry(1.07, 40, 20, 0, TAU, 0, 1.28), hm, [0, .02, 0], U, { ol: .04, rot: [-.22, 0, 0] });
      mesh(new THREE.SphereGeometry(1.06, 32, 20, Math.PI + .1, Math.PI - .2, .3, 1.75), hm, [0, 0, 0], U, { ol: .04 });
      mesh(new THREE.SphereGeometry(.55, 20, 14), hm, [-.32, .74, .6], U, { scale: [1.15, .42, .55], rot: [.3, 0, .42], ol: .03 });
      mesh(new THREE.SphereGeometry(.45, 20, 14), hm, [.42, .78, .55], U, { scale: [1, .38, .5], rot: [.3, 0, -.5], ol: .03 });
      for (const s of [1, -1]) { mesh(new THREE.SphereGeometry(.36, 20, 14), hm, [s * .7, .74, -.18], U, { ol: .035 }); mesh(new THREE.TorusGeometry(.2, .07, 8, 16), M(0xff5fa2), [s * .56, .62, -.12], U, { rot: [0, s * 1.1, s * .7], ol: .02 }); }
      const st = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .07 : .17, a = Math.PI / 2 + i * TAU / 10; i ? st.lineTo(Math.cos(a) * r, Math.sin(a) * r) : st.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
      mesh(new THREE.ExtrudeGeometry(st, { depth: .05, bevelEnabled: false }), M(0xffd23f), [.78, 1.0, .12], U, { rot: [0, .7, .2], ol: .02 }); } },
  prof: { hipY: .84, headY: .3, headR: .225, neckY: .56, neckR: .07, shX: .27, shY: .5, armR: .06, upL: .32, loL: .29, handR: .072, legX: .11, legR: .08, thL: .42, shL: .4,
    top: 0xf4f6fb, bottom: 0x6b4a33, shoe: 0x2c2230, hair: 0xf2f2f2, browCol: 0xf2f2f2, browT: .07, iris: '#3b82f6', irisD: '#173b85', eyeR: .23, noseR: .17, noseY: -.1, mouthTilt: .2, sleeve: 0xf4f6fb, cuff: 0xf4f6fb, blush: 'rgba(255,120,130,.3)',
    torso(ch, o, top) { const shirt = M(0x67b7ff); torsoCapsule(ch, o, shirt, .23, .3, .3, .78);
      lathe([[.2, .55], [.27, .45], [.29, .1], [.31, -.35], [.32, -.5]], M(0xf4f6fb, { side: THREE.DoubleSide }), ch, [0, 0, -.025], { ol: 0, seg: 40, phi: [.5, TAU - 1.0] });
      mesh(new THREE.BoxGeometry(.13, .45, .03), shirt, [0, .26, .215], ch, { ol: 0 });
      const bt = M(0xe63946); for (const s of [1, -1]) mesh(new THREE.ConeGeometry(.05, .09, 4), bt, [s * .045, .5, .235], ch, { rot: [0, 0, s * Math.PI / 2], ol: .006 }); mesh(new THREE.SphereGeometry(.02, 8, 6), bt, [0, .5, .24], ch, { ol: .004 });
      mesh(new THREE.BoxGeometry(.11, .1, .02), M(0xffffff), [.14, .3, .225], ch, { ol: .006 }); mesh(new THREE.CylinderGeometry(.007, .007, .08, 6), M(0xe63946), [.12, .37, .23], ch, { ol: .003 }); mesh(new THREE.CylinderGeometry(.007, .007, .08, 6), M(0x3d63d8), [.15, .37, .23], ch, { ol: .003 }); },
    hairFn(U, o) { const hm = M(o.hair);
      [[.92, .2, -.15, .3], [.8, .52, -.38, .28], [.9, -.12, -.35, .27], [.62, .3, -.75, .3], [.35, .55, -.85, .28], [0, .42, -.98, .3], [.3, .12, -.92, .27], [0, .08, -1.0, .27]].forEach(([px, py, pz, r]) => {
        for (const s of (px ? [1, -1] : [1])) mesh(new THREE.SphereGeometry(r, 16, 12), hm, [s * px, py, pz], U, { ol: .035 }); });
      for (const s of [1, -1]) mesh(new THREE.SphereGeometry(.17, 14, 10), hm, [s * .19, -.27, .95], U, { scale: [1.35, .58, .6], rot: [0, 0, s * .3], ol: .025 });
      const gm = M(0x3a2d4a); for (const s of [1, -1]) { mesh(new THREE.TorusGeometry(.28, .035, 8, 28), gm, [s * .37, .12, 1.1], U, { rot: [0, s * .32, 0], ol: 0 });
        mesh(new THREE.CircleGeometry(.27, 24), MB(0xffffff, { transparent: true, opacity: .14, depthWrite: false }), [s * .37, .12, 1.1], U, { rot: [0, s * .32, 0], ol: 0, cast: false });
        tubeBetween(U, V(s * .63, .14, 1.0), V(s * 1.0, .1, .2), .025, gm, 0); }
      tubeBetween(U, V(-.1, .16, 1.13), V(.1, .16, 1.13), .025, gm, 0); } },
  zina: { hipY: .66, headY: .29, headR: .23, neckY: .5, neckR: .07, shX: .27, shY: .44, armR: .065, upL: .27, loL: .25, handR: .072, legX: .1, legR: .065, thL: .32, shL: .3,
    top: 0xd6334a, bottom: 0x22357a, shoe: 0x8a5cc8, hair: 0x9a9aa8, iris: '#6b5a4a', irisD: '#2e241c', eyeR: .22, blush: 'rgba(255,100,120,.5)', cuff: 0xd6334a, sleeveFull: 1,
    torso(ch, o, top, bot) { torsoCapsule(ch, o, top, .27, .25, .27, .82);
      const dots = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#22357a'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffffff'; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc((i * 53) % w, (i * 97) % h, 7, 0, TAU); g.fill(); } });
      dots.wrapS = dots.wrapT = THREE.RepeatWrapping; dots.repeat.set(4, 2);
      lathe([[0, .12], [.26, .12], [.33, -.1], [.4, -.42], [0, -.42]], M(0xffffff, { map: dots }), ch, [0, 0, 0], { ol: o.olW });
      mesh(new THREE.CylinderGeometry(.295, .425, .44, 24, 1, true, -.5, 1.0), M(0xfff1d6, { side: THREE.DoubleSide }), [0, -.17, 0], ch, { ol: 0 }); mesh(new THREE.CylinderGeometry(.36, .37, .07, 12, 1, true, -.18, .36), M(0xffc4d0, { side: THREE.DoubleSide }), [0, -.2, 0], ch, { ol: 0 });
      for (let i = 0; i < 4; i++) mesh(new THREE.SphereGeometry(.02, 8, 6), M(0xffd23f), [0, .46 - i * .09, .24 - i * .004], ch, { ol: .004 }); },
    hairFn(U, o) { const sc = canvasTex(512, 256, (g, w, h) => { g.fillStyle = '#ff7a33'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff4e6'; for (let yy = 0; yy < 8; yy++) for (let xx = 0; xx < 16; xx++) { g.beginPath(); g.arc(xx * 32 + (yy % 2) * 16 + 8, yy * 32 + 16, 5, 0, TAU); g.fill(); } });
      const sm = M(0xffffff, { map: sc, side: THREE.DoubleSide });
      mesh(new THREE.SphereGeometry(1.12, 44, 26, Math.PI / 2 + .98, TAU - 1.96, 0, 2.35), sm, [0, .02, -.02], U, { ol: .05, rot: [.1, 0, 0] });
      mesh(new THREE.SphereGeometry(1.125, 40, 16, 0, TAU, 0, .9), sm, [0, .03, 0], U, { ol: .04, rot: [-.12, 0, 0] });
      mesh(new THREE.SphereGeometry(1.06, 30, 8, Math.PI / 2 - .9, 1.8, .62, .22), M(o.hair), [0, .02, 0], U, { ol: .02, rot: [-.12, 0, 0] });
      mesh(new THREE.SphereGeometry(.17, 14, 10), sm, [0, -1.12, .5], U, { ol: .03 }); for (const s of [1, -1]) mesh(new THREE.ConeGeometry(.12, .4, 8), sm, [s * .16, -1.3, .5], U, { rot: [0, 0, s * .5], ol: .03 });
      const gm = M(0x7a4a2a); for (const s of [1, -1]) { mesh(new THREE.TorusGeometry(.27, .03, 8, 28), gm, [s * .37, .1, 1.08], U, { rot: [0, s * .32, 0], ol: 0 });
        mesh(new THREE.CircleGeometry(.26, 24), MB(0xffffff, { transparent: true, opacity: .14, depthWrite: false }), [s * .37, .1, 1.08], U, { rot: [0, s * .32, 0], ol: 0, cast: false }); }
      tubeBetween(U, V(-.1, .14, 1.12), V(.1, .14, 1.12), .022, gm, 0); } },
  edison: { hipY: .86, headY: .3, headR: .2, neckY: .58, neckR: .07, shX: .26, shY: .54, armR: .07, upL: .33, loL: .3, handR: .075, legX: .11, legR: .085, thL: .43, shL: .41,
    top: 0x2d3142, bottom: 0x2d3142, shoe: 0x1c1820, hair: 0x4a3526, iris: '#5a6a7a', irisD: '#25303a', eyeR: .2, browT: .065, noseR: .16, skull: [1, 1.03, .97], blush: 'rgba(255,120,130,.22)', cuff: 0xffffff,
    torso(ch, o, top) { suitTorso(ch, o, o.top, '#f7f7f2', '#15121c', '#3b4058', 'bow', 1.05); },
    hairFn(U, o) { const hm = M(o.hair); mesh(new THREE.SphereGeometry(1.06, 40, 20, 0, TAU, 0, 1.12), hm, [0, .03, 0], U, { ol: .04, rot: [-.3, 0, 0] });
      mesh(new THREE.SphereGeometry(1.05, 32, 18, Math.PI + .2, Math.PI - .4, .3, 1.5), hm, [0, 0, 0], U, { ol: .04 });
      mesh(new THREE.SphereGeometry(.5, 16, 12), hm, [-.25, .85, .45], U, { scale: [1.2, .42, .6], rot: [.4, 0, .25], ol: .03 });
      for (const s of [1, -1]) mesh(new THREE.SphereGeometry(.22, 14, 10), M(0x8d8d96), [s * .93, .3, -.15], U, { scale: [.5, 1, .9], ol: .025 }); } },
  tesla: { hipY: .95, headY: .31, headR: .19, neckY: .6, neckR: .065, shX: .25, shY: .56, armR: .065, upL: .36, loL: .33, handR: .07, legX: .1, legR: .078, thL: .47, shL: .45,
    top: 0x23263a, bottom: 0x23263a, shoe: 0x141018, hair: 0x18121e, iris: '#7a8aa0', irisD: '#2a3446', eyeR: .19, eyeY: .14, skull: [.96, 1.08, .96], noseR: .15, noseS: [.85, 1.1, .9], mouthTilt: .1, browT: .055, blush: 'rgba(255,120,130,.18)', cuff: 0xffffff,
    torso(ch, o, top) { suitTorso(ch, o, o.top, '#fafafa', '#6a2a3c', '#30354f', 'tie', .95); mesh(new THREE.CylinderGeometry(.075, .08, .08, 14), M(0xfafafa), [0, .66 * (o.torsoH || 1), 0], ch, { ol: .005 }); },
    hairFn(U, o) { const hm = M(o.hair); for (const s of [1, -1]) mesh(new THREE.SphereGeometry(1.065, 32, 18, s > 0 ? Math.PI / 2 + .06 - Math.PI : Math.PI / 2 + .06, Math.PI - .12, 0, 1.25), hm, [0, .03, 0], U, { ol: .04, rot: [-.28, 0, 0] });
      mesh(new THREE.SphereGeometry(1.05, 32, 18, Math.PI + .2, Math.PI - .4, .3, 1.45), hm, [0, 0, 0], U, { ol: .04 });
      for (const s of [1, -1]) mesh(new THREE.SphereGeometry(.13, 12, 8), hm, [s * .15, -.29, .95], U, { scale: [1.5, .38, .5], rot: [0, 0, s * .25], ol: .02 }); } },
  westing: { hipY: .84, headY: .3, headR: .21, neckY: .58, neckR: .08, shX: .29, shY: .54, armR: .078, upL: .32, loL: .29, handR: .08, legX: .13, legR: .095, thL: .42, shL: .4,
    top: 0x4a3f3a, bottom: 0x3a3330, shoe: 0x1c1820, hair: 0xd8d8dc, browCol: 0xcfcfd6, iris: '#5a6a7a', irisD: '#25303a', eyeR: .2, noseR: .17, noseY: -.08, mouthTilt: .2, blush: 'rgba(255,120,130,.35)', cuff: 0xffffff,
    torso(ch, o, top) { suitTorso(ch, o, o.top, '#f8f8f4', '#7a2a2a', '#5a4e48', 'tie', 1.28); },
    hairFn(U, o) { const hm = M(o.hair); mesh(new THREE.SphereGeometry(1.06, 40, 20, 0, TAU, 0, 1.0), hm, [0, .05, 0], U, { ol: .04, rot: [-.45, 0, 0] });
      mesh(new THREE.SphereGeometry(1.05, 32, 18, Math.PI + .2, Math.PI - .4, .4, 1.4), hm, [0, 0, 0], U, { ol: .04 });
      for (const s of [1, -1]) mesh(new THREE.SphereGeometry(.25, 14, 10), hm, [s * .25, -.3, .92], U, { scale: [1.5, .62, .6], rot: [0, 0, s * .5], ol: .025 }); } },
  worker: { hipY: .82, headY: .3, headR: .2, neckY: .56, neckR: .07, shX: .26, shY: .54, armR: .068, upL: .31, loL: .29, handR: .075, legX: .11, legR: .082, thL: .41, shL: .39,
    top: 0xe9e4d4, bottom: 0x4a4f63, shoe: 0x2c2230, hair: 0x7a4a2a, iris: '#6b4a2a', irisD: '#2e1c10', eyeR: .21, blush: 'rgba(255,120,130,.3)',
    torso(ch, o, top) { suitTorso(ch, o, 0x6b4a33, '#e9e4d4', null, '#5a3d2a', 'vest', 1.05); },
    hairFn(U, o) { mesh(new THREE.SphereGeometry(1.07, 32, 16, 0, TAU, 0, 1.15), M(o.hair), [0, .02, 0], U, { ol: .04, rot: [-.25, 0, 0] });
      mesh(new THREE.SphereGeometry(1.1, 32, 12, 0, TAU, 0, .95), M(0x5a6070), [0, .08, 0], U, { ol: .04, rot: [-.15, 0, 0] }); mesh(new THREE.SphereGeometry(.62, 20, 8), M(0x4a5060), [0, .52, .78], U, { scale: [1, .12, .7], rot: [.15, 0, 0], ol: .02 }); } },
};
// варианты исторических персонажей
CHAR_DEF.newsboy = Object.assign({}, CHAR_DEF.tema, { top: 0x6b7a8f, bottom: 0x5a4a3a, shoe: 0x3a2a20, sole: 0x2a1a10, hair: 0x5a3a22, iris: '#5a6a7a', irisD: '#25303a', cuff: 0x6b7a8f,
  torso(ch, o, top) { suitTorso(ch, o, o.top, '#f2efe6', null, '#56657a', 'vest', .92); },
  hairFn(U, o) { const hm = M(o.hair); mesh(new THREE.SphereGeometry(1.06, 32, 16, 0, TAU, 0, 1.25), hm, [0, .02, 0], U, { ol: .04, rot: [-.25, 0, 0] });
    mesh(new THREE.SphereGeometry(1.1, 32, 12, 0, TAU, 0, 1.0), M(0x8a7a5a), [0, .1, 0], U, { ol: .04, rot: [-.2, 0, 0] }); mesh(new THREE.SphereGeometry(.65, 20, 8), M(0x7a6a4a), [0, .5, .8], U, { scale: [1, .12, .7], rot: [.2, 0, 0], ol: .02 }); } });
CHAR_DEF.friend = Object.assign({}, CHAR_DEF.edison, { top: 0x5a4a6a, bottom: 0x4a3f55, hair: 0xb07a3a, browCol: 0x8a5a2a, iris: '#4a7a5a', irisD: '#1e3a28',
  torso(ch, o, top) { suitTorso(ch, o, o.top, '#f2efe6', '#2a4a3a', '#4a3d5a', 'tie', 1.05); } });
CHAR_DEF.teslaOld = Object.assign({}, CHAR_DEF.tesla, { hair: 0xc8c8d0, browCol: 0xa8a8b0, top: 0x3a3a48, bottom: 0x3a3a48,
  torso(ch, o, top) { suitTorso(ch, o, o.top, '#f2efe6', '#3a2a3a', '#46465a', 'tie', .95); } });
CHAR_DEF.edisonOld = Object.assign({}, CHAR_DEF.edison, { hair: 0xe8e8ec, browCol: 0xd0d0d8 });
CHAR_DEF.mom = Object.assign({}, CHAR_DEF.zina, { top: 0x7a5a9a, bottom: 0x4a3a6a, hair: 0x5a3a22,
  hairFn(U, o) { const hm = M(o.hair); mesh(new THREE.SphereGeometry(1.07, 40, 20, 0, TAU, 0, 1.35), hm, [0, .02, 0], U, { ol: .04, rot: [-.2, 0, 0] });
    mesh(new THREE.SphereGeometry(1.06, 32, 20, Math.PI + .1, Math.PI - .2, .3, 1.6), hm, [0, 0, 0], U, { ol: .04 }); mesh(new THREE.SphereGeometry(.42, 16, 12), hm, [0, .55, -.95], U, { ol: .03 }); } });
// Колбик — живая колба: стекло, жидкость, лицо на стекле, тонкие ручки в белых перчатках
function makeKolbik() {
  const root = new THREE.Group(), body = grp(root, [0, .22, 0]), chest = grp(body);
  const glass = MB(0xeefbff, { transparent: true, opacity: .3, depthWrite: false });
  const fl = lathe([[0, -.3], [.18, -.27], [.28, -.16], [.31, 0], [.28, .15], [.18, .25], [.085, .3], [.08, .48], [.1, .5], [.1, .53], [.07, .53], [0, .53]], glass, chest, [0, .3, 0], { ol: 0, seg: 48 });
  fl.renderOrder = 3; fl.castShadow = false;
  const liq = M(0x2ec4b6), lg = grp(chest, [0, .3, 0]);
  mesh(new THREE.SphereGeometry(.285, 36, 18, 0, TAU, 1.42, Math.PI - 1.42), liq, [0, 0, 0], lg, { ol: 0 });
  mesh(new THREE.CircleGeometry(.284 * Math.sin(1.42), 36), M(0x7fe3d8), [0, .285 * Math.cos(1.42), 0], lg, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  mesh(new THREE.CylinderGeometry(.075, .065, .1, 16), M(0xc08a52), [0, .87, 0], chest, { ol: .01 });
  const bubbles = []; for (let i = 0; i < 6; i++) bubbles.push(mesh(new THREE.SphereGeometry(.018 + hh(i) * .015, 8, 6), MB(0xdffcff), [(hh(i + 3) - .5) * .3, .2, (hh(i + 7) - .5) * .2 + .1], lg, { ol: 0, cast: false }));
  const o = { headR: .3, skin: 0xd8f4ff, lidCol: 0xc8ecff, noEars: 1, noseR: .001, eyeR: .2, eyeX: .34, eyeY: .3, eyeZ: .82, iris: '#2c2a6a', irisD: '#120f3a', browCol: 0x1d1340, browT: .03, browUp: .1, blush: 'rgba(255,110,150,.55)' };
  const head = makeHead(chest, o); head.H0.position.y = .3; head.skull.material = new THREE.MeshBasicMaterial({ visible: false }); head.skull.userData.ol.visible = false; head.skull.castShadow = false;
  const ao = { shX: .3, shY: .3, armR: .016, upL: .2, loL: .18, handR: .06, olW: .008, skin: 0x1d1340, glove: 0xffffff, sleeveFull: 1, sleeve: 0x1d1340 };
  const arms = [1, -1].map(s => makeArm(chest, ao, s, M(0x1d1340)));
  const legs = [1, -1].map(s => { const hip = grp(body, [s * .1, .02, 0]); mesh(new THREE.CylinderGeometry(.018, .018, .2, 8), M(0x1d1340), [0, -.1, 0], hip, { ol: .006 });
    const kn = grp(hip, [0, -.2, 0]), ft = grp(kn); mesh(new THREE.SphereGeometry(.07, 14, 10), M(0x3d63d8), [0, -.01, .04], ft, { scale: [1, .6, 1.5], ol: .008 }); return { hip, kn, ft, s }; });
  root.userData = { kind: 'kolbik', o, body, chest, neck: chest, head, arms, legs, props: {}, bubbles, liq: lg };
  return root;
}
// ---------- позы рук (правая рука; левая зеркалится) ----------
// [наклон вперёд x, отведение в сторону, поворот, сгиб локтя]
const ARM = {
  rest: [.08, .1, 0, -.22], relax: [.0, .14, .2, -.4], hips: [.55, .95, 1.2, -1.75], open: [-.75, .45, .6, -.75], open2: [-1.0, .6, .4, -.5],
  point: [-1.45, .12, .1, -.08], pointUp: [-2.75, .15, 0, -.15], wave: [-2.6, .45, 0, -.7], chin: [-1.1, -.25, .5, -2.35], cross: [-.65, -.38, .8, -1.95],
  shrug: [-.3, .7, .3, -1.5], cheeks: [-1.55, .02, .45, -2.45], fist: [-2.85, .35, 0, -.55], hold: [-.85, .08, .25, -1.15], back: [.35, .2, -.3, -.6],
  heart: [-1.2, .15, .6, -1.9], count: [-1.3, .25, .45, -1.4], stop: [-1.55, .2, .1, -.9], scratch: [-2.3, .45, .9, -2.3], beat: [-.95, .3, .4, -1.15],
};
const ease3 = k => k * k * (3 - 2 * k);
function lerpArm(a, b, k) { return a.map((v, i) => mix(v, b[i], k)); }
function setArm(ch, side, p) { const A = ch.userData.arms[side === 'R' ? 1 : 0], s = side === 'R' ? -1 : 1;
  A.sh.rotation.set(p[0], -s * p[2] * .6, s * p[1]); A.el.rotation.set(p[3], 0, 0); A.hand.rotation.set(0, 0, 0); }
// ---------- лицо на кадр ----------
function setFace(ch, f) {
  const u = ch.userData, hd = u.head, em = EMO[f.emo || 'talk'] || EMO.talk;
  // рот
  let mname = f.mouth || em.rest;
  if (f.lvl !== undefined && f.lvl > .1) { const L = f.lvl < .34 ? 0 : f.lvl < .68 ? 1 : 2; mname = em.talk[L]; if (L > 0 && f.vow === 1) mname = L === 2 ? 'O' : 'talkS'; if (L > 0 && f.vow === 2 && em.talk[0] === 'talkS') mname = 'E'; }
  const mi = Math.max(0, MOUTHS.indexOf(mname)); hd.atlas.offset.set((mi % 4) * .25, 1 - .25 - Math.floor(mi / 4) * .25);
  // веки: моргание + эмоция
  const blink = f.blink || 0, lu = mix(f.lidU ?? em.lidU, .42, blink), ll = mix(f.lidL ?? em.lidL, -.25, blink);
  hd.eyes.forEach(e => { e.up.rotation.x = lu + (f.skew && e.s > 0 ? .2 : 0); e.lo.rotation.x = ll; });
  // брови: [подъём, «домик»(+)/«хмурость»(−)]
  const br = f.brow || em.brow;
  hd.brows.forEach(b => { b.g.position.y = b.y0 + br[0] * 1.1; b.g.rotation.z = b.s * br[1] * .38 + (f.skew && b.s > 0 ? .15 : 0); });
  // взгляд: f.gaze — мировая точка
  if (f.gaze) { const wp = f.gaze.clone(); hd.eyes.forEach(e => { const lp = e.sock.worldToLocal(wp.clone()).normalize();
    const ang = Math.acos(cl(lp.z, -1, 1)), mx = .42; if (ang > mx) { const q = new THREE.Vector3(lp.x, lp.y, 0).normalize(); lp.set(q.x * Math.sin(mx), q.y * Math.sin(mx), Math.cos(mx)); }
    e.ball.quaternion.setFromUnitVectors(V(0, 0, 1), lp); }); }
  else { const wp = hd.U.localToWorld(V(0, .05, 9)); hd.eyes.forEach(e => { const lp = e.sock.worldToLocal(wp.clone()).normalize(); e.ball.quaternion.setFromUnitVectors(V(0, 0, 1), lp); }); }
}
// голову к точке (ограничено), с наклоном
function headLook(ch, target, k = 1, roll = 0, nod = 0) {
  const u = ch.userData, n = u.neck; n.rotation.set(0, 0, 0); n.updateWorldMatrix(true, false);
  const lp = n.worldToLocal(target.clone()); lp.y -= u.o.headY ?? .3;
  const yaw = cl(Math.atan2(lp.x, lp.z), -.95, .95) * k, pitch = cl(-Math.atan2(lp.y, Math.hypot(lp.x, lp.z)), -.5, .45) * k;
  n.rotation.set(pitch + nod, yaw, roll);
}
function blinkAt(t, seed) { // детерминированное моргание: раз в 2.5–5 с, 0.14 с
  const per = 3.2 + hh(seed) * 1.6, ph = (t + hh(seed + 1) * per) % per; return ph < .14 ? Math.sin(ph / .14 * Math.PI) : 0; }
// ---------- поза целиком ----------
// p: {x, z, y, ry, lean, armR, armL ([4] или имя позы), legs: 'stand'|'sit'|['walk', фаза], look (V3), lookK, roll, nod, face{}, breathe t}
function poseChar(ch, p) {
  const u = ch.userData, o = u.o; ch.visible = true;
  ch.position.set(p.x || 0, p.y || 0, p.z || 0); ch.rotation.set(0, p.ry || 0, 0);
  const t = p.t || 0, br = Math.sin(t * 2.2 + (p.seed || 0)) * .5 + .5;
  u.body.position.y = (o.hipY || .22) + (p.bob || 0); u.body.rotation.set(0, 0, 0);
  u.chest.rotation.set((p.lean || 0) + br * .012, p.twist || 0, p.sway || 0); u.chest.scale.set(1, 1 + br * .008, 1);
  const ga = n => typeof n === 'string' ? ARM[n] : n;
  setArm(ch, 'R', ga(p.armR || 'rest')); setArm(ch, 'L', ga(p.armL || 'rest'));
  const lg = p.legs || 'stand';
  u.legs.forEach((L, i) => {
    if (lg === 'sit') { L.hip.rotation.set(-1.5, 0, (i ? -1 : 1) * .06); L.kn.rotation.set(1.45, 0, 0); L.ft.rotation.set(.05, 0, 0); }
    else if (Array.isArray(lg)) { const ph = lg[1] + (i ? Math.PI : 0), s = Math.sin(ph); L.hip.rotation.set(-s * .45, 0, 0); L.kn.rotation.set(Math.max(0, Math.sin(ph + 1.2)) * .7, 0, 0); L.ft.rotation.set(s * .2, 0, 0); }
    else { L.hip.rotation.set(0, 0, (i ? -1 : 1) * .035); L.kn.rotation.set(0, 0, 0); L.ft.rotation.set(0, 0, 0); }
  });
  if (lg === 'sit') u.body.position.y = (p.seatY ?? .45) + .02;
  if (Array.isArray(lg)) u.body.position.y += Math.abs(Math.cos(lg[1])) * .025;
  ch.updateMatrixWorld(true);
  if (p.look) headLook(ch, p.look, p.lookK ?? 1, p.roll || 0, p.nod || 0); else u.neck.rotation.set(p.nod || 0, p.headYaw || 0, p.roll || 0);
  ch.updateMatrixWorld(true);
  setFace(ch, Object.assign({ gaze: p.gaze || p.look }, p.face || {}));
  if (u.bubbles) u.bubbles.forEach((b, i) => { const ph = (t * .35 + hh(i)) % 1; b.position.y = -.25 + ph * .5; b.position.x = (hh(i + 3) - .5) * .3 + Math.sin(t * 3 + i) * .02; b.visible = ph < .9; });
}
