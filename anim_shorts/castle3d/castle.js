// 3D-мир «Строим замок»: холм-диорама с разрезом земли спереди. Общие помощники (рендер, toon-материалы, люди)
// берутся из ../farm3d_full/world.js; здесь только постройки замка. Всё создаётся один раз в buildCastle().
const ZC = 7.6;                 // передний срез холма
const CX = 0, CZ = -4, HW = 6;  // центр двора и полуширина стен (стены: x ±6, z −10..2)
const WALL_H = 3.6, WALL_T = .8;
const STONE = 0xd9d2c6, STONE_D = 0xb9b1a4;
const stoneTex = canvasTex(256, 256, (g) => {
  g.fillStyle = '#d6cfc3'; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 4; r++) for (let k = -1; k < 3; k++) {
    const x0 = k * 128 + (r % 2) * 64, v = hh(r * 7 + k * 3 + 11);
    g.fillStyle = `rgb(${200 + v * 30 | 0},${193 + v * 28 | 0},${182 + v * 26 | 0})`; g.fillRect(x0 + 3, r * 64 + 3, 122, 58);
  }
  g.fillStyle = 'rgba(29,19,64,.55)'; for (let r = 0; r <= 4; r++) g.fillRect(0, r * 64 - 2, 256, 5);
  for (let r = 0; r < 4; r++) for (let k = 0; k < 3; k++) g.fillRect(k * 128 + (r % 2) * 64 - 2, r * 64, 5, 64);
});
stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping; stoneTex.repeat.set(.5, .5);
const SM = () => M(0xffffff, { map: stoneTex });
// UV в «метрах», чтобы камень был одного размера на любых деталях
function boxUV(w, h, d) {
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let i = 0; i < uv.count; i++) { const f = dims[Math.floor(i / 4)]; uv.setXY(i, uv.getX(i) * f[0], uv.getY(i) * f[1]); }
  return g;
}
function cylUV(rt, rb, h, seg) {
  const g = new THREE.CylinderGeometry(rt, rb, h, seg, 1), uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * TAU * rb, uv.getY(i) * h);
  return g;
}
function crenGeo(len, h, th, mw = .5, mh = .55) { // стена с зубцами: профиль по длине, выдавлен на толщину
  const s = new THREE.Shape(); s.moveTo(-len / 2, 0); s.lineTo(len / 2, 0); s.lineTo(len / 2, h + mh);
  const n = Math.max(1, Math.round(len / (mw * 2))), st = len / n;
  for (let i = n - 1; i >= 0; i--) { const xa = -len / 2 + i * st; s.lineTo(xa + st * .5, h + mh); s.lineTo(xa + st * .5, h); s.lineTo(xa, h); if (i) s.lineTo(xa, h + mh); }
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: false }); g.translate(0, 0, -th / 2); return g;
}
function lathe(pts, seg = 8) { return new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), seg); }
function prismRoof(w, d, hgt, col, par, pos) { // двускатная крыша: треугольник по ширине, выдавлен в глубину
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, hgt); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2);
  return mesh(g, M(col), pos, par, { ol: .04 });
}
function makeFlame(par, pos, s = 1) {
  const g = grp(par, pos); g.scale.setScalar(s);
  const o = new THREE.Mesh(new THREE.ConeGeometry(.28, .8, 8), new THREE.MeshBasicMaterial({ color: 0xff6a1a })); o.position.y = .4; g.add(o);
  const i = new THREE.Mesh(new THREE.ConeGeometry(.16, .5, 8), new THREE.MeshBasicMaterial({ color: 0xffe066 })); i.position.set(0, .28, .05); g.add(i);
  const ol = new THREE.Mesh(new THREE.ConeGeometry(.33, .9, 8), INKM); ol.position.y = .42; g.add(ol);
  g.userData.base = s; return g;
}
function flick(f, t, k = 1) { const ph = f.userData.ph ?? (f.userData.ph = hh(f.id) * 9); f.scale.set(f.userData.base * k * (1 + .12 * Math.sin(t * 23 + ph)), f.userData.base * k * (1 + .3 * Math.sin(t * 17 + ph * 2) * Math.sin(t * 7 + ph)), f.userData.base * k); }
function puff(par, col = 0x8a8a96, op = .8) { const m = new THREE.Mesh(new THREE.SphereGeometry(.4, 10, 8), new THREE.MeshToonMaterial({ color: col, gradientMap: GRAD, transparent: true, opacity: op, depthWrite: false })); par.add(m); m.visible = false; return m; }
function setBeam(m, a, b) { const d = new THREE.Vector3().subVectors(b, a), L = d.length(); m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); m.scale.set(1, L, 1); }
// ---------- люди ----------
function makeBandit(top) {
  const p = makePerson({ top, scarf: 0x2a2540, hat: 0x4a3b30, pants: 0x4a3a2a });
  mesh(new THREE.BoxGeometry(.44, .17, .08), M(0x2a2540), [0, -.12, .29], p.userData.head, { ol: .015, cast: false });
  p.userData.brows.forEach(b => b.scale.set(1.3, 1.6, 1)); return p;
}
function makeGuard() {
  const p = makePerson({ top: 0x3d63d8, scarf: 0xffd23f, hat: 0xaab4c4, pants: 0x2a3f7a });
  const sp = grp(p, [-.33, 0, .12]); mesh(new THREE.CylinderGeometry(.035, .035, 2.6, 8), M(0x8d5a3b), [0, 1.3, 0], sp, { ol: .015 });
  mesh(new THREE.ConeGeometry(.08, .3, 8), M(0xc9d2de), [0, 2.75, 0], sp, { ol: .015 }); p.userData.spear = sp; return p;
}
function bowProp(par) { const g = grp(par, [0, -.05, .05]); mesh(new THREE.TorusGeometry(.38, .03, 6, 14, Math.PI), M(0x8d5a3b), [0, 0, 0], g, { rot: [0, Math.PI / 2, Math.PI / 2], ol: .012 });
  mesh(new THREE.CylinderGeometry(.008, .008, .76, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }), [0, 0, 0], g, { ol: 0, cast: false }); return g; }
function torchProp(par) { const g = grp(par, [0, -.05, 0]); mesh(new THREE.CylinderGeometry(.04, .05, .7, 8), M(0x6b4a2a), [0, 0, .25], g, { rot: [Math.PI / 2, 0, 0], ol: .012 });
  g.userData.fl = makeFlame(g, [0, 0, .62], .55); g.userData.fl.rotation.x = Math.PI / 2; return g; }
function shovelProp(par) { const g = grp(par); mesh(new THREE.CylinderGeometry(.03, .03, 1.1, 6), M(0x8d5a3b), [0, 0, .45], g, { rot: [Math.PI / 2, 0, 0], ol: .012 });
  mesh(new THREE.BoxGeometry(.22, .04, .28), M(0x9aa4b5), [0, 0, 1.05], g, { ol: .012 }); return g; }
// ---------- постройки ----------
function sqTower(par, px, pz, w, h) {
  const g = grp(par, [px, 0, pz]); mesh(boxUV(w, h, w), SM(), [0, h / 2, 0], g, { ol: .05 });
  for (let i = 0; i < 4; i++) for (const k of [-1, 1]) { const a = i * Math.PI / 2, ox = Math.cos(a) * (w / 2 - .14), oz = Math.sin(a) * (w / 2 - .14), tx = -Math.sin(a) * k * w * .28, tz = Math.cos(a) * k * w * .28;
    mesh(boxUV(.42, .5, .28), SM(), [ox + tx, h + .25, oz + tz], g, { rot: [0, a, 0], ol: .025 }); }
  return g;
}
function rdTower(par, px, pz, r, h, roofCol) {
  const g = grp(par, [px, 0, pz]); mesh(cylUV(r, r * 1.05, h, 22), SM(), [0, h / 2, 0], g, { ol: .05 });
  for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; mesh(boxUV(.4, .5, .26), SM(), [Math.cos(a) * (r - .1), h + .25, Math.sin(a) * (r - .1)], g, { rot: [0, -a + Math.PI / 2, 0], ol: .025 }); }
  const roof = mesh(new THREE.ConeGeometry(r * 1.18, r * 1.7, 22), M(roofCol), [0, h + .55 + r * .85, 0], g, { ol: .05 }); g.userData.roof = roof;
  const fl = flagOn(g, [0, h + .55 + r * 1.7, 0], .9); g.userData.flag = fl; return g;
}
const flagTex = canvasTex(128, 80, (g) => { g.fillStyle = '#ffd23f'; g.fillRect(0, 0, 128, 80); g.fillStyle = '#e63946'; g.fillRect(0, 26, 128, 28); g.fillStyle = INK; g.fillRect(0, 0, 6, 80); });
function flagOn(par, pos, s = 1) { const g = grp(par, pos); g.scale.setScalar(s); mesh(new THREE.CylinderGeometry(.04, .04, 1.4, 6), M(0x6b4a2a), [0, .7, 0], g, { ol: .012 });
  const f = grp(g, [0, 1.15, 0]); const pg = new THREE.PlaneGeometry(1, .6, 6, 1); pg.translate(.5, 0, 0);
  const fm = new THREE.Mesh(pg, new THREE.MeshToonMaterial({ map: flagTex, gradientMap: GRAD, side: THREE.DoubleSide })); f.add(fm); g.userData.cloth = fm; g.userData.p0 = pg.attributes.position.array.slice(); return g; }
function waveFlag(fg, t) { const pa = fg.userData.cloth.geometry.attributes.position, p0 = fg.userData.p0; for (let i = 0; i < pa.count; i++) { const xx = p0[i * 3]; pa.setZ(i, Math.sin(t * 6 - xx * 4 + fg.id) * .12 * xx); } pa.needsUpdate = true; }
function house(par, px, pz, ry, w, d, roofCol, wallCol = 0xf5e6c8) {
  const g = grp(par, [px, 0, pz]); g.rotation.y = ry; const hgt = 1.5 + hh(px * 3 + pz) * .6;
  mesh(new THREE.BoxGeometry(w, hgt, d), M(wallCol), [0, hgt / 2, 0], g, { ol: .035 });
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.1, hgt, .06), M(0x6b4a2a), [s * (w / 2 - .05), hgt / 2, d / 2 + .02], g, { ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(w, .1, .06), M(0x6b4a2a), [0, hgt * .55, d / 2 + .02], g, { ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(.45, .8, .06), M(0x8d5a3b), [-w * .2, .4, d / 2 + .03], g, { ol: .015, cast: false });
  mesh(new THREE.BoxGeometry(.4, .35, .06), M(0xbfe9ff), [w * .22, hgt * .55 + .35, d / 2 + .03], g, { ol: .015, cast: false });
  const rf = prismRoof(w + .4, d + .4, .9 + w * .15, roofCol, g, [0, hgt, 0]); g.userData.h = hgt; return g;
}
function stall(par, px, pz, ry, col, goods) {
  const g = grp(par, [px, 0, pz]); g.rotation.y = ry;
  for (const [lx, lz] of [[-.8, -.4], [.8, -.4], [-.8, .4], [.8, .4]]) mesh(new THREE.BoxGeometry(.1, 1.7, .1), M(0x8d5a3b), [lx, .85, lz], g, { ol: .015 });
  mesh(new THREE.BoxGeometry(1.8, .1, .9), M(0xc98a48), [0, .8, 0], g, { ol: .02 });
  const aw = canvasTex(128, 32, (c) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#ffffff' : col; c.fillRect(i * 16, 0, 16, 32); } });
  mesh(new THREE.BoxGeometry(2, .08, 1.2), M(0xffffff, { map: aw }), [0, 1.75, .1], g, { rot: [.25, 0, 0], ol: .02 });
  for (let i = 0; i < 6; i++) mesh(new THREE.SphereGeometry(.12, 8, 6), M(goods[i % goods.length]), [-.6 + i * .24, .95, -.1 + (i % 2) * .2], g, { ol: .012, cast: false });
  return g;
}
function tent(par, px, pz, col) { const g = grp(par, [px, 0, pz]); mesh(new THREE.ConeGeometry(1.2, 1.8, 6), M(col), [0, .9, 0], g, { ol: .04 });
  mesh(new THREE.BoxGeometry(.5, .8, .05), M(0x2a2540), [0, .4, 1.02], g, { rot: [-.5, 0, 0], ol: 0, cast: false }); return g; }
function campfire(par, px, pz) { const g = grp(par, [px, 0, pz]); for (let i = 0; i < 3; i++) mesh(new THREE.CylinderGeometry(.07, .07, .8, 6), M(0x6b4a2a), [0, .07, 0], g, { rot: [Math.PI / 2, i * 1.05, 0], ol: .012 });
  g.userData.fl = makeFlame(g, [0, .05, 0], .8); return g; }
function ladder(par) { const g = grp(par); const L = 4.6; for (const s of [-.3, .3]) mesh(new THREE.BoxGeometry(.08, L, .08), M(0xb97a3e), [s, L / 2, 0], g, { ol: .015 });
  for (let i = 0; i < 9; i++) mesh(new THREE.BoxGeometry(.6, .06, .06), M(0xb97a3e), [0, .35 + i * .5, 0], g, { ol: .01, cast: false }); return g; }
// ---------- сборка ----------
function buildCastle() {
  skyDome();
  OBJ.hemi = new THREE.HemisphereLight(0xe8f6ff, 0x7cc95c, 1.5); scene.add(OBJ.hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -22, right: 22, top: 22, bottom: -22, near: 1, far: 120 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03; scene.add(sun); scene.add(sun.target); OBJ.sun = sun;
  OBJ.fire = new THREE.PointLight(0xff8a2a, 0, 16, 1.4); scene.add(OBJ.fire);
  scene.fog = new THREE.Fog(0xd8f0ff, 80, 220);
  const W0 = grp(scene); OBJ.world = W0;
  // холм: трапеция (склоны по бокам), спереди — разрез земли
  const soilTex = canvasTex(512, 512, (g) => { g.fillStyle = '#93603a'; g.fillRect(0, 0, 512, 512);
    g.fillStyle = 'rgba(60,35,20,.35)'; for (let i = 0; i < 46; i++) { g.beginPath(); g.ellipse(hh(i) * 512, hh(i + 77) * 512, 12 + hh(i + 3) * 18, 7 + hh(i + 4) * 9, 0, 0, TAU); g.fill(); }
    g.fillStyle = 'rgba(165,155,145,.9)'; for (let i = 0; i < 12; i++) { g.beginPath(); g.ellipse(30 + hh(i + 30) * 452, 30 + hh(i + 31) * 452, 14, 10, hh(i), 0, TAU); g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); } });
  soilTex.wrapS = soilTex.wrapT = THREE.RepeatWrapping; soilTex.repeat.set(1 / 6, 1 / 6);
  OBJ.grass = M(0x6cc04a);
  { const s = new THREE.Shape(); s.moveTo(-24, 0); s.lineTo(24, 0); s.lineTo(34, -12); s.lineTo(-34, -12); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, { depth: 80, bevelEnabled: false });
    OBJ.hill = mesh(g, [M(0xffffff, { map: soilTex }), OBJ.grass], [0, 0, ZC - 80], W0, { ol: 0, cast: false }); }
  mesh(new THREE.BoxGeometry(48, .12, .12), M(0x3f8f35), [0, -.03, ZC], W0, { ol: .03, cast: false });
  OBJ.valley = mesh(new THREE.BoxGeometry(600, 1, 600), M(0x7cc95c), [0, -12.5, -60], W0, { ol: 0, cast: false });
  OBJ.hills = []; for (let i = 0; i < 9; i++) OBJ.hills.push(mesh(new THREE.SphereGeometry(1, 24, 12), M(i % 2 ? 0x7cc95c : 0x93d66a), [-110 + i * 28, -12, -110 - (i % 3) * 14], W0, { scale: [26 + hh(i) * 12, 16 + hh(i + 3) * 12, 16], ol: 0, cast: false }));
  const VT = grp(W0, [0, -12, 0]); for (let i = 0; i < 30; i++) { const a = hh(i + 50) * TAU, r = 40 + hh(i + 51) * 40; tree(VT, Math.cos(a) * r, -40 + Math.sin(a) * r * .6, 1.4 + hh(i + 52), i % 3 === 0); }
  for (let i = 0; i < 12; i++) tree(W0, -22 + i * 4 + hh(i + 70), -34 - hh(i + 71) * 8, 1 + hh(i + 72) * .5, i % 2 === 0);
  OBJ.clouds = grp(scene); OBJ.cloudMat = M(0xffffff, { fog: false });
  for (let i = 0; i < 10; i++) { const c = grp(OBJ.clouds, [-60 + i * 14, 22 + hh(i + 60) * 8, -70 - hh(i + 61) * 14]); for (let k = 0; k < 4; k++) mesh(new THREE.SphereGeometry(2.4 + hh(i * 4 + k) * 1.5, 14, 10), OBJ.cloudMat, [k * 2.6 - 3.9, hh(i * 4 + k + 1) * 1.2, 0], c, { ol: 0, cast: false }); }
  OBJ.moon = mesh(new THREE.SphereGeometry(3.5, 20, 14), new THREE.MeshBasicMaterial({ color: 0xfff6c8, fog: false }), [24, 44, -120], scene, { ol: 0, cast: false });
  OBJ.sunBall = mesh(new THREE.SphereGeometry(5, 20, 14), new THREE.MeshBasicMaterial({ color: 0xfff3b0, fog: false }), [-40, 50, -140], scene, { ol: 0, cast: false });
  // брёвна
  OBJ.logs = []; for (let i = 0; i < 9; i++) { const row = i < 4 ? 0 : i < 7 ? 1 : 2, k = i < 4 ? i : i < 7 ? i - 4 : i - 7, n = [4, 3, 2][row];
    OBJ.logs.push(mesh(new THREE.CylinderGeometry(.24, .24, 3.2, 12), M(0xa8692f), [3.2 + (k - (n - 1) / 2) * .5, .24 + row * .42, -1.2], W0, { rot: [Math.PI / 2, 0, 0], ol: .03 })); }
  // деревянная башня и частокол
  const wt = grp(W0, [CX, 0, CZ]); OBJ.woodTower = wt; OBJ.wtPosts = [];
  for (const [px, pz] of [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]]) OBJ.wtPosts.push(mesh(new THREE.CylinderGeometry(.18, .2, 4.4, 10), M(0xa8692f), [px, 2.2, pz], wt, { ol: .03 }));
  OBJ.wtTop = grp(wt, [0, 4.3, 0]); mesh(new THREE.BoxGeometry(3.2, .25, 3.2), M(0xffffff, { map: plankTex('#c98a48', '#a8692f') }), [0, 0, 0], OBJ.wtTop, { ol: .03 });
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2; mesh(new THREE.BoxGeometry(3.2, .7, .1), M(0xb97a3e), [Math.sin(a) * 1.55, .45, Math.cos(a) * 1.55], OBJ.wtTop, { rot: [0, a, 0], ol: .02 }); }
  mesh(new THREE.ConeGeometry(2.5, 1.8, 4), M(0xb05a2a), [0, 1.9, 0], OBJ.wtTop, { rot: [0, Math.PI / 4, 0], ol: .04 });
  for (const [px, pz] of [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]]) mesh(new THREE.CylinderGeometry(.08, .08, 1.1, 6), M(0xa8692f), [px, .95, pz], OBJ.wtTop, { ol: .015 });
  OBJ.stakes = []; const stakeGeo = lathe([[0, 0], [.17, 0], [.17, 1.75], [0, 2.25]], 9);
  const perim = []; for (let i = 0; i <= 20; i++) { perim.push([-HW + i * .6, CZ - HW]); }
  for (let i = 1; i <= 20; i++) { perim.push([-HW, CZ - HW + i * .6]); perim.push([HW, CZ - HW + i * .6]); }
  for (let i = 1; i < 20; i++) { const px = -HW + i * .6; if (Math.abs(px) > 1.1) perim.push([px, CZ + HW]); }
  for (const [px, pz] of perim) OBJ.stakes.push(mesh(stakeGeo, M(0xc98a48), [px, 0, pz], W0, { ol: .025 }));
  OBJ.brush = []; for (let i = 0; i < 8; i++) { const g = grp(W0, [-5 + i * 1.4, 0, CZ + HW + .55]); for (let k = 0; k < 6; k++) mesh(new THREE.CylinderGeometry(.03, .03, .8, 5), M(0x6b4a2a), [0, .12, 0], g, { rot: [hh(i * 6 + k) * 3, hh(i * 6 + k + 1) * 3, Math.PI / 2 * hh(k)], ol: 0 }); OBJ.brush.push(g); }
  OBJ.fires = []; for (let i = 0; i < 16; i++) { const [px, pz] = perim[(i * 7 + 3) % perim.length]; OBJ.fires.push(makeFlame(W0, [px, .2, pz + (pz > CZ + HW - .1 ? .1 : 0)], 1.6 + hh(i) * .8)); }
  OBJ.smoke = []; for (let i = 0; i < 16; i++) OBJ.smoke.push(puff(W0, 0x5a5a66, .7));
  // каменные стены, квадратные и круглые башни, донжон, ворота
  OBJ.walls = []; const SW = (len, px, pz, ry) => { const m = mesh(crenGeo(len, WALL_H, WALL_T), SM(), [px, 0, pz], W0, { rot: [0, ry, 0], ol: .05 }); OBJ.walls.push(m); return m; };
  SW(2 * HW, CX, CZ - HW, 0); SW(2 * HW, CX - HW, CZ, Math.PI / 2); SW(2 * HW, CX + HW, CZ, Math.PI / 2); SW(HW - 1.2, CX - (HW + 1.2) / 2, CZ + HW, 0); SW(HW - 1.2, CX + (HW + 1.2) / 2, CZ + HW, 0);
  OBJ.lintel = mesh(boxUV(2.6, 2.4, 1.3), SM(), [CX, 2.8 + 1.2, CZ + HW], W0, { ol: .05 });
  OBJ.gateDoors = []; for (const s of [-1, 1]) OBJ.gateDoors.push(mesh(new THREE.BoxGeometry(1.15, 2.8, .14), M(0xffffff, { map: plankTex('#9a5e2c', '#7a4620') }), [CX + s * .58, 1.4, CZ + HW - .25], W0, { ol: .03 }));
  const TP = [[-HW, CZ - HW, 2.5], [HW, CZ - HW, 2.5], [-HW, CZ + HW, 2.5], [HW, CZ + HW, 2.5], [-1.9, CZ + HW + .2, 1.6], [1.9, CZ + HW + .2, 1.6]];
  OBJ.sqTowers = TP.map(([px, pz, w]) => sqTower(W0, px, pz, w, w > 2 ? 5.2 : 5.4));
  OBJ.rdTowers = TP.map(([px, pz, w], i) => rdTower(W0, px, pz, w > 2 ? 1.45 : 1.0, w > 2 ? 5.8 : 5.6, i < 4 ? 0x3d63d8 : 0xd6453a));
  OBJ.keep = grp(W0, [CX, 0, CZ - .5]); mesh(boxUV(4.2, 7.4, 4.2), SM(), [0, 3.7, 0], OBJ.keep, { ol: .06 });
  for (let i = 0; i < 4; i++) for (const k of [-1.4, -.47, .47, 1.4]) { const a = i * Math.PI / 2; mesh(boxUV(.5, .55, .3), SM(), [Math.cos(a) * 1.95 - Math.sin(a) * k, 7.65, Math.sin(a) * 1.95 + Math.cos(a) * k], OBJ.keep, { rot: [0, a, 0], ol: .025 }); }
  for (const [wx, wy] of [[-.8, 3.2], [.8, 3.2], [0, 5.4]]) mesh(new THREE.BoxGeometry(.3, .7, .08), M(0x2a2540), [wx, wy, 2.11], OBJ.keep, { ol: 0, cast: false });
  OBJ.keepFlag = flagOn(OBJ.keep, [0, 7.4, 0], 1.3);
  OBJ.portc = grp(W0, [CX, 0, CZ + HW + .5]); for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(.09, 2.9, .09), M(0x5a6070), [-1.0 + i * .4, 1.45, 0], OBJ.portc, { ol: .015 });
  for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(2.2, .08, .09), M(0x5a6070), [0, .3 + i * .5, 0], OBJ.portc, { ol: .012 });
  for (let i = 0; i < 6; i++) mesh(new THREE.ConeGeometry(.07, .22, 6), M(0x5a6070), [-1.0 + i * .4, -.08, 0], OBJ.portc, { rot: [Math.PI, 0, 0], ol: .01 });
  // подкоп (на переднем срезе) и обрушение
  const tp = new THREE.CatmullRomCurve3([[-12.2, .1], [-11.8, -1.1], [-10.6, -1.9], [-8.8, -2.2], [-7.0, -2.0], [-6.1, -1.3]].map(([a, b]) => new THREE.Vector3(a, b, 0)));
  OBJ.tunnelPath = tp;
  OBJ.tunnel = mesh(new THREE.TubeGeometry(tp, 90, .5, 12), new THREE.MeshBasicMaterial({ color: 0x3e2a1c }), [0, 0, ZC + .02], W0, { scale: [1, 1, .12], ol: 0, cast: false, recv: false });
  OBJ.tunnelO = mesh(new THREE.TubeGeometry(tp, 90, .6, 12), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [0, 0, ZC + .01], W0, { scale: [1, 1, .1], ol: 0, cast: false, recv: false });
  OBJ.hole = mesh(new THREE.CircleGeometry(.6, 20), new THREE.MeshBasicMaterial({ color: 0x3e2a1c }), [-12.2, .03, ZC - .6], W0, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  OBJ.dirt = mesh(new THREE.SphereGeometry(.7, 12, 8), M(0x7a4a2a), [-13.1, 0, ZC - .7], W0, { scale: [1.2, .55, 1], ol: .03 });
  OBJ.dust = []; for (let i = 0; i < 12; i++) OBJ.dust.push(puff(W0, 0xd9c9a8, .85));
  OBJ.rubble = grp(W0, [-HW, 0, CZ + HW]); for (let i = 0; i < 10; i++) mesh(boxUV(.5 + hh(i) * .4, .4, .45), SM(), [(hh(i + 1) - .5) * 3, .2, .8 + hh(i + 2) * 1.2], OBJ.rubble, { rot: [hh(i + 3), hh(i + 4) * 3, hh(i + 5)], ol: .02 });
  // лестницы, ров, мост, таран, бойницы, стрелы
  OBJ.ladders = [0, 1, 2].map(() => ladder(W0));
  OBJ.moatDirt = grp(W0); OBJ.moatWater = grp(W0); OBJ.moatRim = grp(W0);
  const MI = 7.9, MO = 10.5, MZF = [CZ + HW + 1.8, CZ + HW + 4.4], MZB = [CZ - HW - 4.6, CZ - HW - 2.0];
  OBJ.moatF = MZF; OBJ.water = M(0x3fa9f5);
  const band = (x0, x1, z0, z1) => { mesh(new THREE.BoxGeometry(x1 - x0, .04, z1 - z0), M(0x6b4226), [(x0 + x1) / 2, .02, (z0 + z1) / 2], OBJ.moatDirt, { ol: 0, cast: false });
    mesh(new THREE.BoxGeometry(x1 - x0, .06, z1 - z0), OBJ.water, [(x0 + x1) / 2, .04, (z0 + z1) / 2], OBJ.moatWater, { ol: 0, cast: false }); };
  band(-MO, MO, MZF[0], MZF[1]); band(-MO, MO, MZB[0], MZB[1]); band(-MO, -MI, MZB[1], MZF[0]); band(MI, MO, MZB[1], MZF[0]);
  const rim = (x0, x1, z0, z1) => mesh(new THREE.BoxGeometry(Math.max(.25, x1 - x0), .16, Math.max(.25, z1 - z0)), M(0x9aa4a0), [(x0 + x1) / 2, .08, (z0 + z1) / 2], OBJ.moatRim, { ol: .02, cast: false });
  rim(-MO, MO, MZF[1], MZF[1]); rim(-MO, MO, MZB[0], MZB[0]); rim(-MO, -MO, MZB[0], MZF[1]); rim(MO, MO, MZB[0], MZF[1]);
  rim(-MI, MI, MZF[0], MZF[0]); rim(-MI, MI, MZB[1], MZB[1]); rim(-MI, -MI, MZB[1], MZF[0]); rim(MI, MI, MZB[1], MZF[0]);
  OBJ.dirtPiles = []; for (let i = 0; i < 6; i++) OBJ.dirtPiles.push(mesh(new THREE.SphereGeometry(.45, 10, 8), M(0x7a4a2a), [-9 + i * 3.6, 0, MZF[1] + .7], W0, { scale: [1.4, .35, 1], ol: .02 }));
  OBJ.bridge = grp(W0, [CX, .12, CZ + HW + .75]); mesh(new THREE.BoxGeometry(2.3, .2, 4.6), M(0xffffff, { map: plankTex('#c98a48', '#a8692f') }), [0, 0, 2.3], OBJ.bridge, { ol: .03 });
  OBJ.chains = [0, 1].map(() => mesh(new THREE.CylinderGeometry(.045, .045, 1, 6), M(0x4a4f5c), [0, 0, 0], W0, { ol: .012, cast: false }));
  OBJ.ram = grp(W0); { const r = OBJ.ram; for (const [lx, lz] of [[-.7, -1.4], [.7, -1.4], [-.7, 1.4], [.7, 1.4]]) { mesh(new THREE.BoxGeometry(.14, 1.6, .14), M(0x8d5a3b), [lx, 1.1, lz], r, { ol: .02 }); }
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(1.1, .1, 3.4), M(0xb05a2a), [s * .45, 2.05, 0], r, { rot: [0, 0, -s * .55], ol: .03 });
    OBJ.ramLog = grp(r, [0, 1.0, 0]); mesh(new THREE.CylinderGeometry(.3, .3, 3.6, 12), M(0xa8692f), [0, 0, 0], OBJ.ramLog, { rot: [Math.PI / 2, 0, 0], ol: .03 });
    mesh(new THREE.ConeGeometry(.36, .5, 12), M(0x5a6070), [0, 0, -2.0], OBJ.ramLog, { rot: [-Math.PI / 2, 0, 0], ol: .02 });
    OBJ.ramW = []; for (const [lx, lz] of [[-.8, -1.2], [.8, -1.2], [-.8, 1.2], [.8, 1.2]]) OBJ.ramW.push(mesh(new THREE.CylinderGeometry(.32, .32, .14, 12), M(0x5a3a2a), [lx, .32, lz], r, { rot: [0, 0, Math.PI / 2], ol: .02 })); }
  OBJ.slits = []; for (const sx of [-5.2, -4.2, -3.2, 3.2, 4.2, 5.2]) OBJ.slits.push(mesh(new THREE.BoxGeometry(.16, 1.0, .06), M(0x1d1340), [sx, 2.0, CZ + HW + WALL_T / 2 + .02], W0, { ol: 0, cast: false }));
  OBJ.peek = grp(W0, [-4.2, 2.05, CZ + HW + WALL_T / 2 + .04]); mesh(new THREE.SphereGeometry(.09, 10, 8), M(0xffffff), [0, 0, 0], OBJ.peek, { scale: [1, 1, .5], ol: .01 }); mesh(new THREE.SphereGeometry(.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [0, 0, .04], OBJ.peek, { ol: 0 });
  OBJ.arrows = []; for (let i = 0; i < 9; i++) { const g = grp(W0); mesh(new THREE.CylinderGeometry(.025, .025, .9, 5), M(0x8d5a3b), [0, 0, 0], g, { rot: [Math.PI / 2, 0, 0], ol: .008, cast: false });
    mesh(new THREE.ConeGeometry(.05, .14, 6), M(0x9aa4b5), [0, 0, -.5], g, { rot: [-Math.PI / 2, 0, 0], ol: .008, cast: false }); mesh(new THREE.BoxGeometry(.02, .12, .2), M(0xff5fa2), [0, 0, .4], g, { ol: 0, cast: false }); OBJ.arrows.push(g); }
  // осада: палатки и костры; двор: колодец, амбар, мешки
  OBJ.tents = []; OBJ.camps = [];
  const TPOS = [[-12.6, -9], [-13.2, -3], [-12.6, 3], [12.6, -9], [13.2, -3], [12.6, 3], [-6, -16.4], [0, -17.4], [6, -16.4]];
  TPOS.forEach(([px, pz], i) => OBJ.tents.push(tent(W0, px, pz, [0x8c6d4f, 0x7a6a5a, 0x9a7b55][i % 3])));
  for (const [px, pz] of [[-11.4, -6], [11.4, -6], [-11.5, .2], [11.5, .2], [0, -14.9]]) OBJ.camps.push(campfire(W0, px, pz));
  OBJ.well = grp(W0, [CX - 2.6, 0, CZ + 2.9]); mesh(cylUV(.75, .8, .8, 16), SM(), [0, .4, 0], OBJ.well, { ol: .03 }); mesh(new THREE.CylinderGeometry(.6, .6, .05, 16), M(0x2a5a9a), [0, .78, 0], OBJ.well, { ol: 0 });
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.12, 1.6, .12), M(0x8d5a3b), [s * .7, 1.2, 0], OBJ.well, { ol: .015 });
  prismRoof(1.9, 1.2, .6, 0xb05a2a, OBJ.well, [0, 1.95, 0]); mesh(new THREE.CylinderGeometry(.06, .06, 1.4, 8), M(0x8d5a3b), [0, 1.55, 0], OBJ.well, { rot: [0, 0, Math.PI / 2], ol: .01 });
  OBJ.bucket = mesh(new THREE.CylinderGeometry(.16, .12, .25, 10), M(0x8d5a3b), [0, 1.05, 0], OBJ.well, { ol: .012 });
  OBJ.granary = grp(W0, [CX + 2.8, 0, CZ + 2.6]); mesh(new THREE.BoxGeometry(2.4, 1.6, 1.8), M(0xffffff, { map: plankTex('#c98a48', '#a8692f') }), [0, .8, 0], OBJ.granary, { ol: .03 });
  prismRoof(2.8, 2.2, 1.0, 0xb05a2a, OBJ.granary, [0, 1.6, 0]); mesh(new THREE.BoxGeometry(.7, 1.1, .06), M(0x8d5a3b), [0, .55, .93], OBJ.granary, { ol: .015 });
  OBJ.sacks = []; for (let i = 0; i < 8; i++) OBJ.sacks.push(mesh(new THREE.SphereGeometry(.28, 10, 8), M(0xe8d4a8), [CX + 1.3 + (i % 4) * .55, .22 + Math.floor(i / 4) * .4, CZ + 3.9 + (i % 2) * .1], W0, { scale: [1, 1.2, .9], ol: .015 }));
  OBJ.food = []; for (let i = 0; i < 6; i++) OBJ.food.push(mesh(new THREE.SphereGeometry(.26, 10, 8), M(0xe8d4a8), [CX - 1 + i * .45, .22, CZ + 5.0], W0, { scale: [1, 1.2, .9], ol: .015 }));
  // город, кузница, рынок, внешняя стена
  OBJ.houses = []; const HP = [[-13, -12, .1], [-15.5, -7, 1.6], [-17.5, -1, 1.5], [-13.5, 2.5, -.1], [-18, -12.5, .2], [13, -12, -.1], [15.5, -7, -1.6], [18, -12.5, -.2], [-9, -19, .05], [-3.5, -20.5, 0], [3.5, -20.5, 0], [9, -19, -.05], [-18.5, 4.5, 1.4], [18.5, -1, -1.5]];
  HP.forEach(([px, pz, ry], i) => OBJ.houses.push(house(W0, px, pz, ry, 2 + hh(i + 90) * .8, 1.8 + hh(i + 91) * .6, [0xc8553d, 0x9a5a3a, 0xd6453a, 0x7a5a8a][i % 4])));
  OBJ.smithy = house(W0, 13.6, 2.6, -.15, 2.6, 2.2, 0x5a5a66, 0xd9cbb0); mesh(new THREE.BoxGeometry(.6, 1.6, .6), SM(), [.8, 2.6, -.3], OBJ.smithy, { ol: .03 });
  mesh(new THREE.BoxGeometry(.6, .35, .3), M(0x4a4f5c), [-.2, .55, 1.6], OBJ.smithy, { ol: .02 }); mesh(new THREE.BoxGeometry(.3, .4, .3), M(0x4a4f5c), [-.2, .2, 1.6], OBJ.smithy, { ol: .02 });
  OBJ.smithSmoke = []; for (let i = 0; i < 6; i++) OBJ.smithSmoke.push(puff(W0, 0x9a9aa6, .75));
  OBJ.stalls = [stall(W0, 13.2, 5.9, 0, '#e63946', [0xff5a36, 0xffd23f, 0x2ec27e]), stall(W0, 16.4, 5.6, -.15, '#3d8bff', [0xb07cff, 0xff7ac8]), stall(W0, 19.2, 4.2, -.5, '#2ec27e', [0xf2c94c, 0xd9772b])];
  OBJ.outer = []; const OW = (len, px, pz, ry) => { const m = mesh(crenGeo(len, 2.3, .6, .45, .45), SM(), [px, 0, pz], W0, { rot: [0, ry, 0], ol: .04 }); OBJ.outer.push(m); };
  OW(44, 0, -24, 0); OW(31, -22, -8.5, Math.PI / 2); OW(31, 22, -8.5, Math.PI / 2); OW(12, -16, 7, 0); OW(12, 16, 7, 0);
  for (const [px, pz] of [[-22, -24], [22, -24], [-22, 7], [22, 7], [-10, 7], [10, 7]]) OBJ.outer.push(rdTower(W0, px, pz, .95, 3.4, 0xd6453a));
  // люди
  OBJ.tema = makePerson({ top: 0xff9a3d, scarf: 0xffd23f, hat: 0x3d63d8, pants: 0x3d4f9f }); W0.add(OBJ.tema);
  OBJ.anya = makePerson({ top: 0xb07cff, scarf: 0x2ec4b6, hat: 0xff5fa2, pants: 0x3d4f9f, tails: true }); W0.add(OBJ.anya);
  OBJ.zina = makePerson({ kind: 'gran', top: 0x8a5a9f, dress: 0x3f7a5a, hat: 0xe63946, skin: 0xffd3b0 }); W0.add(OBJ.zina);
  OBJ.guard = makeGuard(); W0.add(OBJ.guard);
  OBJ.bandits = [0x6b5a4a, 0x5a6b4a, 0x7a4a4a, 0x4a5a6b, 0x6b4a6b].map(c => { const b = makeBandit(c); W0.add(b); return b; });
  OBJ.folk = [[0x2ec27e, 0xffd23f, 0x8d5a3b], [0xff7ac8, 0x3d8bff, 0xffffff], [0x3d8bff, 0xff5a36, 0x5a3a2a], [0xffd23f, 0x7a5a8a, 0x2a2540]].map(([top, scarf, hat]) => { const p = makePerson({ top, scarf, hat }); W0.add(p); return p; });
  OBJ.hammer = hammerProp(OBJ.tema.userData.arms[0].hand);
  OBJ.torches = OBJ.bandits.slice(0, 3).map(b => torchProp(b.userData.arms[0].hand));
  OBJ.bows = OBJ.bandits.slice(0, 3).map(b => bowProp(b.userData.arms[1].hand));
  OBJ.shovel = shovelProp(OBJ.bandits[3].userData.arms[0].hand);
  OBJ.pole = mesh(new THREE.CylinderGeometry(.05, .05, 4.6, 8), M(0xb97a3e), [0, 0, 0], W0, { ol: .015 });
  OBJ.sackT = mesh(new THREE.SphereGeometry(.3, 10, 8), M(0xe8d4a8), [0, 0, 0], W0, { scale: [1.2, .9, .9], ol: .015 });
  OBJ.splash = grp(W0); for (let i = 0; i < 14; i++) mesh(new THREE.SphereGeometry(.12, 8, 6), M(i % 2 ? 0xffffff : 0xbfe9ff), [0, 0, 0], OBJ.splash, { ol: .01, cast: false });
  OBJ.pieTable = grp(W0, [CX + 2.4, 0, ZC - .6]); mesh(new THREE.BoxGeometry(1.4, .08, .8), M(0xd6453a), [0, .85, 0], OBJ.pieTable, { ol: .02 });
  for (const [lx, lz] of [[-.6, -.3], [.6, -.3], [-.6, .3], [.6, .3]]) mesh(new THREE.BoxGeometry(.08, .85, .08), M(0x8d5a3b), [lx, .42, lz], OBJ.pieTable, { ol: .012 });
  OBJ.pies = []; for (let i = 0; i < 6; i++) OBJ.pies.push(mesh(new THREE.SphereGeometry(.13, 10, 8), M(0xe0a35e), [-.45 + (i % 3) * .45, .95, -.15 + Math.floor(i / 3) * .3], OBJ.pieTable, { scale: [1.3, .6, .8], ol: .012 }));
  OBJ.pieHand = mesh(new THREE.SphereGeometry(.13, 10, 8), M(0xe0a35e), [0, -.05, .12], OBJ.guard.userData.arms[0].hand, { scale: [1.3, .6, .8], ol: .012 });
  // снег (для «прошёл месяц»)
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(700 * 3), 3));
  const dot = canvasTex(32, 32, (g) => { g.beginPath(); g.arc(16, 16, 13, 0, TAU); g.fillStyle = '#fff'; g.fill(); });
  OBJ.snow = new THREE.Points(sg, new THREE.PointsMaterial({ size: .12, map: dot, transparent: true, depthWrite: false })); OBJ.snow.frustumCulled = false; scene.add(OBJ.snow);
}
