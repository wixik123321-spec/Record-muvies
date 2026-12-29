// 3D-мир «Строим самолёт»: поле с мастерской, стог, гора, аэродром, море с островом — и самолёт, который собирается по частям.
// Самолёт смотрит вдоль +x, начало координат — верх доски под пилотом. Деревья и облака «бесконечные»: переносятся вслед за камерой.
const HAY_X = 74, MNT_X = 330, AIR_X = 520, SEA_X = 2000, GH = .7;   // GH — высота доски над землёй на колёсах
const EXT = 1.35;                                                    // на сколько удлиняется фюзеляж
const PL = {};
const plankTex = canvasTex(256, 64, (g, w, h) => { g.fillStyle = '#c98a48'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(90,50,20,.35)'; g.lineWidth = 2;
  for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(0, 6 + i * 6.5 + hh(i) * 3); g.bezierCurveTo(w * .3, i * 7 + hh(i + 3) * 6, w * .7, 8 + i * 6, w, 5 + i * 6.8); g.stroke(); }
  g.fillStyle = 'rgba(60,30,10,.5)'; [[40, 30], [190, 22]].forEach(([a, b]) => { g.beginPath(); g.ellipse(a, b, 7, 4, 0, 0, TAU); g.fill(); }); });
const dirtTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d9b27a'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 500; i++) { g.fillStyle = hh(i) > .5 ? 'rgba(150,100,50,.25)' : 'rgba(255,240,200,.3)'; g.fillRect(hh(i + 7) * w, hh(i + 9) * h, 2 + hh(i + 3) * 5, 2 + hh(i + 4) * 3); } });
dirtTex.wrapS = dirtTex.wrapT = THREE.RepeatWrapping; dirtTex.repeat.set(60, 1);
// лоскутные поля сверху
const fieldTex = canvasTex(1024, 1024, (g, w, h) => { const c = ['#79c450', '#6ab648', '#8fd05c', '#e6cf6a', '#d9b85a', '#5fae3e', '#a8d86a'];
  for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { g.fillStyle = c[Math.floor(hh(i * 7 + j * 13) * c.length)]; g.fillRect(i * w / 6, j * h / 6, w / 6 + 1, h / 6 + 1);
    g.strokeStyle = 'rgba(60,90,30,.18)'; g.lineWidth = 3; for (let k = 1; k < 9; k++) { g.beginPath(); const v = hh(i + j * 5) > .5; if (v) { g.moveTo(i * w / 6 + k * w / 54, j * h / 6); g.lineTo(i * w / 6 + k * w / 54, (j + 1) * h / 6); } else { g.moveTo(i * w / 6, j * h / 6 + k * h / 54); g.lineTo((i + 1) * w / 6, j * h / 6 + k * h / 54); } g.stroke(); } }
  g.strokeStyle = '#efe0b0'; g.lineWidth = 10; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(i * w / 6, 0); g.lineTo(i * w / 6, h); g.moveTo(0, i * h / 6); g.lineTo(w, i * h / 6); g.stroke(); } });
fieldTex.wrapS = fieldTex.wrapT = THREE.RepeatWrapping; fieldTex.repeat.set(16, 16);
function cloudG(par, s, mat, sd, ox = { ol: 0 }) { const c = grp(par); for (let j = 0; j < 6; j++) { const a = j / 6 * TAU; mesh(new THREE.SphereGeometry(1, 14, 10), mat, [Math.cos(a) * 1.5 * s + (hh(sd + j) - .5) * .8, hh(sd + j + 9) * .5 * s, Math.sin(a) * .8 * s], c, { ...ox, cast: false, recv: false, scale: [(.8 + hh(sd + j + 3) * .5) * s, (.55 + hh(sd + j + 5) * .3) * s, (.8 + hh(sd + j + 7) * .4) * s] }); }
  mesh(new THREE.SphereGeometry(1.35 * s, 16, 12), mat, [0, .35 * s, 0], c, { ...ox, cast: false, recv: false, scale: [1.2, .75, 1] }); return c; }
function buildWorld() {
  OBJ.sky = skyDome(scene, 0x4fb4ff, 0xe3f6ff, 280); OBJ.stars = stars(scene, 260, 250); OBJ.stars.visible = false;
  scene.fog = new THREE.Fog(0xe3f6ff, 60, 230);
  OBJ.hemi = new THREE.HemisphereLight(0xeef8ff, 0x8aa06a, 1.6); scene.add(OBJ.hemi);
  OBJ.sun = new THREE.DirectionalLight(0xfff1d6, 2.3); OBJ.sun.castShadow = true; OBJ.sun.shadow.mapSize.set(2048, 2048);
  Object.assign(OBJ.sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 80 }); OBJ.sun.shadow.bias = -.0006; OBJ.sun.shadow.normalBias = .05; scene.add(OBJ.sun, OBJ.sun.target);
  OBJ.ground = mesh(new THREE.PlaneGeometry(1920, 1920), M(0xffffff, { map: fieldTex }), [0, -.02, 0], scene, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  OBJ.lawn = mesh(new THREE.PlaneGeometry(240, 46), M(0xffffff, { map: grassTex('#79c450', '#5fae3e', 24) }), [40, -.008, 0], scene, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  OBJ.lawn2 = mesh(new THREE.PlaneGeometry(240, 46), OBJ.lawn.material, [AIR_X, -.008, 0], scene, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  for (const c of [40, AIR_X]) mesh(new THREE.PlaneGeometry(240, 3.6), M(0xffffff, { map: dirtTex }), [c, .004, 0], scene, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  // бесконечные деревья и облака
  OBJ.trees = []; for (let i = 0; i < 46; i++) { const side = i % 2 ? 1 : -1, tr = tree(scene, [0, 0, side * (7 + hh(i + 40) * 26)], 1 + hh(i + 3) * .9, [0x3fa34d, 0x56b35a, 0x2e8b57][i % 3]); tr.userData.bx = i * 3.2; OBJ.trees.push(tr); }
  OBJ.cloudMat = M(0xffffff, { emissive: 0x8fa6c0, emissiveIntensity: .35 }); OBJ.clouds = [];
  for (let i = 0; i < 22; i++) { const c = cloudG(scene, 1.6 + hh(i) * 1.8, OBJ.cloudMat, i * 11); c.userData.b = [i * 9, hh(i + 1), (i % 2 ? 1 : -1) * (9 + hh(i + 2) * 34)]; OBJ.clouds.push(c); }
  // море облаков (для полёта «выше облаков»)
  OBJ.deck = grp(scene); for (let i = 0; i < 34; i++) { const c = cloudG(OBJ.deck, 2.8 + hh(i + 5) * 1.8, M(0xb4c8e6), i * 17 + 400, { ol: .045, olMat: MB(0x8fb0dd, { side: THREE.BackSide }) }); c.userData.b = [(i % 12) * 6.4, -3.4 - hh(i) * .9, -20 + Math.floor(i / 12) * 11 + hh(i + 2) * 4]; }
  OBJ.deckFloor = mesh(new THREE.PlaneGeometry(700, 700), MB(0x9dbbe4), [0, -5, 0], OBJ.deck, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false, recv: false });
  // мастерская
  OBJ.shed = grp(scene, [-3.0, 0, -4.4]); mesh(new THREE.BoxGeometry(4.4, 2.6, 3), M(0xffffff, { map: plankTex }), [0, 1.3, 0], OBJ.shed, { ol: .03 });
  const roofG = (w, h, d) => { const s = new THREE.Shape(); s.moveTo(-w, 0); s.lineTo(w, 0); s.lineTo(0, h); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return g; };
  mesh(roofG(2.5, 1.2, 3.4), M(0x3d63d8), [0, 2.6, 0], OBJ.shed, { ol: .03 }); mesh(new THREE.BoxGeometry(1.8, 2, .05), M(0x3a2a40), [.4, 1, 1.51], OBJ.shed, { ol: 0 });
  signMesh(OBJ.shed, ['МАСТЕРСКАЯ'], 2.2, .5, '#fff4d6', '#1d1340', [.2, 2.35, 1.56], { fs: 160 });
  // стог
  OBJ.hay = grp(scene, [HAY_X, 0, 0]); lathe([[0, 0], [1.9, 0], [1.85, .7], [1.5, 1.5], [.9, 2.1], [0, 2.35]], M(0xf2c94c), OBJ.hay, [0, 0, 0], { seg: 20, ol: .03 });
  for (let i = 0; i < 18; i++) mesh(new THREE.BoxGeometry(.6, .03, .03), M(0xd9a92a), [Math.cos(i) * 1.45, .4 + hh(i) * 1.4, Math.sin(i) * 1.45], OBJ.hay, { rot: [0, i, .4], ol: 0 });
  OBJ.straw = []; for (let i = 0; i < 26; i++) OBJ.straw.push(mesh(new THREE.BoxGeometry(.36, .03, .03), M(0xf2c94c), [0, 0, 0], scene, { ol: .008 }));
  // гора
  OBJ.mnt = grp(scene, [MNT_X, 0, 0]);
  [[0, 0, 17, 15, 0], [9, -9, 13, 11, 1], [6, 11, 12, 10, 2]].forEach(([a, c, r, h, k]) => { mesh(new THREE.ConeGeometry(r, h, 7, 1), M([0x7d8aa5, 0x8f9ab3, 0x74819c][k], { flatShading: true }), [a, h / 2, c], OBJ.mnt, { ol: .08, rot: [0, k * .7, 0] });
    mesh(new THREE.ConeGeometry(r * .34, h * .34, 7, 1), M(0xffffff, { flatShading: true }), [a, h * .84, c], OBJ.mnt, { ol: .05, rot: [0, k * .7, 0] }); });
  // аэродром: домик, колдун
  OBJ.port = grp(scene, [AIR_X - 3.4, 0, -6]); mesh(new THREE.BoxGeometry(5, 2.2, 2.6), M(0xfff0c8), [0, 1.1, 0], OBJ.port, { ol: .03 }); mesh(new THREE.BoxGeometry(5.4, .2, 3), M(0xe63946), [0, 2.3, 0], OBJ.port, { ol: .03 });
  [-1.6, 0, 1.6].forEach(a => mesh(new THREE.BoxGeometry(1.1, .9, .05), M(0x8fd3ff), [a, 1.1, 1.31], OBJ.port, { ol: .03 })); signMesh(OBJ.port, ['АЭРОДРОМ'], 2.6, .6, '#fff4d6', '#1d1340', [0, 2.8, 1.2], { fs: 190 });
  OBJ.sock = grp(scene, [AIR_X + 3.4, 0, -4]); mesh(new THREE.CylinderGeometry(.05, .05, 3.2, 8), M(0xffffff), [0, 1.6, 0], OBJ.sock, { ol: .015 }); OBJ.sockC = grp(OBJ.sock, [0, 3.1, 0]);
  for (let i = 0; i < 4; i++) mesh(new THREE.CylinderGeometry(.2 - i * .03, .17 - i * .03, .36, 12), M(i % 2 ? 0xffffff : 0xff5a4e), [-.2 - i * .36, 0, 0], OBJ.sockC, { rot: [0, 0, Math.PI / 2], ol: .012 });
  // море и острова
  OBJ.sea = grp(scene, [SEA_X, 0, 0]); const wt = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#22b5d8'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 4; g.lineCap = 'round';
    for (let i = 0; i < 16; i++) { const a = hh(i) * w, b = hh(i + 20) * h; g.beginPath(); g.moveTo(a, b); g.quadraticCurveTo(a + 14, b - 9, a + 28, b); g.stroke(); } }); wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(60, 60); OBJ.seaTex = wt;
  mesh(new THREE.PlaneGeometry(700, 700), M(0xffffff, { map: wt }), [0, .03, 0], OBJ.sea, { rot: [-Math.PI / 2, 0, 0], ol: 0 });
  [[4, -13, 6], [38, -22, 9], [22, 12, 4.5], [-26, -26, 8]].forEach(([a, c, r], k) => { const is = grp(OBJ.sea, [a, 0, c]); mesh(new THREE.SphereGeometry(r, 24, 10), M(0xffe2a0), [0, 0, 0], is, { scale: [1, .16, .8], ol: .04 }); mesh(new THREE.SphereGeometry(r * .62, 20, 10), M(0x5fbf4a), [0, r * .06, 0], is, { scale: [1, .22, .8], ol: .03 });
    for (let j = 0; j < 4; j++) { const p = grp(is, [(hh(k * 5 + j) - .5) * r, r * .13, (hh(k * 5 + j + 9) - .5) * r * .7]); tubeBetween(p, V(0, 0, 0), V(.35, 2.6, 0), .12, M(0xa8692f)); for (let q = 0; q < 6; q++) mesh(new THREE.SphereGeometry(.9, 10, 6), M(0x2e9b57), [.35 + Math.cos(q * TAU / 6) * .7, 2.55, Math.sin(q * TAU / 6) * .7], p, { scale: [1, .12, .3], rot: [0, -q * TAU / 6, -.25], ol: .02 }); } });
  // ящики с банками огурцов
  OBJ.crates = []; for (let i = 0; i < 4; i++) { const c = grp(scene); mesh(new THREE.BoxGeometry(.5, .16, .4), M(0xc98a48), [0, .08, 0], c, { ol: .015 });
    for (let j = 0; j < 5; j++) { const p = [-.16 + (j % 3) * .16 + (j > 2 ? .08 : 0), .24, j > 2 ? .09 : -.09]; mesh(new THREE.CylinderGeometry(.065, .065, .2, 12), M(0x6cbf4a), p, c, { ol: .008 }); mesh(new THREE.CylinderGeometry(.068, .068, .035, 12), M(0xffd23f), [p[0], .355, p[2]], c, { ol: .006 }); } OBJ.crates.push(c); }
  // мошки
  OBJ.flies = []; for (let i = 0; i < 16; i++) OBJ.flies.push(mesh(new THREE.SphereGeometry(.028, 8, 6), M(0x2b2b36), [0, 0, 0], scene, { ol: 0, cast: false }));
  // большое облако, в которое влетаем
  OBJ.fogCloud = cloudG(scene, 6, OBJ.cloudMat, 900);
  buildPlane();
}
// ---------- самолёт ----------
const RED = 0xe63946, CREAM = 0xfff4d6, DARK = 0x2b2b36, STEEL = 0x9aa3b5;
function propeller(par, pos) { const p = grp(par, pos); const s = new THREE.Shape(); s.moveTo(-.045, .06); s.quadraticCurveTo(-.1, .34, -.05, .6); s.quadraticCurveTo(0, .66, .05, .6); s.quadraticCurveTo(.09, .3, .045, .06); s.closePath();
  const bl = grp(p); for (const a of [0, Math.PI]) { const g = new THREE.ExtrudeGeometry(s, { depth: .03, bevelEnabled: false }); g.rotateY(Math.PI / 2); mesh(g, M(0xc98a48), [0, 0, 0], bl, { rot: [a, 0, 0], ol: .012 }); const tip = new THREE.BoxGeometry(.035, .09, .1); mesh(tip, M(0xffd23f), [.015, Math.cos(a) * .57, Math.sin(a) * .57], bl, { ol: 0 }); }
  mesh(new THREE.SphereGeometry(.1, 16, 12), M(RED), [.03, 0, 0], p, { scale: [1.5, 1, 1], ol: .012 });
  const d = mesh(new THREE.CircleGeometry(.64, 36), new THREE.MeshBasicMaterial({ color: 0xfff4d6, transparent: true, opacity: .3, side: THREE.DoubleSide, depthWrite: false }), [.02, 0, 0], p, { rot: [0, Math.PI / 2, 0], ol: 0, cast: false, recv: false }); d.renderOrder = 4;
  p.userData = { bl, d }; return p; }
function motorG(par, pos) { const mo = grp(par, pos);
  mesh(new THREE.BoxGeometry(.42, .3, .4), M(0x4a4f5c), [0, .17, 0], mo, { ol: .02 }); mesh(new THREE.BoxGeometry(.34, .12, .3), M(0xff7a1a), [0, .38, 0], mo, { ol: .018 });
  for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.38, .02, .44), M(STEEL), [0, .08 + i * .06, 0], mo, { ol: 0 });
  mesh(new THREE.CylinderGeometry(.06, .06, .16, 12), M(DARK), [.27, .2, 0], mo, { rot: [0, 0, Math.PI / 2], ol: .01 }); mo.userData.prop = propeller(mo, [.36, .2, 0]); return mo; }
// половинка трубы вдоль x: профиль [[x, r]…], часть 'low' | 'up' | 'roof'
function halfTube(prof, part, mat, par, o = {}) { const ph = part === 'low' ? [0, Math.PI] : part === 'up' ? [Math.PI, Math.PI] : [Math.PI * 1.5 - (o.a || .5), 2 * (o.a || .5)];
  const g = new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[1], p[0])), 30, ph[0], ph[1]); g.rotateZ(-Math.PI / 2); g.computeVertexNormals(); return mesh(g, mat, o.pos || [0, CY, 0], par, o); }
const CY = .4;                       // ось фюзеляжа над доской
const D2 = c => M(c, { side: THREE.DoubleSide });
const GLASS = o => new THREE.MeshToonMaterial({ color: 0xbfe9ff, gradientMap: GRAD, transparent: true, opacity: o, depthWrite: false, side: THREE.DoubleSide });
function rib(par, px, r) { return mesh(new THREE.TorusGeometry(r, .022, 6, 28, Math.PI), M(CREAM), [px, CY, 0], par, { rot: [0, Math.PI / 2, 0], ol: 0, cast: false }); }
function wingGeo(ch, th, span) { const s = new THREE.Shape(); s.moveTo(ch * .5, 0); s.bezierCurveTo(ch * .5, th * .9, ch * .15, th * 1.25, -ch * .1, th * .85); s.lineTo(-ch * .5, .012); s.lineTo(-ch * .5, 0); s.quadraticCurveTo(0, -th * .25, ch * .5, 0); return new THREE.ExtrudeGeometry(s, { depth: span, bevelEnabled: false, curveSegments: 10 }); }
function buildPlane() {
  const g = PL.g = grp(scene), b = PL.b = grp(g), P = PL.p = {}; g.rotation.order = 'YZX';
  const add = (k, pos = [0, 0, 0], par = b) => { P[k] = grp(par, pos); return P[k]; };
  // доска: передняя и хвостовая половины (хвостовая уезжает при удлинении)
  mesh(new THREE.BoxGeometry(1.5, .07, .7), M(0xffffff, { map: plankTex }), [.155, 0, 0], b, { ol: .02 }); PL.board0 = mesh(new THREE.BoxGeometry(.45, .07, .7), M(0xffffff, { map: plankTex }), [1.13, 0, 0], b, { ol: .02 });
  const T2 = PL.tailG = grp(b); PL.board2 = mesh(new THREE.BoxGeometry(1.5, .07, .7), M(0xffffff, { map: plankTex }), [-1.32, 0, 0], T2, { ol: .02 });
  PL.mid = mesh(new THREE.BoxGeometry(1, .07, .7), M(0xffffff, { map: plankTex }), [0, 0, 0], b, { ol: .02 });
  // моторы
  PL.m1 = motorG(b, [1.12, .03, 0]); PL.m2 = motorG(b, [0, 0, 0]);
  add('seat'); mesh(new THREE.BoxGeometry(.42, .26, .56), M(0xe0a35e), [.12, .165, 0], P.seat, { ol: .02 });
  // колёса: две стойки и носовая; [пивот] вращается при уборке
  PL.gear = [[.05, .72], [.05, -.72], [.95, 0]].map(([a, c], i) => { const pv = grp(b, [a, -.06, c]); const st = tubeBetween(pv, V(0, 0, 0), V(0, -.44, 0), .03, M(DARK)); const w = grp(pv, [0, -.44, 0]);
    const wh = grp(w); mesh(new THREE.CylinderGeometry(.2, .2, .11, 22), M(DARK), [0, 0, 0], wh, { rot: [Math.PI / 2, 0, 0], ol: .014 }); mesh(new THREE.CylinderGeometry(.11, .11, .13, 16), M(0xffd23f), [0, 0, 0], wh, { rot: [Math.PI / 2, 0, 0], ol: .008 }); for (let q = 0; q < 3; q++) mesh(new THREE.BoxGeometry(.2, .035, .14), M(RED), [0, 0, 0], wh, { rot: [0, 0, q * Math.PI / 3], ol: 0 });
    const pts = []; for (let q = 0; q <= 5 * 20; q++) { const an = q / 20 * TAU; pts.push(V(Math.cos(an) * .075, -q / 100 * .28, Math.sin(an) * .075)); }
    const coil = grp(pv, [0, -.04, 0]); mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 110, .02, 6, false), M(0xffd23f), [0, 0, 0], coil, { ol: .006 });
    return { pv, st, w, wh, coil, i }; });
  PL.axle = mesh(new THREE.CylinderGeometry(.03, .03, 1.5, 8), M(DARK), [.05, -.07, 0], b, { rot: [Math.PI / 2, 0, 0], ol: .01 });
  // крылья: левое/правое, элероны, рёбра
  const W2 = add('wings', [-.05, -.1, 0]); PL.ail = []; PL.wings = [1, -1].map(s => { const w = grp(W2); const geo = wingGeo(1.0, .13, 2.55); if (s < 0) geo.translate(0, 0, -2.55); mesh(geo, M(CREAM), [0, 0, 0], w, { ol: .02 });
    for (let i = 1; i < 5; i++) mesh(wingGeo(1.01, .137, .035), M(0xe8c98a), [0, .002, s * i * .52 - .017], w, { ol: 0 }); const tg = wingGeo(1.02, .14, .34); mesh(tg, M(RED), [0, 0, s > 0 ? 2.24 : -2.58], w, { ol: .015 });
    const al = grp(w, [-.46, .02, s * 1.72]); mesh(new THREE.BoxGeometry(.24, .035, .85), M(0xffd23f), [-.12, 0, 0], al, { ol: .014 }); PL.ail.push(al); return w; });
  // баки в крыльях
  const tk = add('tanks', [-.05, 0, 0]); PL.tanks = [1, -1].map(s => { const c = grp(tk, [.08, .0, s * .72]); mesh(new THREE.CylinderGeometry(.13, .13, .62, 18), M(0xff7a1a), [0, 0, 0], c, { rot: [Math.PI / 2, 0, 0], ol: .014 }); [-.2, .2].forEach(q => mesh(new THREE.CylinderGeometry(.135, .135, .05, 18), M(CREAM), [0, 0, q], c, { rot: [Math.PI / 2, 0, 0], ol: 0 })); return c; });
  PL.caps = [1, -1].map(s => mesh(new THREE.CylinderGeometry(.06, .06, .05, 14), M(0xff7a1a), [.05, .065, s * .72], b, { ol: .01 }));
  // хвост: стабилизатор, киль; рули отдельно
  const tl = add('tail', [-1.85, .03, 0], T2); [1, -1].forEach(s => { const geo = wingGeo(.55, .07, .95); if (s < 0) geo.translate(0, 0, -.95); mesh(geo, M(CREAM), [0, 0, 0], tl, { ol: .016 }); mesh(wingGeo(.56, .078, .16), M(RED), [0, 0, s > 0 ? .8 : -.96], tl, { ol: .012 }); });
  { const s = new THREE.Shape(); s.moveTo(.42, 0); s.quadraticCurveTo(.1, .15, -.05, .78); s.lineTo(-.28, .8); s.lineTo(-.28, 0); s.closePath(); const geo = new THREE.ExtrudeGeometry(s, { depth: .06, bevelEnabled: false }); geo.translate(0, 0, -.03); mesh(geo, M(RED), [0, .02, 0], tl, { ol: .016 }); }
  const rd = add('rud', [-1.85, .03, 0], T2); PL.elev = grp(rd, [-.29, .01, 0]); [1, -1].forEach(s => mesh(new THREE.BoxGeometry(.2, .035, .8), M(0xffd23f), [-.1, 0, s * .5], PL.elev, { ol: .014 }));
  PL.rudder = grp(rd, [-.3, .42, 0]); mesh(new THREE.BoxGeometry(.2, .72, .045), M(0xffd23f), [-.1, 0, 0], PL.rudder, { ol: .014 });
  // ручка управления
  PL.stick = grp(b, [.56, .04, 0]); tubeBetween(PL.stick, V(0, 0, 0), V(-.04, .42, 0), .022, M(DARK)); mesh(new THREE.SphereGeometry(.05, 12, 8), M(RED), [-.045, .45, 0], PL.stick, { ol: .008 });
  // кабина: корпус до сиденья и стеклянный фонарь
  const cb = add('cabin'); PL.hullF = halfTube([[-.62, .7], [-.2, .72], [.35, .7], [.85, .55], [1.02, .42]], 'low', D2(RED), cb, { ol: .02 });
  PL.canopy = grp(b); const can = halfTube([[-.62, .02], [-.6, .42], [-.45, .62], [-.15, .73], [.2, .74], [.5, .62], [.72, .4], [.8, .02]], 'up', GLASS(.2), PL.canopy, { ol: 0, cast: false }); can.renderOrder = 3;
  [-.44, .62].forEach((q, i) => rib(PL.canopy, q, i ? .5 : .63)); { const r = mesh(new THREE.BoxGeometry(1.42, .03, .05), M(CREAM), [.09, CY, .7], PL.canopy, { ol: 0, cast: false }); r.visible = false; }
  // герметичный фюзеляж: нос, хвостовой конус, крыша
  const no = add('nose'); PL.noseC = halfTube([[.85, .55], [1.02, .5], [1.3, .36], [1.48, .16], [1.52, .01]], 'low', D2(RED), no, { ol: .02 }); halfTube([[.7, .5], [.85, .52], [1.02, .5], [1.3, .36], [1.48, .16], [1.52, .01]], 'up', D2(RED), no, { ol: .02 });
  const hl = add('hull', [0, 0, 0], T2); PL.cone = halfTube([[-2.12, .1], [-1.8, .24], [-1.3, .46], [-.9, .62], [-.62, .7]], 'low', D2(RED), hl, { ol: .02 }); halfTube([[-2.12, .1], [-1.8, .24], [-1.3, .46], [-.9, .62], [-.62, .7]], 'up', D2(CREAM), hl, { ol: .02 });
  // средняя секция (удлинение): низ, окна, крыша
  const md = add('midS'); PL.midLow = halfTube([[-.5, .7], [.5, .7]], 'low', D2(RED), md, { ol: .02 }); const mg = halfTube([[-.5, .7], [.5, .7]], 'up', GLASS(.2), md, { ol: 0, cast: false }); mg.renderOrder = 3; halfTube([[-.5, .715], [.5, .715]], 'roof', D2(CREAM), md, { ol: .012, a: .62, cast: false });
  PL.ribs = [-.5, 0, .5].map(q => rib(b, q, .71));
  // кресла
  add('seats'); [-.78, -1.5].forEach(q => { mesh(new THREE.BoxGeometry(.44, .26, .56), M(0x3d63d8), [q, .165, 0], P.seats, { ol: .02 }); mesh(new THREE.BoxGeometry(.1, .5, .56), M(0x3d63d8), [q - .24, .5, 0], P.seats, { ol: .02 }); });
  // багажный отсек — люк в хвостовом конусе
  const cg = add('cargo', [-1.02, CY - .02, .0], T2); cg.rotation.set(0, -.2, 0); PL.hatch = grp(cg, [.05, .0, .585]); mesh(new THREE.BoxGeometry(.5, .36, .04), M(0xffd23f), [0, -.18, .0], PL.hatch, { ol: .014 }); mesh(new THREE.BoxGeometry(.14, .045, .04), M(DARK), [0, -.28, .03], PL.hatch, { ol: 0 }); PL.hole = mesh(new THREE.BoxGeometry(.46, .32, .04), M(0x1d1340), [.05, -.18, .545], cg, { ol: 0, rot: [.3, 0, 0] });
  // отделка: полоса, огни
  const tr = add('trim'); PL.stripe = [1, -1].map(s => mesh(new THREE.BoxGeometry(1, .07, .02), M(CREAM), [0, CY - .02, s * .71], tr, { ol: 0 }));
  PL.navL = [[2.58, 0x2ec27e], [-2.58, 0xff3b5c]].map(([z, c]) => { const l = grp(P.wings, [.1, .05, z]); mesh(new THREE.SphereGeometry(.06, 10, 8), MB(c), [0, 0, 0], l, { ol: 0 }); l.userData.h = halo(l, [0, 0, 0], c, 1.0, .8); return l; });
  // шланг «воздух»
  PL.air = grp(b, [-.42, .05, -.42]); mesh(new THREE.CylinderGeometry(.12, .12, .5, 16), M(0x35c8ff), [0, .28, 0], PL.air, { ol: .014 }); mesh(new THREE.SphereGeometry(.12, 14, 10), M(0x35c8ff), [0, .53, 0], PL.air, { ol: .012 }); mesh(new THREE.CylinderGeometry(.035, .035, .1, 8), M(STEEL), [0, .68, 0], PL.air, { ol: .008 });
  // шарф пилота
  PL.scarf = []; for (let i = 0; i < 7; i++) PL.scarf.push(mesh(new THREE.BoxGeometry(.13, .1, .035), M(i % 2 ? 0xffffff : 0xff3b5c), [0, 0, 0], b, { ol: .008 }));
  for (const o of Object.values(P)) o.userData.p0 = o.position.clone();
  // крыша/стёкла не бросают тень на лица
  [PL.canopy, P.midS].forEach(o => o.traverse(m => { m.castShadow = false; }));
}
// K — готовность частей 0..1; o: {gearUp 0..1, spin, rpm 0..1, ext 0..1, susp, stick:[pitch,roll], twin 0..1}
function planeParts(K, o = {}) {
  const P = PL.p, ext = o.ext || 0, back = -EXT * ext, wx = mix(-.05, -.55, ext);
  const drop = (ob, k, dir = 1) => { ob.visible = k > 0; if (!ob.visible) return; const p0 = ob.userData.p0, kk = cl(k); ob.position.set(p0.x, p0.y + dir * (1 - E.out(kk)) * 1.6 + Math.sin(seg(kk, .7, 1) * Math.PI) * .05, p0.z); };
  const pop = (ob, k) => { ob.visible = k > 0; if (ob.visible) ob.scale.setScalar(Math.max(.01, E.back(cl(k)))); };
  drop(P.seat, K.seat ?? 1); PL.tailG.position.x = back; PL.mid.visible = ext > 0; PL.mid.scale.x = Math.max(.01, EXT * ext); PL.mid.position.x = -.58 - EXT * ext / 2;
  // крылья выезжают с боков
  P.wings.visible = (K.wings || 0) > 0; P.wings.position.x = wx; PL.wings.forEach((w, i) => { const k = E.out(cl(K.wings || 0)); w.position.z = (i ? -1 : 1) * ((1 - k) * 2.6 + .0); w.scale.setScalar(1); });
  PL.ail.forEach(a => pop(a, K.rud || 0));
  drop(P.tail, K.tail || 0); drop(P.rud, K.rud || 0); pop(PL.stick, K.rud || 0);
  drop(P.cabin, K.cabin || 0, -1); PL.canopy.visible = (K.canopy || 0) > 0; PL.canopy.position.y = (1 - E.out(cl(K.canopy || 0))) * 1.5;
  P.nose.visible = (K.nose || 0) > 0; P.nose.position.x = (1 - E.out(cl(K.nose || 0))) * 1.6; P.hull.visible = (K.hull || 0) > 0; P.hull.position.x = -(1 - E.out(cl(K.hull || 0))) * 2;
  P.midS.visible = ext > .02 && (K.hull || 0) > 0; P.midS.position.x = -.62 - EXT * ext / 2; P.midS.scale.x = Math.max(.01, EXT * ext); PL.ribs.forEach((r, i) => { r.visible = P.midS.visible && ext > .6; r.position.x = -.62 - EXT * ext * [0, .5, 1][i]; });
  drop(P.seats, K.seats || 0); P.cargo.visible = (K.cargo || 0) > 0; if (P.cargo.visible) P.cargo.scale.setScalar(Math.max(.01, E.back(cl(K.cargo)))); PL.hatch.rotation.x = .3 - (o.hatch || 0) * 2.2; PL.hole.visible = (o.hatch || 0) > .03; PL.board0.visible = (K.nose || 0) < .6;
  P.trim.visible = (K.trim || 0) > 0; PL.stripe.forEach(s => { s.scale.x = (1.45 + EXT * ext) * cl(K.trim || 0); s.position.x = .1 - EXT * ext / 2; }); PL.navL.forEach(l => { l.visible = (K.trim || 0) > .5; });
  PL.air.visible = (K.air || 0) > 0; if (PL.air.visible) PL.air.scale.setScalar(E.back(cl(K.air)));
  // баки: опускаются в крылья, остаётся крышка
  const tk = K.tanks || 0; P.tanks.visible = tk > 0 && tk < 1; P.tanks.position.x = wx; PL.tanks.forEach(c => { c.position.y = mix(1.4, -.12, E.out(seg(tk, 0, .5))) - .0; c.position.y = mix(1.5, .18, E.out(seg(tk, 0, .45))) - .3 * E.io(seg(tk, .6, 1)); }); PL.caps.forEach((c, i) => { c.visible = tk >= .95; c.position.x = wx + .08; });
  // моторы: нос → крылья
  const tw = E.io(cl(o.twin || 0)), wm = V(wx + .5, .02, 1.35); PL.m1.position.set(mix(1.12, wm.x, tw), mix(.03, wm.y, tw) + Math.sin(tw * Math.PI) * 1.0, mix(0, wm.z, tw)); PL.m2.visible = tw > 0; PL.m2.position.set(wm.x, wm.y + (1 - tw) * 2.2, -wm.z);
  [PL.m1, PL.m2].forEach((m, i) => { const p = m.userData.prop, r = o.rpm ?? 1; p.userData.bl.rotation.x = (o.spin || 0) * (i ? -1 : 1) + i; p.userData.d.material.opacity = .34 * cl(r * 1.5 - .4); p.userData.d.visible = r > .3; });
  // шасси
  const wk = K.wheels ?? 1, sp = K.springs || 0; PL.axle.visible = wk > .3 && (K.wings || 0) < .5; PL.gear.forEach((gr, i) => { pop(gr.pv, seg(wk, i * .2, i * .2 + .5)); const u = E.io(cl((o.gearUp || 0) * 1.3 - i * .15)); gr.pv.rotation.set(i < 2 ? (i ? 1 : -1) * -u * 1.52 : 0, 0, i === 2 ? -u * 1.5 : 0); gr.pv.position.x = i < 2 ? (sp > 0 ? wx + .1 : .05) : .95;
    pop(gr.coil, sp); const c = (o.susp || 0) * .13; gr.w.position.y = -.44 + c; gr.coil.scale.y = (1 - c / .28) * (gr.coil.visible ? gr.coil.scale.y : 1); gr.w.scale.setScalar(1 + .22 * cl(sp)); gr.wh.rotation.z = -(o.roll || 0) / .2; if (u > .98) gr.pv.visible = i < 2 ? false : false; });
  const [sx, sy] = o.stick || [0, 0]; PL.stick.rotation.set(sy * .5, 0, sx * .45); PL.elev.rotation.z = -sx * .5; PL.rudder.rotation.y = sy * .4; PL.ail.forEach((a, i) => { a.rotation.z = (i ? 1 : -1) * sy * .5; });
}
function placePlane(px, py, pz, o = {}) { PL.g.position.set(px, py, pz); PL.g.rotation.set(o.roll || 0, o.yaw || 0, o.pitch || 0, 'YZX'); PL.b.position.set(0, o.bounce || 0, 0); PL.b.rotation.set(o.shR || 0, 0, o.shP || 0); PL.g.updateMatrixWorld(true); }
