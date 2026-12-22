// Режиссёр лонга: таймлайн из data.json, планы для каждой реплики, поведение персонажей, переходы, вставки фото.
const PHI = {};
function slideCanvas(a, b, c) { const cv = document.createElement('canvas'); cv.width = 1600; cv.height = 900; const g = cv.getContext('2d'); g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, 1600, 900);
  g.fillStyle = 'rgba(29,19,64,.06)'; for (let i = 0; i < 40; i++) g.fillRect(0, i * 24, 1600, 2); g.lineWidth = 16; g.strokeStyle = INK; g.strokeRect(40, 40, 1520, 820);
  txt(g, a, 800, b ? 330 : 450, a.length > 18 ? 78 : 120, INK, { w: 900 }); if (b) txt(g, b, 800, 500, 100, '#c0392b', { w: 900 }); if (c) txt(g, c, 800, 660, 80, '#3d63d8', { w: 900 }); return cv; }
const LOAD = Promise.all(Object.entries(PH).map(([k, src]) => new Promise(r => { const im = new Image(); im.onload = () => { PHI[k] = im; r(); }; im.onerror = () => r(); im.src = src; })));
// ---------- мир ----------
buildLab(); buildMenlo(); buildBench(); buildTrain(); buildPhono(); buildNYC(); buildBudapest(); buildShip(); buildDitch(); buildOffice(); buildChicago(); buildNiagara();
buildExplain(); buildStage(); buildColorado(); buildPool(); buildWarden(); buildCity31(); buildFinale(); buildHome();
const C = { tema: makeChar('tema'), anya: makeChar('anya'), prof: makeChar('prof'), zina: makeChar('zina'), kolbik: makeKolbik() };
const A = { edison: makeChar('edison'), tesla: makeChar('tesla'), westing: makeChar('westing'), boy: makeChar('newsboy'), mom: makeChar('mom'), friend: makeChar('friend'), w1: makeChar('worker') };
const ALLC = [...Object.values(C), ...Object.values(A)]; ALLC.forEach(c => scene.add(c));
const PHONE = grp(scene); mesh(new THREE.BoxGeometry(.075, .14, .014), M(0x1d1340), [0, 0, 0], PHONE, { ol: .005 }); mesh(new THREE.PlaneGeometry(.064, .122), MB(0x3a6aff), [0, 0, .008], PHONE, { ol: 0 });
const SPK = halo(OBJ.lab, [2.35, .5, -3.5], 0xcfe6ff, 1.4, 0), SPB = boltSet(OBJ.lab, 3);
const HEADY = {}; for (const k in C) { poseChar(C[k], { x: 0, z: 0, t: 0 }); const v = V(); C[k].userData.head.U.getWorldPosition(v); HEADY[k] = v.y; }
HEADY.kolbik += .85;
function hideAll() { OBJ.lab.visible = false; for (const k in SETS) SETS[k].g.visible = false; ALLC.forEach(c => c.visible = false); PHONE.visible = false; }
const hp = c => { const v = V(); (C[c] || c).userData.head.U.getWorldPosition(v); return v; };
let KOLH = null;  // высота головы Колбика над его корнем в нейтральной позе: камера крупного плана не «падает» вместе с ним
function kolHead() { const k = C.kolbik; if (KOLH === null) { const q = k.rotation.clone(), y = k.position.y; k.rotation.set(0, 0, 0); k.updateMatrixWorld(true); KOLH = hp(k).y - k.position.y; k.rotation.copy(q); k.updateMatrixWorld(true); } return V(k.position.x, k.position.y + KOLH, k.position.z); }
function handW(ch, side = 'R', fwd = .4) { const a = ch.userData.arms[side === 'R' ? 1 : 0], r = ch.userData.o.handR || .07; ch.updateMatrixWorld(true); return a.hand.localToWorld(V(0, -r * .8, r * fwd)); }
// ---------- данные ----------
let NIRIS = 0, D = null, IT = [], SEG = [], BY = {}, EV = {}, SCORE = [], SCR = [], FE = 24;
const LEAD = .12, TRH = .28;
window.setWords = () => {};
window.setData = d => { D = d; FE = d.fps || 24; build(); };
function lvlAt(L, t) { if (!L || L.type !== 'line' || t < L.t0 || t > L.t1) return 0; const f = (t - L.t0) * FE, i = Math.floor(f); return mix(L.env[i] || 0, L.env[i + 1] || 0, f - i); }
function vowAt(L, t) { if (!L || L.type !== 'line') return 0; return L.vow[Math.floor((t - L.t0) * FE)] || 0; }
// ---------- явные планы ----------
const SHOT = {
  t001: { cam: 'wideL' }, a001: { cam: 'cu:anya' }, t002: { cam: 'cu:tema' }, z001: { cam: 'cu:zina' }, t003: { cam: 'two' }, a002: { cam: 'cu:anya' }, t004: { cam: 'cu:tema' },
  p001: { cam: 'wide' }, p002: { cam: 'ms:prof' }, k001: { cam: 'cu:kolbik' }, p003: { cam: 'cu:prof' }, p004: { cam: 'wide' }, z002: { cam: 'ms:zina' }, k002: { cam: ['cu:kolbik', .5, 'scrOts'] },
  a003: { cam: 'scr', photo: ['edison', 'ТОМАС ЭДИСОН', '1847 – 1931'] }, a004: { set: 'home', y: '1855 · ПОРТ-ГУРОН' }, t005: { cam: 'cu:tema' },
  a005: { set: 'train', y: '1859 · МИЧИГАН' }, p005: { cam: 'ms:prof' }, a006: { set: 'menlo', y: '1876 · МЕНЛО-ПАРК', pol: ['menlo', 'Лаборатория в Менло-Парке', .3, .96, 1] },
  a007: { set: 'bench', v: 'factory', y: 'ФАБРИКА ИЗОБРЕТЕНИЙ' }, k003: { cam: 'cu:kolbik' }, a008: { set: 'phono', v: 0, y: '1877 · ФОНОГРАФ' }, a009: { set: 'phono', v: 1, y: '1877 · ФОНОГРАФ' },
  z003: { cam: 'cu:zina' }, p006: { cam: 'scr', photo: ['edison_phono', 'ВОЛШЕБНИК ИЗ МЕНЛО-ПАРКА', 'Эдисон и фонограф, 1878'] }, t006: { cam: 'cu:tema' }, a010: { cam: 'cu:anya' },
  p007: { cam: 'scr', photo: ['lodygin', 'АЛЕКСАНДР ЛОДЫГИН', 'лампа накаливания, 1874'] }, p008: { cam: 'scr', photo: ['swan', 'ДЖОЗЕФ СУОН', 'Англия'] },
  a011: { set: 'bench', v: 'fail', y: '1879 · ЛАМПОЧКА', ov: 'plants' }, t007: { cam: 'cu:tema' }, a012: { set: 'bench', v: 'bamboo', y: '1879 · ЛАМПОЧКА', ov: 'hours' },
  p009: { cam: 'ms:prof', ov: 'quote1' }, t008: { cam: 'cu:tema' }, a013: { set: 'nyc', v: 'grid', y: '1882 · НЬЮ-ЙОРК', ov: 'system' }, z004: { cam: 'cu:zina' },
  a014: { set: 'nyc', v: 'lit', y: '1882 · НЬЮ-ЙОРК', pol: ['jumbo', 'Динамо «Джамбо», Перл-стрит', .45, .97, -1] }, p010: { cam: 'board' }, t009: { cam: 'cu:tema' },
  t010: { cam: 'scr', photo: ['tesla', 'НИКОЛА ТЕСЛА', '1856 – 1943'] }, t011: { set: 'exp', v: 'mind' }, a015: { cam: 'cu:anya' },
  t012: { set: 'buda', v: 0, y: '1882 · БУДАПЕШТ' }, p011: { set: 'buda', v: 1, y: '1882 · БУДАПЕШТ', ov: 'field' }, t013: { set: 'ship', y: '1884 · НЬЮ-ЙОРК', ov: 'cents' },
  k004: { cam: 'cu:kolbik' }, z005: { cam: 'cu:zina' }, t014: { set: 'bench', v: 'meet', y: '1884 · МАСТЕРСКИЕ ЭДИСОНА' }, a016: { cam: 'cu:anya' },
  t015: { set: 'bench', v: 'humor', y: '1884 · МАСТЕРСКИЕ ЭДИСОНА', ov: 'dollars' }, a017: { cam: 'cu:anya' }, t016: { cam: 'cu:tema' }, a018: { cam: 'two' }, p012: { cam: 'ms:prof' },
  t017: { set: 'ditch', y: '1886 · НЬЮ-ЙОРК' }, z006: { cam: 'ms:zina' }, t018: { set: 'office', y: '1888 · ВЕСТИНГАУЗ', pol: ['westing', 'Джордж Вестингауз', .1, .56, 1] }, p013: { cam: 'board' },
  k005: { cam: 'cu:kolbik' }, p014: { set: 'exp', v: 'dc0' }, p015: { set: 'exp', v: 'dc' }, p016: { set: 'exp', v: 'ac', ov: 'hz' }, t019: { cam: 'cu:tema' }, a019: { set: 'exp', v: 'saw' },
  t020: { cam: 'cu:tema' }, p017: { set: 'exp', v: 'lamp' }, a020: { cam: 'cu:anya' }, p018: { set: 'exp', v: 'heat' }, p019: { set: 'exp', v: 'km', ov: 'v110' },
  z007: { set: 'nyc', v: 'more', y: '1880-е · НЬЮ-ЙОРК' }, p020: { set: 'exp', v: 'tf' }, k006: { cam: 'cu:kolbik' }, p021: { set: 'exp', v: 'tf2' }, p022: { set: 'exp', v: 'tfdc' },
  t021: { cam: 'cu:tema' }, a021: { cam: 'cu:anya' }, p023: { cam: 'ms:prof' }, t022: { set: 'exp', v: 'motor' }, p024: { cam: 'board' },
  p025: { set: 'exp', v: 'tug', y: '1888 – 1893' }, a022: { cam: 'cu:anya' }, t023: { cam: 'cu:tema', ov: 'news' }, t024: { cam: 'cu:tema' }, p026: { cam: 'ms:prof', ov: 'myth', photo: ['slide_topsy', '', ''] },
  a023: { cam: 'cu:anya' }, z008: { cam: 'cu:zina' }, p027: { cam: 'wide' }, p028: { set: 'nyc', v: 'street', y: '1888 · НЬЮ-ЙОРК', photo: ['tesla', 'НИКОЛА ТЕСЛА', '1856 – 1943'], pol: ['blizzard', 'Нью-Йорк после метели, 1888', .08, .56, 1] },
  t025: { set: 'chi', v: 'wide', y: '1893 · ЧИКАГО' }, t026: { set: 'chi', v: 'west', y: '1893 · ЧИКАГО' }, t027: { set: 'chi', v: 'lights', y: '1893 · ЧИКАГО', ov: 'lamps' },
  t028: { set: 'chi', v: 'egg' }, k007: { cam: 'cu:kolbik' }, t029: { set: 'nia', v: 'falls', y: '1896 · НИАГАРА', pol: ['niagara', 'Генераторы на Ниагаре', .52, .98, 1] },
  t030: { set: 'nia', v: 'line', y: '1896 · НИАГАРА', ov: 'km30' }, a024: { cam: 'cu:anya' }, t031: { cam: 'scr', photo: ['slide_ge', '', ''] }, a025: { cam: 'cu:anya' }, p029: { cam: 'board' },
  t032: { cam: 'wide' }, a026: { cam: 'cu:anya' }, t033: { set: 'stage', y: '1891 · ЛЕКЦИЯ ТЕСЛЫ' }, t034: { cam: 'wideR' }, a027: { cam: 'cu:anya' }, z009: { cam: 'cu:zina', ov: 'warn' },
  p030: { cam: 'cu:prof' }, t035: { cam: 'cu:tema' }, t036: { cam: 'scr', photo: ['colorado', 'КОЛОРАДО-СПРИНГС', '1899'] }, a028: { cam: 'cu:anya' },
  p031: { set: 'colo', v: 'double', y: '1899 · КОЛОРАДО-СПРИНГС' }, t037: { set: 'colo', v: 'bolts', y: '1899 · КОЛОРАДО-СПРИНГС' },
  t038: { set: 'pool', y: '1898 · НЬЮ-ЙОРК', pol: ['boat', 'Лодка Теслы, 1898', .1, .52, -1] }, k008: { cam: 'cu:kolbik' },
  t039: { set: 'ward', v: 'build', y: '1901 · УОРДЕНКЛИФ', pol: ['tower', 'Башня Уорденклиф, 1904', .5, .98, -1] }, a029: { cam: 'cu:anya' }, t040: { set: 'ward', v: 'fall', y: '1901 · УОРДЕНКЛИФ' },
  a030: { cam: 'cu:anya' }, p032: { cam: 'ms:prof' }, p033: { cam: 'wide', ov: 'quote2' }, a031: { cam: 'scr', photo: ['edison', 'БОЛЬШЕ 1000 ПАТЕНТОВ', 'Томас Эдисон'] },
  t041: { cam: 'scr', photo: ['tesla', 'ОКОЛО 300 ПАТЕНТОВ', 'и единица измерения «тесла»'] }, a032: { cam: 'cu:anya' },
  p034: { cam: 'scr', photo: ['tesla', 'МЕДАЛЬ ЭДИСОНА', 'Тесла получил её в 1917 году'] }, z010: { cam: 'cu:zina' },
  p035: { set: 'c31', v: 'off', y: '21 ОКТЯБРЯ 1931' }, p036: { set: 'c31', v: 'win', y: '1943 · НЬЮ-ЙОРК' }, a033: { cam: 'cu:anya' }, t042: { cam: 'cu:tema' }, p037: { cam: 'board' },
  t043: { cam: 'cu:tema' }, a034: { cam: 'cu:anya' }, t044: { cam: 'cu:tema' }, p038: { set: 'fin', v: 'phone', y: 'СЕГОДНЯ' }, p039: { set: 'fin', v: 'charger', y: 'СЕГОДНЯ' },
  a035: { cam: 'cu:anya' }, p040: { set: 'fin', v: 'solar', y: 'СЕГОДНЯ' }, p041: { set: 'fin', v: 'hv', y: 'СЕГОДНЯ · КИТАЙ', ov: 'hvdc' }, t045: { cam: 'cu:tema' }, p042: { cam: 'ms:prof' },
  p043: { cam: 'board' }, t046: { cam: 'cu:tema' }, a036: { cam: 'cu:anya' }, p044: { cam: ['ms:prof', .55, 'wide'] },
  p045: { cam: 'scr', montage: [['lodygin', 'АЛЕКСАНДР ЛОДЫГИН', 'Россия'], ['swan', 'ДЖОЗЕФ СУОН', 'Англия'], ['slide_buda', '', ''], ['slide_many', '', '']] },
  k009: { cam: 'wide' }, t047: { cam: 'cu:tema' }, z011: { cam: 'cu:zina' }, a037: { cam: 'two' }, z012: { cam: 'ms:zina' }, p046: { cam: 'front:prof' },
  t048: { cam: 'cu:tema' }, a038: { cam: 'cu:anya' }, k010: { cam: 'wide' },
};
const SCORE_AT = { p010: [[0, 1], 1, '+1 ЭДИСОНУ', '#bfe3ff'], p013: [[1, 1], 0, '+1 ТЕСЛЕ', '#ffe8a0'], p024: [[1.5, 1.5], -1, '+½ И +½', '#ffffff'],
  p029: [[3.5, 1.5], 0, '+2 ТЕСЛЕ', '#ffe8a0'], p037: [[4.5, 2.5], -1, '+1 И +1', '#ffffff'], p043: [[4.5, 4.5], 1, '+2 ЭДИСОНУ', '#bfe3ff'] };
// ---------- таймлайн ----------
function build() {
  IT = D.items; IT.forEach((it, i) => { it.i = i; BY[it.id] = it; });
  PHI.slide_ge = slideCanvas('ЭДИСОН + ТОМСОН-ХЬЮСТОН', '= «ДЖЕНЕРАЛ ЭЛЕКТРИК»', '1892');
  PHI.slide_buda = slideCanvas('ИНЖЕНЕРЫ ИЗ БУДАПЕШТА', 'ТРАНСФОРМАТОР', '1885'); PHI.slide_many = slideCanvas('И ТЫСЯЧИ МАСТЕРОВ', 'по всему миру'); PHI.slide_topsy = slideCanvas('СЛОНИХА ТОПСИ · 1903', '«ЭДИСОН УБИЛ ТОКОМ»', 'правда или миф?');
  SEG = []; let profIdx = 0, kidIdx = 0;
  IT.forEach((it, i) => {
    const pv = IT[i - 1], nx = IT[i + 1];
    let t0 = i === 0 ? 0 : (pv.type === 'card' ? pv.t1 : it.t0 - LEAD), t1 = nx ? (nx.type === 'card' ? nx.t0 : nx.t0 - LEAD) : D.dur;
    if (it.type === 'card') { SEG.push({ card: it, t0: it.t0, t1: it.t1 }); return; }
    if (it.id === 't002') { const s0 = pv.t1 + .1; SEG.push({ L: pv, spec: { set: 'lab', cam: 'socket', spark: 1 }, t0: s0, t1: t0 }); }
    if (it.id === 'a001') t1 = it.t1 + .1;
    const sp = Object.assign({}, SHOT[it.id] || {});
    if (!sp.set) sp.set = 'lab';
    if (sp.set === 'lab' && !sp.cam) { const w = it.who, dd = it.t1 - it.t0;
      if (w === 'kolbik') sp.cam = 'cu:kolbik'; else if (w === 'zina') sp.cam = 'cu:zina';
      else if (w === 'prof') sp.cam = dd > 6 ? ['ms:prof', .5, 'wide'] : (profIdx++ % 3 === 2 ? 'wide' : 'cu:prof');
      else sp.cam = dd > 6 ? ['cu:' + w, .58, 'cu:' + (w === 'tema' ? 'anya' : 'tema')] : (kidIdx++ % 5 === 4 ? 'two' : 'cu:' + w); }
    SEG.push({ L: it, spec: sp, t0, t1 });
  });
  SEG.forEach((s, i) => { s.i = i; s.set = s.card ? 'card' : s.spec.set; });
  // переходы
  SEG.forEach((s, i) => { const p = SEG[i - 1]; s.tr = 'cut'; if (!p || s.card || p.card) return;
    if (p.set !== s.set) { if (p.set === 'lab') s.tr = (p.spec.photo || p.spec.montage) ? 'screen' : ((NIRIS = (NIRIS || 0) + 1) % 2 ? 'iris' : 'flash'); else if (s.set === 'lab') s.tr = 'wipe'; else s.tr = 'whip'; }
    else if (s.set !== 'lab' && s.set === p.set && (s.spec.v !== p.spec.v)) s.tr = 'dissolve'; });
  // плашки года: непрерывные серии
  SEG.forEach((s, i) => { if (!s.spec || !s.spec.y) return; const p = SEG[i - 1]; if (p && p.spec && p.spec.y === s.spec.y) s.yrun = p.yrun; else s.yrun = { t0: s.t0, t1: s.t1 }; s.yrun.t1 = s.t1; });
  const L = id => BY[id];
  const sp = SEG.find(s => s.spec && s.spec.spark); EV.spark = sp.t0 + .7; EV.blackout = EV.spark + .4; EV.candle = L('t003').t0 + .3; EV.lantern = L('p001').t0 + .4;
  EV.proj = L('k002').t0 + (L('k002').t1 - L('k002').t0) * .5; EV.lightsOn = L('k009').t0 - .4; EV.phoneBack = L('t043').t0 - LEAD;
  SCORE = [[0, [0, 0], -1]]; for (const id in SCORE_AT) { const l = L(id), a = SCORE_AT[id]; SCORE.push([l.t0 + (l.t1 - l.t0) * .62, a[0], a[1], a[2], a[3]]); } SCORE.sort((a, b) => a[0] - b[0]);
  SCR = []; SEG.forEach(s => { if (!s.spec) return; if (s.spec.photo) SCR.push([s.t0, s.spec.photo, 0]); if (s.spec.montage) s.spec.montage.forEach((m, j) => SCR.push([s.t0 + (s.t1 - s.t0) * j / s.spec.montage.length, m, 0])); });
  // события для звука
  window.EVENTS = []; SEG.forEach(s => { if (s.tr !== 'cut') EVENTS.push({ t: s.t0, type: 'tr_' + s.tr }); if (s.card) EVENTS.push({ t: s.t0, type: 'card', id: s.card.id }); });
  EVENTS.push({ t: EV.spark, type: 'spark' }, { t: EV.blackout, type: 'blackout' }, { t: EV.candle, type: 'match' }, { t: EV.lantern, type: 'click' }, { t: EV.proj, type: 'projector' }, { t: EV.lightsOn, type: 'lightson' });
  SCORE.slice(1).forEach(s => EVENTS.push({ t: s[0], type: 'score' }));
  SEG.forEach(s => { if (s.spec && s.spec.pol) EVENTS.push({ t: s.t0 + (s.t1 - s.t0) * s.spec.pol[2], type: 'photo' }); if (s.spec && s.spec.set && s.spec.set !== 'lab') EVENTS.push({ t: s.t0, t1: s.t1, type: 'set_' + s.spec.set + (s.spec.v !== undefined ? '_' + s.spec.v : '') }); });
}
function segAt(t) { let a = 0, b = SEG.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (SEG[m].t0 <= t) a = m; else b = m - 1; } return SEG[a]; }
function scoreAt(t) { let s = SCORE[0]; for (const e of SCORE) if (e[0] <= t) s = e; return s; }
// ---------- лаборатория: постановка ----------
const LP = { tema: [-1.45, .55, .45], anya: [1.45, .55, -.45], prof: [-1.25, -1.9, .15], zina: [3.1, .95, -.75], kolbik: [.5, -.6, -.1] };
const GEST = { happy: [['open', 'rest'], ['open2', 'open2'], ['beat', 'relax'], ['open', 'hips']], talk: [['beat', 'rest'], ['beat', 'relax'], ['count', 'rest'], ['open', 'relax']],
  smug: [['cross', 'cross'], ['hips', 'hips'], ['chin', 'cross']], angry: [['hips', 'hips'], ['point', 'hips'], ['fist', 'rest']], surprised: [['cheeks', 'cheeks'], ['open2', 'open2']],
  scared: [['cheeks', 'cheeks'], ['stop', 'stop']], sad: [['rest', 'rest'], ['relax', 'relax']], think: [['chin', 'rest'], ['chin', 'cross'], ['scratch', 'rest']], shout: [['fist', 'fist'], ['fist', 'rest']] };
const IDLE = { tema: [['relax', 'relax'], ['hips', 'hips'], ['rest', 'relax']], anya: [['cross', 'cross'], ['rest', 'rest'], ['hips', 'rest']], prof: [['rest', 'rest'], ['back', 'back'], ['rest', 'back']],
  zina: [['hips', 'hips'], ['rest', 'rest'], ['cross', 'cross']], kolbik: [['rest', 'rest'], ['relax', 'relax']] };
const REACT = { a001: { tema: 'think' }, t002: { anya: 'angry', kolbik: 'surprised' }, z001: { tema: 'scared', anya: 'scared' }, t004: { anya: 'smug' }, p001: { tema: 'surprised', anya: 'surprised' },
  k001: { tema: 'surprised' }, a010: { tema: 'smug' }, t007: { anya: 'smug' }, p010: { anya: 'happy', tema: 'sad' }, a015: { tema: 'angry' }, a018: { tema: 'sad' }, p013: { tema: 'happy', anya: 'sad' },
  a019: { tema: 'think' }, a021: { tema: 'sad' }, p024: { tema: 'happy', anya: 'happy' }, t024: { anya: 'surprised' }, a023: { tema: 'sad' }, a024: { tema: 'smug' }, p029: { tema: 'happy', anya: 'sad' },
  t032: { anya: 'angry' }, t034: { anya: 'scared', prof: 'surprised', zina: 'scared' }, a027: { tema: 'surprised' }, z009: { tema: 'scared', anya: 'scared' }, p030: { tema: 'sad', anya: 'smug' },
  a028: { tema: 'angry' }, a030: { tema: 'sad' }, p035: { tema: 'sad', anya: 'sad' }, p036: { tema: 'sad', anya: 'sad' }, a033: { tema: 'sad' }, t042: { anya: 'sad' },
  t043: { anya: 'smug' }, a035: { tema: 'surprised' }, t046: { anya: 'surprised' }, a036: { tema: 'surprised' }, k009: { tema: 'surprised', anya: 'surprised', prof: 'happy' },
  z011: { tema: 'surprised', anya: 'happy', prof: 'happy' }, a037: { zina: 'happy', tema: 'happy' }, t048: { anya: 'angry' }, a038: { tema: 'angry' }, k010: { tema: 'happy', anya: 'happy', prof: 'happy', zina: 'happy' } };
function addrOf(L) { const i = L.i; for (const j of [i - 1, i + 1, i - 2, i + 2]) { const o = IT[j]; if (o && o.type === 'line' && o.who !== L.who) return o.who === 'zina' && L.who !== 'prof' ? 'prof' : o.who; } return L.who === 'tema' ? 'anya' : 'tema'; }
function inLab(c, t) { if (c === 'prof') return t >= BY.p001.t0 - LEAD; if (c === 'zina') return t >= BY.z001.t0 - LEAD; return true; }
function basePos(c, L, t) { let [x0, z0, r] = LP[c];
  if (c === 'zina' && L.id === 'z001') { x0 = -4.75; z0 = 2.2; r = 1.35; }
  if (c === 'zina' && L.id === 'z011') { x0 = 5.05; z0 = .45; r = -1.45; }
  if (c === 'prof' && SCORE_AT[L.id]) { x0 = -1.4; z0 = -2.85; r = -.75; }
  if (c === 'tema' && L.id === 'spark') { x0 = 1.75; z0 = -.2; r = 2.55; }
  return [x0, z0, r]; }
const headTarget = (c, L, t) => { const [x0, z0] = basePos(c, L, t); return V(x0, HEADY[c] - (c === 'kolbik' ? 0 : .02), z0); };
function poseFor(c, L, t) {
  const sp = L.who === c, li = L.i || 0, [x0, z0, r0] = basePos(c, L, t);
  let emo, arms, look;
  if (sp) { emo = L.emo; const gs = GEST[emo] || GEST.talk; arms = gs[li % gs.length]; look = headTarget(addrOf(L), L, t); }
  else { emo = (REACT[L.id] && REACT[L.id][c]) || (c === 'anya' && L.who === 'tema' && li % 3 === 0 ? 'smug' : (c === 'kolbik' ? 'happy' : 'talk'));
    const ig = IDLE[c]; arms = ig[Math.floor(li / 3) % ig.length]; look = headTarget(L.who in C ? L.who : 'prof', L, t);
    if (emo === 'surprised' || emo === 'scared') arms = ['cheeks', 'cheeks']; if (emo === 'sad') arms = ['rest', 'rest']; }
  if (L.id === 'spark') { emo = c === 'tema' ? 'happy' : 'talk'; look = V(2.2, .6, -3.4); arms = c === 'tema' ? [[-.5, .1, .2, -.7], 'rest'] : arms; }
  if (c === 'kolbik' && t < EV.blackout) emo = 'sleep';
  // поворот корпуса к собеседнику
  const dx = look.x - x0, dz = look.z - z0, want = Math.atan2(dx, dz); let dr = want - r0; while (dr > Math.PI) dr -= TAU; while (dr < -Math.PI) dr += TAU;
  const ry = r0 + cl(dr, -.7, .7) * (sp ? .3 : .22);
  return { x: x0, z: z0, ry, armR: arms[0], armL: arms[1], emo, look };
}
const ga = n => typeof n === 'string' ? ARM[n] : n;
function labPose(t, L) {
  const pv = IT[L.i - 1] && IT[L.i - 1].type === 'line' ? IT[L.i - 1] : L, kb = ease3(seg(t, L.t0 - LEAD - .05, L.t0 + .3));
  CURL = L;
  for (const c in C) {
    if (!inLab(c, t)) continue;
    const a = poseFor(c, pv, t), b = poseFor(c, L, t), lv = L.who === c ? lvlAt(L, t) : 0;
    const p = { x: mix(a.x, b.x, kb), z: mix(a.z, b.z, kb), ry: mix(a.ry, b.ry, kb), t, seed: c.length * 3,
      armR: lerpArm(ga(a.armR), ga(b.armR), kb), armL: lerpArm(ga(a.armL), ga(b.armL), kb), look: a.look.clone().lerp(b.look, kb), lookK: .75,
      face: { emo: kb > .5 ? b.emo : a.emo, lvl: lv, vow: vowAt(L, t), blink: blinkAt(t, c.length * 7 + 1) } };
    if (lv > 0) { p.armR = p.armR.slice(); p.armR[3] += Math.sin(t * 5.3) * lv * .18; p.armR[0] += Math.sin(t * 2.7) * lv * .08; p.nod = Math.sin(t * 6.5) * lv * .05; }
    p.sway = Math.sin(t * .8 + c.length) * .02;
    if (c === 'kolbik') { p.y = .85; p.bob = Math.abs(Math.sin(t * 2.2)) * .01; }
    ACT[L.id] && ACT[L.id](c, p, t, t - L.t0, L.t1 - L.t0, L);
    poseChar(C[c], p);
    if (c === 'kolbik' && p.tilt) { C.kolbik.rotation.z = p.tilt; C.kolbik.updateMatrixWorld(true); }
  }
}
// особые действия в лаборатории
const walkTo = (p, a, b, k, sp = 4.2) => { const kk = ease3(cl(k)); p.x = mix(a[0], b[0], kk); p.z = mix(a[1], b[1], kk); if (k > 0 && k < 1) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); p.legs = ['walk', kk * d / .55 * Math.PI]; p.ry = Math.atan2(b[0] - a[0], b[1] - a[1]); } };
let CURL = null; const HT = c => headTarget(c, CURL, 0);
const ACT = {
  t001(c, p, t, lt, d) { if (c === 'tema') { walkTo(p, [-3.6, .9], [-1.45, .55], lt / (d * .7)); p.armR = [-1.25, .18, .35, -1.35]; p.look = V(p.x + Math.sin(p.ry ?? .45) * .55, .95, p.z + Math.cos(p.ry ?? .45) * .55); p.face.emo = 'happy'; if (lt > d * .7) p.look = HT('anya'); } },
  a001(c, p, t, lt, d) { if (c === 'anya') { p.armR = 'point'; p.ry = .25; p.look = V(1.4, .9, -1.1); } if (c === 'tema') p.armR = [-1.25, .18, .35, -1.35]; },
  t002(c, p) { if (c === 'tema') { p.armR = 'stop'; p.armL = 'stop'; } },
  z001(c, p) { if (c === 'zina') { p.armR = 'hips'; p.armL = 'hips'; } },
  p001(c, p, t, lt, d) { if (c === 'prof') { walkTo(p, [-3.6, -2.1], [-1.25, -1.9], lt / (d * .75)); if (lt > d * .75) { p.armR = 'open'; } } },
  p004(c, p, t, lt, d) { if (c === 'prof') { p.armR = 'point'; const tg = lt < d * .45 ? 'tema' : 'anya'; p.look = HT(tg); p.ry = lt < d * .45 ? .45 : -.25; } },
  z002(c, p) { if (c === 'zina') p.armR = 'wave'; },
  k002(c, p, t, lt) { if (c === 'kolbik') { p.armR = 'pointUp'; p.armL = lt > 1 ? 'open' : 'rest'; } },
  k006(c, p, t) { if (c === 'kolbik') { const s = Math.floor(t * 4) % 2; p.armR = s ? [-1.55, .1, 0, -1.55] : [-1.55, .1, 0, 0]; p.armL = s ? [-1.55, .1, 0, 0] : [-1.55, .1, 0, -1.55]; p.ry = Math.round(Math.sin(t * 2)) * .3; } },
  k007(c, p, t, lt, d) { if (c === 'kolbik') { const ks = seg(lt, .2, d * .55); p.ry = -.1 + ks * ks * 22; p.armR = 'open2'; p.armL = 'open2';
      const kf = E.out(seg(lt, d * .55, d * .55 + .35)); p.tilt = kf * 1.35; p.y = .85 - kf * .05; p.face.emo = kf > 0 ? 'surprised' : 'happy'; } },
  t032(c, p, t, lt) { if (c === 'tema') { p.armR = 'fist'; p.armL = 'fist'; p.y = Math.abs(Math.sin(lt * 7)) * .22 * (1 - seg(lt, 1.5, 2.2)); } },
  t034(c, p, t, lt, d) { if (c === 'tema') { walkTo(p, [-1.45, .55], [-.7, -.05], lt / d); p.ry = 2.35; p.face.emo = 'happy'; p.look = V(2.35, .6, -3.5); } },
  a027(c, p) { if (c === 'anya') { p.armR = 'stop'; p.armL = 'stop'; } if (c === 'tema') { p.x = -.7; p.z = -.05; p.ry = 1.2; p.look = HT('anya'); } },
  z009(c, p) { if (c === 'zina') { p.armR = 'stop'; p.armL = 'hips'; } if (c === 'tema') { p.x = -.7; p.z = -.05; p.ry = 1.0; } },
  p030(c, p) { if (c === 'prof') { p.armR = 'stop'; p.armL = 'hips'; } },
  k009(c, p) { if (c === 'kolbik') { p.armR = 'fist'; p.armL = 'fist'; } if (c !== 'kolbik' && c !== 'zina') p.look = V(0, 2.8, -.75); },
  t047(c, p, t) { if (c === 'tema') { p.look = V(Math.sin(t * 1.6) * 3, 1.8, 1); p.armR = 'shrug'; p.armL = 'shrug'; } },
  z011(c, p) { if (c === 'zina') { p.armR = 'hips'; p.armL = 'hips'; } if (c !== 'zina') p.look = HT('zina'); },
  p046(c, p) { if (c === 'prof') { p.look = V(p.x + Math.sin(.05) * 2.6, HEADY.prof + .1, p.z + 2.6); p.ry = .05; p.armR = 'open'; p.armL = 'open'; } },
  t048(c, p) { if (c === 'tema') p.armR = 'fist'; }, a038(c, p) { if (c === 'anya') p.armR = 'fist'; },
  k010(c, p) { if (c === 'kolbik') { p.armR = 'open2'; p.armL = 'open2'; } if (c !== 'kolbik') p.look = HT('kolbik'); },
};
for (const id in SCORE_AT) ACT[id] = (c, p, t, lt, d) => { if (c !== 'prof') return; const k = ease3(seg(lt, .2, .8)), k2 = ease3(seg(lt, d * .7, d * .7 + .6));
  p.armR = lerpArm(ARM.rest, ARM.point, k * (1 - k2)); p.armR = lerpArm(p.armR, ARM.open, k2); p.look = V(-2.6, 1.85, -3.5).lerp(V(-1.05, 1.95, .15), k2 * .8); p.ry = mix(-.75, .1, k2); };
function labState(t) {
  let dark = t < EV.blackout ? 0 : t < EV.lightsOn ? 1 : 1 - seg(t, EV.lightsOn, EV.lightsOn + .45);
  if (t > EV.blackout - .45 && t < EV.blackout) dark = Math.floor(t * 20) % 2 ? .85 : .15;
  if (t > EV.lightsOn && t < EV.lightsOn + .45) dark = Math.floor(t * 16) % 2 ? .6 : .1;
  return { dark, cand: seg(t, EV.candle, EV.candle + .7), lan: seg(t, EV.lantern, EV.lantern + .25), proj: seg(t, EV.proj, EV.proj + .5), phone: 1 };
}
function labScreen(t) { const st = labState(t); if (st.proj < .5) { screenPhoto(null, 0); return; } let e = null; for (const s of SCR) if (s[0] <= t + .05) e = s; if (!e) { screenPhoto(null, 0); return; }
  const [id, c1, c2] = e[1]; screenPhoto(id, cl((t - e[0]) / .45) * st.proj, c1 || null, c2 || '', (t - e[0]) * .006); }
// ---------- камеры лаборатории ----------
function camCU(c, side, dist, fov, t) { const h = c === 'kolbik' ? kolHead() : hp(c), ch = C[c], ry = basePos(c, CURL, t)[2] + (c === 'kolbik' ? 0 : ch.userData.neck.rotation.y * .6), a = ry + side * .42;
  const pos = V(h.x + Math.sin(a) * dist, h.y + .05 * dist, h.z + Math.cos(a) * dist), rt = V(Math.cos(a), 0, -Math.sin(a));
  const look = h.clone().addScaledVector(rt, -side * dist * .085).add(V(0, -.035 * dist, 0)); pos.add(drift(t, .012 * dist, .4, c.length)); setCam(pos, look, fov); }
const SIDE = { tema: 1, anya: -1, prof: -1, zina: -1, kolbik: -1 };
function labCam(name, t, lt) {
  const [kind, who] = name.split(':');
  if (kind === 'cu') return who === 'kolbik' ? camCU('kolbik', SIDE.kolbik, 2.4, 32, t) : camCU(who, SIDE[who], who === 'prof' ? 2.5 : 2.3, 30, t);
  if (kind === 'cuB') return camCU(who, -SIDE[who], who === 'kolbik' ? 2.4 : 2.4, who === 'kolbik' ? 32 : 30, t);
  if (kind === 'ms') return camCU(who, who === 'prof' ? SIDE[who] * 1.3 : -SIDE[who], 3.6, 32, t);
  if (kind === 'front') return camCU(who, 0, 2.6, 30, t);
  if (kind === 'two') { const m = hp('tema').lerp(hp('anya'), .5); return setCam(m.clone().add(V(0, .28, 3.9)).add(drift(t, .04)), m.clone().add(V(0, -.12, 0)), 38); }
  if (kind === 'wide') return setCam(V(0, 2.25, 7.4).add(drift(t, .06)), V(0, 1.2, -1.2), 42);
  if (kind === 'wideL') return setCam(V(-3.7, 2.0, 5.6).add(drift(t, .05)), V(.4, 1.2, -1.4), 40);
  if (kind === 'wideR') return setCam(V(3.9, 2.05, 5.5).add(drift(t, .05)), V(-.5, 1.1, -1.4), 40);
  if (kind === 'board') return setCam(V(-1.05, 1.95, .15).add(drift(t, .02)), V(-2.3, 1.68, -3.2), 40);
  if (kind === 'scr') return setCam(V(.9, 1.94, -.6 - lt * .03), V(.9, 1.95, -3.58), 40);
  if (kind === 'scrOts') return setCam(V(-.1, 1.45, 3.5).add(drift(t, .03)), V(.85, 1.8, -3.58), 38);
  if (kind === 'door') return setCam(V(-2.9, 1.55, 4.1).add(drift(t, .03)), hp('zina').add(V(.3, -.1, 0)), 32);
  if (kind === 'socket') return setCam(V(3.7, 1.5, 1.7), V(1.9, .8, -2.1), 44);
}
function drawLab(sg, t, o = {}) {
  const L = sg.L.id === 'a001' && sg.spec.spark ? Object.assign({}, sg.L, { id: 'spark' }) : sg.L;
  OBJ.lab.visible = true; const st = labState(t); labLights(st, t); const sc = scoreAt(t); drawBoard(sc[1], t - sc[0] < 2.6 ? sc[2] : -1); labScreen(t);
  labPose(t, L.id === 'spark' ? Object.assign({}, L, { i: sg.L.i }) : L);
  const ph = t < EV.spark || t > EV.phoneBack; LAB.phone.visible = !ph; if (ph) { PHONE.visible = true; PHONE.position.copy(handW(C.tema)); PHONE.quaternion.copy(C.tema.userData.arms[1].hand.getWorldQuaternion(new THREE.Quaternion())); PHONE.rotateX(-1.2); }
  // искра в розетке
  const ks = seg(t, EV.spark, EV.spark + .4); SPK.material.opacity = ks > 0 && ks < 1 ? (Math.floor(t * 30) % 2 ? 1 : .4) : 0;
  SPB.forEach((b, i) => { b.visible = ks > 0 && ks < 1; if (b.visible) setBolt(b, V(2.35, .5, -3.5), V(2.35 + (hh(i + Math.floor(t * 30)) - .5) * .5, .5 + (hh(i * 3 + Math.floor(t * 30)) - .3) * .4, -3.3), Math.floor(t * 30) + i, .12); });
  let cam = sg.spec.cam; const lt = t - sg.t0, d = sg.t1 - sg.t0; if (Array.isArray(cam)) cam = lt < d * cam[1] ? cam[0] : cam[2];
  if (o.zoomScreen !== undefined) { const k = E.in(o.zoomScreen); setCam(V(.9, 1.94, mix(-.6, -2.4, k)), V(.9, 1.95, -3.58), mix(40, 34, k)); } else labCam(cam, t, lt);
  R3.render(scene, camera); x.drawImage(GL, 0, 0);
}
// ---------- воспоминания ----------
const OF = S => S.g.position.x;
const LV = (S, a, b, c) => V(a + OF(S), b, c);
function P(S, ch, p) { const q = Object.assign({ t: 0 }, p); q.x = (p.x || 0) + OF(S); if (p.look) q.look = p.look.clone().add(V(OF(S), 0, 0)); q.face = Object.assign({ blink: blinkAt(q.t, (ch.name || 'a').length * 5 + 2) }, p.face || {}); poseChar(ch, q); }
function camM(S, a, b, k, t, dr = .03) { const kk = E.io(cl(k)), p = a[0].map((v, i) => mix(v, b[0][i], kk)), l = a[1].map((v, i) => mix(v, b[1][i], kk));
  setCam(LV(S, ...p).add(drift(t, dr)), LV(S, ...l), mix(a[2], b[2], kk)); }
const loc = (S, v) => v.clone().sub(V(OF(S), 0, 0));
function host(S, x0, z0, ry, t, L, look) { const lv = lvlAt(L, t), gs = GEST[L.emo] || GEST.talk, g = gs[L.i % gs.length], ar = ARM[g[0]].slice(); ar[3] += Math.sin(t * 5.3) * lv * .2;
  P(S, C.prof, { x: x0, z: z0, ry, t, armR: ar, armL: g[1], look: look || loc(S, camera.position), lookK: .8, nod: Math.sin(t * 6.5) * lv * .05, face: { emo: L.emo, lvl: lv, vow: vowAt(L, t) } }); }
const F = {};
F.home = (k, lt, d, v, t) => { const S = SETS.home; S.g.visible = true;
  P(S, A.boy, { x: -.42, z: -1.25, ry: .15, t, armR: [-.9, .1, .3, -1.0], armL: [-.9, .1, .3, -1.0], look: V(-.1, .83, -.45), face: { emo: k < .45 ? 'think' : 'happy' } });
  P(S, A.mom, { x: .52, z: -1.42, ry: -.5, t, armR: 'point', look: V(-.42, 1.15, -1.25), face: { emo: 'happy' } });
  camM(S, [[.3, 1.5, 3.1], [0, 1.08, -1.0], 34], [[.05, 1.3, 2.2], [-.05, 1.08, -1.0], 31], k, t); };
F.train = (k, lt, d, v, t) => { const S = SETS.train; S.g.visible = true; const sp = 8;
  S.gt.offset.x = t * sp * 40 / 200; S.ties.forEach((m, i) => { m.position.x = ((i * 3.3 - t * sp) % 198 + 198) % 198 - 99; });
  S.trees.forEach((m, i) => { m.position.x = ((i * 8.3 + hh(i) * 4 - t * sp) % 199 + 199) % 199 - 99.5; }); S.wheels.forEach(w => w.rotation.y = -t * sp / .5); S.locoSmoke.userData.tick(t); S.tr.position.y = Math.abs(Math.sin(t * 9)) * .012;
  camM(S, [[3.4, 1.95, 5.1], [0, 1.65, .6], 38], [[1.7, 1.7, 4.2], [0, 1.55, .9], 33], k, t);
  P(S, A.boy, { x: 0, y: .62 + S.tr.position.y, z: 1.25, ry: .25, t, armR: [-2.4 + Math.sin(t * 5) * .25, .45, 0, -.6], armL: 'hold', look: loc(S, camera.position), face: { emo: 'happy', mouth: Math.floor(t * 3) % 2 ? 'grin' : 'O' } });
  const hd = loc(S, handW(A.boy, 'L')); S.papers.forEach((m, i) => { const ph = (lt * .45 + i / 6) % 1; m.position.set(hd.x - ph * 4.5, hd.y + ph * 1.2 + Math.sin(ph * 9 + i) * .2, hd.z + ph * 1.2); m.rotation.set(ph * 9 + i, ph * 6, ph * 4); m.visible = lt > .3; }); };
F.menlo = (k, lt, d, v, t) => { const S = SETS.menlo; S.g.visible = true; [[3.6, .2, 1.4], [4.15, .2, 1.5], [3.85, .6, 1.45]].forEach((p, i) => S.crates[i].position.set(...p));
  const p = { t, face: { emo: 'happy' } }; walkTo(p, [-6.8, 3.6], [-1.3, 1.6], k / .72);
  setCam(LV(S, p.x + 3.6, 1.75, p.z + 6.6).add(drift(t, .03)), LV(S, p.x + 1.5, 1.95, p.z - 1.2), 38); if (k > .72) { p.ry = mix(1.9, .35, ease3(seg(k, .72, .85))); p.armR = 'open'; } p.look = k > .8 ? loc(S, camera.position) : V(p.x + Math.sin(p.ry || 1.9) * 3, 1.8, p.z + Math.cos(p.ry || 1.9) * 3);
  P(S, A.edison, p); };
F.bench = (k, lt, d, v, t) => { const S = SETS.bench; S.g.visible = true; S.bulbs.forEach(b => b.userData.set(0)); S.big.userData.set(0); S.big.visible = v === 'bamboo';
  if (v === 'factory') { S.bulbs.forEach((b, i) => b.userData.set(seg(k, .1 + i * .07, .14 + i * .07)));
    P(S, A.edison, { x: -.55, z: -.95, ry: .1, t, armR: 'open', armL: 'rest', look: V(-1 + k * 2, 1.3, .3), face: { emo: 'happy' } });
    const w1 = { t, face: { emo: 'happy' } }; const ph = (lt * .25) % 2, kk = ph < 1 ? ph : 2 - ph; walkTo(w1, [-3, -2.15], [3, -2.15], kk); w1.ry = ph < 1 ? Math.PI / 2 : -Math.PI / 2; w1.legs = ['walk', lt * 6]; w1.armR = 'hold'; w1.armL = 'hold'; P(S, A.w1, w1);
    camM(S, [[0, 2.0, 5.3], [0, 1.35, -.6], 42], [[1.3, 1.8, 4.2], [0, 1.35, -.6], 38], k, t); }
  if (v === 'fail') { S.bulbs.forEach((b, i) => { const a = d * (.06 + i * .095), lv = lt - a; let e = 0; if (lv > 0 && lv < 1.1) e = lv < .15 ? lv / .15 : (lv > .8 ? (Math.floor(lt * 25) % 2 ? .9 : .1) : 1); b.userData.set(e); });
    P(S, A.edison, { x: -.45, z: -.95, ry: 0, t, armR: k > .5 ? 'scratch' : 'chin', armL: 'rest', look: V(-2.2 + k * 4.4, 1.38, .25), face: { emo: 'think' } });
    camM(S, [[-.8, 1.8, 3.6], [0, 1.3, -.2], 38], [[.8, 1.7, 3.4], [0, 1.3, -.2], 36], k, t); }
  if (v === 'bamboo') { S.big.userData.set(ease3(seg(k, .05, .2))); P(S, A.edison, { x: -1.0, z: -.95, ry: .3, t, armR: 'open2', armL: 'rest', look: V(0, 1.65, .55), face: { emo: 'happy' } });
    camM(S, [[.35, 1.72, 2.6], [0, 1.6, .5], 30], [[-.2, 1.66, 2.1], [-.15, 1.55, .3], 34], k, t); }
  if (v === 'meet' || v === 'humor') { S.bulbs.forEach((b, i) => b.userData.set(i % 2 ? 1 : .6));
    if (v === 'meet') { const tp = { t, face: { emo: 'happy' }, armL: 'hold' }; walkTo(tp, [3.4, 1.7], [.42, 1.6], k / .6); if (k >= .6) tp.ry = -1.05; tp.look = hp(A.edison).sub(V(OF(S), 0, 0)); const sh = ease3(seg(k, .68, .78));
      tp.armR = lerpArm(ARM.rest, [-1.15, .05, .15, -.25], sh); P(S, A.tesla, tp);
      P(S, A.edison, { x: -.42, z: 1.6, ry: mix(.35, 1.05, ease3(seg(k, .35, .55))), t, armR: lerpArm(ARM.rest, [-1.15, .05, .15, -.25], sh), look: hp(A.tesla).sub(V(OF(S), 0, 0)), face: { emo: 'happy' } });
      camM(S, [[0, 1.65, 6.2], [0, 1.45, 1.4], 38], [[0, 1.6, 5.0], [0, 1.45, 1.5], 36], k, t); }
    else { const laugh = k > .62, tl = { x: .42, z: 1.6, ry: -1.0, t, armR: k < .3 ? 'open' : (laugh ? 'hips' : 'rest'), armL: laugh ? 'hips' : 'rest', face: { emo: laugh ? 'angry' : (k < .3 ? 'happy' : 'talk') } };
      tl.look = hp(A.edison).sub(V(OF(S), 0, 0)); P(S, A.tesla, tl);
      P(S, A.edison, { x: -.42, z: 1.6, ry: 1.0, t, armR: laugh ? 'hips' : 'open', armL: laugh ? 'hips' : 'rest', lean: laugh ? -.12 + Math.sin(t * 14) * .04 : 0, look: hp(A.tesla).sub(V(OF(S), 0, 0)),
        face: { emo: laugh ? 'happy' : 'smug', mouth: laugh ? (Math.floor(t * 8) % 2 ? 'laugh' : 'grin') : undefined } });
      if (k < .82) camM(S, [[.3, 1.65, 4.6], [0, 1.5, 1.5], 36], [[-.2, 1.62, 3.9], [0, 1.5, 1.5], 34], k / .82, t);
      else { const h = hp(A.tesla); setCam(h.clone().add(V(-1.6, .1, .9)), h.clone().add(V(0, -.05, 0)), 30); } } }
};
F.phono = (k, lt, d, v, t) => { const S = SETS.phono; S.g.visible = true; const sp = t * 3.2; S.cyl.rotation.order = 'ZYX'; S.cyl.rotation.set(0, sp, Math.PI / 2); S.crank.rotation.x = sp;
  const cr = Math.sin(sp); P(S, A.edison, { x: .05, z: -.95, ry: 0, t, armL: [-1.05 + cr * .2, .35, .4, -1.15 + Math.cos(sp) * .2], armR: v ? 'open' : 'rest', look: v ? V(-.9, 1.9, -.6) : V(0, 1.2, .1),
    face: { emo: 'happy', mouth: v && Math.floor(t * 5) % 3 ? 'talkM' : undefined } });
  S.rings.forEach((r, i) => { const ph = (lt * .7 + i / 4) % 1; r.position.set(0, 1.2 + ph * .2, .28 + ph * .8); r.scale.setScalar(.6 + ph * 3); r.material.opacity = (1 - ph) * (v ? 1 : .7); });
  S.lamb.visible = !!v; if (v) { const kp = E.back(seg(lt, .6, 1.1)); S.lamb.scale.setScalar(Math.max(.001, kp)); S.lamb.position.y = 1.9 + Math.sin(t * 2) * .05; }
  if (!v) camM(S, [[1.7, 1.5, 2.5], [0, 1.15, 0], 32], [[.9, 1.42, 2.0], [0, 1.15, 0], 30], k, t); else camM(S, [[.2, 1.75, 3.7], [-.4, 1.5, -.3], 36], [[-.2, 1.7, 3.3], [-.45, 1.55, -.3], 35], k, t); };
F.nyc = (k, lt, d, v, t) => { const S = SETS.nyc; S.g.visible = true; S.street.visible = v === 'street'; S.stSmoke.userData.tick(t);
  const r = v === 'lit' ? 10.5 * E.out(seg(k, .12, .75)) : (v === 'more' ? 99 : 0); S.houses.forEach(h => h.userData.lit(h.userData.d < r ? 1 : 0)); S.lamps.forEach(l => l.userData.h.material.opacity = l.userData.d < r ? .9 : 0);
  S.ring.material.opacity = v === 'lit' ? seg(k, .6, .75) * (.6 + Math.sin(t * 4) * .3) : (v === 'more' ? .25 : 0); S.more.forEach((m, i) => { m.visible = v === 'more' && k > .1 + i * .06; if (m.visible) m.userData.sm.userData.tick(t + i); });
  if (v === 'grid') { const a = .5 + k * .5; setCam(LV(S, Math.sin(a) * 15, 13.5, Math.cos(a) * 15), LV(S, 0, 1.2, 0), 40); }
  if (v === 'lit') camM(S, [[7.5, 11, 15.5], [0, 1.2, 0], 40], [[11, 14, 19], [0, 1.0, 0], 44], k, t);
  if (v === 'more') camM(S, [[0, 21, 30], [0, 0, -2], 44], [[9, 24, 31], [0, 0, -2], 46], k, t);
  if (v === 'street') { const sn = S.snowBase, pos = S.snow.geometry.attributes.position; const blz = k < .62;
    for (let i = 0; i < sn.length; i++) pos.setXYZ(i, ((sn[i][0] + t * 2.2 + 7) % 14 + 14) % 14 - 7, ((sn[i][1] - t * (blz ? 2.4 : .6)) % 12 + 12) % 12, sn[i][2]); pos.needsUpdate = true;
    S.wires.visible = blz; S.trench.visible = !blz;
    if (blz) camM(S, [[0, 2.1, 22.5], [0, 4.6, 50], 46], [[.6, 2.6, 25], [0, 5.2, 52], 44], k / .62, t); else camM(S, [[2.2, 4.5, 28], [0, .2, 40], 42], [[1.6, 3.6, 31], [0, .2, 42], 40], seg(k, .62, 1), t);
    if (!blz) return [['ПРОВОДА — ПОД ЗЕМЛЮ', LV(S, 0, .3, 40), d * .64, TEAL, 0, -170]]; }
  if (v === 'grid') return [['ЭЛЕКТРОСТАНЦИЯ', LV(S, 0, 4.4, 0), .8, YEL, 0, -150]]; };
F.buda = (k, lt, d, v, t) => { const S = SETS.buda; S.g.visible = true;
  if (!v) { const wk = cl(k / .5), z = mix(-8.5, -1.75, ease3(wk)), walking = k < .5;
    P(S, A.tesla, { x: -.2, z, ry: walking ? 0 : mix(0, -.3, seg(k, .5, .6)), t, legs: walking ? ['walk', z * 5.7] : 'stand', armR: walking ? 'open2' : [-.7, .2, .2, -.4], lean: k > .6 ? .32 : 0,
      look: walking ? V(-.2, 2.6, z + 4) : V(0, 0, .4), face: { emo: walking ? 'happy' : (k > .62 ? 'surprised' : 'think'), mouth: walking && Math.floor(t * 4) % 2 ? 'talkM' : undefined } });
    P(S, A.friend, { x: .75, z: z - .3, ry: walking ? -.12 : -.6, t, legs: walking ? ['walk', z * 5.7 + 1] : 'stand', armR: 'rest', look: hp(A.tesla).sub(V(OF(S), 0, 0)), face: { emo: 'happy' } });
    drawSand(S, seg(k, .62, 1), 0); S.am.opacity = 0; S.stick.visible = k > .55; if (S.stick.visible) { const hd = loc(S, handW(A.tesla)); S.stick.position.copy(hd).add(V(0, -.5, .1)); S.stick.rotation.set(.2, 0, .1); }
    if (walking) setCam(LV(S, .9, 1.7, z + 4.6).add(drift(t, .04)), LV(S, -.1, 1.45, z), 36); else camM(S, [[1.3, 2.2, 3.4], [-.1, .9, -.9], 40], [[1.0, 2.6, 3.0], [0, .6, -.4], 40], seg(k, .5, 1), t); }
  else { drawSand(S, 1, 1); S.am.opacity = ease3(seg(k, .1, .3)); S.arrow.rotation.y = -t * 2.2; S.stick.visible = false;
    P(S, A.tesla, { x: -1.6, z: -.4, ry: 1.2, t, armR: 'open', lean: .15, look: V(0, 0, .4), face: { emo: 'happy' } }); P(S, A.friend, { x: 1.7, z: -.2, ry: -1.3, t, armR: 'cheeks', armL: 'cheeks', look: V(0, 0, .4), face: { emo: 'surprised' } });
    const a = k * .6; setCam(LV(S, Math.sin(a) * 3.0, 5.6, .4 + Math.cos(a) * 3.0), LV(S, 0, 0, .3), 42); } };
F.ship = (k, lt, d, v, t) => { const S = SETS.ship; S.g.visible = true; S.wt.offset.x = t * .05; S.wt.offset.y = t * .02; S.sh.rotation.z = Math.sin(t * .9) * .018; S.sh.position.y = Math.sin(t * 1.3) * .05; S.smk.forEach(s => s.userData.tick(t));
  S.case.position.set(-3.55, 1.1 + S.sh.position.y, .85); P(S, A.tesla, { x: -4.2, y: 1.1 + S.sh.position.y, z: 1.0, ry: .55, t, armR: 'rest', armL: [-.5, .3, .2, -.9], look: V(-30, 3, -40), lookK: .5, face: { emo: 'happy' } });
  camM(S, [[-.6, 2.7, 7.4], [-3.6, 2.1, 0], 36], [[-2.4, 2.45, 5.6], [-4.1, 2.05, .5], 32], k, t); };
F.ditch = (k, lt, d, v, t) => { const S = SETS.ditch; S.g.visible = true; const ph = (lt / 1.9) % 1, dig = ph < .55, kk = dig ? ph / .55 : 1 - (ph - .55) / .45;
  P(S, A.tesla, { x: -1, y: -.86, z: 0, ry: .25, t, lean: mix(-.08, .3, kk), armR: [mix(-1.6, -.6, kk), .15, .3, -.6], armL: [mix(-1.3, -.4, kk), .25, .3, -.9], look: V(-1, -.4 + (1 - kk) * 1.2, 1.2), face: { emo: 'sad' } });
  const hd = loc(S, handW(A.tesla)); S.shovel.position.copy(hd).add(V(0, -.55, .2)); S.shovel.rotation.set(-.4 - kk * .5, 0, .1);
  S.clods.forEach((c, i) => { const cp = (ph - .55) / .45 - i * .05; c.visible = !dig && cp > 0 && cp < 1; if (c.visible) c.position.set(-1 + (hh(i) - .5) * .3, .2 + Math.sin(cp * Math.PI) * 1.0, mix(.4, -1.45, cp)); });
  P(S, A.w1, { x: 2.5, z: -1.7, ry: -2.6, t, armR: 'hips', armL: 'hips', look: V(-1, .2, 0), face: { emo: 'smug' } });
  camM(S, [[1.9, 1.25, 4.0], [-.8, .45, 0], 36], [[1.2, 1.1, 3.2], [-.9, .5, 0], 33], k, t); };
F.office = (k, lt, d, v, t) => { const S = SETS.office; S.g.visible = true; const sh = ease3(seg(k, .55, .68));
  P(S, A.westing, { x: .46, z: -1.5, ry: -.5, t, armR: lerpArm(ARM.open, [-1.2, .05, .2, -.3], sh), armL: 'rest', look: hp(A.tesla).sub(V(OF(S), 0, 0)), face: { emo: 'happy' } });
  P(S, A.tesla, { x: -.46, z: -1.45, ry: .5, t, armR: lerpArm(ARM.hold, [-1.2, .05, .2, -.3], sh), armL: 'rest', look: hp(A.westing).sub(V(OF(S), 0, 0)), face: { emo: 'happy' } });
  camM(S, [[.1, 1.65, 3.5], [0, 1.45, -1.2], 36], [[.25, 1.58, 2.6], [0, 1.45, -1.2], 34], k, t); };
// объяснялка
function flowEl(S, t, mode) { S.el.forEach((e, i) => { const u0 = i / S.el.length; let u = mode === 'dc' ? u0 + t * .07 : u0 + Math.sin(t * TAU * .8) * .018; u = ((u % 1) + 1) % 1; e.position.copy(S.path.getPointAt(u)); }); }
F.exp = (k, lt, d, v, t, L) => { const S = SETS.exp; S.g.visible = true; S.mind.visible = v === 'mind' || v === 'motor';
  S.loop.visible = ['dc0', 'dc', 'ac', 'lamp'].includes(v); S.sawSet.visible = v === 'saw'; S.line.visible = v === 'heat' || v === 'km'; S.tf.visible = ['tf', 'tf2', 'tfdc'].includes(v) && !(v === 'tf2' && k > .5); S.towers.visible = v === 'tf2' && k > .5; S.tug.visible = v === 'tug';
  S.bat.visible = v === 'dc0' || v === 'dc' || (v === 'lamp' && Math.floor(lt / 2) % 2 === 0); S.gen.visible = !S.bat.visible; S.genRot.rotation.z = Math.sin(t * TAU * .8) * 1.5;
  flowEl(S, t, S.bat.visible ? 'dc' : 'ac'); S.lamp.userData.set(.85 + Math.sin(t * 9) * .05); S.lineSm.userData.tick(t);
  S.heat.forEach((h, i) => h.material.opacity = (v === 'heat' || v === 'km') ? (.35 + Math.sin(t * 3 + i) * .2) * (i / 9 + .2) : 0); S.lineTube.material.color.setHex(v === 'heat' || v === 'km' ? 0xff7a3a : 0x6ac8ff);
  S.lineH.forEach((h, i) => h.userData.lit(v === 'km' ? (i < 2 ? 1 : 0) : 1)); S.kmSign.visible = v === 'km';
  const ac = v !== 'tfdc'; S.tfGlow.forEach(g => g.material.opacity = ac ? .55 + Math.sin(t * TAU * .8) * .35 : (Math.floor(t * 3) % 2 ? .15 : 0));
  S.tpulse.forEach((p, i) => { const ph = (lt * .25 + i / 5) % 1; p.position.set(-14 + ph * 28, 4.65, -ph * 10.5); p.material.opacity = v === 'tf2' && k > .5 ? .9 : 0; });
  const tg = [];
  if (v === 'dc0' || v === 'dc' || v === 'ac' || v === 'lamp') { if (v !== 'lamp') { setCam(LV(S, .6, 1.7, 8.8).add(drift(t, .04)), LV(S, .9, 1.25, 0), 40); host(S, 4.7, 1.3, -.55, t, L); }
    else { setCam(LV(S, 3.9, 1.5, 3.4).add(drift(t, .03)), LV(S, 2.4, 1.2, 0), 34); }
    if (v === 'dc0') tg.push(['ЭЛЕКТРОНЫ', LV(S, .8, .0, 0), .6, YEL, 0, 150], ['ПРОВОД — ЭТО ТРУБА', LV(S, -1, 2.4, 0), 2.2, TEAL, 0, -130]);
    if (v === 'dc') tg.push(['ПОСТОЯННЫЙ ТОК →', LV(S, 0, 2.45, 0), .5, YEL, 0, -140], ['БАТАРЕЙКА', LV(S, -3, 1.6, 0), 1.6, '#ffffff', -40, -160]);
    if (v === 'ac') tg.push(['← ПЕРЕМЕННЫЙ ТОК →', LV(S, 0, 2.45, 0), .5, PINK, 0, -140], ['ГЕНЕРАТОР', LV(S, -3, 1.7, .3), 1.6, '#ffffff', -40, -160]);
    if (v === 'lamp') tg.push([S.bat.visible ? 'ПОСТОЯННЫЙ' : 'ПЕРЕМЕННЫЙ', LV(S, 3, 1.55, 0), .2, S.bat.visible ? YEL : PINK, -280, -170]); }
  if (v === 'saw') { S.saw.position.x = Math.sin(lt * 6) * .55; S.dust.forEach((p, i) => { const ph = (lt * 1.7 + i / 10) % 1; p.position.set((hh(i) - .5) * .4, 1.35 - ph * 1.2, (hh(i + 5) - .5) * .5 + .3); });
    setCam(LV(S, 2.1, 2.35, -2.0).add(drift(t, .03)), LV(S, 0, 1.2, -5), 36); tg.push(['ТУДА-СЮДА', LV(S, 0, 1.75, -5), .6, PINK, 0, -150]); }
  if (v === 'heat' || v === 'km') { if (v === 'heat') camM(S, [[-6.5, 2.7, 12.5], [-3, 1.6, 6], 40], [[4.5, 2.5, 12.5], [4, 1.5, 6], 40], k, t); else camM(S, [[-1, 5.2, 17], [0, 1.2, 5], 44], [[1, 5.5, 18], [0, 1.2, 5], 44], k, t);
    if (v === 'heat') tg.push(['ТЕПЛО = ПОТЕРИ', LV(S, 0, 1.75, 6), .8, '#ff9a5a', 0, -160]); }
  if (v === 'tf' || v === 'tfdc' || (v === 'tf2' && k <= .5)) { setCam(LV(S, .2, 2.5, 20.6).add(drift(t, .03)), LV(S, 0, 2.15, 14), 36);
    tg.push(v === 'tfdc' ? ['ПОСТОЯННЫЙ: НЕ РАБОТАЕТ', LV(S, 0, 2.0, 14), .5, '#ff6a6a', 0, 260] : ['ТРАНСФОРМАТОР', LV(S, 0, 1.6, 14), .4, TEAL, 0, 250]); }
  if (v === 'tf2' && k > .5) { camM(S, [[-12, 6.2, 31], [0, 4, 20], 44], [[-8, 5.6, 30], [2, 4, 18], 42], seg(k, .5, 1), t); tg.push(['ДАЛЕКО И ПОЧТИ БЕЗ ПОТЕРЬ', LV(S, 0, 5.4, 18), .3, YEL, 0, -150]); }
  if (v === 'mind' || v === 'motor') { S.mparts.forEach((m, i) => { const kk = v === 'motor' ? 1 : E.io(seg(k, .12 + i * .045, .42 + i * .045)); m.p.position.copy(m.from).lerp(m.to, kk); m.p.rotation.set((1 - kk) * 3 + i, (1 - kk) * 2, 0); });
    S.rotor.rotation.z = v === 'motor' ? t * 9 : (k > .8 ? (lt - d * .8) * 4 : 0); S.mglow.material.opacity = v === 'motor' ? .7 + Math.sin(t * 6) * .2 : seg(k, .75, .95) * .7; S.mlines.material.opacity = v === 'motor' ? .5 : .55 * (1 - seg(k, .6, .9));
    P(S, A.tesla, { x: -1.9, z: -18.7, ry: .6, t, armR: v === 'motor' ? 'open' : (k > .8 ? 'open2' : 'rest'), armL: 'rest', look: V(0, 2.2, -20), face: { emo: v === 'motor' ? 'happy' : (k < .55 ? 'sleep' : 'happy') } });
    camM(S, [[-.3, 1.9, -14.0], [-1.0, 1.75, -20], 40], [[-.5, 1.95, -14.9], [-1.0, 1.8, -20], 38], k, t); if (v === 'motor') tg.push(['МОТОР НА ПЕРЕМЕННОМ ТОКЕ', LV(S, .4, 1.1, -20), .4, YEL, 120, 110]); }
  if (v === 'tug') { const sh = Math.sin(lt * 1.6) * .1 + E.io(k) * .6; S.rope.position.x = sh; S.flag.position.x = sh;
    const pull = (ch, x0, ry, emo) => P(S, ch, { x: x0 + sh, z: -12, ry, t, lean: -.25 + Math.sin(lt * 3 + x0) * .04, armR: [-1.05, .02, .2, -.35], armL: [-1.05, .02, .2, -.35], look: V(0, 1.4, -12), face: { emo } });
    pull(A.edison, -2.2, Math.PI / 2, 'angry'); pull(A.westing, 1.95, -Math.PI / 2, 'angry'); pull(A.tesla, 2.75, -Math.PI / 2, 'happy');
    camM(S, [[0, 1.7, -6.2], [0, 1.25, -12], 40], [[.6, 1.6, -7], [.4, 1.25, -12], 38], k, t); }
  R3.render(scene, camera); x.drawImage(GL, 0, 0); tg.forEach(a => tag(a[0], a[1], t - (a.lt0 || 0) - SEGCUR.t0, a[2], a[3] || YEL, a[4] || 0, a[5] || -150)); return 'done'; };
F.chi = (k, lt, d, v, t) => { const S = SETS.chi; S.g.visible = true; S.beams.forEach((b, i) => { b.rotation.z = Math.sin(t * .4 + i * 1.7) * .35; b.rotation.x = Math.cos(t * .3 + i) * .15; });
  const n = S.pts.geometry.attributes.position.count; S.pts.geometry.setDrawRange(0, v === 'lights' ? Math.floor(n * E.io(seg(k, .08, .75))) : n);
  S.refl.material.opacity = v === 'lights' ? .4 * seg(k, .5, .8) : .4; S.crowd.forEach((c, i) => c.position.y = Math.abs(Math.sin(t * 3 + i)) * .03);
  if (v === 'wide') camM(S, [[0, 6.5, 12], [0, 4, -38], 44], [[1.5, 3.6, -6], [0, 4.2, -38], 46], k, t, .05);
  if (v === 'west') { camM(S, [[1.4, 1.9, 9.6], [0, 2.1, -6], 38], [[1.0, 1.8, 8.8], [0, 2.0, -6], 36], k, t); P(S, A.westing, { x: .3, z: 4.4, ry: .1, t, armR: k > .55 ? 'fist' : 'open', armL: 'rest', look: loc(S, camera.position), face: { emo: 'happy' } }); }
  if (v === 'lights') camM(S, [[0, 2.3, 12.5], [0, 3.2, -30], 44], [[0, 5.2, 8], [0, 3.2, -30], 44], k, t);
  if (v === 'egg') { S.egg.rotation.order = 'YXZ'; const up = E.io(seg(k, .25, .7)), tilt = (1 - up) * Math.PI / 2; S.egg.rotation.set(tilt, t * mix(5, 14, up), 0); S.egg.position.y = .955 + mix(.17, .235, up);
    S.eggRings.forEach((r, i) => { r.material.opacity = (.3 + Math.sin(t * 6 - i) * .3) * seg(k, .1, .25); r.rotation.z = t * 3 + i; });
    P(S, A.tesla, { x: 4.2, z: 8.9, ry: -1.0, t, armR: 'open', armL: 'rest', look: V(3, 1.1, 8), face: { emo: 'happy' } }); camM(S, [[1.4, 1.5, 10.9], [3.1, 1.12, 8], 30], [[1.8, 1.36, 10.3], [3.1, 1.12, 8], 27], k, t); } };
F.nia = (k, lt, d, v, t) => { const S = SETS.nia; S.g.visible = true; S.ft.offset.y = t * .9; S.mist.forEach((m, i) => { m.position.x = (hh(i) - .5) * 24 + Math.sin(t * .3 + i) * 1.5; m.material.opacity = .35 + Math.sin(t * .7 + i) * .15; });
  S.rotors.forEach((r, i) => r.rotation.y = t * 4 + i); S.cityH.forEach(h => h.userData.lit(v === 'line' && k > .55 + h.userData.d * .35 ? 1 : 0));
  const tops = S.towers.map(tw => tw.position.clone().add(V(0, 5.65, 0))); tops.unshift(V(10, 4.5, -6)); tops.push(V(86, 3, 46));
  S.pulse.forEach((p, i) => { const ph = (lt * .3 + i / 6) % 1, f = ph * (tops.length - 1), j = Math.floor(f); p.position.copy(tops[j]).lerp(tops[Math.min(j + 1, tops.length - 1)], f - j); p.material.opacity = v === 'line' ? .9 : 0; });
  if (v === 'falls') { if (k < .55) camM(S, [[-8, 6.5, 14.5], [0, -1, -22], 44], [[4, 5.2, 12], [9, 2, -6], 42], k / .55, t);
    else { P(S, A.tesla, { x: 8.1, z: 32.8, ry: .35, t, armR: 'open', look: V(10, 1.3, 30), face: { emo: 'happy' } }); P(S, A.westing, { x: 11.9, z: 33, ry: -.4, t, armR: 'hips', armL: 'hips', look: V(10, 1.3, 30), face: { emo: 'happy' } });
      camM(S, [[10, 2.8, 38.5], [10, 1.3, 30], 40], [[10.5, 2.4, 37], [10, 1.4, 30], 38], seg(k, .55, 1), t); } }
  if (v === 'line') camM(S, [[12, 8.5, 9], [30, 4.5, 12], 44], [[58, 10, 50], [86, 3, 46], 46], k, t, .05); };
F.stage = (k, lt, d, v, t) => { const S = SETS.stage; S.g.visible = true; camM(S, [[0, 1.9, 7.6], [0, 1.6, -1.5], 32], [[.3, 1.85, 3.7], [0, 1.6, -1.6], 30], k, t);
  P(S, A.tesla, { x: 0, y: .6, z: -1.6, ry: 0, t, armR: [-1.05, .12, .45, -1.05], armL: [-1.05, .12, .45, -1.05], look: loc(S, camera.position).add(V(0, -.3, 0)), lookK: .6, face: { emo: 'happy' } });
  const hr = loc(S, handW(A.tesla, 'R')), hl = loc(S, handW(A.tesla, 'L')); S.tube.position.copy(hr).lerp(hl, .5); S.tube.rotation.set(0, 0, Math.PI / 2);
  const gl = .65 + Math.sin(t * 11) * .2 + Math.sin(t * 23) * .1; S.tubeH.material.opacity = gl; S.tubeM.color.setRGB(.75 + gl * .25, .6 + gl * .3, 1); S.glow.position.copy(S.tube.position).add(S.g.position); S.glow.intensity = gl * 6;
  S.bolts.forEach((b, i) => { const sd = Math.floor(t * 14) + i * 13; b.visible = hh(sd) > .35; if (b.visible) setBolt(b, V(2.6, 3.0, -2.2), V(2.6 + (hh(sd + 1) - .5) * 3, 3 + (hh(sd + 2) - .3) * 2.2, -2.2 + (hh(sd + 3) - .5) * 1.5), sd, .5); });
  S.aud.forEach((a, i) => a.position.y = Math.abs(Math.sin(t * 2 + i * 1.3)) * .02); };
F.colo = (k, lt, d, v, t) => { const S = SETS.colo; S.g.visible = true;
  const boltsOn = on => { S.bolts.forEach((b, i) => { const sd = Math.floor(t * 12) + i * 17; b.visible = on && hh(sd) > .3; if (b.visible) { const a = hh(sd + 1) * TAU, r = 3 + hh(sd + 2) * 5;
      setBolt(b, V(-3, 5.1, -3), V(-3 + Math.cos(a) * r, Math.max(.2, 5.1 + (hh(sd + 3) - .65) * 6), -3 + Math.sin(a) * r * .7), sd, .9); } }); S.boltL.intensity = on ? 18 * hh(Math.floor(t * 12)) : 0; };
  const lights = (h, s) => { S.lt.hemi.intensity = h; S.lt.d.intensity = s; };
  if (v === 'bolts') { lights(.3, .4); boltsOn(true); S.chair.visible = true; S.book.visible = false;
    P(S, A.tesla, { x: 3.4, z: 2.4, ry: -1.0, t, armR: 'rest', armL: 'rest', look: V(-3, 4.5, -3), lookK: .7, face: { emo: 'happy' } }); camM(S, [[6.4, 1.7, 8.4], [-1.5, 3.1, -2], 42], [[5.6, 1.5, 7.4], [-1.5, 3.4, -2], 44], k, t); }
  else { const ph = k < .34 ? 0 : (k < .67 ? 1 : 2); setCam(LV(S, 5.2, 2.3, 9.4), LV(S, -.4, 2.6, -1), 44);
    const shotA = () => { lights(.12, .1); boltsOn(true); A.tesla.visible = false; S.book.visible = false; R3.render(scene, camera); };
    const shotB = () => { lights(1.0, 1.3); boltsOn(false); P(S, A.tesla, { x: 4, z: 1.55, ry: -.5, t, legs: 'sit', seatY: .5, armR: [-.85, .1, .3, -1.25], armL: [-.85, .1, .3, -1.25], look: V(3.8, .9, 1.9), face: { emo: 'think' } });
      const hd = loc(S, handW(A.tesla)).lerp(loc(S, handW(A.tesla, 'L')), .5); S.book.position.copy(hd).add(V(0, .03, 0)); S.book.rotation.set(-.5, -.5, 0); S.book.visible = true; R3.render(scene, camera); };
    if (ph === 0) { shotA(); x.drawImage(GL, 0, 0); } else if (ph === 1) { shotB(); x.drawImage(GL, 0, 0); }
    else { shotA(); bx.drawImage(GL, 0, 0); shotB(); x.filter = 'sepia(.7) contrast(1.05)'; x.drawImage(GL, 0, 0); x.globalCompositeOperation = 'screen'; x.drawImage(BUF, 0, 0); x.globalCompositeOperation = 'source-over'; x.filter = 'none'; }
    const lab = ['КАДР 1: МОЛНИИ В ТЕМНОТЕ', 'КАДР 2: ТЕСЛА ПРИ СВЕТЕ', 'ВМЕСТЕ — ФОТОМОНТАЖ'][ph]; const lk = seg(k, [0, .34, .67][ph], [0, .34, .67][ph] + .05);
    x.save(); x.globalAlpha = lk; x.font = '900 64px Rubik'; const w = x.measureText(lab).width + 80; x.fillStyle = ph === 2 ? YEL : '#fff'; rrect(x, W / 2 - w / 2, H - 170, w, 100, 30); x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
    x.fillStyle = INK; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(lab, W / 2, H - 117); x.restore(); return 'done'; } };
F.pool = (k, lt, d, v, t) => { const S = SETS.pool; S.g.visible = true; S.wt.offset.set(t * .03, t * .02); const a = lt * .55, bp = V(Math.cos(a) * 2.7, .55, Math.sin(a) * 1.25);
  S.boat.position.copy(bp); S.boat.rotation.y = Math.atan2(-(Math.cos(a) * 1.25), -Math.sin(a) * 2.7); S.lampB.material.opacity = Math.floor(t * 2) % 2 ? .9 : .2;
  P(S, A.tesla, { x: 4.9, z: -.5, ry: -1.35, t, armR: 'hold', armL: 'hold', look: bp.clone().add(V(0, .3, 0)), face: { emo: 'happy' } });
  const hd = loc(S, handW(A.tesla)).lerp(loc(S, handW(A.tesla, 'L')), .5); S.box.position.copy(hd).add(V(0, .05, 0)); S.box.rotation.y = -1.35; S.lever.rotation.z = Math.sin(t * 3) * .5;
  S.waves.forEach((w, i) => { const ph = (lt * .8 + i / 6) % 1; w.position.copy(hd).add(V(0, .4 + ph * .2, 0)); w.scale.setScalar(.5 + ph * 6); w.rotation.set(0, -1.35 + Math.PI / 2, 0); w.material.opacity = (1 - ph) * .8; });
  const mk = E.back(seg(k, .66, .74)) * (1 - seg(k, .9, .95)); S.monkey.visible = mk > .01; S.monkey.position.copy(bp).add(V(0, -.1 + mk * .25, 0)); S.monkey.rotation.y = S.boat.rotation.y + Math.PI / 2;
  if (k < .6) camM(S, [[.6, 3.3, 8.6], [1.2, .6, 0], 42], [[1.3, 2.7, 7.3], [1.3, .65, 0], 40], k / .6, t); else setCam(bp.clone().add(V(1.4, .9, 2.3)).add(S.g.position).add(drift(t, .03)), bp.clone().add(V(0, .35, 0)).add(S.g.position), 34);
  R3.render(scene, camera); x.drawImage(GL, 0, 0);
  if (k > .66 && k < .95) bubbleTxt('Там обезьянка?!', W * .3, H * .32, lt, d * .67); return 'done'; };
F.ward = (k, lt, d, v, t) => { const S = SETS.ward; S.g.visible = true;
  const lvl = v === 'build' ? k * 9.5 : (1 - E.io(seg(k, .2, .85))) * 8.5; S.parts.forEach(p => { const on = p.lv < lvl; p.g.visible = on; if (on && v === 'build') p.g.scale.setScalar(E.back(cl((lvl - p.lv) * 1.5))); else p.g.scale.setScalar(1);
    if (v === 'fall' && on) p.g.position.y = 0; });
  S.rays.forEach((r, i) => { const ph = (lt * .5 + i / 4) % 1, on = v === 'build' && k > .78; r.scale.setScalar(.5 + ph * 4); r.material.opacity = on ? (1 - ph) * .7 : 0; });
  S.coins.forEach((c, i) => { const ph = (lt * .9 + i / 6) % 1, on = v === 'build' || k < .2; c.visible = on; c.position.set(5 + (hh(i) - .5) * .6, 1.6 + ph * 1.5, 6 + (hh(i + 2) - .5) * .5); c.rotation.x = ph * 9; });
  S.bag.scale.setScalar(v === 'fall' ? mix(1, .45, seg(k, .1, .4)) : 1);
  P(S, A.tesla, { x: 3, z: 8, ry: -.45, t, armR: v === 'build' ? 'open2' : 'rest', armL: 'rest', look: v === 'build' ? V(0, 16, -5) : V(1, 1, 3), face: { emo: v === 'build' ? 'happy' : 'sad' } });
  if (v === 'build') camM(S, [[9.5, 3.2, 22.5], [0, 9, -5], 44], [[6.2, 2.2, 18.5], [0, 11, -5], 48], k, t); else camM(S, [[9.5, 2.8, 20.5], [1, 6.5, 0], 44], [[8, 2.4, 18], [1.5, 5, 1], 42], k, t); };
F.c31 = (k, lt, d, v, t) => { const S = SETS.c31; S.g.visible = true;
  if (v === 'off') { S.hs.forEach(h => { const a = .26 + (h.userData.x + 22) / 46 * .18; h.userData.lit(k < a || k > .9 ? 1 : 0); }); camM(S, [[0, 14, 25], [0, 4, -12], 44], [[2, 12, 21], [0, 4, -12], 42], k, t); }
  else { const sn = S.snowBase, pos = S.snow.geometry.attributes.position; for (let i = 0; i < sn.length; i++) pos.setXYZ(i, sn[i][0] + Math.sin(t * .5 + i) * .3, ((sn[i][1] - t * .5) % 8 + 8) % 8, sn[i][2]); pos.needsUpdate = true;
    S.pig.forEach((p, i) => { p.children[1].rotation.x = Math.max(0, Math.sin(t * 2.5 + i * 2)) * .8; p.position.y = 1.55 + Math.abs(Math.sin(t * 1.3 + i)) * .01; });
    S.seeds.forEach((s, i) => { const ph = (lt * .5 + i / 8) % 1; s.position.set(-.8 + hh(i) * 1.6, 2.8 - ph * 1.25, .55 + hh(i + 3) * .3); s.visible = ph < .97; });
    camM(S, [[0, 2.5, 34.2], [0, 2.0, 30], 34], [[.3, 2.2, 33.0], [0, 1.85, 30], 32], k, t); } };
F.fin = (k, lt, d, v, t) => { const S = SETS.fin; S.g.visible = true; const tg = []; S.batBar.scale.x = .2 + .8 * ((lt * .25) % 1); S.batBar.position.x = -.25 + .25 * S.batBar.scale.x;
  S.waveIn.forEach((b, i) => { b.position.set(-7.2 + i * .1, 1.4 + Math.sin(i * .55 - t * 7) * .22, -.6); b.visible = v === 'charger'; });
  const a = V(-2.15, 1.25, -.6), bb = V(1.2, .6, 0); S.waveOut.forEach((b, i) => { const ph = (i / 40 + t * .35) % 1; b.position.copy(a).lerp(bb, ph); b.visible = v === 'charger'; });
  S.carBat.material.opacity = v === 'solar' ? .55 + Math.sin(t * 4) * .2 : 0; S.carMot.material.opacity = v === 'solar' ? .6 + Math.sin(t * 9) * .3 : 0;
  S.hvP.forEach((p, i) => { const ph = (lt * .2 + i / 8) % 1, f = ph * 9, j = Math.floor(f); p.position.set(-18 + f * 4, 5.65, -f * .8); p.material.opacity = v === 'hv' ? .9 : 0; });
  if (v === 'phone') { camM(S, [[4.0, 1.7, 3.8], [1.5, 1.1, .2], 34], [[3.5, 1.55, 3.3], [1.5, 1.05, .2], 32], k, t); tg.push(['ВНУТРИ — ПОСТОЯННЫЙ ТОК', LV(S, 1.55, 1.6, .25), .5, '#6ac8ff', 220, -190]); }
  if (v === 'charger') { camM(S, [[-3.0, 2.2, 6.4], [-2.6, 1.2, -.4], 42], [[-2.6, 2.0, 5.8], [-2.3, 1.1, -.3], 40], k, t);
    tg.push(['ПЕРЕМЕННЫЙ ИЗ РОЗЕТКИ', LV(S, -4.8, 1.65, -.6), .4, '#ffb347', -60, -170], ['ПОСТОЯННЫЙ', LV(S, -.4, .95, -.3), 1.6, '#6ac8ff', 120, -170], ['ЗАРЯДКА', LV(S, -2.6, 1.9, -.6), 1.0, '#fff', 90, -300]); }
  if (v === 'solar') { camM(S, [[-9.5, 2.6, -2.2], [-4.5, 1, -6.5], 42], [[2.4, 2.2, -2.4], [5, .8, -5.5], 42], k, t);
    if (k < .5) tg.push(['СОЛНЦЕ → ПОСТОЯННЫЙ', LV(S, -3.6, 1.6, -6), .5, YEL, 0, -170]); else tg.push(['АККУМУЛЯТОР: ПОСТОЯННЫЙ', LV(S, 5, .5, -5), .1, '#6ac8ff', -330, -230], ['МОТОР: ПЕРЕМЕННЫЙ', LV(S, 5.9, .5, -5.6), .6, '#ffb347', 300, -60]); }
  if (v === 'hv') camM(S, [[-6, 6.0, 21], [-1, 5.6, 12], 46], [[3, 6.8, 21.5], [1, 5.8, 11], 46], k, t);
  R3.render(scene, camera); x.drawImage(GL, 0, 0); tg.forEach(a => tag(a[0], a[1], lt, a[2], a[3], a[4], a[5])); return 'done'; };
// ---------- рендер плана ----------
let SEGCUR = null;
function renderSeg(sg, t, o = {}) {
  hideAll(); SEGCUR = sg; const lt = t - sg.t0, d = sg.t1 - sg.t0, k = cl(lt / d);
  if (sg.set === 'lab') { drawLab(sg, t, o); return; }
  const r = F[sg.set](k, Math.max(0, lt), d, sg.spec.v, t, sg.L); if (r !== 'done') { R3.render(scene, camera); x.drawImage(GL, 0, 0); if (Array.isArray(r)) r.forEach(q => tag(q[0], q[1], Math.max(0, lt), q[2], q[3] || YEL, q[4] || 0, q[5] || -150)); }
  if (sg.set !== 'exp' && sg.set !== 'fin') filmLook(t, 1);
}
const BUF2 = document.createElement('canvas'); BUF2.width = W; BUF2.height = H; const b2 = BUF2.getContext('2d');
function blurDraw(src, off, n = 6, spread = 90) { for (let i = 0; i < n; i++) { x.globalAlpha = 1 / (i + 1) * .9 + .1; x.drawImage(src, off + (i - n / 2) * spread / n, 0); } x.globalAlpha = 1; }
function transition(A, B, t, k) {
  if (B.tr === 'screen') { renderSeg(A, t, { zoomScreen: cl(k / .6) }); bx.drawImage(out, 0, 0); renderSeg(B, t); x.globalAlpha = 1 - E.io(seg(k, .45, .9)); x.drawImage(BUF, 0, 0); x.globalAlpha = 1;
    x.fillStyle = `rgba(255,255,255,${Math.sin(Math.PI * seg(k, .35, .85)) * .55})`; x.fillRect(0, 0, W, H); return; }
  renderSeg(A, t); bx.drawImage(out, 0, 0); renderSeg(B, t);
  if (B.tr === 'dissolve') { x.globalAlpha = 1 - E.io(k); x.drawImage(BUF, 0, 0); x.globalAlpha = 1; }
  if (B.tr === 'flash') { x.globalAlpha = 1 - E.io(seg(k, .3, .7)); x.drawImage(BUF, 0, 0); x.globalAlpha = 1; x.fillStyle = `rgba(255,248,225,${Math.sin(Math.PI * k) * .85})`; x.fillRect(0, 0, W, H); }
  if (B.tr === 'wipe') { const e = mix(-H * .4, W + H * .4, E.io(k)); x.save(); wipePath(x, e, true); x.clip(); x.drawImage(BUF, 0, 0); x.restore(); wipeBand(x, e); }
  if (B.tr === 'iris') { const r = (k < .5 ? 1 - E.in(k * 2) : E.out(k * 2 - 1)) * 1150; if (k < .5) x.drawImage(BUF, 0, 0); x.save(); x.fillStyle = INK; x.beginPath(); x.rect(0, 0, W, H); x.arc(W / 2, H / 2, Math.max(1, r), 0, TAU, true); x.fill('evenodd'); x.restore(); }
  if (B.tr === 'whip') { b2.drawImage(out, 0, 0); const e = E.io(k); x.fillStyle = '#000'; x.fillRect(0, 0, W, H); blurDraw(BUF, -e * W); blurDraw(BUF2, W - e * W); }
}
function overlaysFor(sg, t) {
  const lt = t - sg.t0, d = sg.t1 - sg.t0, sp = sg.spec || {};
  if (sp.y && sg.yrun) yearBadge(sp.y, t - sg.yrun.t0, sg.yrun.t1 - sg.yrun.t0);
  if (sp.pol) polaroid(sp.pol[0], sp.pol[1], lt, d, sp.pol[2], sp.pol[3], sp.pol[4]);
  const ov = sp.ov;
  if (ov === 'plants') bigText('6000+', 'растений', lt, d, d * .5);
  if (ov === 'hours') counter(15, 1200, 'часов горения', lt, d, .3, .8);
  if (ov === 'quote1') quote('Гений — это один процент вдохновения\nи девяносто девять процентов пота', 'Томас Эдисон', lt, d);
  if (ov === 'quote2') quote('Немного теории и расчётов сэкономили бы ему\nдевяносто процентов работы', 'Никола Тесла об Эдисоне', lt, d);
  if (ov === 'system') checklist(['Электростанция', 'Провода', 'Выключатели', 'Предохранители', 'Счётчик'], lt, d);
  if (ov === 'field') bigText('ВРАЩАЮЩЕЕСЯ', 'магнитное поле', lt, d, d * .25, [W / 2, H * .8], YEL, 110);
  if (ov === 'cents') bigText('4 ¢', 'в кармане', lt, d, d * .55);
  if (ov === 'dollars') bigText('$50 000?', 'обещание', lt, d * .62, d * .18);
  if (ov === 'news') news(lt, d);
  if (ov === 'myth') stamp('МИФ', lt, .5);
  if (ov === 'lamps') bigText('≈ 100 000', 'ламп', lt, d, d * .45);
  if (ov === 'km30') bigText('> 30 км', 'до Буффало', lt, d, d * .35);
  if (ov === 'warn') banner('НЕ ПОВТОРЯЙТЕ ЭТО ДОМА!', lt, d + .5);
  if (ov === 'hz') bigText('50 раз', 'в секунду', lt, d, d * .55, [W * .3, H * .8]);
  if (ov === 'v110') bigText('110 В', 'хватает меньше чем на 1 км', lt, d, d * .3);
  if (ov === 'hvdc') bigText('> 3000 км', '1 100 000 вольт', lt, d, d * .55);
  if (sp.cam === 'board') { const s = SCORE.find(e => e[0] > sg.t0 && e[0] < sg.t1); if (s) scorePop(s[3], t - s[0], 0, s[4]); }
}
function checklist(items, lt, d) { const k0 = eo(seg(lt, .1, .5)), ko = seg(lt, d - .4, d); if (k0 <= 0 || ko >= 1) return; const pw = 620, ph = 110 + items.length * 92, px = W - pw - 70 + (1 - k0) * 700, py = 170;
  x.save(); x.globalAlpha = 1 - ko; shade(x, 30, 12, .45); x.fillStyle = 'rgba(244,241,234,.97)'; rrect(x, px, py, pw, ph, 36); x.fill(); noShade(x); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();
  txt(x, 'СИСТЕМА ЭДИСОНА', px + pw / 2, py + 58, 50, INK, { w: 900 });
  items.forEach((s, i) => { const ki = eb(seg(lt, d * (.12 + i * .15), d * (.12 + i * .15) + .35)); if (ki <= 0) return; const yy = py + 140 + i * 92;
    x.save(); x.translate(px + 70, yy); x.scale(ki, ki); x.fillStyle = TEAL; x.beginPath(); x.arc(0, 0, 30, 0, TAU); x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke();
    x.strokeStyle = '#fff'; x.lineWidth = 8; x.beginPath(); x.moveTo(-13, 0); x.lineTo(-3, 11); x.lineTo(15, -11); x.stroke(); x.restore();
    x.globalAlpha = (1 - ko) * cl(ki); x.font = '800 50px Rubik'; x.fillStyle = INK; x.textBaseline = 'middle'; x.fillText(s, px + 125, yy + 3); x.globalAlpha = 1 - ko; }); x.restore(); }
let LAST_T = -9;
function frameInner(t) {
  const sg = segAt(t);
  if (sg.card) { const c = sg.card, lt = t - c.t0, d = c.t1 - c.t0, kin = E.io(seg(lt, 0, .45)), kout = E.io(seg(lt, d - .45, d)), pv = SEG[sg.i - 1], nx = SEG[sg.i + 1];
    const under = kin < 1 && pv && !pv.card ? pv : (kout > 0 && nx && !nx.card ? nx : null);
    if (under) { renderSeg(under, t); bx.drawImage(out, 0, 0); }
    drawCard(c, t);
    if (under && kin < 1) { const e = mix(-H * .4, W + H * .4, kin); x.save(); wipePath(x, e, true); x.clip(); x.drawImage(BUF, 0, 0); x.restore(); wipeBand(x, e); }
    else if (under && kout > 0) { const e = mix(-H * .4, W + H * .4, kout); x.save(); wipePath(x, e, false); x.clip(); x.drawImage(BUF, 0, 0); x.restore(); wipeBand(x, e); }
    return; }
  const pv = SEG[sg.i - 1], nx = SEG[sg.i + 1];
  if (pv && sg.tr !== 'cut' && t < sg.t0 + TRH) transition(pv, sg, t, (t - (sg.t0 - TRH)) / (2 * TRH));
  else if (nx && nx.tr !== 'cut' && t > sg.t1 - TRH) transition(sg, nx, t, (t - (sg.t1 - TRH)) / (2 * TRH));
  else renderSeg(sg, t);
  overlaysFor(sg, t);
}
window.renderFrame = t => { if (Math.abs(t - LAST_T) > .2) frameInner(t); frameInner(t); LAST_T = t; };
window.READY = false;
Promise.all([LOAD, document.fonts.load('900 60px Rubik', 'АБВ'), document.fonts.load('800 60px Rubik', 'АБВ'), document.fonts.load('700 50px Rubik', 'АБВ–1234'), document.fonts.load('400 50px Rubik', 'АБВ'), document.fonts.load('700 50px Caveat', 'АБВ')]).then(() => { window.READY = true; });
