// Наборы-воспоминания (часть 1): Менло-Парк снаружи, стол с лампочками, поезд, фонограф, Нью-Йорк 1882.
const SETS = {};
function setLights(g, o = {}) {
  const hemi = new THREE.HemisphereLight(o.sky || 0xffffff, o.gnd || 0x8a7a6a, o.hi ?? 1.2); g.add(hemi);
  const d = new THREE.DirectionalLight(o.sun || 0xfff2dc, o.si ?? 1.8); d.position.set(...(o.dir || [6, 10, 7])); d.target.position.set(0, 0, 0); g.add(d, d.target);
  d.castShadow = true; d.shadow.mapSize.set(2048, 2048); const r = o.sr || 12; Object.assign(d.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: .5, far: 60 }); d.shadow.bias = -.0005; d.shadow.normalBias = .03;
  return { hemi, d };
}
function ground(g, size, tex, col = 0xffffff) { return mesh(new THREE.PlaneGeometry(size, size), M(col, { map: tex }), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false }); }
// ---------- Менло-Парк, снаружи ----------
function buildMenlo() {
  const g = grp(scene, [100, 0, 0]), S = SETS.menlo = { g }; skyDome(g, 0x5aa8ff, 0xdff2ff, 120); setLights(g, { dir: [8, 12, 10], sr: 16 });
  ground(g, 120, grassTex('#7cc35a', '#5aa83e', 30));
  mesh(new THREE.PlaneGeometry(3, 60), M(0xd9b27a), [0, .01, 8], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const b = house(g, [0, 0, -2], 10, 4, 5.4, '#f3efe4', 0x6a6f82, { win: '#2e3550', ph: 1.6 }); S.house = b;
  for (let i = 0; i < 6; i++) mesh(new THREE.CylinderGeometry(.08, .08, 2.4, 8), M(0xf3efe4), [-4.5 + i * 1.8, 1.2, .55], g, { ol: .015 });
  mesh(new THREE.BoxGeometry(10.4, .15, 1.4), M(0x6a6f82), [0, 2.45, -.05], g, { ol: .02 });
  mesh(new THREE.BoxGeometry(10.2, .25, 1.3), M(0xc9b28a), [0, .12, -.05], g, { ol: .015 });
  signMesh(g, ['ЛАБОРАТОРИЯ ЭДИСОНА', 'МЕНЛО-ПАРК · 1876'], 5.2, 1.0, '#1d1340', '#ffd23f', [0, 3.3, .02], { side: 0x1d1340 });
  for (let i = -9; i <= 9; i++) if (Math.abs(i) > 1) { mesh(new THREE.BoxGeometry(.12, .9, .06), M(0xffffff), [i * .7, .45, 4.5], g, { ol: .01 }); }
  mesh(new THREE.BoxGeometry(12.6, .08, .05), M(0xffffff), [0, .7, 4.48], g, { ol: .008 }); mesh(new THREE.BoxGeometry(12.6, .08, .05), M(0xffffff), [0, .3, 4.48], g, { ol: .008 });
  [[-8, -4, 1.4], [8.5, -5, 1.6], [-11, 2, 1.2], [11, 3, 1.3], [-6, -9, 1.5], [6, -10, 1.6]].forEach(([a, c, s]) => tree(g, [a, 0, c], s));
  S.crates = []; for (let i = 0; i < 3; i++) S.crates.push(mesh(new THREE.BoxGeometry(.5, .4, .4), M(0xc08a52), [0, 0, 0], g, { ol: .015 }));
}
// ---------- стол с лампочками (внутри лаборатории) ----------
function buildBench() {
  const g = grp(scene, [130, 0, 0]), S = SETS.bench = { g }; const lt = setLights(g, { hi: .7, si: 1.0, sky: 0xffe2b8, gnd: 0x5a4030, dir: [4, 8, 6] }); S.lt = lt;
  mesh(new THREE.PlaneGeometry(20, 14), M(0xffffff, { map: plankFloor('#9a6a3e', '#7a4f2a', 4) }), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const wt = canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#c7b089'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(80,50,20,.25)'; for (let i = 0; i < 16; i++) c.fillRect(i * 32, 0, 3, h); }); wt.wrapS = THREE.RepeatWrapping; wt.repeat.set(4, 1);
  mesh(new THREE.BoxGeometry(20, 5, .2), M(0xffffff, { map: wt }), [0, 2.5, -3], g, { ol: 0 });
  for (const yy of [1.4, 2.1, 2.8]) { mesh(new THREE.BoxGeometry(8, .06, .35), M(0x7a4f2a), [0, yy, -2.75], g, { ol: .01 });
    for (let i = 0; i < 26; i++) { const c = [0x6a8a5a, 0x8a5a3a, 0xc9b28a, 0x5a6a8a][i % 4]; mesh(new THREE.CylinderGeometry(.06, .07, .22 + hh(i + yy) * .12, 10), new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, transparent: true, opacity: .85 }), [-3.8 + i * .3, yy + .14, -2.75], g, { ol: .006 }); } }
  mesh(new THREE.BoxGeometry(5.5, .1, 1.3), M(0x8a5a33), [0, .95, 0], g, { ol: .02 });
  for (const [a, b] of [[-2.6, -.55], [2.6, -.55], [-2.6, .55], [2.6, .55]]) mesh(new THREE.BoxGeometry(.1, .95, .1), M(0x6a4024), [a, .47, b], g, { ol: .01 });
  S.bulbs = []; for (let i = 0; i < 9; i++) { const st = grp(g, [-2.2 + i * .55, 1.0, .25]); mesh(new THREE.CylinderGeometry(.08, .1, .05, 12), M(0x2a2430), [0, .025, 0], st, { ol: .005 });
    mesh(new THREE.CylinderGeometry(.015, .015, .14, 6), M(0x77777f), [0, .1, 0], st, { ol: 0 }); S.bulbs.push(bulb(st, [0, .38, 0], 1.25)); }
  const pump = grp(g, [-1.9, 1.0, -.35]); mesh(new THREE.CylinderGeometry(.25, .28, .08, 16), M(0x5a5a66), [0, .04, 0], pump, { ol: .008 });
  const bell = mesh(new THREE.SphereGeometry(.22, 20, 14, 0, TAU, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xeaf8ff, transparent: true, opacity: .35, depthWrite: false }), [0, .08, 0], pump, { ol: .006, scale: [1, 1.5, 1] }); bell.renderOrder = 4;
  mesh(new THREE.CylinderGeometry(.04, .04, .6, 8), M(0x8a8a96), [.35, .3, 0], pump, { ol: .006 });
  S.bam = grp(g, [1.6, 1.0, -.3]); for (let i = 0; i < 7; i++) mesh(new THREE.CylinderGeometry(.03, .03, .7, 8), M(0xb8c27a), [i * .07 - .2, .35, 0], S.bam, { rot: [0, 0, (hh(i) - .5) * .2], ol: .006 });
  const gasL = new THREE.PointLight(0xffc070, 3, 8, 1.4); gasL.position.set(0, 2.6, 1); g.add(gasL); S.gas = gasL;
  for (const xx of [-3, 3]) { mesh(new THREE.CylinderGeometry(.02, .02, .4, 6), M(0x3a3a46), [xx, 2.8, -2.8], g, { rot: [Math.PI / 2, 0, 0], ol: 0 }); halo(g, [xx, 2.8, -2.55], 0xffc070, .9, .8); }
  S.big = bulb(g, [0, 1.65, .55], 2.2);
}
// ---------- поезд: юный Эдисон продаёт газеты ----------
function buildTrain() {
  const g = grp(scene, [160, 0, 0]), S = SETS.train = { g }; skyDome(g, 0x5aa8ff, 0xfff0d6, 150); setLights(g, { dir: [6, 10, 8], sr: 14 });
  S.land = grp(g); const gt = grassTex('#9bd06a', '#7ab84e', 40); S.gt = gt; ground(S.land, 200, gt);
  for (let i = 0; i < 2; i++) mesh(new THREE.BoxGeometry(200, .06, .08), M(0x5a5a66), [0, .1, i * 1.2 - .6], g, { ol: 0 });
  S.ties = []; for (let i = 0; i < 60; i++) S.ties.push(mesh(new THREE.BoxGeometry(.25, .06, 1.8), M(0x6a4a33), [0, .04, 0], g, { ol: 0 }));
  S.trees = []; for (let i = 0; i < 24; i++) S.trees.push(tree(g, [0, 0, i % 2 ? -7 - hh(i) * 6 : 6 + hh(i) * 4], 1 + hh(i + 4) * .5, i % 3 ? 0x3fa34d : 0x5ab85a));
  const tr = S.tr = grp(g, [0, 0, 0]);
  const loco = grp(tr, [-4.2, 0, 0]);
  mesh(new THREE.CylinderGeometry(.75, .75, 3.2, 20), M(0x2c3a4f), [0, 1.55, 0], loco, { rot: [0, 0, Math.PI / 2], ol: .03 });
  mesh(new THREE.CylinderGeometry(.25, .4, 1.0, 14), M(0x1d1a24), [-1.1, 2.6, 0], loco, { ol: .02 }); S.locoSmoke = smoke(loco, [-1.1, 3.2, 0], 0x6a6a76, 8, 1.3, 4);
  mesh(new THREE.BoxGeometry(1.4, 1.8, 1.6), M(0xc0392b), [1.8, 1.65, 0], loco, { ol: .03 }); mesh(new THREE.BoxGeometry(1.6, .15, 1.8), M(0x1d1a24), [1.8, 2.6, 0], loco, { ol: .02 });
  mesh(new THREE.ConeGeometry(.9, .9, 4), M(0xc0392b), [-1.9, .6, 0], loco, { rot: [0, Math.PI / 4, Math.PI / 2], scale: [1, 1, .6], ol: .02 });
  S.wheels = []; for (const [xx, r] of [[-1, .55], [.2, .55], [1.5, .45], [2.3, .45]]) for (const zz of [-.75, .75]) S.wheels.push(mesh(new THREE.CylinderGeometry(r, r, .12, 18), M(0xc0392b), [xx, r, zz], loco, { rot: [Math.PI / 2, 0, 0], ol: .015 }));
  const car = grp(tr, [0, 0, 0]); S.car = car;
  mesh(new THREE.BoxGeometry(4.2, 2.1, 2.1), M(0x8a5a33), [0, 1.65, -.0], car, { ol: .03 }); mesh(new THREE.BoxGeometry(4.4, .15, 2.3), M(0x5a3a22), [0, 2.75, 0], car, { ol: .02 });
  mesh(new THREE.BoxGeometry(1.5, 1.6, .05), MB(0x2a1a12), [0, 1.6, 1.06], car, { ol: 0 });
  mesh(new THREE.BoxGeometry(1.4, .1, .9), M(0x6a4a33), [.1, .7, .6], car, { ol: .01 });
  signMesh(car, ['ГАЗЕТЫ!'], 1.3, .4, '#fff4d6', '#c0392b', [-1.4, 2.25, 1.08], { side: 0x5a3a22, fs: 200 });
  const pr = grp(car, [.9, .62, .2]); mesh(new THREE.BoxGeometry(.6, .5, .5), M(0x3a3a46), [0, .25, 0], pr, { ol: .01 }); mesh(new THREE.CylinderGeometry(.1, .1, .62, 12), M(0x8a8a96), [0, .58, 0], pr, { rot: [Math.PI / 2, 0, 0], ol: .006 });
  for (const xx of [-1.4, 1.4]) for (const zz of [-.8, .8]) S.wheels.push(mesh(new THREE.CylinderGeometry(.4, .4, .12, 16), M(0x3a3a46), [xx, .4, zz], car, { rot: [Math.PI / 2, 0, 0], ol: .012 }));
  S.papers = []; for (let i = 0; i < 6; i++) S.papers.push(mesh(new THREE.PlaneGeometry(.3, .22), M(0xf2efe6, { side: THREE.DoubleSide }), [0, 0, 0], g, { ol: 0 }));
}
// ---------- фонограф ----------
function buildPhono() {
  const g = grp(scene, [190, 0, 0]), S = SETS.phono = { g }; setLights(g, { hi: .9, si: 1.6, sky: 0xffeedd, gnd: 0x504058, dir: [3, 6, 5], sr: 6 });
  const bgT = canvasTex(256, 256, (c, w, h) => { const r = c.createRadialGradient(128, 110, 10, 128, 128, 170); r.addColorStop(0, '#8a6a9a'); r.addColorStop(1, '#2a1f3a'); c.fillStyle = r; c.fillRect(0, 0, w, h); });
  mesh(new THREE.PlaneGeometry(14, 8), MB(0xffffff, { map: bgT }), [0, 3, -3], g, { ol: 0, cast: false });
  mesh(new THREE.PlaneGeometry(14, 10), M(0x5a4a6a), [0, 0, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  mesh(new THREE.CylinderGeometry(.75, .75, .06, 30), M(0x8a2a3a), [0, .86, 0], g, { ol: .015 }); mesh(new THREE.CylinderGeometry(.78, .95, .84, 30, 1, true), M(0x7a1f30, { side: THREE.DoubleSide }), [0, .42, 0], g, { ol: 0 });
  const ph = grp(g, [0, .9, 0]); S.ph = ph;
  mesh(new THREE.BoxGeometry(.9, .06, .32), M(0x6a4a33), [0, .03, 0], ph, { ol: .01 });
  for (const xx of [-.38, .38]) mesh(new THREE.BoxGeometry(.04, .28, .04), M(0x3a3a46), [xx, .17, 0], ph, { ol: .006 });
  S.cyl = mesh(new THREE.CylinderGeometry(.09, .09, .5, 24), M(0xd9d9e2), [0, .27, 0], ph, { rot: [0, 0, Math.PI / 2], ol: .008 });
  mesh(new THREE.CylinderGeometry(.012, .012, 1.0, 8), M(0x3a3a46), [0, .27, 0], ph, { rot: [0, 0, Math.PI / 2], ol: 0 });
  S.crank = grp(ph, [.5, .27, 0]); mesh(new THREE.BoxGeometry(.03, .2, .03), M(0x3a3a46), [0, -.1, 0], S.crank, { ol: .005 }); mesh(new THREE.CylinderGeometry(.025, .025, .08, 8), M(0x6a4a33), [.04, -.2, 0], S.crank, { rot: [0, 0, Math.PI / 2], ol: .005 });
  const mp = grp(ph, [0, .3, .2]); mesh(new THREE.CylinderGeometry(.08, .03, .12, 16, 1, true), M(0x3a3a46, { side: THREE.DoubleSide }), [0, 0, .06], mp, { rot: [Math.PI / 2, 0, 0], ol: .006 });
  S.rings = []; for (let i = 0; i < 4; i++) { const r = mesh(new THREE.TorusGeometry(.12, .008, 6, 32), MB(0xffd23f, { transparent: true }), [0, 0, 0], g, { ol: 0, cast: false }); S.rings.push(r); }
  // барашек на облачке
  const lamb = grp(g, [-.9, 1.9, -.6]); S.lamb = lamb;
  for (let i = 0; i < 7; i++) mesh(new THREE.SphereGeometry(.16, 12, 10), M(0xffffff), [Math.cos(i) * .16, Math.sin(i * 1.7) * .08, Math.sin(i) * .1], lamb, { ol: .012 });
  const lh = mesh(new THREE.SphereGeometry(.12, 14, 10), M(0x3a2a3a), [.26, .06, .05], lamb, { scale: [1.1, .95, .9], ol: .01 });
  for (const s of [-1, 1]) { mesh(new THREE.SphereGeometry(.03, 8, 6), MB(0xffffff), [.34, .1, .05 + s * .05], lamb, { ol: 0 }); mesh(new THREE.SphereGeometry(.015, 6, 4), MB(0x1d1340), [.36, .1, .05 + s * .05], lamb, { ol: 0 }); }
  for (const [a, b] of [[-.1, -.06], [.1, -.06], [-.1, .06], [.1, .06]]) mesh(new THREE.CylinderGeometry(.025, .025, .16, 6), M(0x3a2a3a), [a, -.16, b], lamb, { ol: .006 });
  for (let i = 0; i < 6; i++) mesh(new THREE.SphereGeometry(.22, 10, 8), M(0xeaf2ff), [Math.cos(i) * .3, -.28, Math.sin(i) * .12], lamb, { ol: .01 });
}
// ---------- Нью-Йорк 1882: станция на Перл-стрит ----------
function buildNYC() {
  const g = grp(scene, [230, 0, 0]), S = SETS.nyc = { g }; S.sky = skyDome(g, 0x0c1240, 0x3a3070, 160); stars(g, 200, 150);
  const lt = setLights(g, { hi: .85, si: .7, sky: 0x9aaaff, gnd: 0x3a3050, sun: 0xa8b8ff, dir: [-6, 12, 8], sr: 30 }); S.lt = lt;
  ground(g, 160, grassTex('#4a4a5a', '#3a3a48', 40));
  S.houses = [];
  for (let i = -5; i <= 5; i++) for (let j = -4; j <= 4; j++) { if (i === 0 && j === 0) continue; if (hh(i * 9 + j) < .12) continue;
    const hgt = 2.2 + hh(i * 7 + j * 3) * 3.2, col = ['#9a4a3a', '#8a5a4a', '#a86a4a', '#7a5a5a', '#b88a6a'][Math.floor(hh(i + j * 11) * 5)];
    const hs = house(g, [i * 3.6, 0, j * 3.6], 2.6, 2.6, hgt, col, 0x3a3346, { flat: hh(i * 3 + j) < .5, win: '#22263a', ph: .8 }); hs.userData.d = Math.hypot(i * 3.6, j * 3.6); S.houses.push(hs); }
  const st = grp(g, [0, 0, 0]); S.station = st;
  house(st, [0, 0, 0], 3, 2.8, 3.2, '#7a3a2a', 0x2a2430, { flat: 1, win: '#ffd77a' }).userData.lit(1);
  mesh(new THREE.CylinderGeometry(.3, .38, 4.5, 14), M(0x6a2a20), [.8, 3.4, -.6], st, { ol: .02 }); S.stSmoke = smoke(st, [.8, 5.8, -.6], 0x8a8a9a, 8, 1.4, 4);
  signMesh(st, ['ЭЛЕКТРОСТАНЦИЯ', 'ПЕРЛ-СТРИТ · 1882'], 2.8, .9, '#1d1340', '#ffd23f', [0, 3.75, 1.45], { side: 0x1d1340 });
  S.ring = mesh(new THREE.RingGeometry(9.6, 10, 80), MB(0xffd23f, { transparent: true, opacity: 0, side: THREE.DoubleSide }), [0, .05, 0], g, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  S.lamps = []; for (let i = 0; i < 30; i++) { const a = hh(i) * TAU, r = 2 + hh(i + 50) * 7.5; const lp = grp(g, [Math.round(Math.cos(a) * r / 1.8) * 1.8 + .9, 0, Math.round(Math.sin(a) * r / 1.8) * 1.8 + .9]);
    mesh(new THREE.CylinderGeometry(.04, .05, 1.8, 6), M(0x2a2430), [0, .9, 0], lp, { ol: .006 }); lp.userData.h = halo(lp, [0, 1.85, 0], 0xffe0a0, 1.2, 0); lp.userData.d = r; S.lamps.push(lp); }
  // соседние станции (для «на каждый район — своя»)
  S.more = []; for (const [a, b] of [[-14.4, -10.8], [14.4, 10.8], [-14.4, 10.8], [14.4, -10.8], [0, -14.4], [0, 14.4], [-18, 0], [18, 0]]) { const m = grp(g, [a, 0, b]);
    mesh(new THREE.BoxGeometry(2.2, 2.4, 2.2), M(0x7a3a2a), [0, 1.2, 0], m, { ol: .02 }); mesh(new THREE.CylinderGeometry(.25, .3, 3.6, 12), M(0x6a2a20), [.5, 3.6, 0], m, { ol: .015 }); m.userData.sm = smoke(m, [.5, 5.5, 0], 0x7a7a8a, 6, 1.1, 3); m.visible = false; S.more.push(m); }
  // улица с паутиной проводов и снегом (метель 1888)
  const str = grp(g, [0, 0, 40]); S.street = str; str.visible = false;
  mesh(new THREE.PlaneGeometry(6, 40), M(0xe8eef8), [0, .02, 0], str, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) house(str, [s * 5, 0, -18 + i * 6.5], 3.6, 5.6, 6 + hh(i * 3 + s) * 4, ['#8a5a4a', '#9a6a5a', '#7a4a3a'][i % 3], 0x3a3346, { flat: 1, ry: s > 0 ? -Math.PI / 2 : Math.PI / 2, win: '#3a4060' });
  const poles = []; for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { const pz = -16 + i * 6.5, px = s * 2.6; const p = grp(str, [px, 0, pz]); mesh(new THREE.CylinderGeometry(.09, .12, 8, 8), M(0x6a4a33), [0, 4, 0], p, { ol: .015 });
    for (let k = 0; k < 5; k++) mesh(new THREE.BoxGeometry(1.6, .08, .08), M(0x6a4a33), [0, 5.4 + k * .55, 0], p, { rot: [0, Math.PI / 2, 0], ol: .008 }); poles.push([px, pz]); }
  S.wires = grp(str); for (let i = 0; i < poles.length - 2; i++) { const [ax, az] = poles[i], [bx, bz] = poles[i + 2]; for (let k = 0; k < 5; k++) for (const o of [-.6, -.2, .2, .6]) wire(S.wires, V(ax, 5.45 + k * .55, az + o), V(bx, 5.45 + k * .55, bz + o), .25 + hh(i * 5 + k) * .3, .02, 0xdfe6f5); }
  for (let i = 0; i < 6; i += 2) { const [ax, az] = poles[i], [bx, bz] = poles[i + 1]; for (let k = 0; k < 5; k++) wire(S.wires, V(ax, 5.4 + k * .55, az + .3 * k - .6), V(bx, 5.4 + k * .55, bz - .3 * k + .6), .5, .018, 0xdfe6f5); }
  const sn = []; for (let i = 0; i < 900; i++) sn.push([(hh(i) - .5) * 14, hh(i + 1) * 12, (hh(i + 2) - .5) * 36]);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sn.flat(), 3)); S.snowBase = sn;
  S.snow = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: .09, map: HALO, transparent: true, depthWrite: false })); str.add(S.snow);
  S.trench = mesh(new THREE.BoxGeometry(1.2, .1, 30), MB(0x3a2a20), [0, .03, 0], str, { ol: 0 }); S.trench.visible = false;
}
