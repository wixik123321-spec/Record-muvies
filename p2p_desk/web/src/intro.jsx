import { useEffect, useRef, useState } from "react";

/** Піксельна заставка: монета обертається, поки програма запускається, і зупиняється на боці з назвою. */
export const W = 80, H = 84;
const R = 30, CX = 40, CY = 36, SPIN = 7.25, MIN = 1.0, HOLD = 0.4;       // секунди; найкоротший показ: 1 с обертів + 0,6 с зупинка + 0,4 с назва
const BTC = ["..##.##...", "..##.##...", "########..", "#########.", ".###..####", ".###...###", ".###..###.", ".#######..", ".########.", ".###..####", ".###...###", ".###..####", "#########.", "########..", "..##.##...", "..##.##..."];
const FONT = {
  P: ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."], 2: ["####.", "....#", "....#", ".###.", "#....", "#....", "#####"],
  D: ["###.", "#..#", "#..#", "#..#", "#..#", "#..#", "###."], E: ["####", "#...", "#...", "###.", "#...", "#...", "####"], S: ["####", "#...", "#...", "####", "...#", "...#", "####"], K: ["#..#", "#..#", "#.#.", "##..", "#.#.", "#..#", "#..#"],
};
const word = (s) => FONT.P.map((_, y) => [...s].map((c) => FONT[c][y]).join("."));
const sheet = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.imageSmoothingEnabled = false; return g; };
const stamp = (g, rows, y, color, d = 0) => { g.fillStyle = color; rows.forEach((r, j) => [...r].forEach((v, i) => v === "#" && g.fillRect(R - rows[0].length + i * 2 + d, y + j * 2 + d, 2, 2))); };

function face(name) {
  const g = sheet(R * 2, R * 2);
  for (let y = 0; y < R * 2; y++) for (let x = 0; x < R * 2; x++) {
    const dx = x + 0.5 - R, dy = y + 0.5 - R, r = Math.hypot(dx, dy), lit = dx + dy < 0;
    if (r > R) continue;
    g.fillStyle = r > 29 ? "#5a3104" : r > 26 ? (lit ? "#ffe07a" : "#d4810f") : r > 25 ? "#8a4d08" : name ? (lit && r > 23.5 ? "#101112" : "#1d2022") : r > 23.5 ? (lit ? "#d4780c" : "#ffb437") : "#f7931a";
    g.fillRect(x, y, 1, 1);
  }
  if (name) { stamp(g, word("P2P"), 13, "#ffc94a"); stamp(g, word("DESK"), 30, "#fff4d2"); }
  else { stamp(g, BTC, 14, "#a85a06", 1); stamp(g, BTC, 14, "#fff4d2"); }
  return g.canvas;
}

export function scene(canvas) {
  const g = canvas.getContext("2d"), coin = sheet(W, H), sides = [face(false), face(true)];
  const sparks = Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * 2 * Math.PI + 0.2; return [Math.cos(a), Math.sin(a), 14 + (i % 3) * 5, i % 2 ? "#ffe07a" : "#f7931a"]; });
  /** a — кут монети, hold — скільки секунд вона вже стоїть назвою до глядача. */
  return (a, hold) => {
    const cos = Math.cos(a), w = Math.max(1, Math.round(R * Math.abs(cos))), edge = Math.round(6 * Math.abs(Math.sin(a))), lean = Math.sin(a) * cos > 0 ? 1 : -1, bob = hold ? Math.round(-3 * Math.abs(Math.sin(Math.min(hold / 0.25, 1) * Math.PI))) : 0;
    coin.clearRect(0, 0, W, H);
    for (let k = edge; k >= 0; k--) {                                   // ребро: силует монети, зсунутий убік
      coin.drawImage(sides[+(cos < 0)], CX - w + lean * (k - (edge >> 1)), CY - R + bob, w * 2, R * 2);
      if (k) { coin.globalCompositeOperation = "source-atop"; coin.fillStyle = k % 2 ? "#a85f0b" : "#c9770f"; coin.fillRect(0, 0, W, H); coin.globalCompositeOperation = "source-over"; }
    }
    if (hold) {                                                          // відблиск пробігає назвою
      coin.globalCompositeOperation = "source-atop"; coin.fillStyle = "#ffffff66";
      const x = Math.round(-20 + (hold / HOLD) * 130);
      for (let y = 0; y < H; y++) coin.fillRect(x - (y >> 1), y, 7, 1);
      coin.globalCompositeOperation = "source-over";
    }
    g.clearRect(0, 0, W, H);
    g.fillStyle = "#88888838"; const s = Math.round(w * 0.8) + 3; g.fillRect(CX - s, 77, s * 2, 3); g.fillRect(CX - s + 3, 76, s * 2 - 6, 1); g.fillRect(CX - s + 3, 80, s * 2 - 6, 1);
    g.drawImage(coin.canvas, 0, 0);
    if (hold) for (const [x, y, far, color] of sparks) { const p = Math.min(hold / 0.35, 1), d = R + 1 + far * p, z = p < 0.5 ? 2 : 1; if (p < 1) { g.fillStyle = color; g.fillRect(Math.round(CX + x * d), Math.round(CY + y * d), z, z); } }
  };
}

export function Intro({ step, ready, done }) {
  const ref = useRef(), live = useRef({}), [slow, setSlow] = useState(false);
  live.current = { ready, done };
  useEffect(() => { const t = setTimeout(() => setSlow(true), 4000); return () => clearTimeout(t); }, []);
  useEffect(() => {
    const draw = scene(ref.current), still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let id, t0, from = null;
    const frame = (now) => {
      const t = (now - (t0 ??= now)) / 1000, L = live.current;
      if (still) { draw(Math.PI, 0); if (L.ready) return L.done(); }
      else {
        if (from === null && L.ready && t >= MIN) {                     // пора зупинятись: до найближчого боку з назвою, щонайменше чверть оберту
          const a = t * SPIN, to = Math.PI * (2 * Math.ceil((a / Math.PI + 0.5 - 1) / 2) + 1);
          from = { t, a, way: to - a, d: Math.min((2 * (to - a)) / SPIN, 0.6) };
        }
        const p = from ? Math.min((t - from.t) / from.d, 1) : 0, hold = from ? Math.max(t - from.t - from.d, 0) : 0;
        draw(from ? from.a + from.way * (1 - (1 - p) ** 2) : t * SPIN, p === 1 ? Math.max(hold, 0.001) : 0);
        if (hold >= HOLD) return L.done();
      }
      id = requestAnimationFrame(frame);
    };
    id = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(id);
  }, []);
  return <main className="boot intro" aria-label="P2P Desk" onClick={() => ready && done()}><canvas ref={ref} width={W} height={H} aria-hidden="true" />
    <p role="status">{slow ? step || "Запускаю…" : ""}</p>{slow && <small>Першого разу це довше: програма завантажується на телефон.</small>}</main>;
}
