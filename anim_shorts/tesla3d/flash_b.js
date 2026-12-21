// Наборы-воспоминания (часть 2): парк в Будапеште, пароход, канава, кабинет Вестингауза, Чикаго-1893, Ниагара.
// ---------- Будапешт: закат, рисунок на песке ----------
function buildBudapest() {
  const g = grp(scene, [290, 0, 0]), S = SETS.buda = { g }; skyDome(g, 0x3a3a8a, 0xffa05a, 150);
  setLights(g, { hi: .9, si: 2.0, sky: 0xffc8a0, gnd: 0x5a4060, sun: 0xffb070, dir: [-10, 4, -6], sr: 14 });
  ground(g, 140, grassTex('#6aa84a', '#4a8a3a', 30));
  mesh(new THREE.CircleGeometry(4.5, 40), M(0xe8c98a), [0, .015, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.PlaneGeometry(2.4, 40), M(0xe8c98a), [0, .012, -20], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.SphereGeometry(5, 24, 12), MB(0xffd08a), [-60, 9, -60], g, { ol: 0, cast: false }); halo(g, [-60, 9, -60], 0xffa050, 50, .8);
  [[-6, -4, 1.6], [6.5, -3, 1.4], [-8, 3, 1.8], [8, 4, 1.5], [-4, -10, 1.7], [4, -12, 1.6], [-12, -8, 1.9], [12, -9, 1.7]].forEach(([a, c, s], i) => tree(g, [a, 0, c], s, i % 2 ? 0x3f8a4d : 0x5a9a4a));
  const bench = grp(g, [-3.6, 0, -2.6], [0, .6, 0]); mesh(new THREE.BoxGeometry(1.6, .08, .45), M(0x8a5a33), [0, .5, 0], bench, { ol: .01 }); mesh(new THREE.BoxGeometry(1.6, .4, .06), M(0x8a5a33), [0, .8, -.2], bench, { ol: .01 });
  for (const xx of [-.7, .7]) mesh(new THREE.BoxGeometry(.06, .5, .4), M(0x2a2430), [xx, .25, 0], bench, { ol: .006 });
  for (const [a, c] of [[-5, 2], [5, -1]]) { const lp = grp(g, [a, 0, c]); mesh(new THREE.CylinderGeometry(.05, .07, 2.6, 8), M(0x2a2430), [0, 1.3, 0], lp, { ol: .008 }); mesh(new THREE.SphereGeometry(.16, 12, 8), MB(0xfff0c8), [0, 2.7, 0], lp, { ol: .01 }); halo(lp, [0, 2.7, 0], 0xffd08a, 1.4, .7); }
  // рисунок на песке: 3 катушки по кругу + стрелка поля; раскрывается по k (draw)
  S.cv = document.createElement('canvas'); S.cv.width = S.cv.height = 1024; S.tex = new THREE.CanvasTexture(S.cv); S.tex.colorSpace = THREE.SRGBColorSpace;
  S.draw = mesh(new THREE.PlaneGeometry(3.6, 3.6), MB(0xffffff, { map: S.tex, transparent: true, depthWrite: false }), [0, .03, .4], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  S.arrow = grp(g, [0, .4, .4]); const am = MB(0xff5a3a, { transparent: true, opacity: 0 }); S.am = am;
  mesh(new THREE.CylinderGeometry(.05, .05, 1.0, 8), am, [0, 0, -.45], S.arrow, { rot: [Math.PI / 2, 0, 0], ol: 0, cast: false }); mesh(new THREE.ConeGeometry(.13, .3, 10), am, [0, 0, -1.05], S.arrow, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  S.stick = mesh(new THREE.CylinderGeometry(.015, .02, 1.0, 6), M(0x7a4a2a), [0, 0, 0], g, { ol: .006 });
  S.lastK = -1;
}
function drawSand(S, k, glow) {
  const kk = Math.round(k * 60) / 60 + (glow > .5 ? 1 : 0); if (kk === S.lastK) return; S.lastK = kk;
  const g = S.cv.getContext('2d'), w = 1024, c = w / 2; g.clearRect(0, 0, w, w); g.lineCap = 'round'; g.lineJoin = 'round';
  const col = glow > .5 ? 'rgba(255,230,140,.95)' : 'rgba(110,70,30,.8)'; g.strokeStyle = col; g.lineWidth = 14;
  const seg1 = cl(k * 3), seg2 = cl(k * 3 - 1), seg3 = cl(k * 3 - 2);
  g.beginPath(); g.arc(c, c, 330, -Math.PI / 2, -Math.PI / 2 + TAU * seg1); g.stroke();
  for (let i = 0; i < 3; i++) { if (seg2 * 3 < i + .3) break; const a = -Math.PI / 2 + i * TAU / 3, px = c + Math.cos(a) * 330, py = c + Math.sin(a) * 330;
    g.save(); g.translate(px, py); g.rotate(a); g.strokeRect(-55, -80, 110, 160); for (let j = -60; j <= 60; j += 30) { g.beginPath(); g.moveTo(-55, j); g.lineTo(55, j + 14); g.stroke(); } g.restore(); }
  if (seg3 > 0) { g.beginPath(); g.arc(c, c, 150, 0, TAU * seg3 * .8); g.stroke(); const a = TAU * seg3 * .8; g.beginPath(); g.moveTo(c + Math.cos(a) * 150, c + Math.sin(a) * 150);
    g.lineTo(c + Math.cos(a - .25) * 120, c + Math.sin(a - .25) * 120); g.moveTo(c + Math.cos(a) * 150, c + Math.sin(a) * 150); g.lineTo(c + Math.cos(a - .25) * 185, c + Math.sin(a - .25) * 185); g.stroke(); }
  S.tex.needsUpdate = true;
}
// ---------- пароход к Нью-Йорку (1884) ----------
function buildShip() {
  const g = grp(scene, [330, 0, 0]), S = SETS.ship = { g }; skyDome(g, 0x6ab0ff, 0xe8f4ff, 160); setLights(g, { dir: [8, 10, 6], sr: 16 });
  const wt = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#2f7fc4'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 3; for (let i = 0; i < 40; i++) { const xx = hh(i) * w, yy = hh(i + 9) * h; c.beginPath(); c.moveTo(xx, yy); c.quadraticCurveTo(xx + 10, yy - 5, xx + 22, yy); c.stroke(); } });
  wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(30, 30); S.wt = wt; ground(g, 300, wt);
  const sk = grp(g, [-40, 0, -70]); for (let i = 0; i < 26; i++) { const hgt = 2 + hh(i) * 6; mesh(new THREE.BoxGeometry(2.4, hgt, 2), M([0x9a8a8a, 0x8a7a7a, 0xb0a090][i % 3]), [i * 2.6, hgt / 2, hh(i + 3) * 4], sk, { ol: .02 }); }
  mesh(new THREE.BoxGeometry(80, .8, 8), M(0x6a8a5a), [20, .3, 2], sk, { ol: 0 });
  const sh = grp(g, [0, 0, 0]); S.sh = sh;
  const hs = new THREE.Shape(); hs.moveTo(-6, 0); hs.lineTo(5, 0); hs.quadraticCurveTo(7.5, 0, 8, 1.6); hs.lineTo(-6.3, 1.6); hs.closePath();
  const hg = new THREE.ExtrudeGeometry(hs, { depth: 3, bevelEnabled: false }); hg.translate(0, -.6, -1.5); mesh(hg, M(0x1d1a24), [0, 0, 0], sh, { ol: .04 });
  mesh(new THREE.BoxGeometry(14, .12, 2.95), M(0xc0392b), [.8, .1, 0], sh, { ol: 0 });
  mesh(new THREE.BoxGeometry(14.2, .1, 3.1), M(0xb08a5a), [.8, 1.05, 0], sh, { ol: .02 });
  mesh(new THREE.BoxGeometry(5, 1.2, 2.2), M(0xf2efe6), [-1, 1.7, 0], sh, { ol: .025 });
  for (const xx of [-2.4, .4]) { mesh(new THREE.CylinderGeometry(.45, .5, 2.4, 16), M(0xe8a33a), [xx, 3.4, 0], sh, { ol: .025 }); mesh(new THREE.CylinderGeometry(.47, .47, .45, 16), M(0x1d1a24), [xx, 4.4, 0], sh, { ol: .015 }); }
  S.smk = [smoke(sh, [-2.4, 4.8, 0], 0x5a5a66, 8, 1.4, 4), smoke(sh, [.4, 4.8, 0], 0x5a5a66, 8, 1.4, 4)];
  for (let i = 0; i < 24; i++) mesh(new THREE.CylinderGeometry(.025, .025, .6, 6), M(0xf2efe6), [-5.5 + i * .55, 1.4, 1.45], sh, { ol: 0 });
  mesh(new THREE.BoxGeometry(13, .05, .05), M(0xf2efe6), [.8, 1.72, 1.45], sh, { ol: .006 });
  const mast = mesh(new THREE.CylinderGeometry(.08, .1, 7, 8), M(0x6a4a33), [4.2, 4.5, 0], sh, { ol: .012 });
  S.case = grp(g); mesh(new THREE.BoxGeometry(.45, .32, .14), M(0x7a4a2a), [0, .16, 0], S.case, { ol: .01 }); mesh(new THREE.TorusGeometry(.06, .012, 6, 12, Math.PI), M(0x2a1a12), [0, .34, 0], S.case, { ol: 0 });
}
// ---------- канава: Тесла копает ----------
function buildDitch() {
  const g = grp(scene, [370, 0, 0]), S = SETS.ditch = { g }; skyDome(g, 0x7a8aa0, 0xc8d0dc, 120); setLights(g, { hi: .9, si: 1.1, sky: 0xc8d4e8, gnd: 0x4a4a55, sun: 0xd8e0ff, dir: [5, 9, 7], sr: 12 });
  const ct = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#6a6a74'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(30,30,40,.35)'; c.lineWidth = 3; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) c.strokeRect(i * 32 + (j % 2) * 16, j * 32, 32, 32); });
  ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(20, 20); ground(g, 80, ct);
  mesh(new THREE.BoxGeometry(14, .9, 1.4), MB(0x3a2a20), [0, -.43, 0], g, { ol: 0 }); mesh(new THREE.PlaneGeometry(14, 1.4), M(0x4a3426), [0, -.86, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  for (let i = 0; i < 9; i++) mesh(new THREE.SphereGeometry(.5 + hh(i) * .3, 10, 8), M(0x7a5a3a), [-6 + i * 1.5, .1, -1.4 - hh(i + 2) * .3], g, { scale: [1, .45, 1], ol: .015 });
  for (let i = 0; i < 5; i++) for (const s of [-1, 1]) house(g, [-12 + i * 6, 0, s * -9], 5, 4, 5 + hh(i + s) * 3, ['#8a5a4a', '#7a6a6a', '#9a7a5a'][i % 3], 0x3a3346, { flat: 1, ry: s > 0 ? 0 : Math.PI, win: '#4a5070' });
  S.shovel = grp(g); mesh(new THREE.CylinderGeometry(.022, .022, 1.2, 8), M(0x8a5a33), [0, .6, 0], S.shovel, { ol: .006 }); mesh(new THREE.BoxGeometry(.22, .28, .03), M(0x8a8a96), [0, -.1, 0], S.shovel, { ol: .008 });
  S.clods = []; for (let i = 0; i < 5; i++) S.clods.push(mesh(new THREE.SphereGeometry(.07, 8, 6), M(0x6a4a2a), [0, 0, 0], g, { ol: .006 }));
  S.coin = []; signMesh(g, ['2 $ В ДЕНЬ'], 1.6, .55, '#fff4d6', '#1d1340', [3.4, 1.1, -.9], { side: 0x6a4a33, fs: 200, rot: [0, -.3, 0] });
  mesh(new THREE.CylinderGeometry(.04, .04, 1.1, 6), M(0x6a4a33), [3.4, .55, -.95], g, { ol: .006 });
}
// ---------- кабинет: Вестингауз покупает патенты ----------
function buildOffice() {
  const g = grp(scene, [400, 0, 0]), S = SETS.office = { g }; setLights(g, { hi: 1.0, si: 1.5, sky: 0xfff0dc, gnd: 0x5a4030, dir: [3, 7, 6], sr: 8 });
  mesh(new THREE.PlaneGeometry(16, 12), M(0xffffff, { map: plankFloor('#7a4a2a', '#5a3420', 3) }), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const wt = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#5a7a5a'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(255,255,255,.08)'; for (let i = 0; i < 16; i++) c.fillRect(i * 16, 0, 6, h); });
  wt.wrapS = THREE.RepeatWrapping; wt.repeat.set(6, 1); mesh(new THREE.BoxGeometry(16, 4.5, .2), M(0xffffff, { map: wt }), [0, 2.25, -3], g, { ol: 0 });
  mesh(new THREE.BoxGeometry(2.6, .1, 1.2), M(0x6a3a22), [0, .9, -.6], g, { ol: .02 }); mesh(new THREE.BoxGeometry(2.4, .8, 1.0), M(0x5a3020), [0, .45, -.6], g, { ol: .02 });
  for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.4, .01, .3), M(0xf2efe6), [-.6 + i * .12, .96 + i * .01, -.5], g, { rot: [0, (hh(i) - .5) * .5, 0], ol: .003 });
  S.bag = grp(g, [.8, .95, -.6]); mesh(new THREE.SphereGeometry(.22, 14, 10), M(0xc8a85a), [0, .18, 0], S.bag, { scale: [1, 1.1, 1], ol: .012 }); mesh(new THREE.CylinderGeometry(.06, .1, .12, 10), M(0xc8a85a), [0, .42, 0], S.bag, { ol: .008 });
  signMesh(S.bag, ['$'], .2, .2, '#c8a85a', '#1d1340', [0, .2, .2], { border: 0, side: 0xc8a85a, fs: 140, ol: 0, d: .01 });
  signMesh(g, ['ПАТЕНТЫ ТЕСЛЫ', '1888'], 1.0, .44, '#fff4d6', '#1d1340', [-.3, .99, -.32], { side: 0x6a4a33, rot: [-1.25, 0, 0], d: .02 });
  const pic = grp(g, [-2.8, 2.4, -2.88]); mesh(new THREE.BoxGeometry(1.3, .9, .05), M(0xc8a85a), [0, 0, 0], pic, { ol: .01 }); mesh(new THREE.PlaneGeometry(1.15, .75), M(0x6a8aaa), [0, 0, .03], pic, { ol: 0 });
  const wl = new THREE.PointLight(0xffd08a, 2, 6, 1.5); wl.position.set(1.5, 2.2, 0); g.add(wl);
}
// ---------- Чикаго 1893: «Белый город» ночью + яйцо Колумба ----------
function buildChicago() {
  const g = grp(scene, [500, 0, 0]), S = SETS.chi = { g }; skyDome(g, 0x070b2a, 0x2a2a6a, 200); stars(g, 300, 180);
  setLights(g, { hi: .5, si: .6, sky: 0x8a9aff, gnd: 0x2a2040, sun: 0xb0c0ff, dir: [-8, 12, 10], sr: 40 });
  ground(g, 200, grassTex('#2a3a2a', '#223022', 30));
  S.water = mesh(new THREE.PlaneGeometry(14, 40), M(0x101a44, { emissive: 0x050a20 }), [0, .03, -14], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  S.lights = []; const pts = [];
  const bld = (x0, z0, w, d, h, dome) => { const b = grp(g, [x0, 0, z0]); mesh(new THREE.BoxGeometry(w, h, d), M(0xf4f1ea), [0, h / 2, 0], b, { ol: .04 });
    mesh(new THREE.BoxGeometry(w + .4, .4, d + .4), M(0xe8e4d8), [0, h + .2, 0], b, { ol: .03 });
    for (let i = 0; i < Math.floor(w / 1.3); i++) mesh(new THREE.CylinderGeometry(.18, .2, h * .7, 10), M(0xffffff), [-w / 2 + .7 + i * 1.3, h * .38, d / 2 + .3], b, { ol: .015 });
    if (dome) { mesh(new THREE.SphereGeometry(dome, 24, 12, 0, TAU, 0, Math.PI / 2), M(0xf8f4e8), [0, h + .4, 0], b, { ol: .03 }); mesh(new THREE.CylinderGeometry(dome * .9, dome * .9, 1.2, 24), M(0xf4f1ea), [0, h + .4 - .6 + .01, 0], b, { ol: .02 }); }
    for (let i = 0; i <= 24; i++) { pts.push([x0 - w / 2 + w * i / 24, h + .45, z0 + d / 2 + .25]); pts.push([x0 - w / 2 + w * i / 24, .3, z0 + d / 2 + .5]); }
    for (let i = 0; i <= 10; i++) pts.push([x0 + (i % 2 ? -1 : 1) * w / 2, h * i / 10, z0 + d / 2 + .25]);
    if (dome) for (let i = 0; i < 24; i++) { const a = i * TAU / 24; pts.push([x0 + Math.cos(a) * dome, h + .45, z0 + Math.sin(a) * dome]); for (let j = 1; j < 5; j++) pts.push([x0 + Math.cos(a) * dome * Math.cos(j * .35), h + .4 + dome * Math.sin(j * .35), z0 + Math.sin(a) * dome * Math.cos(j * .35)]); }
    return b; };
  bld(0, -38, 14, 8, 7, 4.5);
  for (let i = 0; i < 3; i++) { bld(-12, -30 + i * 10, 7, 8, 5, i === 1 ? 2.5 : 0).rotation.y = Math.PI / 2; bld(12, -30 + i * 10, 7, 8, 5, i === 1 ? 2.5 : 0).rotation.y = -Math.PI / 2; }
  for (let i = 0; i < 40; i++) { pts.push([-7, .25, -34 + i]); pts.push([7, .25, -34 + i]); }
  S.pts = lightPoints(g, pts, 0xffe6a0, 1.0); S.ptsMat = S.pts.material;
  const refl = pts.filter(p => Math.abs(p[0]) < 8 && p[2] < -30).map(p => [p[0], -p[1] * .6 + .05, p[2] + 2]); S.refl = lightPoints(g, refl, 0xffd080, .7); S.refl.material.opacity = .4;
  S.beams = []; for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(.2, 2.4, 60, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xcfe0ff, transparent: true, opacity: .06, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    b.position.set(-12 + i * 8, 30, -36); g.add(b); S.beams.push(b); }
  const st = mesh(new THREE.CylinderGeometry(.4, .5, 6, 12), M(0xd4af37), [0, 3, -20], g, { ol: .02 }); mesh(new THREE.SphereGeometry(.5, 12, 8), M(0xd4af37), [0, 6.4, -20], g, { ol: .015 });
  // павильон с яйцом Колумба (крупный план)
  const egg = grp(g, [3, 0, 8]); S.eggSet = egg;
  mesh(new THREE.CylinderGeometry(1.0, 1.1, .9, 30), M(0x6a1f3a), [0, .45, 0], egg, { ol: .02 }); S.plate = mesh(new THREE.CylinderGeometry(.75, .75, .05, 40), M(0x2a2a36), [0, .93, 0], egg, { ol: .008 });
  S.egg = grp(egg, [0, .96, 0]); mesh(new THREE.SphereGeometry(.17, 24, 16), M(0xd88a4a, { emissive: 0x2a1000 }), [0, 0, 0], S.egg, { scale: [1, 1.38, 1], ol: .01 });
  for (let i = 0; i < 6; i++) { const r = mesh(new THREE.TorusGeometry(.4 + i * .05, .012, 6, 40), MB(0x6ac8ff, { transparent: true, opacity: .0, blending: THREE.AdditiveBlending }), [0, .99, 0], egg, { rot: [Math.PI / 2, 0, 0], ol: 0, cast: false }); (S.eggRings = S.eggRings || []).push(r); }
  signMesh(egg, ['ЯЙЦО КОЛУМБА'], 1.8, .45, '#1d1340', '#ffd23f', [0, 1.65, -1.2], { side: 0x1d1340, fs: 180 });
  S.eggL = new THREE.PointLight(0xfff0c8, 4, 7, 1.4); S.eggL.position.set(1, 3, 3); egg.add(S.eggL);
  S.crowd = []; for (let i = 0; i < 12; i++) S.crowd.push(crowdMan(g, [(hh(i) - .5) * 14, 0, 2 + hh(i + 4) * 5], [0x2a2a3a, 0x4a3a5a, 0x3a2a2a][i % 3], i % 3 === 1 ? 2 : 1, .95));
}
// ---------- Ниагара: водопад, электростанция, линия в Буффало ----------
function buildNiagara() {
  const g = grp(scene, [560, 0, 0]), S = SETS.nia = { g }; S.sky = skyDome(g, 0x2a3a8a, 0xffa868, 220);
  setLights(g, { hi: .9, si: 1.7, sky: 0xffd0b0, gnd: 0x4a5040, sun: 0xffc090, dir: [12, 9, 6], sr: 40 });
  ground(g, 300, grassTex('#5a8a4a', '#4a7a3a', 40));
  const rk = M(0x8a7a6a); mesh(new THREE.BoxGeometry(40, 8, 10), rk, [0, -4 + .01, -16], g, { ol: 0 });
  const ft = canvasTex(256, 512, (c, w, h) => { c.fillStyle = '#d8f0ff'; c.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { c.fillStyle = hh(i) < .5 ? 'rgba(80,150,210,.55)' : 'rgba(255,255,255,.9)'; c.fillRect(hh(i + 1) * w, hh(i + 2) * h, 3 + hh(i + 3) * 6, 40 + hh(i + 4) * 120); } });
  ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(6, 1); S.ft = ft;
  S.fall = mesh(new THREE.CylinderGeometry(14, 14, 8, 40, 1, true, -Math.PI * .4, Math.PI * .8), MB(0xffffff, { map: ft, side: THREE.DoubleSide }), [0, -4, -28], g, { ol: 0, cast: false });
  mesh(new THREE.PlaneGeometry(60, 26), M(0x3a7ac4), [0, .02, -45], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.PlaneGeometry(60, 30), M(0x2f6ab0), [0, -7.9, -10], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  S.mist = []; for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SMOKE, color: 0xffffff, transparent: true, opacity: .5, depthWrite: false })); s.position.set((hh(i) - .5) * 24, -6, -16 + hh(i + 3) * 6); s.scale.set(6, 4, 1); g.add(s); S.mist.push(s); }
  const ph = grp(g, [10, 0, -6]); S.power = ph;
  mesh(new THREE.BoxGeometry(9, 4.2, 4.5), M(0xb8a888), [0, 2.1, 0], ph, { ol: .04 }); mesh(new THREE.BoxGeometry(9.4, .5, 4.9), M(0x8a6a5a), [0, 4.45, 0], ph, { ol: .03 });
  for (let i = 0; i < 5; i++) { mesh(new THREE.PlaneGeometry(.9, 2.2), MB(0x2a3050), [-3.4 + i * 1.7, 2.2, 2.26], ph, { ol: 0 }); mesh(new THREE.CircleGeometry(.45, 16, 0, Math.PI), MB(0x2a3050), [-3.4 + i * 1.7, 3.3, 2.26], ph, { ol: 0 }); }
  signMesh(ph, ['ЭЛЕКТРОСТАНЦИЯ', 'НИАГАРА · 1896'], 3.6, 1.0, '#1d1340', '#ffd23f', [0, 3.6, 2.3], { side: 0x1d1340 });
  // генераторы (внутри — отдельный крупный план)
  const gen = grp(g, [10, 0, 30]); S.gen = gen; mesh(new THREE.PlaneGeometry(20, 14), M(0x9a8a7a), [0, 0, 0], gen, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  S.rotors = []; for (let i = 0; i < 3; i++) { const gg = grp(gen, [-4 + i * 4, 0, 0]); mesh(new THREE.CylinderGeometry(1.4, 1.4, 1.2, 28), M(0x3a4a6a), [0, .6, 0], gg, { ol: .03 });
    const r = grp(gg, [0, 1.25, 0]); mesh(new THREE.CylinderGeometry(1.2, 1.2, .25, 28), M(0xc8a85a), [0, 0, 0], r, { ol: .02 }); for (let k = 0; k < 8; k++) mesh(new THREE.BoxGeometry(.25, .1, 1.0), M(0x8a6a3a), [Math.cos(k * TAU / 8) * .7, .15, Math.sin(k * TAU / 8) * .7], r, { rot: [0, -k * TAU / 8, 0], ol: .006 }); S.rotors.push(r); }
  // ЛЭП к Буффало
  S.towers = []; S.lineW = grp(g); for (let i = 0; i < 9; i++) { const tw = grp(g, [16 + i * 7, 0, -2 + i * 5]); S.towers.push(tw);
    for (const s of [-1, 1]) tubeBetween(tw, V(s * .8, 0, 0), V(s * .2, 6, 0), .06, M(0x5a5a66), .01); mesh(new THREE.BoxGeometry(2.4, .12, .12), M(0x5a5a66), [0, 5.6, 0], tw, { ol: .008 }); }
  for (let i = 0; i < 8; i++) for (const s of [-1, 1]) wire(S.lineW, V(16 + i * 7 + s * 1.1, 5.65, -2 + i * 5), V(23 + i * 7 + s * 1.1, 5.65, 3 + i * 5), .6, .025, 0x2a2430);
  S.pulse = []; for (let i = 0; i < 6; i++) S.pulse.push(halo(g, [0, 0, 0], 0xfff08a, 2.2, 0));
  const city = grp(g, [86, 0, 46]); S.city = city; S.cityH = []; for (let i = 0; i < 30; i++) { const hgt = 2 + hh(i) * 5;
    const hs = house(city, [(i % 6) * 3.2 - 8, 0, Math.floor(i / 6) * 3.2 - 8], 2.4, 2.4, hgt, ['#9a6a5a', '#8a7a6a', '#a87a5a'][i % 3], 0x3a3346, { flat: 1, win: '#30364a' }); hs.userData.d = hh(i + 5); S.cityH.push(hs); }
  signMesh(city, ['БУФФАЛО'], 4, 1.1, '#1d1340', '#ffffff', [0, 9, 0], { side: 0x1d1340, fs: 300, rot: [0, -.9, 0] });
}
