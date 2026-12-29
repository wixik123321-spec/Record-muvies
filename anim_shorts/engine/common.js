// Общие утилиты анимаций «Что Если Лаб»: easing, seeded random, тайминги слов, субтитры по словам.
const W = 1080, H = 1920, TAU = Math.PI * 2;
const E = {
  lin: t => t,
  io: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
  out: t => 1 - Math.pow(1 - t, 3),
  in: t => t * t * t,
  back: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  elastic: t => t <= 0 ? 0 : t >= 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * TAU / 3) + 1,
};
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const seg = (t, a, b) => cl((t - a) / (b - a));
const mix = (a, b, k) => a + (b - a) * k;
function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }

let WORDS = [], DUR = 5, CHUNKS = [];
window.setWords = (w, d) => { WORDS = w || []; DUR = d || 5; CHUNKS = makeChunks(3); if (window.onWords) window.onWords(); };
// время слова по регулярке (по нижнему регистру), key: 's' начало, 'e' конец
function wt(re, def, key = 's') { const x = WORDS.find(w => re.test(w.w.toLowerCase())); return x ? x[key] : def; }

function makeChunks(maxN) {
  const out = []; let cur = [];
  WORDS.forEach((w, i) => {
    const prev = WORDS[i - 1];
    const hard = cur.length && (/[.,!?…:;]$/.test(prev.w) || w.s - prev.e > .35);
    const soft = cur.length >= maxN && !(prev.hl && w.hl);
    if (hard || soft) {
      const last = cur[cur.length - 1], carry = !hard && cur.length > 1 && /^[а-яёa-z]{1,2}$/i.test(last.w) ? cur.pop() : null;
      out.push(cur); cur = carry ? [carry] : [];
    }
    cur.push(w);
  });
  if (cur.length) out.push(cur);
  return out.map((ws, i) => ({ ws, s: ws[0].s, e: ws[ws.length - 1].e }))
    .map((c, i, a) => ({ ...c, end: a[i + 1] ? a[i + 1].s : c.e + .8 }));
}

// Субтитры: o = {font, size, y, maxW, upper, fill, hl, stroke, sw, shadow, enter(ctx,k), before(ctx,word,x,y,w,h,t)}
function drawCaption(ctx, t, o) {
  const c = CHUNKS.find(c => t >= c.s - .05 && t < c.end);
  if (!c) return;
  ctx.save();
  ctx.font = `${o.weight || 900} ${o.size}px ${o.font}`;
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  const words = c.ws.map(w => ({ ...w, txt: o.upper ? w.w.toUpperCase() : w.w }));
  const sp = ctx.measureText(' ').width;
  words.forEach(w => w.wd = ctx.measureText(w.txt).width);
  const lines = [[]]; let lw = 0;
  for (const w of words) {
    if (lines[lines.length - 1].length && lw + sp + w.wd > o.maxW) { lines.push([]); lw = 0; }
    lines[lines.length - 1].push(w); lw += (lw ? sp : 0) + w.wd;
  }
  const lh = o.size * (o.lh || 1.12), y0 = o.y - (lines.length - 1) * lh / 2;
  const k = cl((t - c.s + .05) / .2);
  ctx.translate(W / 2, o.y);
  if (o.enter) o.enter(ctx, k, t - c.s); else { const s = .7 + .3 * E.back(k); ctx.scale(s, s); }
  ctx.translate(-W / 2, -o.y);
  lines.forEach((ln, li) => {
    const tw = ln.reduce((a, w) => a + w.wd, 0) + sp * (ln.length - 1);
    let xx = W / 2 - tw / 2; const yy = y0 + li * lh;
    for (const w of ln) {
      const on = t >= w.s - .03;
      if (o.before) o.before(ctx, w, xx, yy, w.wd, o.size, t);
      ctx.lineJoin = 'round';
      if (o.shadow) { ctx.fillStyle = o.shadow; ctx.fillText(w.txt, xx + 5, yy + 8); }
      if (o.sw) { ctx.lineWidth = o.sw; ctx.strokeStyle = o.stroke; ctx.strokeText(w.txt, xx, yy); }
      ctx.globalAlpha = on ? 1 : (o.dim ?? .55);
      ctx.fillStyle = w.hl ? o.hl : o.fill; ctx.fillText(w.txt, xx, yy);
      ctx.globalAlpha = 1;
      xx += w.wd + sp;
    }
  });
  ctx.restore();
}

function fmtKm(v) { return String(Math.round(v / 100) * 100).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' км'; }
