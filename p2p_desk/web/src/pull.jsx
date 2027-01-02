import { useEffect, useRef, useState } from "react";
import { H, scene, W } from "./intro.jsx";

const NEED = 64, MAX = 96;                                               // скільки пікселів смуги треба, щоб оновити, і більше якої вона не росте
const SKIP = "dialog, .talk, .pop, .sheet, .phone, .assistant";          // тут палець робить щось інше

/** Потягнути сторінку донизу → оновити. Програма, відкрита з іконки, сама цього не вміє: це робить лише Safari. */
export function Pull({ run }) {
  const box = useRef(), coin = useRef(), live = useRef(), [text, setText] = useState("");
  live.current = run;
  useEffect(() => {
    const draw = scene(coin.current), still = matchMedia("(prefers-reduced-motion: reduce)").matches, css = document.documentElement.style;
    let from = null, d = 0, on = false, busy = false, id;
    const show = (v, slide) => { d = v; box.current.classList.toggle("slide", !!slide); box.current.style.setProperty("--d", v + "px"); if (!busy) draw(still ? 0 : (v / NEED) * 2 * Math.PI, 0); };
    const start = (e) => {
      from = null;
      if (busy || e.touches.length > 1 || scrollY > 0 || e.target.closest(SKIP) || document.querySelector("dialog[open]") || /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName)) return;
      from = [e.touches[0].clientX, e.touches[0].clientY];
    };
    const move = (e) => {
      if (!from) return;
      const x = e.touches[0].clientX - from[0], y = e.touches[0].clientY - from[1];
      if (e.touches.length > 1) return stop();
      if (!on) {
        if (Math.hypot(x, y) < 6) return;                                // ще може бути звичайний дотик
        if (y <= Math.abs(x) || scrollY > 0) { from = null; return; }
        on = true;
      }
      if (e.cancelable) e.preventDefault();
      show(y > 0 ? MAX * (1 - Math.exp(-y / 110)) : 0);
      setText(d >= NEED ? "Відпусти, щоб оновити" : "Тягни ще");
    };
    const stop = () => { from = null; if (on) { on = false; show(0, true); setText(""); } };
    const end = async () => {
      if (!on || d < NEED) return stop();
      from = null; on = false; busy = true; setText("Оновлюю…"); show(NEED, true);
      const t0 = performance.now(), spin = (t) => { draw((t - t0) / 1000 * 7.25, 0); id = requestAnimationFrame(spin); };
      if (!still) id = requestAnimationFrame(spin);
      await Promise.all([live.current(setText), new Promise((ok) => setTimeout(ok, 600))]).catch(console.error);
      cancelAnimationFrame(id); busy = false;
      if (box.current) { show(0, true); setText(""); }
    };
    css.overscrollBehaviorY = "none";                                    // інакше айфон ще й сам відтягує сторінку
    const all = [["touchstart", start, true], ["touchmove", move, false], ["touchend", end, true], ["touchcancel", stop, true]];
    all.forEach(([n, fn, passive]) => document.addEventListener(n, fn, { passive }));
    return () => { all.forEach(([n, fn]) => document.removeEventListener(n, fn)); cancelAnimationFrame(id); css.overscrollBehaviorY = ""; };
  }, []);
  return <div className="pull" ref={box}><canvas ref={coin} width={W} height={H} aria-hidden="true" /><span role="status">{text}</span></div>;
}
