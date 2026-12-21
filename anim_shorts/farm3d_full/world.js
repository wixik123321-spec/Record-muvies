// 3D-мир «Из двух кур — в ферму»: диорама с разрезом земли спереди, мультяшный toon-шейдинг + контур.
// Всё создаётся один раз в buildWorld(); на каждом кадре сцена только двигает/показывает готовые объекты.
const GL = document.createElement('canvas'); GL.width = W; GL.height = H;
const R3 = new THREE.WebGLRenderer({ canvas: GL, antialias: true, preserveDrawingBuffer: true });
R3.setSize(W, H, false); R3.shadowMap.enabled = true; R3.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, W / H, .05, 400);
const hh = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const GRAD = new THREE.DataTexture(new Uint8Array([120, 120, 120, 255, 200, 200, 200, 255, 255, 255, 255, 255]), 3, 1, THREE.RGBAFormat);
GRAD.minFilter = GRAD.magFilter = THREE.NearestFilter; GRAD.needsUpdate = true;
const M = (c, o = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o });
const INKM = new THREE.MeshBasicMaterial({ color: 0x1d1340, side: THREE.BackSide });
const ZF = 4.6; // передний срез диорамы
function mesh(geo, mat, pos, par, o = {}) {
  const m = new THREE.Mesh(geo, mat); m.position.set(...pos); if (o.rot) m.rotation.set(...o.rot); if (o.scale) m.scale.set(...o.scale);
  m.castShadow = o.cast ?? true; m.receiveShadow = o.recv ?? true; par.add(m);
  if (o.ol !== 0) { geo.computeBoundingBox(); const b = geo.boundingBox, s = new THREE.Vector3(); b.getSize(s); const e = o.ol ?? .04;
    const ol = new THREE.Mesh(geo, INKM); ol.scale.set((s.x + 2 * e) / Math.max(s.x, 1e-3), (s.y + 2 * e) / Math.max(s.y, 1e-3), (s.z + 2 * e) / Math.max(s.z, 1e-3)); ol.castShadow = false; m.add(ol); }
  return m;
}
const grp = (par, pos = [0, 0, 0]) => { const g = new THREE.Group(); g.position.set(...pos); par.add(g); return g; };
function canvasTex(w, h, draw) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function signTex(lines, w, h, bg, cols, fs) {
  return canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.lineWidth = Math.max(10, h * .06); g.strokeStyle = INK; g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 ${fs}px Rubik`; lines.forEach((s, i) => { g.fillStyle = cols[i % cols.length]; g.fillText(s, w / 2, h * (i + .5) / lines.length + fs * .04); }); });
}
function plankTex(col, dark) { const t = canvasTex(256, 256, (g) => { g.fillStyle = col; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 4; i++) { g.fillStyle = dark; g.globalAlpha = i % 2 ? 0 : .25; g.fillRect(i * 64, 0, 64, 256); g.globalAlpha = 1; g.fillStyle = INK; g.fillRect(i * 64, 0, 5, 256);
    g.fillStyle = 'rgba(29,19,64,.55)'; g.beginPath(); g.arc(i * 64 + 32, 22, 5, 0, TAU); g.arc(i * 64 + 32, 234, 5, 0, TAU); g.fill(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(.5, .5); return t; }
const WOOD = 0xe0a35e, WOOD_D = 0xb97a3e, WOOD_B = 0xa8692f;
const OBJ = {};
// ---------- небо ----------
function skyDome() {
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(0x4fb4ff) }, bot: { value: new THREE.Color(0xe3f6ff) } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 bot; varying vec3 vp; void main(){ float k = clamp(vp.y*1.6+.15,0.,1.); gl_FragColor = vec4(mix(bot,top,k),1.0); }' });
  const m = new THREE.Mesh(new THREE.SphereGeometry(250, 32, 16), mat); m.renderOrder = -1; scene.add(m); OBJ.sky = m;
}
// ---------- курица ----------
const HEN_COLS = [0xffffff, 0xd9772b, 0x8b5a2b, 0xf4d58d, 0xffffff, 0xc45a1c, 0xe9e2d0, 0x5b5266];
function makeHen(col) {
  const g = new THREE.Group(), up = grp(g), body = M(col), dk = M(new THREE.Color(col).multiplyScalar(.8));
  const bodyM = mesh(new THREE.SphereGeometry(.36, 18, 14), body, [0, .52, 0], up, { scale: [1.25, 1, 1], ol: .035 });
  const wings = [mesh(new THREE.SphereGeometry(.2, 14, 10), dk, [-.04, .55, .3], up, { scale: [1.3, .8, .4], ol: .03 }), mesh(new THREE.SphereGeometry(.2, 14, 10), dk, [-.04, .55, -.3], up, { scale: [1.3, .8, .4], ol: .03 })];
  const tail = grp(up, [-.42, .68, 0]);
  for (const [a, l] of [[-.45, .36], [0, .42], [.45, .34]]) mesh(new THREE.SphereGeometry(.12, 10, 8), dk, [0, l * .5, 0], tail, { rot: [a, 0, .55], scale: [.7, l / .24, .7], ol: .025 });
  // «пух» после фена
  const fg = new THREE.IcosahedronGeometry(.45, 2), pa = fg.attributes.position; for (let i = 0; i < pa.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(pa, i); v.multiplyScalar(1 + .28 * hh(i * 1.37)); pa.setXYZ(i, v.x, v.y, v.z); } fg.computeVertexNormals();
  const fluff = mesh(fg, body, [0, .62, 0], up, { ol: .04 }); fluff.material = new THREE.MeshToonMaterial({ color: col, gradientMap: GRAD, flatShading: true }); fluff.visible = false;
  const head = grp(up, [.3, .78, 0]), hd = grp(head, [.08, .2, 0]);
  mesh(new THREE.CylinderGeometry(.11, .16, .3, 10), body, [0, .02, 0], head, { rot: [0, 0, -.35], ol: .03 });
  mesh(new THREE.SphereGeometry(.17, 14, 12), body, [0, 0, 0], hd, { ol: .03 });
  for (const [cx, cy, r] of [[-.08, .17, .065], [.01, .2, .075], [.09, .16, .06]]) mesh(new THREE.SphereGeometry(r, 8, 6), M(0xff3b3b), [cx, cy, 0], hd, { ol: .02, scale: [1, 1, .6] });
  const beak = mesh(new THREE.ConeGeometry(.06, .18, 8), M(0xffb703), [.21, -.01, 0], hd, { rot: [0, 0, -Math.PI / 2], ol: .02 });
  mesh(new THREE.SphereGeometry(.05, 8, 6), M(0xff3b3b), [.14, -.12, 0], hd, { scale: [.8, 1.4, .6], ol: .015 });
  const eyes = [], pupils = [], brows = [];
  for (const s of [1, -1]) { eyes.push(mesh(new THREE.SphereGeometry(.05, 10, 8), M(0xffffff), [.07, .04, s * .135], hd, { ol: .012, cast: false }));
    pupils.push(mesh(new THREE.SphereGeometry(.027, 8, 6), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [.1, .04, s * .168], hd, { ol: 0, cast: false }));
    const b = mesh(new THREE.BoxGeometry(.12, .025, .02), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [.07, .11, s * .15], hd, { rot: [0, 0, -.5], ol: 0, cast: false }); b.visible = false; brows.push(b); }
  const legs = []; for (const s of [1, -1]) { const lg = grp(g, [0, .24, s * .11]); mesh(new THREE.CylinderGeometry(.03, .03, .26, 6), M(0xf2a93b), [0, -.13, 0], lg, { ol: .015 });
    mesh(new THREE.BoxGeometry(.18, .03, .09), M(0xf2a93b), [.05, -.26, 0], lg, { ol: .012 }); legs.push(lg); }
  g.userData = { up, head, hd, legs, wings, tail, body, dk, base: new THREE.Color(col), dkBase: new THREE.Color(col).multiplyScalar(.8), fluff, bodyM, eyes, pupils, brows };
  return g;
}
const WET = new THREE.Color(0x7d8aa3);
function setHen(g, s, t) {
  const u = g.userData, pop = s.pop ?? 1; g.visible = pop > 0; if (!g.visible) return;
  const ph = s.ph || 0, sv = s.shiver ? Math.sin(t * 55 + ph * 3) * .025 * s.shiver : 0, walk = s.walk ? 1 : 0;
  g.position.set(s.x + sv, (s.y || 0) + (s.hop || 0) + (walk ? Math.abs(Math.sin(t * 9 + ph)) * .03 : 0), s.z);
  g.rotation.y = s.ry ?? 0; g.scale.setScalar((s.s || 1) * E.back(cl(pop)));
  const peck = s.peck || 0, fl = s.fluff || 0, sit = s.sit || 0, wet = s.wet || 0;
  u.head.rotation.z = -peck * 1.05; u.head.position.set(.3 + peck * .1 + fl * .28, .78 + fl * .62, 0);
  const st = walk ? Math.sin(t * 9 + ph) * .35 : 0; u.legs[0].rotation.z = st; u.legs[1].rotation.z = -st; u.legs.forEach(l => { l.visible = sit < .6; });
  u.up.position.y = -.2 * sit;
  u.body.color.copy(u.base).lerp(WET, wet * .45); u.dk.color.copy(u.dkBase).lerp(WET, wet * .45);
  u.tail.rotation.z = -wet * .7; u.tail.rotation.x = Math.sin(t * 3 + ph) * .05;
  u.fluff.visible = fl > .02; u.fluff.scale.setScalar(.3 + fl * 1.05); u.fluff.material.color.copy(u.body.color);
  const fa = s.flap ? Math.sin(t * 34 + ph) * .7 : 0; u.wings[0].rotation.x = fa; u.wings[1].rotation.x = -fa;
  const closed = s.sleep || s.happy, ek = s.wide ? 1.35 : 1;
  u.eyes.forEach(e => e.scale.set(ek, closed ? .2 : ek, ek)); u.pupils.forEach(p => { p.visible = !closed; p.scale.setScalar(s.wide ? .85 : 1); });
  u.brows.forEach(b => { b.visible = !!s.angry; });
}
// ---------- люди ----------
function makePerson(o) {
  const g = new THREE.Group(), skin = M(o.skin || 0xffd3b0), top = M(o.top), pants = M(o.pants || 0x3d4f9f), dark = M(0x2a2540);
  const gran = o.kind === 'gran';
  for (const s of [1, -1]) { mesh(new THREE.CylinderGeometry(.085, .085, .52, 10), gran ? skin : pants, [s * .11, .28, 0], g, { ol: .025 }); mesh(new THREE.BoxGeometry(.17, .1, .28), dark, [s * .11, .05, .05], g, { ol: .02 }); }
  if (gran) { mesh(new THREE.CylinderGeometry(.28, .45, .62, 16), M(o.dress), [0, .78, 0], g, { ol: .03 }); mesh(new THREE.CapsuleGeometry(.29, .22, 6, 14), top, [0, 1.16, 0], g, { ol: .03 }); }
  else { mesh(new THREE.CapsuleGeometry(.26, .32, 6, 14), top, [0, .92, 0], g, { ol: .03 }); }
  if (o.scarf) mesh(new THREE.TorusGeometry(.19, .075, 8, 18), M(o.scarf), [0, 1.2, 0], g, { rot: [Math.PI / 2, 0, 0], ol: .02 });
  const head = grp(g, [0, gran ? 1.62 : 1.52, 0]);
  mesh(new THREE.SphereGeometry(.31, 20, 16), skin, [0, 0, 0], head, { ol: .03 });
  const eyes = [], pupils = [], brows = [], cheeks = [];
  for (const s of [1, -1]) {
    eyes.push(mesh(new THREE.SphereGeometry(.078, 12, 10), M(0xffffff), [s * .115, .04, .255], head, { scale: [1, 1, .6], ol: .014, cast: false }));
    pupils.push(mesh(new THREE.SphereGeometry(.042, 10, 8), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [s * .115, .04, .3], head, { ol: 0, cast: false }));
    const b = mesh(new THREE.BoxGeometry(.12, .028, .02), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [s * .115, .15, .29], head, { ol: 0, cast: false }); brows.push(b);
    cheeks.push(mesh(new THREE.SphereGeometry(.07, 10, 8), M(0xff9db0), [s * .19, -.07, .215], head, { ol: 0, cast: false })); }
  mesh(new THREE.SphereGeometry(.045, 8, 6), M(0xf2b48f), [0, -.02, .31], head, { ol: .01, cast: false });
  const mouth = mesh(new THREE.SphereGeometry(.07, 12, 8), new THREE.MeshBasicMaterial({ color: 0x8a1f3a }), [0, -.13, .27], head, { scale: [1.4, .45, .5], ol: .012, cast: false });
  if (gran) { mesh(new THREE.SphereGeometry(.35, 18, 12, 0, TAU, 0, Math.PI * .56), M(o.hat), [0, .03, -.02], head, { ol: .025 }); mesh(new THREE.SphereGeometry(.09, 8, 6), M(o.hat), [0, -.3, .05], head, { ol: .02 });
    for (const s of [1, -1]) mesh(new THREE.TorusGeometry(.07, .014, 6, 14), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [s * .115, .04, .31], head, { ol: 0, cast: false }); }
  else { mesh(new THREE.SphereGeometry(.325, 18, 10, 0, TAU, 0, Math.PI / 2), M(o.hat), [0, .03, 0], head, { ol: .025 });
    mesh(new THREE.TorusGeometry(.31, .055, 8, 22), M(new THREE.Color(o.hat).multiplyScalar(.8)), [0, .04, 0], head, { rot: [Math.PI / 2, 0, 0], ol: .015 });
    mesh(new THREE.SphereGeometry(.09, 10, 8), M(0xffffff), [0, .37, 0], head, { ol: .02 }); }
  if (o.tails) for (const s of [1, -1]) mesh(new THREE.SphereGeometry(.11, 10, 8), M(0x6b3f22), [s * .33, -.12, -.06], head, { scale: [.8, 1.3, .8], ol: .02 });
  const arms = [];
  for (const s of [1, -1]) { const pv = grp(g, [s * (gran ? .36 : .33), gran ? 1.3 : 1.17, 0]); mesh(new THREE.CylinderGeometry(.075, .07, .48, 10), top, [0, -.24, 0], pv, { ol: .022 });
    mesh(new THREE.SphereGeometry(.088, 10, 8), skin, [0, -.5, 0], pv, { ol: .02 }); const hand = grp(pv, [0, -.52, 0]); arms.push({ pv, hand }); }
  g.userData = { head, eyes, pupils, brows, cheeks, mouth, arms, eyeBase: eyes.map(e => e.scale.clone()) };
  return g;
}
function setFace(p, f = {}) {
  const u = p.userData, closed = f.eyes === 'closed' || f.eyes === 'happy', ek = f.eyes === 'wide' ? 1.3 : 1;
  u.eyes.forEach(e => e.scale.set(ek, closed ? .15 : ek, .6)); u.pupils.forEach((q, i) => { q.visible = !closed; q.position.x = (i ? -.115 : .115) + (f.look ? f.look[0] * .03 : 0); q.position.y = .04 + (f.look ? f.look[1] * .02 : 0); });
  const ba = { up: [.08, .17], angry: [-.45, .14], worried: [.4, .16] }[f.brows || 'up']; u.brows.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * ba[0]; b.position.y = ba[1]; });
  const mo = { smile: [1.4, .45], grin: [1.9, .8], O: [1.0, 1.2], flat: [1.3, .2], chew: [1.2, .35] }[f.mouth || 'smile']; u.mouth.scale.set(mo[0], mo[1], .5);
  u.cheeks.forEach(c => c.scale.setScalar(1 + (f.cheeks || 0) * 1.4));
}
function setArms(p, a, b) { // a — рука на +x, b — на −x: [поворот вперёд(x), в сторону(z)]
  const [A, B] = p.userData.arms; A.pv.rotation.set(a[0], 0, a[1]); B.pv.rotation.set(b[0], 0, -b[1]);
}
function hammerProp(par) { const g = grp(par); mesh(new THREE.CylinderGeometry(.03, .035, .5, 8), M(0xb07a4a), [0, 0, .2], g, { rot: [Math.PI / 2, 0, 0], ol: .015 });
  mesh(new THREE.BoxGeometry(.11, .28, .11), M(0x8c98ad), [0, 0, .44], g, { ol: .02 }); return g; }
function dryerProp(par) { const g = grp(par); mesh(new THREE.CylinderGeometry(.045, .05, .24, 10), M(0xff5fa2), [0, 0, .1], g, { rot: [Math.PI / 2, 0, 0], ol: .015 });
  mesh(new THREE.CylinderGeometry(.09, .09, .38, 14), M(0xff5fa2), [0, -.1, .26], g, { ol: .02 });
  const noz = mesh(new THREE.CylinderGeometry(.075, .065, .1, 12), M(0xc43d7d), [0, -.33, .26], g, { ol: .015 });
  mesh(new THREE.CylinderGeometry(.08, .08, .03, 14), M(0xffd1e6), [0, .1, .26], g, { ol: .01 }); g.userData.noz = noz; return g; }
function basketProp(par) { const g = grp(par, [0, -.1, 0]); mesh(new THREE.CylinderGeometry(.2, .15, .18, 14), M(0xd9a066), [0, -.18, 0], g, { ol: .02 });
  mesh(new THREE.TorusGeometry(.17, .02, 6, 16, Math.PI), M(0xc98b4a), [0, -.1, 0], g, { ol: .01 });
  const eggs = []; for (let i = 0; i < 3; i++) eggs.push(mesh(new THREE.SphereGeometry(.055, 8, 6), M(0xfff1d6), [-.08 + i * .08, -.07, 0], g, { scale: [1, 1.3, 1], ol: .012 })); g.userData.eggs = eggs; return g; }
// ---------- лиса ----------
function makeFox() {
  const g = new THREE.Group(), OR = M(0xef7d2d), WH = M(0xffffff), DK = M(0x5a3a2a);
  mesh(new THREE.SphereGeometry(.4, 16, 12), OR, [0, .5, 0], g, { scale: [1.5, .75, .7], ol: .03 });
  mesh(new THREE.SphereGeometry(.2, 12, 10), WH, [.4, .45, 0], g, { scale: [1, .9, 1.1], ol: .02 });
  const tail = grp(g, [-.55, .58, 0]); mesh(new THREE.SphereGeometry(.3, 14, 10), OR, [-.28, .1, 0], tail, { scale: [1.5, .7, .7], ol: .025 }); mesh(new THREE.SphereGeometry(.14, 10, 8), WH, [-.66, .16, 0], tail, { ol: .02 });
  const head = grp(g, [.62, .78, 0]); mesh(new THREE.SphereGeometry(.24, 14, 12), OR, [0, 0, 0], head, { ol: .025 });
  mesh(new THREE.ConeGeometry(.13, .36, 10), OR, [.3, -.06, 0], head, { rot: [0, 0, -Math.PI / 2], ol: .02 }); mesh(new THREE.SphereGeometry(.05, 8, 6), M(0x1d1340), [.48, -.05, 0], head, { ol: 0 });
  for (const s of [1, -1]) { mesh(new THREE.ConeGeometry(.08, .22, 4), OR, [-.02, .26, s * .1], head, { ol: .015 });
    const eye = mesh(new THREE.SphereGeometry(.045, 8, 6), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [.15, .07, s * .17], head, { ol: 0 }); if (s > 0) g.userData.eye = eye; }
  const legs = []; for (const [lx, lz] of [[.35, .15], [.35, -.15], [-.35, .15], [-.35, -.15]]) { const l = grp(g, [lx, .35, lz]); mesh(new THREE.CylinderGeometry(.05, .05, .36, 8), DK, [0, -.17, 0], l, { ol: .015 }); legs.push(l); }
  g.userData = { ...g.userData, tail, head, legs }; return g;
}
// ---------- постройки ----------
function houseBody(par, { w, d, hw, hp, wall, dark }) { // стены «домиком» (без крыши)
  const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2, hw); sh.lineTo(0, hp); sh.lineTo(-w / 2, hw); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: d, bevelEnabled: false }); geo.translate(0, -hp / 2, -d / 2);
  return mesh(geo, M(0xffffff, { map: plankTex(wall, dark) }), [0, hp / 2, 0], par, { ol: .06 });
}
function roofBoards(par, { w, d, hw, hp, roof }) {
  const g = grp(par), ov = .45, run = w / 2 + ov, ang = Math.atan2(hp - hw, w / 2), len = run / Math.cos(ang), ye = hw - ov * Math.tan(ang), snow = [];
  for (const sd of [-1, 1]) { const b = mesh(new THREE.BoxGeometry(len, .24, d + .7), M(roof), [sd * run / 2, (hp + ye) / 2 + .14, 0], g, { rot: [0, 0, -sd * ang], ol: .045 });
    const sn = mesh(new THREE.BoxGeometry(len * .98, .16, d + .6), M(0xffffff), [0, .2, 0], b, { ol: .03 }); sn.visible = false; snow.push(sn); }
  g.userData.snow = snow; return g;
}
function tree(par, px, pz, s, kind) {
  const g = grp(par, [px, 0, pz]); g.scale.setScalar(s);
  mesh(new THREE.CylinderGeometry(.22, .3, 1.6, 8), M(0x8d5a3b), [0, .8, 0], g, { ol: .04 });
  const crowns = [];
  if (kind) for (let i = 0; i < 3; i++) crowns.push(mesh(new THREE.ConeGeometry(1.4 - i * .35, 1.6, 9), M(i % 2 ? 0x3fae6a : 0x2f9e5e), [0, 1.9 + i * .85, 0], g, { ol: .05 }));
  else { crowns.push(mesh(new THREE.SphereGeometry(1.25, 14, 10), M(0x55c26a), [0, 2.6, 0], g, { ol: .05 })); crowns.push(mesh(new THREE.SphereGeometry(.85, 12, 9), M(0x6fd17d), [.7, 2.2, .4], g, { ol: .05 })); }
  return crowns;
}
function car(par, col) { const g = grp(par); mesh(new THREE.BoxGeometry(2.4, .6, 1.3), M(col), [0, .55, 0], g, { ol: .04 }); mesh(new THREE.BoxGeometry(1.3, .55, 1.2), M(col), [-.1, 1.1, 0], g, { ol: .04 });
  mesh(new THREE.BoxGeometry(1.1, .4, 1.22), M(0xbfe9ff), [-.1, 1.12, 0], g, { ol: 0 });
  const w = []; for (const [wx, wz] of [[-.75, .62], [-.75, -.62], [.75, .62], [.75, -.62]]) w.push(mesh(new THREE.CylinderGeometry(.3, .3, .2, 14), M(0x2a2540), [wx, .3, wz], g, { rot: [Math.PI / 2, 0, 0], ol: .02 }));
  g.userData.wheels = w; return g; }
// ---------- сборка мира ----------
function buildWorld() {
  skyDome();
  OBJ.hemi = new THREE.HemisphereLight(0xe8f6ff, 0x7cc95c, 1.5); scene.add(OBJ.hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 90 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03; scene.add(sun); scene.add(sun.target); OBJ.sun = sun;
  OBJ.warm = new THREE.PointLight(0xffa040, 0, 6, 1.5); OBJ.warm.position.set(0, 1.2, .6); scene.add(OBJ.warm);
  OBJ.spot = new THREE.SpotLight(0xfff0b0, 0, 14, .35, .5, 1); OBJ.spot.position.set(-6, 6, 10); scene.add(OBJ.spot); scene.add(OBJ.spot.target);
  scene.fog = new THREE.Fog(0xd8f0ff, 60, 170);
  const W0 = grp(scene); OBJ.world = W0;
  // диорама: верх — трава, спереди — разрез почвы
  const soilTex = canvasTex(512, 1430, (g) => { const gr = g.createLinearGradient(0, 0, 0, 1430); gr.addColorStop(0, '#a86d42'); gr.addColorStop(1, '#5e3a22'); g.fillStyle = gr; g.fillRect(0, 0, 512, 1430);
    g.fillStyle = 'rgba(60,35,20,.35)'; for (let i = 0; i < 110; i++) { g.beginPath(); g.ellipse(hh(i) * 512, 40 + hh(i + 77) * 1370, 10 + hh(i + 3) * 18, 7 + hh(i + 4) * 9, 0, 0, TAU); g.fill(); }
    g.fillStyle = 'rgba(160,150,140,.8)'; for (let i = 0; i < 25; i++) { g.beginPath(); g.ellipse(hh(i + 30) * 512, 120 + hh(i + 31) * 1270, 14, 10, hh(i), 0, TAU); g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); } });
  soilTex.wrapS = THREE.RepeatWrapping; soilTex.repeat.set(110 / 5, 1);
  OBJ.grass = M(0x6cc04a); const soil = M(0xffffff, { map: soilTex }), soilP = M(0x7a4a2a);
  mesh(new THREE.BoxGeometry(110, 14, 90), [soilP, soilP, OBJ.grass, soilP, soil, soilP], [15, -7, ZF - 45], W0, { ol: 0, cast: false });
  mesh(new THREE.BoxGeometry(110, .1, .1), M(0x3f8f35), [15, -.02, ZF], W0, { ol: .03, cast: false });
  for (let i = 0; i < 8; i++) mesh(new THREE.SphereGeometry(1, 24, 12), M(i % 2 ? 0x7cc95c : 0x93d66a), [-40 + i * 16, -2, -42 - (i % 3) * 8], W0, { scale: [16 + hh(i) * 8, 7 + hh(i + 3) * 6, 10], ol: 0, cast: false });
  OBJ.hills = W0.children.slice(-8);
  for (let i = 0; i < 22; i++) tree(W0, -24 + i * 3.6 + hh(i + 40) * 2, -9 - hh(i + 41) * 10, .9 + hh(i + 42) * .6, i % 3 === 0);
  // облака
  OBJ.clouds = grp(scene); OBJ.cloudMat = M(0xffffff, { fog: false });
  for (let i = 0; i < 9; i++) { const c = grp(OBJ.clouds, [-30 + i * 11, 16 + hh(i + 60) * 7, -40 - hh(i + 61) * 12]); for (let k = 0; k < 4; k++) mesh(new THREE.SphereGeometry(2 + hh(i * 4 + k) * 1.3, 14, 10), OBJ.cloudMat, [k * 2.2 - 3.3, hh(i * 4 + k + 1) * 1.1, 0], c, { ol: 0, cast: false }); }
  OBJ.moon = mesh(new THREE.SphereGeometry(3, 20, 14), new THREE.MeshBasicMaterial({ color: 0xfff6c8, fog: false }), [18, 34, -90], scene, { ol: 0, cast: false });
  OBJ.sunBall = mesh(new THREE.SphereGeometry(4, 20, 14), new THREE.MeshBasicMaterial({ color: 0xfff3b0, fog: false }), [-30, 40, -110], scene, { ol: 0, cast: false });
  // забор (столбики по трём сторонам двора)
  OBJ.pickets = []; const pk = (px, pz, ry) => { const m = mesh(new THREE.BoxGeometry(.17, 1.05, .07), M(0xf0cf9a), [px, .52, pz], W0, { rot: [0, ry, 0], ol: .025 }); OBJ.pickets.push(m); };
  for (let i = 0; i <= 22; i++) pk(-5.5 + i * .5, -3, 0);
  for (let i = 1; i <= 15; i++) { pk(-5.5, -3 + i * .5, Math.PI / 2); pk(5.5, -3 + i * .5, Math.PI / 2); }
  OBJ.rails = []; for (const yy of [.3, .78]) { OBJ.rails.push(mesh(new THREE.BoxGeometry(11.1, .09, .07), M(WOOD), [0, yy, -3.05], W0, { ol: .02 }));
    for (const sx of [-5.5, 5.5]) OBJ.rails.push(mesh(new THREE.BoxGeometry(.07, .09, 7.4), M(WOOD), [sx, yy, .7], W0, { ol: .02 })); }
  OBJ.fenceSnow = OBJ.rails.filter((r, i) => i % 3 === 0).map(r => { const s = mesh(new THREE.BoxGeometry(11.1, .06, .12), M(0xffffff), [0, .07, 0], r, { ol: 0 }); s.visible = false; return s; });
  // зёрнышки
  OBJ.grain = []; for (let i = 0; i < 40; i++) OBJ.grain.push(mesh(new THREE.SphereGeometry(.03, 6, 4), M(0xffd23f), [-1.6 + hh(i + 9) * 3.2, .02, -.6 + hh(i + 2) * 1.6], W0, { ol: 0, cast: false }));
  // ---- маленький курятник ----
  const SC = grp(W0); OBJ.sc = SC;
  OBJ.posts = [[-2, -1.5], [2, -1.5], [-2, 1.5], [2, 1.5]].map(([px, pz]) => mesh(new THREE.BoxGeometry(.2, 2.2, .2), M(WOOD_D), [px, 1.1, pz], SC, { ol: .03 }));
  OBJ.beam = [mesh(new THREE.BoxGeometry(4.3, .18, .2), M(WOOD), [0, 2.2, 1.5], SC, { ol: .03 }), mesh(new THREE.BoxGeometry(4.3, .18, .2), M(WOOD), [0, 2.2, -1.5], SC, { ol: .03 })];
  OBJ.roof = roofBoards(SC, { w: 4, d: 3, hw: 2.2, hp: 3.3, roof: 0xd6453a });
  OBJ.planks = []; const ptex = plankTex('#c98a48', '#a8692f');
  for (let i = 0; i < 10; i++) OBJ.planks.push(mesh(new THREE.BoxGeometry(.4, 2.2, .08), M(0xffffff, { map: ptex }), [-1.8 + i * .4, 1.1, -1.46], SC, { ol: .015 }));
  for (const sx of [-2, 2]) for (let i = 0; i < 7; i++) OBJ.planks.push(mesh(new THREE.BoxGeometry(.08, 2.2, .43), M(0xffffff, { map: ptex }), [sx * .985, 1.1, -1.29 + i * .43], SC, { ol: .015 }));
  { const sh = new THREE.Shape(); sh.moveTo(-2, 0); sh.lineTo(2, 0); sh.lineTo(0, 1.1); sh.closePath(); const gg = new THREE.ExtrudeGeometry(sh, { depth: .08, bevelEnabled: false }); gg.translate(0, 0, -.04);
    OBJ.planks.push(mesh(gg, M(0xffffff, { map: ptex }), [0, 2.2, -1.46], SC, { ol: .02 })); }
  // передняя панель с лазом (слева)
  OBJ.panel = grp(SC); const pm = M(0xffffff, { map: plankTex('#e0a35e', '#c98a48') });
  mesh(new THREE.BoxGeometry(.15, 2.2, .08), pm, [-1.925, 1.1, 1.5], OBJ.panel, { ol: .015 }); mesh(new THREE.BoxGeometry(.15, 2.2, .08), pm, [-1.275, 1.1, 1.5], OBJ.panel, { ol: .015 });
  mesh(new THREE.BoxGeometry(.5, 1.55, .08), pm, [-1.6, 1.425, 1.5], OBJ.panel, { ol: .015 });
  mesh(new THREE.BoxGeometry(1, .06, .5), M(WOOD), [-1.6, .03, 1.85], OBJ.panel, { rot: [.25, 0, 0], ol: .015 });
  OBJ.door = mesh(new THREE.BoxGeometry(.5, .66, .05), M(0xc9853f), [-1.6, .33, 1.44], SC, { ol: .015 });
  OBJ.straw = grp(SC); mesh(new THREE.BoxGeometry(3.8, .18, 2.8), M(0xf2c94c), [0, .09, 0], OBJ.straw, { ol: .02 });
  for (let i = 0; i < 40; i++) mesh(new THREE.BoxGeometry(.3, .03, .03), M(0xd9a92c), [-1.7 + hh(i + 20) * 3.4, .19, -1.2 + hh(i + 21) * 2.4], OBJ.straw, { rot: [0, hh(i) * 3, .2], ol: 0, cast: false });
  OBJ.perch = grp(SC, [-.55, 1.05, -.7]); mesh(new THREE.CylinderGeometry(.06, .06, 1.8, 10), M(WOOD), [0, 0, 0], OBJ.perch, { rot: [0, 0, Math.PI / 2], ol: .02 });
  for (const sx of [-.95, .95]) mesh(new THREE.BoxGeometry(.1, .2, .7), M(WOOD_D), [sx, 0, -.35], OBJ.perch, { ol: .015 });
  OBJ.nests = [.95, 1.62].map((nx, i) => { const g = grp(SC, [nx, 0, -.95]); const box = grp(g, [0, .95, 0]);
    mesh(new THREE.BoxGeometry(.62, .06, .7), M(WOOD_D), [0, -.28, 0], box, { ol: .015 }); mesh(new THREE.BoxGeometry(.62, .56, .06), M(WOOD_D), [0, 0, -.32], box, { ol: .015 });
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.06, .56, .7), M(WOOD_D), [s * .28, 0, 0], box, { ol: .015 }); mesh(new THREE.BoxGeometry(.62, .06, .7), M(WOOD_D), [0, .28, 0], box, { ol: .015 });
    mesh(new THREE.BoxGeometry(.62, .16, .06), M(WOOD), [0, -.2, .33], box, { ol: .015 });
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(.06, .67, .06), M(WOOD_D), [s * .27, .33, .3], g, { ol: .01 });
    const st = mesh(new THREE.BoxGeometry(.5, .1, .55), M(0xf2c94c), [0, -.2, 0], box, { ol: .01 }); const egg = mesh(new THREE.SphereGeometry(.08, 10, 8), M(0xfff1d6), [0, -.08, .1], box, { scale: [1, 1.3, 1], ol: .012 });
    const shade = mesh(new THREE.BoxGeometry(.5, .5, .02), new THREE.MeshBasicMaterial({ color: 0x1d1340, transparent: true, opacity: 0 }), [0, 0, -.28], box, { ol: 0, cast: false });
    g.userData = { box, st, egg, shade }; return g; });
  // ---- подкоп и сетка (на переднем срезе) ----
  const tp = new THREE.CatmullRomCurve3([new THREE.Vector3(-8.3, .1, 0), new THREE.Vector3(-7.95, -.8, 0), new THREE.Vector3(-7.25, -1.4, 0), new THREE.Vector3(-6.55, -1.55, 0), new THREE.Vector3(-5.85, -1.55, 0)]);
  OBJ.tunnelPath = tp;
  OBJ.tunnel = mesh(new THREE.TubeGeometry(tp, 80, .42, 12), new THREE.MeshBasicMaterial({ color: 0x3e2a1c }), [0, 0, ZF + .02], W0, { scale: [1, 1, .12], ol: 0, cast: false, recv: false });
  OBJ.tunnelO = mesh(new THREE.TubeGeometry(tp, 80, .5, 12), new THREE.MeshBasicMaterial({ color: 0x1d1340 }), [0, 0, ZF + .01], W0, { scale: [1, 1, .1], ol: 0, cast: false, recv: false });
  OBJ.hole = mesh(new THREE.CircleGeometry(.5, 20), new THREE.MeshBasicMaterial({ color: 0x3e2a1c }), [-8.3, .03, ZF - .45], W0, { rot: [-Math.PI / 2, 0, 0], ol: 0, cast: false });
  const meshTex = canvasTex(128, 128, (g) => { g.clearRect(0, 0, 128, 128); g.strokeStyle = 'rgba(150,165,190,1)'; g.lineWidth = 6; for (let i = -4; i < 8; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + 128, 128); g.moveTo(i * 32 + 128, 0); g.lineTo(i * 32, 128); g.stroke(); } });
  meshTex.wrapS = meshTex.wrapT = THREE.RepeatWrapping;
  { const t1 = meshTex.clone(); t1.needsUpdate = true; t1.repeat.set(1.5, 9); OBJ.mesh = grp(W0);
    mesh(new THREE.BoxGeometry(.5, 3.6, .06), new THREE.MeshBasicMaterial({ map: t1, transparent: true }), [-5.5, -1.0, ZF + .06], OBJ.mesh, { ol: .03, cast: false });
    const t2 = meshTex.clone(); t2.needsUpdate = true; t2.repeat.set(7, 1.2); const pl = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 1.0), new THREE.MeshBasicMaterial({ map: t2, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
    pl.position.set(-5.48, .5, .8); pl.rotation.y = Math.PI / 2; OBJ.mesh.add(pl); }
  OBJ.fox = makeFox(); W0.add(OBJ.fox);
  // ---- большой курятник «ФЕРМА» ----
  OBJ.big = grp(W0, [11.5, 0, -1]); OBJ.bigWalls = grp(OBJ.big);
  houseBody(OBJ.bigWalls, { w: 7.5, d: 6, hw: 3.6, hp: 5.6, wall: '#e0a35e', dark: '#c98a48' });
  { const dg = grp(OBJ.bigWalls, [0, 0, 3.04]); mesh(new THREE.BoxGeometry(2, 2.6, .1), M(0xc0392b), [0, 1.3, 0], dg, { ol: .04 }); const a = Math.atan2(2.6, 2), dl = Math.hypot(2, 2.6);
    for (const s of [1, -1]) mesh(new THREE.BoxGeometry(dl - .2, .12, .04), M(0xffffff), [0, 1.3, .07], dg, { rot: [0, 0, s * a], ol: 0, cast: false });
    for (const wx of [-2.5, 2.5]) { mesh(new THREE.BoxGeometry(1.1, .95, .1), M(0xbfe9ff), [wx, 2.4, 0], dg, { ol: .05 }); mesh(new THREE.BoxGeometry(.08, .95, .04), M(0x1d1340), [wx, 2.4, .07], dg, { ol: 0, cast: false }); mesh(new THREE.BoxGeometry(1.1, .08, .04), M(0x1d1340), [wx, 2.4, .07], dg, { ol: 0, cast: false }); } }
  OBJ.bigRoof = roofBoards(OBJ.big, { w: 7.5, d: 6, hw: 3.6, hp: 5.6, roof: 0x3d63d8 });
  OBJ.sign = grp(OBJ.big, [0, 6.8, 2.1]);
  mesh(new THREE.BoxGeometry(5, 1.45, .25), [M(0xffd23f), M(0xffd23f), M(0xffd23f), M(0xffd23f), M(0xffffff, { map: signTex(['ФЕРМА'], 1024, 296, '#ffd23f', [INK], 210) }), M(0xffd23f)], [0, 0, 0], OBJ.sign, { ol: .07 });
  for (const s of [-1.5, 1.5]) mesh(new THREE.BoxGeometry(.2, 1.4, .2), M(0x8d5a3b), [s, -1.1, -.1], OBJ.sign, { ol: .04 });
  // загон
  OBJ.runParts = []; const runPts = [[15.6, -3.6], [22.2, -3.6], [22.2, 3.0], [15.6, 3.0]];
  mesh(new THREE.CylinderGeometry(3.6, 3.6, .03, 32), M(0xc9a36a), [18.9, .015, -.3], W0, { scale: [1, 1, .95], ol: 0, cast: false }); OBJ.runDirt = W0.children[W0.children.length - 1];
  for (let i = 0; i < 3; i++) { const [ax, az] = runPts[i], [bx, bz] = runPts[i + 1], L = Math.hypot(bx - ax, bz - az), n = Math.round(L / 1.65);
    for (let k = 0; k <= n; k++) OBJ.runParts.push(mesh(new THREE.BoxGeometry(.18, 1.6, .18), M(WOOD_D), [mix(ax, bx, k / n), .8, mix(az, bz, k / n)], W0, { ol: .03 }));
    const tx = meshTex.clone(); tx.needsUpdate = true; tx.repeat.set(L / 1.2, 1.4 / 1.2); const pl = new THREE.Mesh(new THREE.PlaneGeometry(L, 1.4), new THREE.MeshBasicMaterial({ map: tx, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
    pl.position.set((ax + bx) / 2, .75, (az + bz) / 2); pl.rotation.y = -Math.atan2(bz - az, bx - ax); W0.add(pl); OBJ.runParts.push(pl);
    OBJ.runParts.push(mesh(new THREE.BoxGeometry(L, .1, .1), M(WOOD), [(ax + bx) / 2, 1.5, (az + bz) / 2], W0, { rot: [0, -Math.atan2(bz - az, bx - ax), 0], ol: .025 })); }
  // дорога, столик, магазин, город
  OBJ.road = grp(W0); mesh(new THREE.BoxGeometry(50, .04, 1.4), M(0x5f6b7d), [48, .02, 3.85], OBJ.road, { ol: 0, cast: false });
  for (let i = 0; i < 22; i++) mesh(new THREE.BoxGeometry(1.1, .05, .14), M(0xffffff), [24 + i * 2.2, .04, 3.85], OBJ.road, { ol: 0, cast: false });
  OBJ.stand = grp(W0, [27, 0, 2.3]);
  for (const [lx, lz] of [[-1.1, -.4], [1.1, -.4], [-1.1, .4], [1.1, .4]]) mesh(new THREE.BoxGeometry(.14, 1, .14), M(WOOD_D), [lx, .5, lz], OBJ.stand, { ol: .02 });
  mesh(new THREE.BoxGeometry(2.6, .14, 1.1), M(WOOD), [0, 1.05, 0], OBJ.stand, { ol: .03 }); mesh(new THREE.BoxGeometry(2, .1, .7), M(0xd9b38c), [0, 1.17, 0], OBJ.stand, { ol: .02 });
  OBJ.standEggs = []; for (let i = 0; i < 12; i++) OBJ.standEggs.push(mesh(new THREE.SphereGeometry(.1, 10, 8), M(0xfff1d6), [-.8 + (i % 6) * .32, 1.32, -.16 + Math.floor(i / 6) * .32], OBJ.stand, { scale: [1, 1.3, 1], ol: .015 }));
  OBJ.standSign = grp(OBJ.stand, [1.6, 0, -.2]); mesh(new THREE.BoxGeometry(.14, 2.4, .14), M(WOOD_D), [0, 1.2, 0], OBJ.standSign, { ol: .02 });
  mesh(new THREE.BoxGeometry(2.1, 1.1, .1), [M(0xfffaf0), M(0xfffaf0), M(0xfffaf0), M(0xfffaf0), M(0xffffff, { map: signTex(['СВЕЖИЕ', 'ЯЙЦА'], 768, 400, '#fffaf0', ['#e63946', INK], 150) }), M(0xfffaf0)], [0, 2.6, .1], OBJ.standSign, { rot: [0, 0, .05], ol: .04 });
  OBJ.shop = grp(W0, [38.5, 0, .2]); OBJ.shop.rotation.y = -.2;
  mesh(new THREE.BoxGeometry(7, 4.2, 5), M(0xffe1a8), [0, 2.1, 0], OBJ.shop, { ol: .06 }); mesh(new THREE.BoxGeometry(7.4, .3, 5.4), M(WOOD), [0, 4.35, 0], OBJ.shop, { ol: .05 });
  const aw = canvasTex(256, 64, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#ffffff' : '#e63946'; g.fillRect(i * 32, 0, 32, 64); } });
  mesh(new THREE.BoxGeometry(7.2, .12, 1.6), M(0xffffff, { map: aw }), [0, 3.3, 3.1], OBJ.shop, { rot: [.35, 0, 0], ol: .03 });
  mesh(new THREE.BoxGeometry(5.6, 1.1, .2), [M(0x3d63d8), M(0x3d63d8), M(0x3d63d8), M(0x3d63d8), M(0xffffff, { map: signTex(['МАГАЗИН'], 1024, 200, '#3d63d8', ['#ffffff'], 140) }), M(0x3d63d8)], [0, 5, 2.4], OBJ.shop, { ol: .05 });
  mesh(new THREE.BoxGeometry(3, 1.8, .1), M(0xbfe9ff), [-1.4, 1.6, 2.55], OBJ.shop, { ol: .04 }); mesh(new THREE.BoxGeometry(1.3, 2.5, .1), M(0x2ec27e), [2.3, 1.25, 2.55], OBJ.shop, { ol: .04 });
  for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(.5, .4, .3), M(0xd9b38c), [-2.4 + i * .6, 1.1, 2.4], OBJ.shop, { ol: .015 });
  OBJ.city = grp(W0); for (let i = 0; i < 9; i++) { const bh = 5 + hh(i + 40) * 8; mesh(new THREE.BoxGeometry(3, bh, 3), M(i % 2 ? 0xb9c7e6 : 0xa9b8dc), [44 + i * 3.6, bh / 2, -9 - hh(i + 3) * 5], OBJ.city, { ol: .06 }); }
  // грузовик, машины
  OBJ.truck = grp(W0); OBJ.truckW = [];
  mesh(new THREE.BoxGeometry(3.4, 2.2, 2), [M(0xffffff), M(0xffffff), M(0xffffff), M(0xffffff), M(0xffffff, { map: signTex(['ЯЙЦА'], 512, 330, '#ffffff', ['#ff5a36'], 170) }), M(0xffffff)], [-.6, 1.75, 0], OBJ.truck, { ol: .05 });
  mesh(new THREE.BoxGeometry(1.5, 1.7, 1.9), M(0x2ec27e), [1.9, 1.5, 0], OBJ.truck, { ol: .05 }); mesh(new THREE.BoxGeometry(.1, .8, 1.6), M(0xbfe9ff), [2.66, 1.85, 0], OBJ.truck, { ol: .02 });
  mesh(new THREE.BoxGeometry(5, .3, 2), M(0x5f6b7d), [.1, .6, 0], OBJ.truck, { ol: .03 });
  for (const [wx, wz] of [[-1.4, 1], [-1.4, -1], [1.8, 1], [1.8, -1]]) OBJ.truckW.push(mesh(new THREE.CylinderGeometry(.45, .45, .3, 16), M(0x2a2540), [wx, .45, wz], OBJ.truck, { rot: [Math.PI / 2, 0, 0], ol: .03 }));
  OBJ.truck.scale.setScalar(.8);
  OBJ.cars = [car(W0, 0x3d8bff), car(W0, 0xffd23f)];
  // столик «сотни яиц»
  OBJ.table = grp(W0, [11.5, 0, 3.2]); mesh(new THREE.BoxGeometry(2.8, .1, 1.2), M(0xd6453a), [0, .95, 0], OBJ.table, { ol: .03 });
  for (const [lx, lz] of [[-1.25, -.5], [1.25, -.5], [-1.25, .5], [1.25, .5]]) mesh(new THREE.BoxGeometry(.1, .95, .1), M(WOOD_D), [lx, .47, lz], OBJ.table, { ol: .02 });
  mesh(new THREE.CylinderGeometry(.75, .7, .05, 24), M(0xffffff), [0, 1.03, 0], OBJ.table, { ol: .02 });
  OBJ.pile = []; for (let r = 0, k = 0; r < 7; r++) { const m = 7 - r; for (let j = 0; j < m; j++, k++) OBJ.pile.push(mesh(new THREE.SphereGeometry(.075, 10, 8), M(0xfff1d6), [(j - (m - 1) / 2) * .17, 1.15 + r * .15, (r % 2) * .03], OBJ.table, { scale: [1, 1.3, 1], ol: .012 })); }
  OBJ.trays = []; for (const sx of [-1.05, 1.05]) for (let i = 0; i < 5; i++) { const tr = grp(OBJ.table, [sx, 1.04 + i * .11, 0]); mesh(new THREE.BoxGeometry(.5, .06, .5), M(0xd9b38c), [0, 0, 0], tr, { ol: .012 });
    for (let k = 0; k < 4; k++) mesh(new THREE.SphereGeometry(.05, 8, 6), M(0xfff1d6), [-.12 + (k % 2) * .24, .05, -.12 + Math.floor(k / 2) * .24], tr, { ol: .008, cast: false }); OBJ.trays.push(tr); }
  // персонажи
  OBJ.tema = makePerson({ top: 0xff9a3d, scarf: 0xffd23f, hat: 0x3d63d8, pants: 0x3d4f9f }); W0.add(OBJ.tema);
  OBJ.anya = makePerson({ top: 0xb07cff, scarf: 0x2ec4b6, hat: 0xff5fa2, pants: 0x3d4f9f, tails: true }); W0.add(OBJ.anya);
  OBJ.zina = makePerson({ kind: 'gran', top: 0x8a5a9f, dress: 0x3f7a5a, hat: 0xe63946, skin: 0xffd3b0 }); W0.add(OBJ.zina);
  OBJ.hammer = hammerProp(OBJ.tema.userData.arms[0].hand); OBJ.dryer = dryerProp(OBJ.tema.userData.arms[0].hand); OBJ.basket = basketProp(OBJ.zina.userData.arms[0].hand);
  // пулы: куры, яйца, перья
  OBJ.hens = []; for (let i = 0; i < 26; i++) { const h = makeHen(HEN_COLS[i % HEN_COLS.length]); W0.add(h); OBJ.hens.push(h); }
  OBJ.eggs = []; for (let i = 0; i < 6; i++) { const g = grp(W0); const e = mesh(new THREE.SphereGeometry(.09, 12, 10), M(0xfff1d6), [0, .12, 0], g, { scale: [1, 1.3, 1], ol: .014 });
    const sp = grp(g); mesh(new THREE.CylinderGeometry(.22, .24, .02, 16), M(0xfff6e6), [0, .01, 0], sp, { ol: .012, cast: false }); mesh(new THREE.SphereGeometry(.08, 10, 8), M(0xffb703), [0, .03, 0], sp, { scale: [1, .45, 1], ol: .012, cast: false });
    g.userData = { e, sp }; OBJ.eggs.push(g); }
  OBJ.feathers = []; for (let i = 0; i < 24; i++) OBJ.feathers.push(mesh(new THREE.SphereGeometry(.05, 8, 6), M(0xffffff), [0, -10, 0], W0, { scale: [.6, 1.8, .3], ol: .01, cast: false }));
  // дождь и снег
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(900 * 6), 3));
  OBJ.rain = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xd0e8ff, transparent: true, opacity: .8 })); OBJ.rain.frustumCulled = false; scene.add(OBJ.rain);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(700 * 3), 3));
  const dot = canvasTex(32, 32, (g) => { g.beginPath(); g.arc(16, 16, 13, 0, TAU); g.fillStyle = '#fff'; g.fill(); });
  OBJ.snow = new THREE.Points(sg, new THREE.PointsMaterial({ size: .09, map: dot, transparent: true, depthWrite: false })); OBJ.snow.frustumCulled = false; scene.add(OBJ.snow);
}
