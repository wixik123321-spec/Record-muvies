// Наборы (часть 3): объяснялка «ток в трубе» и трансформатор, сцена лекции Теслы, Колорадо, лодка на радио, Уорденклиф,
// ночной город 1931 и окно с голубями, финальная объяснялка (зарядка, солнце, электромобиль, ЛЭП постоянного тока).
function blueprintTex(rep = 20) { const t = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#1b3a7a'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(160,200,255,.35)'; c.lineWidth = 2;
    for (let i = 0; i <= 8; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, h); c.stroke(); c.beginPath(); c.moveTo(0, i * 32); c.lineTo(w, i * 32); c.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; }
// ---------- объяснялка: труба-провод, электроны, пила, трансформатор, ЛЭП ----------
function buildExplain() {
  const g = grp(scene, [420, 0, 0]), S = SETS.exp = { g }; skyDome(g, 0x10204a, 0x2a4a8a, 120); setLights(g, { hi: 1.1, si: 1.4, sky: 0xd8e8ff, gnd: 0x2a3a6a, dir: [4, 10, 8], sr: 14 });
  ground(g, 120, blueprintTex(40));
  // контур «труба»: скруглённый прямоугольник 6×3, электроны — шарики по контуру
  const loop = grp(g, [0, 1.2, 0]); S.loop = loop; const path = new THREE.CurvePath(); const R = .7, A = 3, B = 1.2;
  const P = (x, y) => V(x, y, 0); path.add(new THREE.LineCurve3(P(-A + R, -B), P(A - R, -B))); path.add(new THREE.QuadraticBezierCurve3(P(A - R, -B), P(A, -B), P(A, -B + R)));
  path.add(new THREE.LineCurve3(P(A, -B + R), P(A, B - R))); path.add(new THREE.QuadraticBezierCurve3(P(A, B - R), P(A, B), P(A - R, B))); path.add(new THREE.LineCurve3(P(A - R, B), P(-A + R, B)));
  path.add(new THREE.QuadraticBezierCurve3(P(-A + R, B), P(-A, B), P(-A, B - R))); path.add(new THREE.LineCurve3(P(-A, B - R), P(-A, -B + R))); path.add(new THREE.QuadraticBezierCurve3(P(-A, -B + R), P(-A, -B), P(-A + R, -B)));
  S.path = path; const tm = new THREE.MeshBasicMaterial({ color: 0xbfe8ff, transparent: true, opacity: .28, depthWrite: false, side: THREE.DoubleSide });
  const tube = mesh(new THREE.TubeGeometry(path, 160, .22, 16, true), tm, [0, 0, 0], loop, { ol: 0, cast: false }); tube.renderOrder = 4;
  mesh(new THREE.TubeGeometry(path, 160, .235, 16, true), new THREE.MeshBasicMaterial({ color: 0x1d1340, side: THREE.BackSide }), [0, 0, 0], loop, { ol: 0, cast: false });
  S.el = []; for (let i = 0; i < 44; i++) S.el.push(mesh(new THREE.SphereGeometry(.09, 12, 8), MB(0x7fdcff), [0, 0, 0], loop, { ol: 0, cast: false }));
  S.elH = S.el.map(e => halo(e, [0, 0, 0], 0x5ac8ff, .5, .8));
  const bat = grp(loop, [-A, 0, 0]); S.bat = bat; mesh(new THREE.CylinderGeometry(.42, .42, 1.3, 20), M(0xffd23f), [0, 0, 0], bat, { ol: .02 }); mesh(new THREE.CylinderGeometry(.43, .43, .45, 20), M(0x1d1340), [0, -.45, 0], bat, { ol: .01 });
  S.batSign = signMesh(bat, ['+'], .3, .3, '#ffd23f', '#1d1340', [0, .3, .43], { border: 0, side: 0xffd23f, fs: 260, ol: 0, d: .01 });
  S.gen = grp(loop, [-A, 0, 0]); mesh(new THREE.CylinderGeometry(.55, .55, .5, 24), M(0x2ec4b6), [0, 0, 0], S.gen, { rot: [Math.PI / 2, 0, 0], ol: .02 }); S.genRot = grp(S.gen, [0, 0, .3]);
  mesh(new THREE.BoxGeometry(.8, .12, .06), M(0x1d1340), [0, 0, 0], S.genRot, { ol: 0 }); mesh(new THREE.BoxGeometry(.12, .8, .06), M(0x1d1340), [0, 0, 0], S.genRot, { ol: 0 });
  S.lamp = bulb(loop, [A, .0, 0], 3.2); S.lamp.rotation.z = -Math.PI / 2;
  // пила и бревно
  const saw = grp(g, [0, 0, -5]); S.sawSet = saw; mesh(new THREE.CylinderGeometry(.45, .45, 3, 18), M(0xb07a4a), [0, .9, 0], saw, { rot: [0, 0, Math.PI / 2], ol: .02 });
  for (const xx of [-1.2, 1.2]) mesh(new THREE.BoxGeometry(.2, .5, .9), M(0x6a4a33), [xx, .25, 0], saw, { ol: .01 });
  S.saw = grp(saw, [0, 1.45, 0]); const bs = new THREE.Shape(); bs.moveTo(-1.2, 0); for (let i = 0; i <= 24; i++) bs.lineTo(-1.2 + i * .1, i % 2 ? -.08 : 0); bs.lineTo(1.2, .35); bs.lineTo(-1.2, .35); bs.closePath();
  mesh(new THREE.ExtrudeGeometry(bs, { depth: .02, bevelEnabled: false }), M(0xc8ccd8), [0, -.2, 0], S.saw, { ol: .008 }); mesh(new THREE.BoxGeometry(.5, .35, .1), M(0xe63946), [1.4, -.05, 0], S.saw, { ol: .01 });
  S.dust = []; for (let i = 0; i < 10; i++) S.dust.push(mesh(new THREE.SphereGeometry(.03, 6, 4), M(0xe8c98a), [0, 0, 0], saw, { ol: 0, cast: false }));
  // длинная линия: станция → дома, «потери в тепло»
  const ln = grp(g, [0, 0, 6]); S.line = ln; S.lineSt = grp(ln, [-9, 0, 0]); mesh(new THREE.BoxGeometry(2, 2, 2), M(0x7a3a2a), [0, 1, 0], S.lineSt, { ol: .02 }); mesh(new THREE.CylinderGeometry(.2, .25, 2.2, 10), M(0x6a2a20), [.5, 3, 0], S.lineSt, { ol: .015 });
  S.lineSm = smoke(S.lineSt, [.5, 4.2, 0], 0x8a8a9a, 6, 1, 3);
  S.lineTube = mesh(new THREE.CylinderGeometry(.09, .09, 18, 12), MB(0xff7a3a), [0, 1.6, 0], ln, { rot: [0, 0, Math.PI / 2], ol: 0 }); S.heat = [];
  for (let i = 0; i < 10; i++) S.heat.push(halo(ln, [-8 + i * 1.8, 1.6, 0], 0xff6a2a, 1.4, 0));
  S.lineH = []; for (let i = 0; i < 5; i++) { const hs = house(ln, [-5 + i * 3.4, 0, -2.4], 1.6, 1.6, 1.8, '#f2efe6', 0x3d63d8, { win: '#3a4060', ph: .7 }); S.lineH.push(hs); }
  S.kmSign = signMesh(ln, ['≈ 1 КМ'], 2.4, .7, '#ffd23f', '#1d1340', [-3.5, 3.2, 0], { side: 0x1d1340, fs: 230 });
  // трансформатор: железное кольцо + две катушки
  const tf = grp(g, [0, 0, 14]); S.tf = tf; mesh(new THREE.TorusGeometry(1.3, .28, 12, 4), M(0x6a7088), [0, 2, 0], tf, { rot: [0, 0, Math.PI / 4], ol: .02 });
  S.coilA = grp(tf, [-.92, 2, 0]); for (let i = 0; i < 8; i++) mesh(new THREE.TorusGeometry(.42, .05, 6, 20), M(0xd88a4a), [0, -.5 + i * .14, 0], S.coilA, { rot: [Math.PI / 2, 0, 0], ol: .006 });
  S.coilB = grp(tf, [.92, 2, 0]); for (let i = 0; i < 18; i++) mesh(new THREE.TorusGeometry(.4, .025, 6, 20), M(0xe8a33a), [0, -.6 + i * .07, 0], S.coilB, { rot: [Math.PI / 2, 0, 0], ol: .004 });
  S.tfGlow = [halo(tf, [-.92, 2, .5], 0xff9a3a, 2.4, 0), halo(tf, [.92, 2, .5], 0x6ac8ff, 2.4, 0)];
  S.tfIn = signMesh(tf, ['220 В'], 1.6, .6, '#1d1340', '#ffd23f', [-2.4, 3.2, 0], { side: 0x1d1340, fs: 230 }); S.tfOut = signMesh(tf, ['110 000 В'], 2.4, .6, '#1d1340', '#6ac8ff', [2.8, 3.2, 0], { side: 0x1d1340, fs: 220 });
  S.towers = grp(g, [0, 0, 22]); for (let i = 0; i < 8; i++) { const tw = grp(S.towers, [-14 + i * 4, 0, -i * 1.5]);
    for (const s of [-1, 1]) tubeBetween(tw, V(s * .7, 0, 0), V(s * .15, 5, 0), .05, M(0x8a9ab8), .01); mesh(new THREE.BoxGeometry(2, .1, .1), M(0x8a9ab8), [0, 4.6, 0], tw, { ol: .008 });
    if (i < 7) for (const s of [-1, 1]) wire(S.towers, V(-14 + i * 4 + s * .95, 4.65, -i * 1.5), V(-10 + i * 4 + s * .95, 4.65, -(i + 1) * 1.5), .5, .02, 0xbfe8ff); }
  S.tpulse = []; for (let i = 0; i < 5; i++) S.tpulse.push(halo(S.towers, [0, 0, 0], 0x9ae0ff, 1.6, 0));
  // канат: перетягивание DC vs AC
  const tug = grp(g, [0, 0, -12]); S.tug = tug; S.rope = mesh(new THREE.CylinderGeometry(.04, .04, 6, 8), M(0xd9b27a), [0, 1.05, 0], tug, { rot: [0, 0, Math.PI / 2], ol: .008 });
  S.flag = signMesh(tug, ['ПОСТОЯННЫЙ   ⟷   ПЕРЕМЕННЫЙ'], 4.6, .5, '#ffffff', '#1d1340', [0, 2.6, -.4], { side: 0x1d1340, fs: 120 });
}
// ---------- сцена лекции: лампы светятся в руках Теслы ----------
function buildStage() {
  const g = grp(scene, [620, 0, 0]), S = SETS.stage = { g }; setLights(g, { hi: .6, si: .8, sky: 0x8a8aff, gnd: 0x201830, dir: [2, 8, 6], sr: 10 });
  mesh(new THREE.PlaneGeometry(30, 20), M(0x2a1a2a), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(10, .6, 5), M(0x6a3a22), [0, .3, -1.5], g, { ol: .02 });
  for (const s of [-1, 1]) for (let i = 0; i < 7; i++) mesh(new THREE.CylinderGeometry(.35, .35, 6, 10, 1, true, 0, Math.PI), M(0x8a1f30, { side: THREE.DoubleSide }), [s * (4.2 + i * .25), 3.3, -3.5 + i * .1], g, { ol: 0 });
  mesh(new THREE.PlaneGeometry(12, 7), M(0x3a1a2a), [0, 3.5, -4], g, { ol: 0 });
  const coil = grp(g, [2.6, .6, -2.2]); S.coil = coil; mesh(new THREE.CylinderGeometry(.35, .4, 2.2, 20), M(0xd88a4a), [0, 1.1, 0], coil, { ol: .02 });
  for (let i = 0; i < 14; i++) mesh(new THREE.TorusGeometry(.37, .015, 6, 20), M(0x8a4a2a), [0, .2 + i * .14, 0], coil, { rot: [Math.PI / 2, 0, 0], ol: 0 });
  mesh(new THREE.TorusGeometry(.6, .2, 12, 24), M(0xc8ccd8), [0, 2.4, 0], coil, { rot: [Math.PI / 2, 0, 0], ol: .015 });
  S.bolts = boltSet(g, 5); S.tube = grp(g); const tm = MB(0xd0b0ff); S.tubeM = tm; mesh(new THREE.CylinderGeometry(.05, .05, 1.0, 10), tm, [0, 0, 0], S.tube, { ol: 0, cast: false }); S.tubeH = halo(S.tube, [0, 0, 0], 0xb080ff, 2.4, 0);
  S.spot = new THREE.SpotLight(0xffffff, 30, 20, .5, .5, 1.2); S.spot.position.set(0, 9, 6); S.spot.target.position.set(0, 1, -1.5); g.add(S.spot, S.spot.target);
  S.aud = []; for (let i = 0; i < 16; i++) S.aud.push(crowdMan(g, [-6 + (i % 8) * 1.7 + (Math.floor(i / 8) % 2) * .8, 0, 3 + Math.floor(i / 8) * 1.6], [0x1d1a24, 0x2a2a3a, 0x3a2a3a][i % 3], i % 4 === 1 ? 2 : (i % 2 ? 1 : 0), 1));
  S.glow = new THREE.PointLight(0xc8a0ff, 0, 8, 1.4); g.add(S.glow);
}
// ---------- Колорадо-Спрингс: гигантская катушка, молнии, стул ----------
function buildColorado() {
  const g = grp(scene, [660, 0, 0]), S = SETS.colo = { g }; S.lt = setLights(g, { hi: .45, si: .7, sky: 0xb0c0ff, gnd: 0x3a2a20, dir: [-4, 10, 8], sr: 14 });
  const wt = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#7a5a3a'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(30,20,10,.35)'; for (let i = 0; i < 8; i++) c.fillRect(i * 32, 0, 4, h); });
  wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(6, 1);
  mesh(new THREE.PlaneGeometry(30, 24), M(0xffffff, { map: plankFloor('#8a6a4a', '#6a4a2a', 6) }), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(30, 10, .2), M(0xffffff, { map: wt }), [0, 5, -9], g, { ol: 0 }); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.2, 10, 24), M(0xffffff, { map: wt }), [s * 12, 5, 0], g, { ol: 0 });
  for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(24, .25, .25), M(0x5a3a22), [0, 9 - i * .1, -8 + i * 3.2], g, { ol: .01 });
  const cg = grp(g, [-3, 0, -3]); S.cage = cg; for (let i = 0; i < 24; i++) { const a = i * TAU / 24; mesh(new THREE.CylinderGeometry(.04, .04, 2.6, 6), M(0x8a6a4a), [Math.cos(a) * 3.2, 1.3, Math.sin(a) * 3.2], cg, { ol: .006 }); }
  for (const yy of [.2, 1.3, 2.5]) mesh(new THREE.TorusGeometry(3.2, .05, 6, 48), M(0xd88a4a), [0, yy, 0], cg, { rot: [Math.PI / 2, 0, 0], ol: .006 });
  mesh(new THREE.CylinderGeometry(.9, .9, 4.5, 24), M(0x6a4a2a), [0, 2.25, 0], cg, { ol: .02 }); for (let i = 0; i < 20; i++) mesh(new THREE.TorusGeometry(.92, .02, 6, 24), M(0xd88a4a), [0, .3 + i * .2, 0], cg, { rot: [Math.PI / 2, 0, 0], ol: 0 });
  mesh(new THREE.SphereGeometry(.7, 20, 14), M(0xc8ccd8), [0, 5.1, 0], cg, { ol: .02 });
  S.bolts = boltSet(g, 9, 0xe8f2ff); S.boltL = new THREE.PointLight(0xc8dcff, 0, 30, 1.2); S.boltL.position.set(-3, 5, -3); g.add(S.boltL);
  const ch = grp(g, [4, 0, 1.5], [0, -.5, 0]); S.chair = ch; mesh(new THREE.BoxGeometry(.6, .08, .6), M(0x5a3a22), [0, .5, 0], ch, { ol: .01 }); mesh(new THREE.BoxGeometry(.6, .7, .08), M(0x5a3a22), [0, .9, -.28], ch, { ol: .01 });
  for (const [a, b] of [[-.26, -.26], [.26, -.26], [-.26, .26], [.26, .26]]) mesh(new THREE.BoxGeometry(.06, .5, .06), M(0x4a2a18), [a, .25, b], ch, { ol: .006 });
  S.book = grp(g); mesh(new THREE.BoxGeometry(.26, .03, .2), M(0x8a1f30), [0, 0, 0], S.book, { ol: .006 });
}
// ---------- лодка на радиоуправлении в бассейне ----------
function buildPool() {
  const g = grp(scene, [700, 0, 0]), S = SETS.pool = { g }; setLights(g, { hi: .9, si: 1.4, sky: 0xffe8c8, gnd: 0x4a3a3a, dir: [3, 9, 7], sr: 12 });
  mesh(new THREE.PlaneGeometry(40, 30), M(0xffffff, { map: plankFloor('#a86a4a', '#8a5234', 6) }), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(9, .5, 5), M(0xd8d0c0), [0, .25, 0], g, { ol: .02 });
  const wt = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#3a8ad0'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(255,255,255,.3)'; c.lineWidth = 3; for (let i = 0; i < 30; i++) { const xx = hh(i) * w, yy = hh(i + 7) * h; c.beginPath(); c.arc(xx, yy, 12, 0, Math.PI); c.stroke(); } });
  wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(3, 2); S.wt = wt; mesh(new THREE.PlaneGeometry(8.4, 4.4), M(0xffffff, { map: wt }), [0, .52, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const bt = grp(g, [0, .55, 0]); S.boat = bt; const hs = new THREE.Shape(); hs.moveTo(-.6, 0); hs.lineTo(.45, 0); hs.quadraticCurveTo(.75, 0, .8, .18); hs.lineTo(-.65, .18); hs.closePath();
  const hg = new THREE.ExtrudeGeometry(hs, { depth: .4, bevelEnabled: false }); hg.translate(0, -.05, -.2); mesh(hg, M(0x2a2a36), [0, 0, 0], bt, { ol: .012 });
  mesh(new THREE.BoxGeometry(.7, .14, .34), M(0x5a5a6a), [-.05, .2, 0], bt, { ol: .01 }); for (const [xx, hgt] of [[-.3, .5], [0, .9], [.25, .5]]) mesh(new THREE.CylinderGeometry(.012, .012, hgt, 6), M(0x8a8a96), [xx, .27 + hgt / 2, 0], bt, { ol: 0 });
  S.lampB = halo(bt, [0, .75, 0], 0xffe08a, .5, 0);
  S.box = grp(g); mesh(new THREE.BoxGeometry(.3, .2, .2), M(0x5a3a22), [0, 0, 0], S.box, { ol: .008 }); mesh(new THREE.CylinderGeometry(.015, .015, .4, 6), M(0x8a8a96), [.08, .25, 0], S.box, { ol: 0 }); S.lever = mesh(new THREE.CylinderGeometry(.012, .012, .14, 6), M(0xe63946), [-.06, .15, 0], S.box, { ol: .004 });
  S.waves = []; for (let i = 0; i < 6; i++) S.waves.push(mesh(new THREE.TorusGeometry(.3, .01, 6, 30, Math.PI), MB(0xffd23f, { transparent: true }), [0, 0, 0], g, { ol: 0, cast: false }));
  S.aud = []; for (let i = 0; i < 14; i++) { const a = (i / 13 - .5) * 2.6; S.aud.push(crowdMan(g, [Math.sin(a) * 7.5, 0, Math.cos(a) * 4.8 + 1.5], [0x2a2a3a, 0x4a3a5a, 0x3a2a2a][i % 3], i % 3 === 1 ? 2 : 1, 1)); }
  // обезьянка (воображаемая)
  const mk = grp(g, [.05, .62, 0]); S.monkey = mk; const fur = M(0x8a5a33), face = M(0xf2c8a0);
  mesh(new THREE.SphereGeometry(.13, 16, 12), fur, [0, .12, 0], mk, { ol: .008 }); mesh(new THREE.SphereGeometry(.1, 14, 10), face, [0, .1, .07], mk, { scale: [1, .85, .7], ol: 0 });
  for (const s of [-1, 1]) { mesh(new THREE.SphereGeometry(.055, 10, 8), face, [s * .14, .14, 0], mk, { scale: [.5, 1, .8], ol: .006 }); mesh(new THREE.SphereGeometry(.028, 8, 6), MB(0xffffff), [s * .045, .16, .11], mk, { ol: 0 }); mesh(new THREE.SphereGeometry(.015, 6, 4), MB(0x1d1340), [s * .045, .16, .135], mk, { ol: 0 }); }
}
// ---------- Уорденклиф ----------
function buildWarden() {
  const g = grp(scene, [740, 0, 0]), S = SETS.ward = { g }; skyDome(g, 0x4a5aa8, 0xffc8a0, 160); setLights(g, { hi: 1.0, si: 1.7, sky: 0xffd8c0, gnd: 0x5a6a4a, sun: 0xffd0a0, dir: [10, 8, 8], sr: 22 });
  ground(g, 200, grassTex('#8ab86a', '#6a9a4a', 40));
  house(g, [0, 0, 2], 9, 4, 3.4, '#a85a3a', 0x6a4a4a, { flat: 1, win: '#2a3050' });
  mesh(new THREE.CylinderGeometry(.3, .35, 3, 10), M(0x8a4a3a), [0, 4.6, 2], g, { ol: .015 });
  const tw = grp(g, [0, 0, -5]); S.tower = tw; S.parts = [];
  for (let lv = 0; lv < 7; lv++) { const y0 = lv * 2.6, r0 = 3.2 - lv * .32, r1 = 3.2 - (lv + 1) * .32;
    for (let k = 0; k < 8; k++) { const a = k * TAU / 8, a2 = (k + 1) * TAU / 8; const p = grp(tw); S.parts.push({ g: p, lv });
      tubeBetween(p, V(Math.cos(a) * r0, y0, Math.sin(a) * r0), V(Math.cos(a) * r1, y0 + 2.6, Math.sin(a) * r1), .07, M(0x8a6a4a), .012);
      tubeBetween(p, V(Math.cos(a) * r0, y0, Math.sin(a) * r0), V(Math.cos(a2) * r1, y0 + 2.6, Math.sin(a2) * r1), .04, M(0x8a6a4a), .008);
      tubeBetween(p, V(Math.cos(a) * r1, y0 + 2.6, Math.sin(a) * r1), V(Math.cos(a2) * r1, y0 + 2.6, Math.sin(a2) * r1), .05, M(0x8a6a4a), .008); } }
  const dome = grp(tw, [0, 18.6, 0]); S.dome = dome; S.parts.push({ g: dome, lv: 7 });
  mesh(new THREE.SphereGeometry(3.4, 20, 10, 0, TAU, 0, Math.PI / 2), M(0x8a8a96, { wireframe: false }), [0, 0, 0], dome, { scale: [1, .55, 1], ol: .03 });
  for (let i = 0; i < 16; i++) { const a = i * TAU / 16; tubeBetween(dome, V(0, 1.85, 0), V(Math.cos(a) * 3.4, 0, Math.sin(a) * 3.4), .04, M(0x5a5a66), 0); }
  S.rays = []; for (let i = 0; i < 4; i++) { const r = mesh(new THREE.TorusGeometry(2 + i, .06, 6, 40), MB(0x9ae0ff, { transparent: true, opacity: 0 }), [0, 20, -5], g, { rot: [Math.PI / 2, 0, 0], ol: 0, cast: false }); S.rays.push(r); }
  S.bag = grp(g, [5, 0, 6]); mesh(new THREE.SphereGeometry(.5, 14, 10), M(0xc8a85a), [0, .5, 0], S.bag, { scale: [1, 1.1, 1], ol: .015 }); mesh(new THREE.CylinderGeometry(.14, .22, .25, 10), M(0xc8a85a), [0, 1.05, 0], S.bag, { ol: .01 });
  signMesh(S.bag, ['$'], .5, .5, '#c8a85a', '#1d1340', [0, .55, .5], { border: 0, side: 0xc8a85a, fs: 140, ol: 0, d: .01 }); S.coins = []; for (let i = 0; i < 6; i++) S.coins.push(mesh(new THREE.CylinderGeometry(.12, .12, .03, 14), M(0xe8c84a), [0, 0, 0], g, { rot: [Math.PI / 2, 0, 0], ol: .005 }));
}
// ---------- 1931: город выключает свет; 1943: окно отеля с голубями ----------
function buildCity31() {
  const g = grp(scene, [800, 0, 0]), S = SETS.c31 = { g }; skyDome(g, 0x060a24, 0x1a1a4a, 200); stars(g, 300, 180); setLights(g, { hi: .45, si: .4, sky: 0x8a9aff, gnd: 0x2a2040, sun: 0xa0b0ff, dir: [-6, 10, 8], sr: 40 });
  ground(g, 200, grassTex('#1a1a2a', '#14141f', 30)); S.hs = [];
  for (let i = 0; i < 70; i++) { const xx = (i % 14) * 3.4 - 22, zz = -Math.floor(i / 14) * 5 - 6, hgt = 4 + hh(i) * (Math.floor(i / 14) > 1 ? 16 : 9);
    const hs = house(g, [xx, 0, zz], 2.8, 2.8, hgt, ['#5a5a6a', '#6a5a5a', '#4a4a5a', '#7a6a5a'][i % 4], 0x2a2a36, { flat: 1, win: '#1a1e30' }); hs.userData.lit(1); hs.userData.x = xx; S.hs.push(hs); }
  S.moon = mesh(new THREE.SphereGeometry(2.2, 20, 14), MB(0xfff4c8), [18, 26, -80], g, { ol: 0 });
  // окно отеля «Нью-Йоркер», голуби
  const w = grp(g, [0, 0, 30]); S.win = w; mesh(new THREE.BoxGeometry(8, 6, .4), M(0x8a7a6a), [0, 3, 0], w, { ol: .03 });
  S.winGlass = mesh(new THREE.PlaneGeometry(2.4, 3), MB(0xffd08a), [0, 3, .21], w, { ol: 0 }); mesh(new THREE.BoxGeometry(3, .2, .9), M(0x9a8a7a), [0, 1.42, .4], w, { ol: .015 });
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.16, 3.2, .3), M(0x5a4a3a), [s * 1.25, 3, .26], w, { ol: .01 }); mesh(new THREE.BoxGeometry(2.6, .16, .3), M(0x5a4a3a), [0, 4.55, .26], w, { ol: .01 }); mesh(new THREE.BoxGeometry(.1, 3, .25), M(0x5a4a3a), [0, 3, .26], w, { ol: .006 });
  signMesh(w, ['ОТЕЛЬ', 'НЬЮ-ЙОРКЕР'], 2.4, .9, '#1d1340', '#ff6a8a', [2.8, 5.0, .25], { side: 0x1d1340 });
  S.pig = []; for (let i = 0; i < 5; i++) { const p = grp(w, [-.9 + i * .45, 1.55, .6], [0, (hh(i) - .5) * 1.6, 0]); const pm = M(i === 2 ? 0xffffff : 0x9aa0b8);
    mesh(new THREE.SphereGeometry(.12, 12, 10), pm, [0, .1, 0], p, { scale: [1, .85, 1.3], ol: .008 }); const hd = mesh(new THREE.SphereGeometry(.07, 10, 8), pm, [0, .22, .12], p, { ol: .006 });
    mesh(new THREE.ConeGeometry(.02, .06, 6), M(0xffb030), [0, .22, .2], p, { rot: [Math.PI / 2, 0, 0], ol: 0 }); mesh(new THREE.ConeGeometry(.08, .18, 6), pm, [0, .1, -.2], p, { rot: [-Math.PI / 2 - .3, 0, 0], ol: .005 });
    for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(.014, 6, 4), MB(0x1d1340), [s * .04, .24, .17], p, { ol: 0 }); S.pig.push(p); }
  S.seeds = []; for (let i = 0; i < 8; i++) S.seeds.push(mesh(new THREE.SphereGeometry(.015, 6, 4), M(0xe8c98a), [0, 0, 0], w, { ol: 0 }));
  const sn = []; for (let i = 0; i < 500; i++) sn.push([(hh(i) - .5) * 12, hh(i + 1) * 8, 30 + (hh(i + 2) - .5) * 6]); const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sn.flat(), 3));
  S.snow = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: .12, map: HALO, transparent: true, depthWrite: false })); g.add(S.snow); S.snowBase = sn;
}
// ---------- финал: телефон и зарядка, солнечная панель, электромобиль, ЛЭП постоянного тока ----------
function buildFinale() {
  const g = grp(scene, [860, 0, 0]), S = SETS.fin = { g }; skyDome(g, 0x10204a, 0x2a4a8a, 120); setLights(g, { hi: 1.1, si: 1.5, sky: 0xd8e8ff, gnd: 0x2a3a6a, dir: [4, 10, 8], sr: 16 });
  ground(g, 140, blueprintTex(46));
  const wall = grp(g, [-3, 0, -1]); mesh(new THREE.BoxGeometry(2.2, 3, .2), M(0xb9a6e6), [0, 1.5, 0], wall, { ol: .02 }); mesh(new THREE.BoxGeometry(.5, .5, .06), M(0xf4f1ea), [0, 1.4, .13], wall, { ol: .008 });
  S.chg = grp(g, [-2.6, 1.4, -.6]); mesh(new THREE.BoxGeometry(.9, .9, .7), new THREE.MeshBasicMaterial({ color: 0xf4f6fb, transparent: true, opacity: .55, depthWrite: false }), [0, 0, 0], S.chg, { ol: .015 });
  mesh(new THREE.BoxGeometry(.5, .35, .3), M(0x3d63d8), [0, .1, 0], S.chg, { ol: .008 }); mesh(new THREE.BoxGeometry(.35, .2, .2), M(0x2ec4b6), [0, -.22, 0], S.chg, { ol: .006 });
  S.wave = grp(g, [-5.2, 1.4, -.6]); S.waveIn = []; S.waveOut = [];
  for (let i = 0; i < 40; i++) S.waveIn.push(mesh(new THREE.SphereGeometry(.05, 8, 6), MB(0xffb347), [0, 0, 0], g, { ol: 0, cast: false }));
  for (let i = 0; i < 40; i++) S.waveOut.push(mesh(new THREE.SphereGeometry(.05, 8, 6), MB(0x6ac8ff), [0, 0, 0], g, { ol: 0, cast: false }));
  tubeBetween(g, V(-2.15, 1.25, -.6), V(1.2, .6, 0), .03, M(0x1d1340), 0);
  const ph = grp(g, [1.6, .3, .2], [-.6, -.4, 0]); S.phone = ph; mesh(new THREE.BoxGeometry(.9, 1.7, .1), M(0x1d1340), [0, .85, 0], ph, { ol: .015 });
  S.phScr = mesh(new THREE.PlaneGeometry(.8, 1.55), MB(0x3a6aff), [0, .85, .052], ph, { ol: 0 }); S.batBar = mesh(new THREE.PlaneGeometry(.5, .12), MB(0x5af07a), [0, .85, .055], ph, { ol: 0 });
  S.solar = grp(g, [-6, 0, -6]); for (let i = 0; i < 3; i++) { const p = grp(S.solar, [i * 2.4, 0, 0]); mesh(new THREE.BoxGeometry(2.1, .06, 1.3), M(0x1b3a9a), [0, 1.1, 0], p, { rot: [-.6, 0, 0], ol: .01 });
    for (let k = 0; k < 4; k++) mesh(new THREE.BoxGeometry(.02, .07, 1.3), MB(0x9ab8ff), [-.9 + k * .6, 1.1, 0], p, { rot: [-.6, 0, 0], ol: 0 }); mesh(new THREE.CylinderGeometry(.05, .05, 1.0, 6), M(0x8a8a96), [0, .5, .2], p, { ol: .005 }); }
  S.sun = mesh(new THREE.SphereGeometry(1.2, 20, 14), MB(0xffd23f), [-3, 7, -12], g, { ol: .03 }); halo(g, [-3, 7, -12], 0xffc040, 9, .8);
  const car = grp(g, [5, 0, -5], [0, -.6, 0]); S.car = car; mesh(new THREE.BoxGeometry(3.2, .7, 1.5), M(0xe63946), [0, .65, 0], car, { ol: .03 }); mesh(new THREE.BoxGeometry(1.7, .6, 1.4), M(0xe63946), [-.2, 1.25, 0], car, { ol: .025 });
  mesh(new THREE.BoxGeometry(1.5, .45, 1.42), MB(0x9ad0ff), [-.2, 1.27, 0], car, { ol: 0 }); for (const [a, b] of [[-1.05, -.75], [1.05, -.75], [-1.05, .75], [1.05, .75]]) mesh(new THREE.CylinderGeometry(.33, .33, .22, 18), M(0x1d1a24), [a, .33, b], car, { rot: [Math.PI / 2, 0, 0], ol: .012 });
  S.carBat = mesh(new THREE.BoxGeometry(2.2, .18, 1.2), MB(0x6ac8ff, { transparent: true, opacity: 0 }), [0, .38, 0], car, { ol: 0 }); S.carMot = halo(car, [1.05, .5, 0], 0xffb347, 1.6, 0);
  S.hv = grp(g, [0, 0, 14]); for (let i = 0; i < 10; i++) { const tw = grp(S.hv, [-18 + i * 4, 0, -i * .8]); for (const s of [-1, 1]) tubeBetween(tw, V(s * .8, 0, 0), V(s * .15, 6, 0), .06, M(0x8a9ab8), .01);
    mesh(new THREE.BoxGeometry(2.4, .12, .12), M(0x8a9ab8), [0, 5.6, 0], tw, { ol: .008 }); if (i < 9) for (const s of [-1, 1]) wire(S.hv, V(-18 + i * 4 + s * 1.1, 5.65, -i * .8), V(-14 + i * 4 + s * 1.1, 5.65, -(i + 1) * .8), .5, .025, 0x9ae0ff); }
  S.hvP = []; for (let i = 0; i < 8; i++) S.hvP.push(halo(S.hv, [0, 0, 0], 0x6ac8ff, 1.8, 0));
  S.hvSign = signMesh(S.hv, ['3 293 КМ · 1 100 000 В'], 6, .8, '#1d1340', '#6ac8ff', [0, 8, -4], { side: 0x1d1340, fs: 190 });
  signMesh(S.hv, ['СИНЬЦЗЯН'], 2.6, .6, '#ffd23f', '#1d1340', [-18, 7.2, 0], { side: 0x1d1340, fs: 200 }); signMesh(S.hv, ['АНЬХОЙ'], 2.2, .6, '#ffd23f', '#1d1340', [18, 7.2, -7.2], { side: 0x1d1340, fs: 200 });
}
// ---------- дом: мама учит маленького Эдисона ----------
function buildHome() {
  const g = grp(scene, [900, 0, 0]), S = SETS.home = { g }; setLights(g, { hi: .8, si: 1.2, sky: 0xffe8c8, gnd: 0x5a4030, dir: [-3, 7, 6], sr: 8 });
  mesh(new THREE.PlaneGeometry(16, 12), M(0xffffff, { map: plankFloor('#a8784a', '#8a5a33', 3) }), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const wt = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#d8b88a'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(160,90,60,.25)'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { c.beginPath(); c.arc(i * 32 + 16, j * 32 + 16, 5, 0, TAU); c.fill(); } });
  wt.wrapS = THREE.RepeatWrapping; wt.repeat.set(5, 1); mesh(new THREE.BoxGeometry(16, 4.5, .2), M(0xffffff, { map: wt }), [0, 2.25, -2.6], g, { ol: 0 });
  const wn = grp(g, [1.8, 1.9, -2.48]); mesh(new THREE.PlaneGeometry(1.3, 1.5), MB(0xbfe0ff), [0, 0, 0], wn, { ol: 0 }); for (const [a, b, c, d] of [[0, .78, 1.45, .1], [0, -.78, 1.45, .12], [0, 0, .08, 1.6]]) mesh(new THREE.BoxGeometry(c, d, .1), M(0xf2efe6), [a, b, .03], wn, { ol: .01 });
  mesh(new THREE.BoxGeometry(2.0, .08, 1.0), M(0x8a5a33), [0, .78, -.6], g, { ol: .02 }); for (const [a, b] of [[-.9, -1.0], [.9, -1.0], [-.9, -.2], [.9, -.2]]) mesh(new THREE.BoxGeometry(.08, .78, .08), M(0x6a4024), [a, .39, b], g, { ol: .008 });
  const bk = grp(g, [-.1, .83, -.45]); S.book = bk; for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.3, .03, .4), M(0xf2efe6), [s * .16, .02, 0], bk, { rot: [0, 0, -s * .08], ol: .006 }); mesh(new THREE.BoxGeometry(.66, .02, .44), M(0x8a1f30), [0, 0, 0], bk, { ol: .006 });
  const lp = grp(g, [.7, .82, -.8]); mesh(new THREE.CylinderGeometry(.1, .14, .2, 14), M(0xd4af37), [0, .1, 0], lp, { ol: .006 }); mesh(new THREE.CylinderGeometry(.06, .08, .25, 14), MB(0xfff0c8, { transparent: true, opacity: .6 }), [0, .32, 0], lp, { ol: .006 }); halo(lp, [0, .34, 0], 0xffc070, 1.2, .8);
  const lt = new THREE.PointLight(0xffc070, 3, 6, 1.5); lt.position.set(.7, 1.3, -.6); g.add(lt);
  for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.12, .35, .25), M([0x8a1f30, 0x2a4a6a, 0x5a6a3a, 0x6a3a5a, 0x8a6a3a][i]), [-2.8 + i * .14, 1.95, -2.35], g, { ol: .008 });
  mesh(new THREE.BoxGeometry(1.0, .05, .3), M(0x6a4024), [-2.5, 1.75, -2.38], g, { ol: .008 });
  // мысленный мотор Теслы: детали слетаются (в наборе объяснялки)
  const E = SETS.exp, mind = grp(E.g, [0, 0, -20]); E.mind = mind; E.mparts = [];
  const add = (geo, mat, pos, rot) => { const p = grp(mind); const m = mesh(geo, mat, [0, 0, 0], p, { rot, ol: .012 }); const from = V((hh(E.mparts.length) - .5) * 8, 2 + hh(E.mparts.length + 9) * 4, (hh(E.mparts.length + 3) - .5) * 6);
    E.mparts.push({ p, to: V(...pos), from }); return p; };
  const bl = new THREE.MeshBasicMaterial({ color: 0x9ae0ff, transparent: true, opacity: .55, depthWrite: false });
  add(new THREE.TorusGeometry(.95, .12, 10, 40), M(0x6a7088), [0, 2.2, 0]); for (let i = 0; i < 6; i++) { const a = i * TAU / 6; add(new THREE.CylinderGeometry(.16, .16, .36, 14), M(i % 2 ? 0xd88a4a : 0xe8a33a), [Math.cos(a) * .95, 2.2 + Math.sin(a) * .95, 0], [0, 0, a + Math.PI / 2]); }
  E.rotor = add(new THREE.CylinderGeometry(.45, .45, .5, 24), M(0xc8ccd8), [0, 2.2, 0], [Math.PI / 2, 0, 0]); mesh(new THREE.BoxGeometry(.8, .1, .52), M(0x3d63d8), [0, 0, 0], E.rotor, { ol: .006 });
  add(new THREE.CylinderGeometry(.05, .05, 1.6, 10), M(0x8a8a96), [0, 2.2, 0], [Math.PI / 2, 0, 0]); add(new THREE.BoxGeometry(2.2, .2, .7), M(0x3a4a6a), [0, 1.15, 0]);
  E.mglow = halo(mind, [0, 2.2, .3], 0x9ae0ff, 3.5, 0); E.mlines = mesh(new THREE.RingGeometry(1.5, 1.53, 60), bl, [0, 2.2, -.2], mind, { ol: 0, cast: false });
}
