// 3D-мир «Строим машину»: дорога через поле (забор, кочки, стог, горка, дача) и самоходка, которая собирается по частям.
// Машина смотрит вдоль +x. Всё создаётся один раз в buildWorld(); видимость/положение — в кадре.
const FENCE_X = 16, BUMPS = [31, 33.4, 35.8, 38.2], HAY_X = 64, HILL = [82, 91, 95, 104], HILL_H = 2.2, DACHA_X = 150;
const WR = .27, WB0 = .72, WB1 = 1.72;            // радиус колеса, база спереди/сзади (сзади — после удлинения рамы)
// высота дороги по x: кочки и горка
function roadY(px) {
  let y = 0;
  for (const c of BUMPS) { const d = Math.abs(px - c); if (d < .5) y = Math.max(y, .17 * Math.cos(d / .5 * Math.PI / 2)); }
  const [a, b, c, d] = HILL;
  if (px > a && px < d) y = Math.max(y, px < b ? HILL_H * E.sine(seg(px, a, b)) : px < c ? HILL_H : HILL_H * (1 - E.sine(seg(px, c, d))));
  return y;
}
const CAR = {};
const plankTex = canvasTex(256, 64, (g, w, h) => { g.fillStyle = '#c98a48'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(90,50,20,.35)'; g.lineWidth = 2;
  for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(0, 6 + i * 6.5 + hh(i) * 3); g.bezierCurveTo(w * .3, i * 7 + hh(i + 3) * 6, w * .7, 8 + i * 6, w, 5 + i * 6.8); g.stroke(); }
  g.fillStyle = 'rgba(60,30,10,.5)'; [[40, 30], [190, 22]].forEach(([a, b]) => { g.beginPath(); g.ellipse(a, b, 7, 4, 0, 0, TAU); g.fill(); }); });
const dirtTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d9b27a'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 500; i++) { g.fillStyle = hh(i) > .5 ? 'rgba(150,100,50,.25)' : 'rgba(255,240,200,.3)'; g.fillRect(hh(i + 7) * w, hh(i + 9) * h, 2 + hh(i + 3) * 5, 2 + hh(i + 4) * 3); } });
dirtTex.wrapS = dirtTex.wrapT = THREE.RepeatWrapping;
const canvasTop = canvasTex(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#fff4d6' : '#ff5a4e'; g.fillRect(i * w / 8, 0, w / 8, h); } });
function coilGeo(r, h, turns, tr) { const pts = []; for (let i = 0; i <= turns * 24; i++) { const a = i / 24 * TAU; pts.push(V(Math.cos(a) * r, i / (turns * 24) * h, Math.sin(a) * r)); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), turns * 24, tr, 6, false); }
function buildWorld() {
  // небо, свет
  OBJ.sky = skyDome(scene, 0x4fb4ff, 0xe3f6ff, 260); OBJ.stars = stars(scene, 260, 240); OBJ.stars.visible = false;
  scene.fog = new THREE.Fog(0xe3f6ff, 40, 150);
  OBJ.hemi = new THREE.HemisphereLight(0xeef8ff, 0x6c8a4a, 1.5); scene.add(OBJ.hemi);
  OBJ.sun = new THREE.DirectionalLight(0xfff1d6, 2.4); OBJ.sun.castShadow = true; OBJ.sun.shadow.mapSize.set(2048, 2048);
  Object.assign(OBJ.sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 80 }); OBJ.sun.shadow.bias = -.0006; scene.add(OBJ.sun, OBJ.sun.target);
  // земля
  const gr = grassTex('#79c450', '#5fae3e', 60); OBJ.grassMat = M(0xffffff, { map: gr });
  mesh(new THREE.PlaneGeometry(600, 600), OBJ.grassMat, [60, -.01, 0], scene, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  // дорога — лента по roadY
  { const xs = [], st = .25; for (let px = -40; px <= 230; px += st) xs.push(px); const pos = [], uv = [], idx = [];
    xs.forEach((px, i) => { const y = roadY(px) + .012; pos.push(px, y, -1.6, px, y, 1.6); uv.push(px / 3, 0, px / 3, 1); if (i) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
    OBJ.road = mesh(g, M(0xffffff, { map: dirtTex, side: THREE.DoubleSide }), [0, 0, 0], scene, { ol: 0, cast: false }); }
  // горка — профиль, вытянутый поперёк
  { const [a, , , d] = HILL, s = new THREE.Shape(); s.moveTo(a - .5, -.02); for (let px = a; px <= d; px += .5) s.lineTo(px, roadY(px)); s.lineTo(d + .5, -.02); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, { depth: 30, bevelEnabled: false }); g.translate(0, 0, -15); OBJ.hill = mesh(g, M(0x6cc04a), [0, -.005, 0], scene, { ol: .03 }); }
  // кочки
  OBJ.bumps = BUMPS.map(c => { const g = new THREE.CylinderGeometry(.5, .5, 3.1, 16, 1, false, 0, Math.PI); g.rotateX(Math.PI / 2); g.rotateZ(Math.PI / 2); g.scale(1, .34, 1);
    return mesh(g, M(0xb98a52), [c, 0, 0], scene, { ol: .02 }); });
  // забор поперёк дороги
  OBJ.fence = grp(scene, [FENCE_X, 0, 0]); OBJ.fenceParts = [];
  for (let i = 0; i < 9; i++) { const z = -2.4 + i * .6; OBJ.fenceParts.push(mesh(new THREE.BoxGeometry(.12, 1.2, .18), M(0xe0a35e), [0, .6, z], OBJ.fence, { ol: .02 })); }
  for (const y of [.4, .9]) OBJ.fenceParts.push(mesh(new THREE.BoxGeometry(.08, .14, 5.2), M(0xc98a48), [-.1, y, 0], OBJ.fence, { ol: .02 }));
  OBJ.fenceParts.forEach(p => { p.userData.p0 = p.position.clone(); });
  // стог сена
  OBJ.hay = grp(scene, [HAY_X, 0, 0]); lathe([[0, 0], [1.5, 0], [1.45, .6], [1.2, 1.3], [.7, 1.8], [0, 2.0]], M(0xf2c94c), OBJ.hay, [0, 0, 0], { seg: 20, ol: .03 });
  for (let i = 0; i < 14; i++) mesh(new THREE.BoxGeometry(.5, .03, .03), M(0xd9a92a), [Math.cos(i) * 1.2, .4 + hh(i) * 1.2, Math.sin(i) * 1.2], OBJ.hay, { rot: [0, i, .4], ol: 0 });
  OBJ.straw = []; for (let i = 0; i < 26; i++) OBJ.straw.push(mesh(new THREE.BoxGeometry(.34, .03, .03), M(0xf2c94c), [0, 0, 0], scene, { ol: .008 }));
  // деревья, кусты, столбики
  for (let i = 0; i < 60; i++) { const px = -20 + i * 4.3 + hh(i) * 2, side = i % 2 ? 1 : -1, pz = side * (5 + hh(i + 40) * 9);
    if (px > 150 && px < 158 && side < 0) continue; tree(scene, [px, roadY(px) * (Math.abs(pz) < 15 ? 1 : 0), pz], .9 + hh(i + 3) * .7, [0x3fa34d, 0x56b35a, 0x2e8b57][i % 3]); }
  for (let i = 0; i < 40; i++) { const px = -10 + i * 6, pz = (i % 2 ? 1 : -1) * 2.05; if (Math.abs(px - FENCE_X) < 2 || (px > HAY_X - 3 && px < HAY_X + 3)) continue;
    mesh(new THREE.BoxGeometry(.1, .5, .1), M(0xffffff), [px, roadY(px) + .25, pz], scene, { ol: .015 }); mesh(new THREE.BoxGeometry(.11, .1, .11), M(0xe63946), [px, roadY(px) + .45, pz], scene, { ol: 0 }); }
  // сарай-мастерская у старта
  OBJ.shed = grp(scene, [-3.2, 0, -4.2]);
  mesh(new THREE.BoxGeometry(4, 2.6, 3), M(0xffffff, { map: plankTex }), [0, 1.3, 0], OBJ.shed, { ol: .03 });
  { const s = new THREE.Shape(); s.moveTo(-2.3, 0); s.lineTo(2.3, 0); s.lineTo(0, 1.2); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: 3.4, bevelEnabled: false }); g.translate(0, 0, -1.7);
    mesh(g, M(0xe63946), [0, 2.6, 0], OBJ.shed, { ol: .03 }); }
  mesh(new THREE.BoxGeometry(1.6, 2, .05), M(0x3a2a40), [.6, 1, 1.51], OBJ.shed, { ol: 0 });
  signMesh(OBJ.shed, ['МАСТЕРСКАЯ'], 2.2, .5, '#fff4d6', '#1d1340', [0, 2.35, 1.56], { fs: 160 });
  // верстак с инструментом
  OBJ.bench = grp(scene, [-5.6, 0, -1.6]); mesh(new THREE.BoxGeometry(1.6, .08, .7), M(0xc98a48), [0, .82, 0], OBJ.bench, { ol: .02 });
  [[-.7, -.28], [.7, -.28], [-.7, .28], [.7, .28]].forEach(([a, b]) => mesh(new THREE.BoxGeometry(.08, .8, .08), M(0x8a5a33), [a, .4, b], OBJ.bench, { ol: .015 }));
  mesh(new THREE.CylinderGeometry(.05, .05, .5, 8), M(0x9aa3b5), [-.3, .9, 0], OBJ.bench, { rot: [0, 0, Math.PI / 2], ol: .01 });
  // дача бабы Зины
  OBJ.dacha = grp(scene, [DACHA_X + 2, 0, -6.5]);
  mesh(new THREE.BoxGeometry(4.4, 2.6, 3.4), M(0xfff0c8), [0, 1.3, 0], OBJ.dacha, { ol: .03 });
  { const s = new THREE.Shape(); s.moveTo(-2.7, 0); s.lineTo(2.7, 0); s.lineTo(0, 1.6); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: 3.8, bevelEnabled: false }); g.translate(0, 0, -1.9);
    mesh(g, M(0x3d63d8), [0, 2.6, 0], OBJ.dacha, { ol: .03 }); }
  [[-1.2, 1.4], [1.2, 1.4]].forEach(([a, b]) => { mesh(new THREE.BoxGeometry(.9, .8, .05), M(0x8fd3ff), [a, b, 1.71], OBJ.dacha, { ol: .03 }); });
  mesh(new THREE.BoxGeometry(.8, 1.6, .05), M(0x8a5a33), [0, .8, 1.72], OBJ.dacha, { ol: .02 });
  for (let i = 0; i < 14; i++) mesh(new THREE.BoxGeometry(.1, .8, .06), M(0xffffff), [-3.4 + i * .5, .4, 3.4], OBJ.dacha, { ol: .012 });
  mesh(new THREE.BoxGeometry(7, .08, .05), M(0xffffff), [0, .55, 3.4], OBJ.dacha, { ol: .012 });
  signMesh(OBJ.dacha, ['ДАЧА'], 1.6, .5, '#fff4d6', '#1d1340', [0, 3.2, 1.95], { fs: 200 });
  // ящики с рассадой
  OBJ.crates = []; for (let i = 0; i < 3; i++) { const c = grp(scene, [0, 0, 0]); mesh(new THREE.BoxGeometry(.36, .16, .26), M(0xc98a48), [0, .08, 0], c, { ol: .015 });
    for (let j = 0; j < 4; j++) { const sp = grp(c, [-.11 + (j % 2) * .22, .16, -.06 + Math.floor(j / 2) * .12]); mesh(new THREE.CylinderGeometry(.008, .008, .12, 5), M(0x2e8b57), [0, .06, 0], sp, { ol: 0 });
      mesh(new THREE.SphereGeometry(.045, 8, 6), M(0x56c35a), [.03, .12, 0], sp, { scale: [1.2, .5, .8], ol: .006 }); mesh(new THREE.SphereGeometry(.045, 8, 6), M(0x56c35a), [-.03, .1, 0], sp, { scale: [1.2, .5, .8], ol: .006 }); }
    OBJ.crates.push(c); }
  // дождь
  { const n = 900, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 6), 3));
    OBJ.rain = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: .7 })); OBJ.rain.frustumCulled = false; scene.add(OBJ.rain); }
  // облака
  OBJ.clouds = grp(scene); OBJ.cloudMat = M(0xffffff);
  for (let i = 0; i < 14; i++) { const c = grp(OBJ.clouds, [-30 + i * 18, 22 + hh(i) * 8, -40 - hh(i + 1) * 30]); for (let j = 0; j < 4; j++) mesh(new THREE.SphereGeometry(2.4 + hh(i * 4 + j) * 1.6, 12, 8), OBJ.cloudMat, [j * 2.6 - 4, hh(j + i) * 1.2, 0], c, { ol: 0, cast: false }); }
  buildCar();
}
// ---------- машина ----------
function wheel(par, pos) { const piv = grp(par, pos), w = grp(piv);
  mesh(new THREE.CylinderGeometry(WR, WR, .13, 24), M(0x2b2b36), [0, 0, 0], w, { rot: [Math.PI / 2, 0, 0], ol: .015 });
  mesh(new THREE.CylinderGeometry(WR * .55, WR * .55, .15, 16), M(0xffd23f), [0, 0, 0], w, { rot: [Math.PI / 2, 0, 0], ol: .01 });
  for (let i = 0; i < 3; i++) mesh(new THREE.BoxGeometry(WR * 1.05, .05, .16), M(0xe63946), [0, 0, 0], w, { rot: [0, 0, i * Math.PI / 3], ol: 0 });
  piv.userData.spin = w; return piv; }
function buildCar() {
  const g = CAR.g = grp(scene), b = CAR.body = grp(g), P = CAR.p = {};
  const add = (k, o) => { P[k] = o; return o; };
  // доска + удлинение рамы
  add('board', mesh(new THREE.BoxGeometry(2.1, .07, .9), M(0xffffff, { map: plankTex }), [-.05, .49, 0], b, { ol: .02 }));
  add('ext', mesh(new THREE.BoxGeometry(1.05, .07, .9), M(0xffffff, { map: plankTex }), [-1.62, .49, 0], b, { ol: .02 }));
  // мотор спереди
  const mo = add('motor', grp(b, [.62, .525, 0]));
  mesh(new THREE.BoxGeometry(.46, .3, .46), M(0x4a4f5c), [0, .15, 0], mo, { ol: .02 });
  mesh(new THREE.BoxGeometry(.4, .14, .4), M(0xff7a1a), [0, .37, 0], mo, { ol: .02 });
  for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.42, .02, .5), M(0x9aa3b5), [0, .06 + i * .065, 0], mo, { ol: 0 });
  CAR.fly = grp(mo, [0, .16, .27]); mesh(new THREE.CylinderGeometry(.15, .15, .05, 20), M(0x9aa3b5), [0, 0, 0], CAR.fly, { rot: [Math.PI / 2, 0, 0], ol: .012 });
  mesh(new THREE.BoxGeometry(.26, .04, .06), M(0x4a4f5c), [0, 0, .03], CAR.fly, { ol: 0 });
  add('stack', tubeBetween(b, V(.52, .95, .1), V(.4, 1.22, .1), .035, M(0x2b2b36)));
  // колёса (передние — на поворотных стойках)
  CAR.wheels = [[WB0, .52], [WB0, -.52], [-WB0, .52], [-WB0, -.52]].map(([a, c]) => wheel(g, [a, WR, c]));
  CAR.axles = [mesh(new THREE.CylinderGeometry(.03, .03, 1.04, 8), M(0x6b6f7c), [WB0, WR, 0], g, { rot: [Math.PI / 2, 0, 0], ol: 0 }),
    mesh(new THREE.CylinderGeometry(.03, .03, 1.04, 8), M(0x6b6f7c), [-WB0, WR, 0], g, { rot: [Math.PI / 2, 0, 0], ol: 0 })];
  // жёсткие бруски (до пружин) и пружины
  CAR.blocks = []; CAR.coils = [];
  [[WB0, .3], [WB0, -.3], [-WB0, .3], [-WB0, -.3]].forEach(([a, c]) => { CAR.blocks.push(mesh(new THREE.BoxGeometry(.12, .2, .1), M(0x8a5a33), [a, .36, c], g, { ol: .012 }));
    const cl2 = grp(g, [a, WR + .03, c]); mesh(coilGeo(.07, .17, 5, .018), M(0xffd23f), [0, 0, 0], cl2, { ol: .006 }); CAR.coils.push(cl2); });
  // сиденье-ящик для водителя
  add('seat', mesh(new THREE.BoxGeometry(.42, .26, .62), M(0xe0a35e), [-.32, .655, 0], b, { ol: .02 }));
  // руль
  const st = add('steer', grp(b, [0, 0, 0]));
  tubeBetween(st, V(.4, .53, 0), V(.12, 1.0, 0), .025, M(0x2b2b36));
  CAR.wheelRing = grp(st, [.11, 1.02, 0], [0, 0, .55]); mesh(new THREE.TorusGeometry(.15, .025, 8, 24), M(0x2b2b36), [0, 0, 0], CAR.wheelRing, { rot: [0, Math.PI / 2, 0], ol: .008 });
  mesh(new THREE.BoxGeometry(.02, .02, .28), M(0x2b2b36), [0, 0, 0], CAR.wheelRing, { ol: 0 });
  // тормоза: педаль и колодки
  const br = add('brakes', grp(b, [0, 0, 0]));
  CAR.pedal = grp(br, [.18, .53, -.12]); mesh(new THREE.BoxGeometry(.04, .16, .1), M(0xe63946), [0, .08, 0], CAR.pedal, { ol: .01 });
  CAR.pads = [[-WB0, .52], [-WB0, -.52], [WB0, .52], [WB0, -.52]].map(([a, c]) => mesh(new THREE.BoxGeometry(.1, .06, .1), M(0xe63946), [a + .05, WR * 2 + .04, c], g, { ol: .01 }));
  // коробка передач и рычаг
  const gb = add('gear', grp(b, [0, 0, 0]));
  mesh(new THREE.BoxGeometry(.28, .2, .3), M(0x9aa3b5), [.28, .625, .02], gb, { ol: .015 });
  CAR.lever = grp(gb, [-.02, .54, -.36]); tubeBetween(CAR.lever, V(0, 0, 0), V(0, .36, 0), .018, M(0x2b2b36)); mesh(new THREE.SphereGeometry(.05, 12, 8), M(0xe63946), [0, .38, 0], CAR.lever, { ol: .008 });
  // крыша и стекло
  const rf = add('roof', grp(b, [0, 0, 0]));
  [[.3, .42], [.3, -.42], [-.82, .42], [-.82, -.42]].forEach(([a, c]) => tubeBetween(rf, V(a, .52, c), V(a, 1.62, c), .025, M(0x2b2b36)));
  mesh(new THREE.BoxGeometry(1.3, .05, 1.0), M(0xffffff, { map: canvasTop }), [-.26, 1.64, 0], rf, { ol: .015 });
  CAR.glass = mesh(new THREE.BoxGeometry(.03, .6, .86), new THREE.MeshToonMaterial({ color: 0xbfe9ff, gradientMap: GRAD, transparent: true, opacity: .3, depthWrite: false }), [.31, 1.28, 0], rf, { ol: 0, cast: false });
  CAR.glass.renderOrder = 2;
  rf.traverse(o => { o.castShadow = false; });   // тень крыши пятнами ложится на лица — без неё
  // дворники
  const wp = add('wipers', grp(b, [0, 0, 0])); CAR.wipers = [-.2, .22].map(c => { const p = grp(wp, [.34, 1.0, c]); mesh(new THREE.BoxGeometry(.02, .42, .025), M(0x1d1340), [0, .21, 0], p, { ol: 0 }); return p; });
  // фары
  const lt = add('lights', grp(b, [0, 0, 0])); CAR.lamps = [.3, -.3].map(c => { const l = grp(lt, [.98, .66, c]);
    mesh(new THREE.CylinderGeometry(.08, .1, .12, 16), M(0x9aa3b5), [0, 0, 0], l, { rot: [0, 0, Math.PI / 2], ol: .01 }); const gl = mesh(new THREE.CircleGeometry(.075, 16), MB(0xfff3c4), [.061, 0, 0], l, { rot: [0, Math.PI / 2, 0], ol: 0 });
    l.userData.halo = halo(l, [.12, 0, 0], 0xfff1a8, .9, 0); return l; });
  CAR.spots = [.3, -.3].map(c => { const s = new THREE.SpotLight(0xfff1c8, 0, 26, .42, .5, 1.2); s.position.set(1.0, .66, c); b.add(s); const tg = new THREE.Object3D(); tg.position.set(8, -.2, c * 1.5); b.add(tg); s.target = tg; return s; });
  // выхлоп с глушителем назад
  const ex = add('exhaust', grp(b, [0, 0, 0]));
  tubeBetween(ex, V(.5, .58, .3), V(.5, .42, .3), .03, M(0x2b2b36)); tubeBetween(ex, V(.5, .42, .3), V(-1.05, .42, .3), .03, M(0x2b2b36));
  mesh(new THREE.CylinderGeometry(.08, .08, .5, 14), M(0x6b6f7c), [-.55, .42, .3], ex, { rot: [0, 0, Math.PI / 2], ol: .012 });
  CAR.tipF = V(-1.08, .42, .3); CAR.tipB = V(-2.12, .42, .3);
  CAR.exTail = tubeBetween(ex, V(-1.05, .42, .3), V(-2.1, .42, .3), .03, M(0x2b2b36));
  // задний диван
  add('bench', mesh(new THREE.BoxGeometry(.5, .26, .86), M(0x3d63d8), [-1.55, .655, 0], b, { ol: .02 }));
  // багажник
  const tk = add('trunk', grp(b, [-2.0, .525, 0])); mesh(new THREE.BoxGeometry(.44, .34, .86), M(0x8a5a33), [-.02, .17, 0], tk, { ol: .02 });
  CAR.lid = grp(tk, [.2, .34, 0]); mesh(new THREE.BoxGeometry(.46, .04, .88), M(0xa8692f), [-.23, .02, 0], CAR.lid, { ol: .012 });
  // финальный кузов
  const sh = add('shell', grp(b, [0, 0, 0])), red = M(0xe63946), wht = M(0xfff4d6);
  [.47, -.47].forEach(c => { mesh(new THREE.BoxGeometry(3.1, .3, .05), red, [-.55, .66, c], sh, { ol: .015 }); mesh(new THREE.BoxGeometry(3.1, .05, .06), wht, [-.55, .72, c], sh, { ol: 0 }); });
  mesh(new THREE.BoxGeometry(.6, .3, .96), red, [.73, .82, 0], sh, { ol: .015 }); mesh(new THREE.BoxGeometry(.04, .3, .7), M(0x9aa3b5), [1.04, .7, 0], sh, { ol: .01 });
  [[WB0, .52], [WB0, -.52], [-WB1, .52], [-WB1, -.52]].forEach(([a, c], i) => { const f = mesh(new THREE.CylinderGeometry(.36, .36, .2, 20, 1, true, -Math.PI / 2, Math.PI), red, [a, WR, c], sh, { rot: [-Math.PI / 2, 0, 0], ol: .012 }); f.userData.rear = i > 1; });
  CAR.shellParts = sh.children.slice();
  for (const o of Object.values(P)) o.userData.p0 = o.position.clone();
  CAR.extOn = 0;
}
// поставить машину: px — положение передней точки отсчёта (центр машины), pz — поперёк; o: {yaw, steer, bounce, spin, ext}
function placeCar(px, pz, o = {}) {
  const ext = o.ext ?? CAR.extOn, wbR = mix(WB0, WB1, ext), yaw = o.yaw || 0;
  const fx = px + Math.cos(yaw) * WB0, rx = px - Math.cos(yaw) * wbR, yf = roadY(fx), yr = roadY(rx), pitch = Math.atan2(yf - yr, WB0 + wbR);
  CAR.g.position.set(px, (yf * wbR + yr * WB0) / (WB0 + wbR), pz); CAR.g.rotation.set(0, yaw, pitch, 'YZX');
  CAR.body.position.y = o.bounce || 0; CAR.body.rotation.set(o.roll || 0, 0, o.pitchB || 0);
  CAR.wheels.forEach((w, i) => { if (i > 1) w.position.x = -wbR; w.rotation.y = i < 2 ? (o.steer || 0) : 0; w.userData.spin.rotation.z = -(o.spin || 0) / WR; });
  CAR.axles[1].position.x = -wbR; CAR.blocks.forEach((bk, i) => { if (i > 1) bk.position.x = -wbR; }); CAR.coils.forEach((c, i) => { if (i > 1) c.position.x = -wbR; });
  CAR.pads.forEach((p, i) => { if (i < 2) p.position.x = -wbR + .05; });
  CAR.p.ext.visible = ext > 0; CAR.p.ext.scale.x = Math.max(.01, ext); CAR.p.ext.position.x = -1.1 - .52 * ext;
  CAR.p.trunk.position.x = -1.05 - .95 * ext; CAR.exTail.visible = ext > .5;
  CAR.g.updateMatrixWorld(true);
}
// какие части видны (k 0..1 — «выскакивание»)
function carParts(K) {
  const pop = (o, k, base = 1) => { o.visible = k > 0; if (o.visible) o.scale.setScalar(base * Math.max(.01, E.back(cl(k)))); };
  // детали кузова «падают» сверху на место с отскоком
  const drop = (o, k) => { o.visible = k > 0; if (!o.visible) return; const p0 = o.userData.p0, kk = cl(k); o.scale.setScalar(1);
    o.position.set(p0.x, p0.y + (1 - E.out(kk)) * 1.6 + Math.sin(seg(kk, .7, 1) * Math.PI) * .05, p0.z); };
  for (const [k, o] of Object.entries(CAR.p)) if (!['ext', 'board', 'shell'].includes(k)) drop(o, K[k] ?? 0);
  CAR.p.board.visible = true;
  CAR.wheels.forEach((w, i) => pop(w, seg(K.wheels ?? 0, i * .2, i * .2 + .4)));
  CAR.axles.forEach(a => { a.visible = (K.wheels ?? 0) > .3; });
  CAR.coils.forEach(c => pop(c, K.springs ?? 0)); CAR.blocks.forEach(bk => { bk.visible = (K.wheels ?? 0) > .3 && (K.springs ?? 0) < .5; });
  CAR.pads.forEach(p => pop(p, K.brakes ?? 0));
  CAR.p.shell.children.forEach((m, i) => pop(m, seg(K.shell ?? 0, i / CAR.p.shell.children.length * .6, i / CAR.p.shell.children.length * .6 + .4)));
  CAR.p.shell.visible = (K.shell ?? 0) > 0; CAR.p.shell.scale.setScalar(1);
}
