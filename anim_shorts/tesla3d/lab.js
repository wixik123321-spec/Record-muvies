// Лаборатория профессора Пробиркина: вечер, свет выбило. Экран проектора (фото), доска-табло со счётом, розетка, щиток.
const LAB = {};
function buildLab() {
  const L = grp(scene); OBJ.lab = L;
  const floorT = plankFloor('#c98d55', '#a86c3c', 5);
  mesh(new THREE.PlaneGeometry(12, 9), M(0xffffff, { map: floorT }), [0, 0, -.3], L, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const wallT = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#b9a6e6'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.18)';
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.beginPath(); g.arc(i * 64 + (j % 2) * 32 + 16, j * 64 + 32, 9, 0, TAU); g.fill(); }
    g.fillStyle = '#8f7cc8'; g.fillRect(0, h * .72, w, h * .28); g.fillStyle = '#6f5ca8'; g.fillRect(0, h * .72, w, 10); });
  wallT.wrapS = wallT.wrapT = THREE.RepeatWrapping; wallT.repeat.set(4, 1);
  const wm = M(0xffffff, { map: wallT });
  mesh(new THREE.BoxGeometry(12, 3.6, .2), wm, [0, 1.8, -3.7], L, { ol: 0 });
  const wl = mesh(new THREE.BoxGeometry(.2, 3.6, 9), M(0xffffff, { map: wallT }), [-5.6, 1.8, -.3], L, { ol: 0 }); wl.material.map.repeat.set(3, 1);
  mesh(new THREE.BoxGeometry(.2, 3.6, 9), M(0xffffff, { map: wallT }), [5.6, 1.8, -.3], L, { ol: 0 });
  mesh(new THREE.BoxGeometry(12, .12, .1), M(0x6b4a33), [0, .06, -3.58], L, { ol: .01 });
  mesh(new THREE.PlaneGeometry(12, 9.4), M(0x8f7cc8), [0, 3.6, -.3], L, { rot: [Math.PI / 2, 0, 0], ol: 0, cast: false });
  for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(12, .14, .2), M(0x6f5ca8), [0, 3.53, -3.4 + i * 2], L, { ol: 0, cast: false });
  // окно слева: ночное небо, луна
  const winT = canvasTex(512, 640, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0b1240'); gr.addColorStop(1, '#2b2a6e'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff'; for (let i = 0; i < 60; i++) { g.globalAlpha = .4 + hh(i) * .6; g.fillRect(hh(i + 1) * w, hh(i + 2) * h * .7, 3, 3); } g.globalAlpha = 1;
    g.fillStyle = '#fff4c8'; g.beginPath(); g.arc(w * .68, h * .26, 52, 0, TAU); g.fill(); g.fillStyle = '#0b1240'; g.beginPath(); g.arc(w * .68 + 26, h * .26 - 12, 46, 0, TAU); g.fill();
    g.fillStyle = '#141a3a'; for (let i = 0; i < 9; i++) { const bw = 40 + hh(i + 9) * 50, bh = 60 + hh(i + 19) * 160; g.fillRect(i * 60 - 10, h - bh, bw, bh); } });
  const win = grp(L, [-5.48, 1.75, -.9]);
  mesh(new THREE.PlaneGeometry(1.5, 1.9), MB(0xffffff, { map: winT }), [0, 0, 0], win, { rot: [0, Math.PI / 2, 0], ol: 0, cast: false });
  for (const [a, b, c, d] of [[0, .99, 1.7, .1], [0, -.99, 1.7, .12], [0, 0, .08, 1.95], [0, 0, 1.6, .06]]) mesh(new THREE.BoxGeometry(.12, d, c), M(0xf2efe6), [.02, b, 0], win, { ol: .01 });
  for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.22, .3, 2.3, 12, 1, true, 0, Math.PI), M(0xe85d75, { side: THREE.DoubleSide }), [.15, -.05, s * .95], win, { rot: [0, Math.PI / 2, 0], ol: 0 });
  // экран проектора
  const scr = grp(L, [.9, 1.95, -3.58]); LAB.scr = scr;
  mesh(new THREE.BoxGeometry(3.3, 1.95, .06), M(0x2c2236), [0, 0, 0], scr, { ol: .015 });
  LAB.screenMat = MB(0x3a3550); mesh(new THREE.PlaneGeometry(3.14, 1.8), LAB.screenMat, [0, 0, .035], scr, { ol: 0, cast: false });
  mesh(new THREE.CylinderGeometry(.06, .06, 3.5, 12), M(0x2c2236), [0, 1.03, .03], scr, { rot: [0, 0, Math.PI / 2], ol: .01 });
  LAB.photoMat = MB(0xffffff, { transparent: true, opacity: 0 }); LAB.photo = mesh(new THREE.PlaneGeometry(1, 1), LAB.photoMat, [0, .12, .04], scr, { ol: 0, cast: false });
  LAB.capMat = MB(0xffffff, { transparent: true, opacity: 0 }); LAB.cap = mesh(new THREE.PlaneGeometry(2.6, .32), LAB.capMat, [0, -.72, .045], scr, { ol: 0, cast: false });
  // доска-табло
  const brd = grp(L, [-2.75, 1.85, -3.58]); LAB.board = brd;
  mesh(new THREE.BoxGeometry(2.0, 1.25, .08), M(0x8a5a33), [0, 0, 0], brd, { ol: .015 });
  LAB.boardCv = document.createElement('canvas'); LAB.boardCv.width = 1024; LAB.boardCv.height = 620; LAB.boardTex = new THREE.CanvasTexture(LAB.boardCv); LAB.boardTex.colorSpace = THREE.SRGBColorSpace;
  mesh(new THREE.PlaneGeometry(1.85, 1.1), M(0xffffff, { map: LAB.boardTex }), [0, 0, .045], brd, { ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(1.9, .05, .1), M(0x8a5a33), [0, -.6, .07], brd, { ol: .008 });
  // стол
  const tb = grp(L, [0, 0, -.75]); LAB.table = tb;
  mesh(new THREE.BoxGeometry(2.8, .09, 1.0), M(0xa86c3c), [0, .8, 0], tb, { ol: .02 });
  for (const [a, b] of [[-1.3, -.42], [1.3, -.42], [-1.3, .42], [1.3, .42]]) mesh(new THREE.CylinderGeometry(.045, .045, .78, 10), M(0x7a4a2a), [a, .39, b], tb, { ol: .012 });
  // на столе: фонарь, проектор Колбика, свеча, чашки, колбы
  const lan = grp(tb, [1.0, .85, .05]); LAB.lantern = lan;
  mesh(new THREE.BoxGeometry(.22, .3, .18), M(0x2f8f6a), [0, .15, 0], lan, { ol: .012 }); LAB.lanFace = mesh(new THREE.PlaneGeometry(.17, .2), MB(0x555555), [0, .15, .092], lan, { ol: 0, cast: false });
  mesh(new THREE.TorusGeometry(.08, .015, 6, 16, Math.PI), M(0x1d1340), [0, .3, 0], lan, { ol: 0 }); LAB.lanHalo = halo(lan, [0, .15, .12], 0xfff1c8, 1.2, 0);
  const pj = grp(tb, [.05, .85, .2], [0, -.25, 0]); LAB.proj = pj;
  mesh(new THREE.BoxGeometry(.32, .16, .26), M(0x3d63d8), [0, .08, 0], pj, { ol: .012 }); mesh(new THREE.CylinderGeometry(.05, .06, .08, 14), M(0x1d1340), [0, .09, -.16], pj, { rot: [Math.PI / 2, 0, 0], ol: .006 });
  LAB.lens = halo(pj, [0, .09, -.21], 0xcfe8ff, .5, 0);
  const cnd = grp(tb, [-.95, .85, .15]); LAB.candle = cnd;
  mesh(new THREE.CylinderGeometry(.1, .12, .03, 14), M(0xd4af37), [0, .015, 0], cnd, { ol: .006 }); mesh(new THREE.CylinderGeometry(.035, .035, .2, 12), M(0xfff6e6), [0, .13, 0], cnd, { ol: .006 });
  LAB.flame = mesh(new THREE.SphereGeometry(.025, 10, 8), MB(0xffc94a), [0, .26, 0], cnd, { scale: [1, 1.9, 1], ol: 0, cast: false }); LAB.flameHalo = halo(cnd, [0, .27, 0], 0xffb347, .7, 0);
  for (const [a, c] of [[-.45, 0xe63946], [-.2, 0xffd23f]]) { mesh(new THREE.CylinderGeometry(.05, .04, .09, 14), M(c), [a, .895, .25], tb, { ol: .006 }); }
  [[.55, 0xff5fa2, .2], [.7, 0x2ec4b6, .14], [-1.25, 0x8b5cf6, .17]].forEach(([a, c, hgt], i) => { lathe([[0, 0], [.07, 0], [.08, .05], [.06, .1], [.025, .14], [.025, hgt + .05], [0, hgt + .05]], new THREE.MeshBasicMaterial({ color: 0xeaf8ff, transparent: true, opacity: .45, depthWrite: false }), tb, [a, .845, -.3], { ol: .006 });
    mesh(new THREE.SphereGeometry(.06, 12, 8, 0, TAU, 1.2, 2), MB(c), [a, .9, -.3], tb, { ol: 0 }); });
  LAB.phone = grp(tb, [1.35, .85, -.32]); mesh(new THREE.BoxGeometry(.09, .012, .17), M(0x1d1340), [0, .006, 0], LAB.phone, { ol: .004 });
  LAB.phoneScr = mesh(new THREE.PlaneGeometry(.075, .15), MB(0x3a6aff), [0, .013, 0], LAB.phone, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  // розетка и шнур
  const so = grp(L, [2.35, .5, -3.58]); LAB.socket = so; mesh(new THREE.BoxGeometry(.16, .16, .03), M(0xf4f1ea), [0, 0, .015], so, { ol: .006 });
  for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.012, .012, .01, 8), MB(0x1d1340), [s * .03, 0, .032], so, { rot: [Math.PI / 2, 0, 0], ol: 0 });
  wire(L, V(2.35, .5, -3.5), V(1.4, .86, -1.05), .5, .008, 0xf4f1ea);
  // щиток с пробками (правая стена)
  const fb = grp(L, [5.47, 1.55, .4]); LAB.fuse = fb; mesh(new THREE.BoxGeometry(.08, .6, .45), M(0x9aa3b5), [0, 0, 0], fb, { ol: .01 });
  for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.045, .045, .08, 12), M(0xf4f1ea), [-.06, .1, s * .1], fb, { rot: [0, 0, Math.PI / 2], ol: .005 });
  // полки с колбами справа
  const sh = grp(L, [3.9, 0, -3.35]);
  for (const yy of [.9, 1.55, 2.2]) mesh(new THREE.BoxGeometry(2.2, .06, .5), M(0x8a5a33), [0, yy, 0], sh, { ol: .01 });
  for (let i = 0; i < 12; i++) { const yy = [.93, 1.58, 2.23][i % 3], xx = -.9 + Math.floor(i / 3) * .6 + (i % 3) * .07, c = [0xff5fa2, 0x2ec4b6, 0xffd23f, 0x8b5cf6, 0x3d63d8][i % 5];
    lathe([[0, 0], [.09, 0], [.1, .06], [.07, .14], [.03, .18], [.03, .28], [0, .28]], new THREE.MeshBasicMaterial({ color: 0xeaf8ff, transparent: true, opacity: .4, depthWrite: false }), sh, [xx, yy, .05], { ol: .006 });
    mesh(new THREE.SphereGeometry(.075, 10, 8, 0, TAU, 1.1, 2.04), M(c), [xx, yy + .07, .05], sh, { ol: 0 }); }
  for (let i = 0; i < 5; i++) mesh(new THREE.BoxGeometry(.12, .3 + hh(i) * .1, .22), M([0xe63946, 0x3d63d8, 0xffd23f, 0x2ec4b6, 0xff8a2a][i]), [-.8 + i * .14, 2.38, 0], sh, { ol: .008 });
  // ковёр, растение, потолочная лампа, дверь слева
  mesh(new THREE.CircleGeometry(2.2, 40), M(0xe85d75), [-.4, .005, .9], L, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.RingGeometry(1.95, 2.05, 40), M(0xffd23f), [-.4, .008, .9], L, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const pl = grp(L, [4.6, 0, 1.6]); mesh(new THREE.CylinderGeometry(.28, .22, .5, 14), M(0xe2701c), [0, .25, 0], pl, { ol: .015 });
  for (let i = 0; i < 6; i++) { const a = i * TAU / 6; mesh(new THREE.SphereGeometry(.32, 10, 8), M(0x3fa34d), [Math.cos(a) * .25, .75 + hh(i) * .3, Math.sin(a) * .25], pl, { scale: [.5, 1.2, .5], rot: [Math.sin(a) * .4, 0, Math.cos(a) * .4], ol: .015 }); }
  const cl0 = grp(L, [0, 3.6, -.75]); mesh(new THREE.CylinderGeometry(.008, .008, .7, 6), MB(0x1d1340), [0, -.35, 0], cl0, { ol: 0 });
  mesh(new THREE.ConeGeometry(.35, .3, 20, 1, true), M(0x2ec4b6, { side: THREE.DoubleSide }), [0, -.82, 0], cl0, { ol: 0 }); LAB.ceilBulb = bulb(cl0, [0, -.95, 0], 1.1);
  const dr = grp(L, [-5.48, 0, 2.2]); mesh(new THREE.BoxGeometry(.08, 2.3, 1.1), M(0x8a5a33), [0, 1.15, 0], dr, { ol: .012 }); mesh(new THREE.SphereGeometry(.05, 8, 6), M(0xd4af37), [.06, 1.1, -.4], dr, { ol: .005 });
  // свет
  LAB.hemi = new THREE.HemisphereLight(0xfff4e6, 0x7a6aa8, 1.0); L.add(LAB.hemi);
  LAB.key = new THREE.DirectionalLight(0xfff2dc, 1.0); LAB.key.position.set(3, 5, 5); LAB.key.target.position.set(0, 1, 0); L.add(LAB.key, LAB.key.target);
  LAB.key.castShadow = true; LAB.key.shadow.mapSize.set(2048, 2048); Object.assign(LAB.key.shadow.camera, { left: -7, right: 7, top: 6, bottom: -4, near: 1, far: 20 }); LAB.key.shadow.bias = -.0005; LAB.key.shadow.normalBias = .03;
  LAB.moon = new THREE.DirectionalLight(0x8aa0ff, .6); LAB.moon.position.set(-6, 3, 1); L.add(LAB.moon);
  LAB.lanL = new THREE.PointLight(0xffe2b0, 0, 9, 1.3); LAB.lanL.position.set(1.0, 1.2, -.55); L.add(LAB.lanL);
  LAB.candL = new THREE.PointLight(0xffa040, 0, 6, 1.5); LAB.candL.position.set(-.95, 1.15, -.6); L.add(LAB.candL);
  LAB.scrL = new THREE.PointLight(0xbfd8ff, 0, 7, 1.4); LAB.scrL.position.set(.9, 1.8, -2.6); L.add(LAB.scrL);
  LAB.ceilL = new THREE.PointLight(0xfff0d0, 0, 12, 1.2); LAB.ceilL.position.set(0, 2.6, -.6); L.add(LAB.ceilL);
  // луч проектора
  LAB.beam = new THREE.Mesh(new THREE.ConeGeometry(1.0, 1, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  LAB.beam.renderOrder = 7; L.add(LAB.beam);
  drawBoard([0, 0], -1);
}
// счёт на доске: [Тесла, Эдисон]; hl — чья колонка подсвечена
let BOARD_KEY = '';
function drawBoard(sc, hl, chalk = 1) {
  const key = sc.join() + hl + chalk; if (key === BOARD_KEY) return; BOARD_KEY = key;
  const g = LAB.boardCv.getContext('2d'), w = 1024, h = 620; g.fillStyle = '#2f5e46'; g.fillRect(0, 0, w, h);
  g.globalAlpha = .08; g.fillStyle = '#fff'; for (let i = 0; i < 60; i++) g.fillRect(hh(i) * w, hh(i + 7) * h, 90, 6); g.globalAlpha = 1;
  const f = v => (v % 1 ? (Math.floor(v) ? Math.floor(v) + '½' : '½') : String(v));
  txt(g, 'СЧЁТ', w / 2, 70, 64, '#f4f1ea', { w: 900 });
  g.strokeStyle = '#f4f1ea'; g.lineWidth = 6; g.beginPath(); g.moveTo(w / 2, 130); g.lineTo(w / 2, 590); g.stroke();
  [['ТЕСЛА', '#ffe8a0'], ['ЭДИСОН', '#bfe3ff']].forEach(([n, c], i) => { const cx = w * (.25 + i * .5);
    if (hl === i) { g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(cx - 230, 135, 460, 455); }
    txt(g, n, cx, 190, 74, c, { w: 900 }); txt(g, f(sc[i]), cx, 400, 230, '#f4f1ea', { w: 900 }); });
  LAB.boardTex.needsUpdate = true;
}
// состояние света: dark 0..1 (1 — свет выбит), lan/cand/proj 0..1
function labLights(st, t) {
  const d = st.dark, on = 1 - d;
  LAB.hemi.intensity = mix(.34, 1.15, on); LAB.hemi.color.setRGB(mix(.55, 1, on), mix(.6, .96, on), mix(1, .9, on));
  LAB.key.intensity = mix(.28, 1.1, on); LAB.key.color.setRGB(mix(.7, 1, on), mix(.75, .95, on), mix(1, .86, on));
  LAB.moon.intensity = d * .7;
  const fl = 1 + Math.sin(t * 23) * .06 + Math.sin(t * 37 + 1) * .05;
  LAB.lanL.intensity = st.lan * 9; LAB.lanHalo.material.opacity = st.lan * .9; LAB.lanFace.material.color.setRGB(mix(.33, 1, st.lan), mix(.33, .97, st.lan), mix(.33, .85, st.lan));
  LAB.candL.intensity = st.cand * 5 * fl; LAB.flame.visible = st.cand > .02; LAB.flameHalo.material.opacity = st.cand * .9 * fl; LAB.flame.scale.set(1, 1.9 * fl, 1);
  LAB.scrL.intensity = st.proj * 3; LAB.lens.material.opacity = st.proj; LAB.screenMat.color.setRGB(mix(.23, .92, st.proj), mix(.21, .95, st.proj), mix(.31, 1, st.proj));
  LAB.ceilL.intensity = on * 6; LAB.ceilBulb.userData.set(on);
  LAB.beam.material.opacity = st.proj * .07 * d;
  if (st.proj > 0) { const a = V(.05 - .21 * Math.sin(-.25), .94, -.55 - .21 * Math.cos(-.25)), b = V(.9, 2.05, -3.55), dd = b.clone().sub(a), Lg = dd.length();
    LAB.beam.position.copy(a).addScaledVector(dd, .5); LAB.beam.scale.set(1.55, Lg, .9); LAB.beam.quaternion.setFromUnitVectors(V(0, -1, 0), dd.normalize()); }
  LAB.phoneScr.material.color.setHex(st.phone ? 0x3a6aff : 0x1d1340);
}
// фото на экране: id из PH (photos.js), k — видимость 0..1
const PHT = {}, CAPT = {};
function photoTex(id) { if (PHT[id]) return PHT[id]; const t = new THREE.Texture(PHI[id]); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; t.anisotropy = 8; return PHT[id] = t; }
function capTex(s1, s2) { const k = s1 + '|' + s2; if (CAPT[k]) return CAPT[k];
  return CAPT[k] = canvasTex(1300, 160, (g, w, h) => { g.fillStyle = 'rgba(29,19,64,.92)'; rrect(g, 0, 0, w, h, 40); g.fill(); txt(g, s1, w / 2, s2 ? 58 : h / 2 + 4, 62, '#ffd23f', { w: 900 }); if (s2) txt(g, s2, w / 2, 122, 42, '#ffffff', { w: 700 }); }); }
function screenPhoto(id, k, cap1, cap2, zoom = 0) {
  if (!id || k <= 0) { LAB.photoMat.opacity = 0; LAB.capMat.opacity = 0; return; }
  const img = PHI[id], ar = img.width / img.height, maxW = 3.0, maxH = cap1 ? 1.25 : 1.7; let w = maxW, h = w / ar; if (h > maxH) { h = maxH; w = h * ar; }
  const tx = photoTex(id); if (LAB.photoMat.map !== tx) { LAB.photoMat.map = tx; LAB.photoMat.needsUpdate = true; } LAB.photoMat.opacity = k; LAB.photo.scale.set(w * (1 + zoom), h * (1 + zoom), 1); LAB.photo.position.y = cap1 ? .16 : 0;
  if (cap1) { const ct = capTex(cap1, cap2 || ''); if (LAB.capMat.map !== ct) { LAB.capMat.map = ct; LAB.capMat.needsUpdate = true; } LAB.capMat.opacity = k; } else LAB.capMat.opacity = 0;
}
