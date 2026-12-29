// Общие реквизиты: свечение, лампочки, дома, дым, провода, люди-силуэты, текстуры.
const OBJ = {}, DYN = [];  // DYN — функции, вызываемые каждый кадр видимого набора
const HALO = canvasTex(128, 128, (g, w, h) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); });
function halo(par, pos, col, size, op = 1) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: HALO, color: col, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.position.set(...pos); s.scale.set(size, size, 1); s.renderOrder = 5; par.add(s); return s; }
function glowMat(col) { return new THREE.MeshBasicMaterial({ color: col }); }
// лампа накаливания; .userData.set(k) — яркость 0..1
function bulb(par, pos, s = 1, col = 0xffd27a) {
  const g = grp(par, pos); g.scale.setScalar(s);
  const glass = new THREE.MeshBasicMaterial({ color: 0xfff6dc, transparent: true, opacity: .35, depthWrite: false });
  const gl = mesh(new THREE.SphereGeometry(.12, 20, 16), glass, [0, .02, 0], g, { ol: .008 }); gl.renderOrder = 4;
  mesh(new THREE.CylinderGeometry(.05, .065, .08, 14), glass, [0, -.1, 0], g, { ol: 0 });
  mesh(new THREE.CylinderGeometry(.052, .05, .09, 14), M(0xb8a06a), [0, -.17, 0], g, { ol: .006 });
  const fm = new THREE.MeshBasicMaterial({ color: 0x55402a }), fil = new THREE.Mesh(new THREE.TorusGeometry(.035, .006, 6, 16, Math.PI * 1.4), fm); fil.position.set(0, .02, 0); fil.rotation.z = Math.PI * .8; g.add(fil);
  for (const sx of [-1, 1]) tubeBetween(g, V(sx * .03, .0, 0), V(sx * .022, -.12, 0), .004, M(0x77777f), 0);
  const h = halo(g, [0, .02, 0], col, .9, 0);
  g.userData.set = k => { fm.color.setRGB(mix(.33, 1, k), mix(.25, .9, k), mix(.16, .55, k)); h.material.opacity = k; glass.opacity = .35 + k * .3; glass.color.setRGB(1, mix(.96, 1, k), mix(.86, .8, k)); };
  g.userData.set(0); return g;
}
// окно-текстура для домов: k — доля горящих окон (через отдельный материал)
const FAC = {};
function facadeTex(wall, win, cols, rows, lit) {
  const k = [wall, win, cols, rows, lit].join(); if (FAC[k]) return FAC[k];
  return FAC[k] = canvasTex(256, 256, (g, w, h) => { g.fillStyle = wall; g.fillRect(0, 0, w, h);
    if (wall.startsWith('#8') || wall.startsWith('#9') || wall.startsWith('#a')) { g.fillStyle = 'rgba(0,0,0,.08)'; for (let yy = 0; yy < h; yy += 8) g.fillRect(0, yy, w, 1); }
    const cw = w / cols, rh = h / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const on = lit && hh(r * 31 + c * 7 + wall.length) < lit;
      g.fillStyle = on ? '#ffd77a' : win; g.fillRect(c * cw + cw * .28, r * rh + rh * .22, cw * .44, rh * .56); g.fillStyle = 'rgba(29,19,64,.6)'; g.fillRect(c * cw + cw * .28, r * rh + rh * .22 + rh * .56, cw * .44, 3); } });
}
// дом-коробка: возвращает группу; .userData.lit(k) переключает горящие окна
function house(par, pos, w, d, h, wall, roof, o = {}) {
  const g = grp(par, pos, [0, o.ry || 0, 0]);
  const cols = Math.max(2, Math.round(w / .9)), rows = Math.max(1, Math.round(h / 1.1));
  const dark = M(0xffffff, { map: facadeTex(wall, o.win || '#3a3f5a', cols, rows, 0) }), lit = M(0xffffff, { map: facadeTex(wall, o.win || '#3a3f5a', cols, rows, .75), emissive: 0x000000 });
  const side = M(0xffffff, { map: facadeTex(wall, o.win || '#3a3f5a', Math.max(2, Math.round(d / .9)), rows, 0) });
  const b = mesh(new THREE.BoxGeometry(w, h, d), [side, side, M(wall), M(wall), dark, dark], [0, h / 2, 0], g, { ol: .03 });
  if (roof) { if (o.flat) mesh(new THREE.BoxGeometry(w + .15, .18, d + .15), M(roof), [0, h + .09, 0], g, { ol: .02 });
    else { const sh = new THREE.Shape(); sh.moveTo(-w / 2 - .15, 0); sh.lineTo(0, o.ph || h * .35); sh.lineTo(w / 2 + .15, 0); sh.closePath();
      const rg = new THREE.ExtrudeGeometry(sh, { depth: d + .3, bevelEnabled: false }); rg.translate(0, 0, -(d + .3) / 2); mesh(rg, M(roof), [0, h, 0], g, { ol: .03 }); } }
  g.userData.lit = k => { const on = k > .5; b.material[4] = b.material[5] = on ? lit : dark; lit.emissive.setRGB(on ? .35 : 0, on ? .28 : 0, on ? .1 : 0); };
  return g;
}
// дым из трубы (спрайты по кругу времени)
const SMOKE = canvasTex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 4, 64, 64, 62); r.addColorStop(0, 'rgba(255,255,255,.9)'); r.addColorStop(.6, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
function smoke(par, pos, col = 0x8a8a96, n = 7, sz = 1, rise = 3) {
  const g = grp(par, pos), ps = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SMOKE, color: col, transparent: true, depthWrite: false })); s.renderOrder = 3; g.add(s); ps.push(s); }
  g.userData.tick = t => ps.forEach((s, i) => { const ph = (t * .22 + i / n) % 1; s.position.set(Math.sin(ph * 5 + i) * .25 * sz + ph * .6 * sz, ph * rise * sz, 0); const k = (.4 + ph * 1.6) * sz; s.scale.set(k, k, 1); s.material.opacity = Math.sin(ph * Math.PI) * .75; });
  return g;
}
// провисающий провод между точками
function wire(par, a, b, sag = .3, r = .012, col = 0x1d1340) { const mid = a.clone().lerp(b, .5); mid.y -= sag;
  const cur = new THREE.QuadraticBezierCurve3(a, mid, b); return mesh(new THREE.TubeGeometry(cur, 16, r, 5), MB(col), [0, 0, 0], par, { ol: 0, cast: false }); }
// упрощённый зритель (силуэт со спины/сбоку)
function crowdMan(par, pos, col, hat, s = 1) { const g = grp(par, pos); g.scale.setScalar(s);
  mesh(new THREE.CapsuleGeometry(.22, .5, 6, 12), M(col), [0, .75, 0], g, { ol: .02 }); mesh(new THREE.SphereGeometry(.17, 14, 10), M(SKIN), [0, 1.32, 0], g, { ol: .02 });
  if (hat === 1) { mesh(new THREE.CylinderGeometry(.15, .15, .22, 14), M(0x1d1a24), [0, 1.52, 0], g, { ol: .015 }); mesh(new THREE.CylinderGeometry(.25, .25, .03, 16), M(0x1d1a24), [0, 1.42, 0], g, { ol: .01 }); }
  else if (hat === 2) { mesh(new THREE.SphereGeometry(.2, 14, 8, 0, TAU, 0, 1.4), M(0x7a4a8a), [0, 1.4, 0], g, { ol: .015 }); mesh(new THREE.TorusGeometry(.22, .04, 6, 16), M(0xffb4c8), [0, 1.42, 0], g, { rot: [Math.PI / 2, 0, 0], ol: 0 }); }
  else mesh(new THREE.SphereGeometry(.18, 14, 8, 0, TAU, 0, 1.3), M(0x3a2a20), [0, 1.36, -.01], g, { ol: .015 });
  return g; }
// молния: ломаная трубка между точками, пересоздаётся «по зерну»
function boltGeo(a, b, seed, jag = .25, n = 10) { const pts = []; for (let i = 0; i <= n; i++) { const k = i / n, p = a.clone().lerp(b, k);
    if (i && i < n) p.add(V((hh(seed * 13 + i) - .5) * jag, (hh(seed * 7 + i * 3) - .5) * jag, (hh(seed * 3 + i * 5) - .5) * jag)); pts.push(p); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'catmullrom', .1), n * 3, .025, 5); }
function boltSet(par, n, col = 0xcfe6ff) { const ms = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    m.renderOrder = 6; par.add(m); ms.push(m); } return ms; }
function setBolt(m, a, b, seed, jag, w = 1) { m.geometry.dispose(); m.geometry = boltGeo(a, b, seed, jag); m.scale.setScalar(1); m.userData.w = w; }
// деревянная текстура пола
function plankFloor(col, dark, rep = 4) { const t = canvasTex(512, 512, (g, w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? dark : col; g.globalAlpha = .35; g.fillRect(0, i * 64, w, 64); g.globalAlpha = 1; g.fillStyle = 'rgba(29,19,64,.45)'; g.fillRect(0, i * 64, w, 3);
      for (let j = 0; j < 3; j++) g.fillRect(((i * 137 + j * 211) % 512), i * 64, 3, 64); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; }
function grassTex(c1, c2, rep = 8) { const t = canvasTex(256, 256, (g, w, h) => { g.fillStyle = c1; g.fillRect(0, 0, w, h); g.fillStyle = c2;
    for (let i = 0; i < 400; i++) { g.globalAlpha = .4; g.fillRect(hh(i) * w, hh(i + 99) * h, 3, 6); } g.globalAlpha = 1; });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; }
function tree(par, pos, s = 1, col = 0x3fa34d) { const g = grp(par, pos); g.scale.setScalar(s);
  mesh(new THREE.CylinderGeometry(.12, .18, 1.2, 8), M(0x8a5a33), [0, .6, 0], g, { ol: .02 });
  [[0, 1.6, 0, .75], [.35, 1.3, .1, .5], [-.35, 1.35, -.05, .52], [0, 2.1, 0, .5]].forEach(([a, b, c, r]) => mesh(new THREE.IcosahedronGeometry(r, 1), M(col), [a, b, c], g, { ol: .025 }));
  return g; }
function skyMat(top, bot) { return new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { top: { value: new THREE.Color(top) }, bot: { value: new THREE.Color(bot) } },
  vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: 'uniform vec3 top; uniform vec3 bot; varying vec3 vp; void main(){ float k = clamp(vp.y*1.5+.12,0.,1.); gl_FragColor = vec4(mix(bot,top,k),1.0); }' }); }
function skyDome(par, top, bot, r = 220) { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16), skyMat(top, bot)); m.renderOrder = -1; par.add(m); return m; }
function stars(par, n = 300, r = 200) { const pos = []; for (let i = 0; i < n; i++) { const a = hh(i) * TAU, e = .1 + hh(i + 500) * 1.2; pos.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); const p = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false })); par.add(p); return p; }
// точки-огоньки (гирлянды выставки, окна города)
function lightPoints(par, pts, col, size) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flat(), 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({ color: col, size, map: HALO, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); par.add(p); return p; }
// табличка с текстом (в мире)
function signMesh(par, lines, w, h, bg, fg, pos, o = {}) { const tex = canvasTex(Math.round(512 * w / h), 512, (g, cw, ch) => { g.fillStyle = bg; g.fillRect(0, 0, cw, ch);
    if (o.border !== 0) { g.lineWidth = 22; g.strokeStyle = o.bc || INK; g.strokeRect(11, 11, cw - 22, ch - 22); }
    lines.forEach((s, i) => txt(g, s, cw / 2, ch * (i + .5) / lines.length + 6, o.fs || ch * .7 / lines.length, fg, { w: 900 })); });
  return mesh(new THREE.BoxGeometry(w, h, o.d || .06), [M(o.side || 0x6b4a33), M(o.side || 0x6b4a33), M(o.side || 0x6b4a33), M(o.side || 0x6b4a33), MB(0xffffff, { map: tex }), M(o.side || 0x6b4a33)], pos, par, { ol: o.ol ?? .02, rot: o.rot }); }
