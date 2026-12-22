// Базовая библиотека 3D-шорта 9:16 (1080×1920; копия tesla3d/lib.js): рендерер, toon-материалы с контуром, утилиты, текстуры.
const W = 1080, H = 1920, TAU = Math.PI * 2, INK = '#1d1340';
const E = { lin: t => t, io: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, out: t => 1 - Math.pow(1 - t, 3), in: t => t * t * t,
  back: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  elastic: t => t <= 0 ? 0 : t >= 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * TAU / 3) + 1, sine: t => .5 - .5 * Math.cos(Math.PI * t) };
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, seg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const hh = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise1 = t => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return mix(hh(i), hh(i + 1), u) * 2 - 1; };
const V = (a, b, c) => new THREE.Vector3(a, b, c);
const out = document.getElementById('out'), x = out.getContext('2d');
const GL = document.createElement('canvas'); GL.width = W; GL.height = H;
const R3 = new THREE.WebGLRenderer({ canvas: GL, antialias: true, preserveDrawingBuffer: true });
R3.setSize(W, H, false); R3.shadowMap.enabled = true; R3.shadowMap.type = THREE.PCFSoftShadowMap; R3.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, W / H, .05, 600);
const GRAD = new THREE.DataTexture(new Uint8Array([105, 105, 105, 255, 170, 170, 170, 255, 225, 225, 225, 255, 255, 255, 255, 255]), 4, 1, THREE.RGBAFormat);
GRAD.minFilter = GRAD.magFilter = THREE.NearestFilter; GRAD.needsUpdate = true;
const MC = {};
const M = (c, o = {}) => { const k = Object.keys(o).length ? null : c; if (k !== null && MC[k]) return MC[k]; const m = new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD, ...o }); if (k !== null) MC[k] = m; return m; };
const MB = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
const INKM = new THREE.MeshBasicMaterial({ color: 0x1d1340, side: THREE.BackSide });
// mesh с «перевёрнутым» контуром: o.ol — толщина контура в единицах сцены (0 — без контура)
function mesh(geo, mat, pos, par, o = {}) {
  const m = new THREE.Mesh(geo, mat); m.position.set(...(pos || [0, 0, 0])); if (o.rot) m.rotation.set(...o.rot); if (o.scale) m.scale.set(...o.scale);
  m.castShadow = o.cast ?? true; m.receiveShadow = o.recv ?? true; if (par) par.add(m);
  const e = o.ol ?? .02;
  if (e > 0) { geo.computeBoundingBox(); const b = geo.boundingBox, s = new THREE.Vector3(); b.getSize(s); const c = new THREE.Vector3(); b.getCenter(c);
    const ol = new THREE.Mesh(geo, o.olMat || INKM); ol.scale.set((s.x + 2 * e) / Math.max(s.x, 1e-3), (s.y + 2 * e) / Math.max(s.y, 1e-3), (s.z + 2 * e) / Math.max(s.z, 1e-3));
    ol.position.set(-c.x * (ol.scale.x - 1), -c.y * (ol.scale.y - 1), -c.z * (ol.scale.z - 1)); ol.castShadow = false; ol.receiveShadow = false; m.add(ol); m.userData.ol = ol; }
  return m;
}
const grp = (par, pos = [0, 0, 0], rot) => { const g = new THREE.Group(); g.position.set(...pos); if (rot) g.rotation.set(...rot); if (par) par.add(g); return g; };
function canvasTex(w, h, draw, srgb = true) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h, cv);
  const t = new THREE.CanvasTexture(cv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData.cv = cv; return t; }
function rrect(g, x0, y0, w, h, r) { g.beginPath(); g.roundRect(x0, y0, w, h, r); }
// капсула от точки a до b (для рук/ног/труб)
function tubeBetween(par, a, b, r, mat, ol = .015) { const d = new THREE.Vector3().subVectors(b, a), L = d.length();
  const m = mesh(new THREE.CylinderGeometry(r, r, L, 12), mat, [0, 0, 0], par, { ol }); m.position.copy(a).addScaledVector(d, .5);
  m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return m; }
function lathe(pts, mat, par, pos, o = {}) { const ph = o.phi || [0, TAU]; return mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), o.seg || 40, ph[0], ph[1]), mat, pos, par, o); }
// текст на канвасе с переносом и обводкой
function txt(g, s, px, py, fs, col = '#fff', o = {}) { g.save(); g.font = `${o.w || 900} ${fs}px ${o.font || 'Rubik'}`; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
  if (o.stroke) { g.lineJoin = 'round'; g.lineWidth = o.stroke; g.strokeStyle = o.sc || INK; g.strokeText(s, px, py); } g.fillStyle = col; g.fillText(s, px, py); g.restore(); }
function setCam(pos, look, fov = 40) { camera.position.copy(pos); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(look); return look; }
// плавный «ручной» дрейф камеры
function drift(t, amp = .04, sp = .35, seed = 1) { return V(noise1(t * sp + seed) * amp, noise1(t * sp + seed + 10) * amp * .6, noise1(t * sp + seed + 20) * amp * .5); }
