import { useEffect, useMemo, useRef, useState } from "react";
import { clock, day, f } from "./lib.jsx";

const H = 220, PAD = { l: 58, r: 14, t: 12, b: 24 };

function ticks(lo, hi, n = 4) {
  const raw = (hi - lo) / n, mag = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map((k) => k * mag).find((s) => s >= raw);
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(v);
  return { out, dp: Math.max(0, -Math.floor(Math.log10(step)) + (String(step / mag).includes(".") ? 1 : 0)) };
}

/** Лінійний графік: одна вісь, перехрестя з підказкою, легенда і таблиця як запасний шлях. */
export default function Chart({ series, unit = "", gap = 5400, label }) {
  const box = useRef(), [w, setW] = useState(600), [hover, setHover] = useState(null), [table, setTable] = useState(false);
  useEffect(() => { const o = new ResizeObserver(([e]) => setW(Math.max(260, e.contentRect.width))); o.observe(box.current); return () => o.disconnect(); }, []);
  const live = series.filter((s) => s.pts.length);
  const m = useMemo(() => {
    const all = live.flatMap((s) => s.pts);
    if (!all.length) return null;
    let [x0, x1, y0, y1] = [Infinity, -Infinity, Infinity, -Infinity];
    for (const [x, y] of all) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const pad = (y1 - y0 || Math.abs(y1) * 0.01 || 1) * 0.08;
    y0 -= pad; y1 += pad; if (x1 === x0) x0 -= 3600;
    return { X: (x) => PAD.l + ((x - x0) / (x1 - x0)) * (w - PAD.l - PAD.r), Y: (y) => PAD.t + (1 - (y - y0) / (y1 - y0)) * (H - PAD.t - PAD.b), x0, x1, t: ticks(y0, y1), xs: [...new Set(all.map((p) => p[0]))].sort((a, b) => a - b) };
  }, [series, w]);
  const at = (s, x) => { let b = null; for (const p of s.pts) if (!b || Math.abs(p[0] - x) < Math.abs(b[0] - x)) b = p; return b && Math.abs(b[0] - x) <= gap ? b : null; };
  const move = (px) => { const x = m.x0 + ((px - PAD.l) / (w - PAD.l - PAD.r)) * (m.x1 - m.x0); setHover(m.xs.reduce((a, b) => (Math.abs(b - x) < Math.abs(a - x) ? b : a))); };
  const key = (e) => {
    const i = m.xs.indexOf(hover ?? m.xs.at(-1)), d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (d) { e.preventDefault(); setHover(m.xs[Math.min(m.xs.length - 1, Math.max(0, i + d))]); }
  };
  const span = m && m.x1 - m.x0 > 86400;
  return <figure className="chart" ref={box}>
    {!m ? <p className="muted">Даних для графіка ще немає.</p> : <>
      <div className="legend">{live.length > 1 && live.map((s) => <span key={s.name}><i style={{ background: s.color }} />{s.name}</span>)}<button type="button" className="link" onClick={() => setTable(!table)}>{table ? "Графік" : "Таблиця"}</button></div>
      {table ? <div className="scroll tall"><table><thead><tr><th>Час</th>{live.map((s) => <th key={s.name} className="n">{s.name}</th>)}</tr></thead>
        <tbody>{[...m.xs].reverse().slice(0, 200).map((x) => <tr key={x}><td>{day(x)}</td>{live.map((s) => { const p = at(s, x); return <td key={s.name} className="n">{p ? f(p[1]) : "—"}</td>; })}</tr>)}</tbody></table></div>
        : <div className="plot" tabIndex={0} role="img" aria-label={label} onPointerMove={(e) => move(e.clientX - e.currentTarget.getBoundingClientRect().left)} onPointerLeave={() => setHover(null)} onKeyDown={key} onBlur={() => setHover(null)}>
          <svg width={w} height={H}>
            {m.t.out.map((v) => <g key={v}><line className="grid" x1={PAD.l} x2={w - PAD.r} y1={m.Y(v)} y2={m.Y(v)} /><text x={PAD.l - 8} y={m.Y(v) + 4} textAnchor="end">{v.toLocaleString("uk-UA", { minimumFractionDigits: m.t.dp, maximumFractionDigits: m.t.dp })}</text></g>)}
            {[0, 0.5, 1].map((k) => { const x = m.x0 + (m.x1 - m.x0) * k; return <text key={k} x={m.X(x)} y={H - 6} textAnchor={k ? (k === 1 ? "end" : "middle") : "start"}>{span ? day(x) : clock(x)}</text>; })}
            {live.map((s) => <path key={s.name} d={s.pts.map((p, i) => (i && p[0] - s.pts[i - 1][0] <= gap ? "L" : "M") + m.X(p[0]).toFixed(1) + " " + m.Y(p[1]).toFixed(1)).join("")} fill="none" stroke={s.color} strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />)}
            {hover !== null && <line className="cross" x1={m.X(hover)} x2={m.X(hover)} y1={PAD.t} y2={H - PAD.b} />}
            {live.map((s) => { const p = hover === null ? s.pts.at(-1) : at(s, hover); return p && <circle key={s.name} className="ring" cx={m.X(p[0])} cy={m.Y(p[1])} r="4" fill={s.color} />; })}
          </svg>
          {hover !== null && <div className="tip" style={m.X(hover) > w / 2 ? { right: w - m.X(hover) + 12 } : { left: m.X(hover) + 12 }}><small>{day(hover)}</small>{live.map((s) => { const p = at(s, hover); return p && <div key={s.name}><i style={{ background: s.color }} /><b>{f(p[1], unit)}</b> {s.name}</div>; })}</div>}
        </div>}
    </>}
  </figure>;
}
