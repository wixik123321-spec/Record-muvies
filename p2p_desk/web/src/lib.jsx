import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";

export const Ctx = createContext(null);
export const useDesk = () => useContext(Ctx);

/** Телефонна збірка: замість сервера — фоновий потік у цьому ж браузері. */
export const PHONE = import.meta.env.MODE === "phone";
const wait = new Map(), hear = new Set();
let worker, seq = 0;
export function engine() {
  if (!worker) {
    worker = new Worker(new URL(`app/${import.meta.env.VITE_REL}/worker.js`, document.baseURI), { type: "module" });
    worker.onmessage = ({ data: m }) => {
      if (m.event) return hear.forEach((f) => f(m));
      const [ok, no] = wait.get(m.id); wait.delete(m.id);
      m.error ? no(new Error(m.error)) : ok(m);
    };
    worker.onerror = (e) => hear.forEach((f) => f({ event: "fatal", text: "Не вдалося запустити програму. Онови iOS до останньої версії та спробуй ще раз. " + (e.message || "") }));
  }
  return worker;
}
export const call = (cmd, data) => new Promise((ok, no) => { const id = ++seq; wait.set(id, [ok, no]); engine().postMessage({ id, cmd, ...data }); });

/** Чи вийшла нова версія програми. Якщо так, чекаємо, поки вона стане на телефон: далі досить перезавантажити сторінку. */
let fresh = false;
if (PHONE && "serviceWorker" in navigator) {
  const first = !navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener("controllerchange", () => { fresh = !first; });
  navigator.serviceWorker.register("sw.js");
}
export async function newer(found) {
  const reg = !fresh && await navigator.serviceWorker?.getRegistration();
  await reg?.update().catch(() => {});
  const w = reg?.installing || reg?.waiting;
  if (w) { found(); await new Promise((ok) => { w.onstatechange = () => /activated|redundant/.test(w.state) && ok(); w.onstatechange(); setTimeout(ok, 30000); }); }
  return fresh || w?.state === "activated";
}
/** Пара, на яку зараз дивляться: її оголошення й оновлює жест. */
export const view = { pair: null };

/** Віддати файл: на айфоні через «Поділитися», деінде звичайним завантаженням. */
export async function give(name, type, data) {
  const file = new File([data], name, { type });
  if (matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [file] })) {
    try { return await navigator.share({ files: [file] }); } catch (e) { if (e.name === "AbortError") return; }
  }
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(file), download: name });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}

export async function api(path, method = "GET", body) {
  if (PHONE) {
    const { status, text } = await call("api", { method, path: "/api" + path, body: body && JSON.stringify(body) }), d = path.endsWith(".csv") && status === 200 ? text : JSON.parse(text);
    if (status >= 400) throw Object.assign(new Error(d.error), { field: d.field, status });
    return d;
  }
  const r = await fetch("/api" + path, { method, headers: { "x-desk": "1", ...(body ? { "content-type": "application/json" } : {}) }, body: body && JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(d.error || "Помилка " + r.status), { field: d.field, status: r.status });
  return d;
}

/** Стан приходить цілим знімком: сервер каже «changed», ми перечитуємо. Запізніла стара відповідь не затирає новішу. */
export function useLive() {
  const [st, setSt] = useState(null), [online, setOnline] = useState(false), [err, setErr] = useState(null), [step, setStep] = useState("");
  const load = useCallback(() => api("/state").then((s) => (setSt((old) => (old && old.now > s.now ? old : s)), setErr(null)), setErr), []);
  useEffect(() => {
    let ws, t, dead = false, wait = 1000, queued;
    if (PHONE) {
      const on = (m) => {
        if (m.event === "step") setStep(m.text);
        else if (m.event === "fatal") setErr(Object.assign(new Error(m.text), { fatal: true }));
        else { setOnline(true); clearTimeout(queued); queued = setTimeout(load, 60); }
      };
      hear.add(on); engine();
      const net = () => setOnline(navigator.onLine);
      addEventListener("online", net); addEventListener("offline", net);
      return () => { hear.delete(on); removeEventListener("online", net); removeEventListener("offline", net); };
    }
    const open = () => {
      ws = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws");
      ws.onopen = () => { setOnline(true); wait = 1000; load(); };
      ws.onmessage = () => { clearTimeout(queued); queued = setTimeout(load, 80); };
      ws.onclose = () => { setOnline(false); if (!dead) t = setTimeout(open, wait = Math.min(wait * 2, 15000)); };
    };
    load(); open();
    return () => { dead = true; clearTimeout(t); ws.close(); };
  }, [load]);
  return { st, online, err, load, step };
}

export const num = (x) => (x === null || x === undefined || x === "" ? null : Number(x));
export function f(x, unit = "", dp) {
  const v = num(x);
  if (v === null || Number.isNaN(v)) return "—";
  const a = Math.abs(v);
  const d = dp ?? (a >= 100 || a === 0 ? 2 : a >= 0.01 ? 4 : 8);
  const s = a.toLocaleString("uk-UA", { minimumFractionDigits: Math.min(2, d), maximumFractionDigits: d });
  return (v < 0 && Number(a.toFixed(d)) ? "−" : "") + s + (unit ? "\u00a0" + unit : "");
}
export const money = (x, unit) => f(x, unit, 2);
export const round = (x, unit) => f(x, unit, Math.abs(num(x)) >= 1000 ? 0 : 2);
export const signed = (x, unit) => (num(x) > 0 ? "+" : "") + money(x, unit);
export const pct = (x, dp = 2) => (num(x) === null ? "—" : (num(x) > 0 ? "+" : "") + f(x, "", dp).replace(/^−?0,0+$/, (m) => m.replace("−", "")) + "%");
export const tone = (x) => (num(x) > 0 ? "up" : num(x) < 0 ? "down" : "");
export const clock = (ts) => new Date(ts * 1000).toLocaleTimeString("uk-UA", { hour: "2-digit", minute: "2-digit" });
export const day = (ts) => new Date(ts * 1000).toLocaleString("uk-UA", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
export const left = (sec) => (sec <= 0 ? "застаріло" : sec < 90 ? Math.round(sec) + " с" : sec < 5400 ? Math.round(sec / 60) + " хв" : Math.round(sec / 3600) + " год");
export const RISK = { low: "низький ризик", medium: "середній ризик", high: "високий ризик", critical: "критичний ризик" };

export function Risk({ level }) {
  return <span className={"risk " + level}><i aria-hidden="true">{level === "low" ? "✓" : level === "critical" ? "✕" : "!"}</i>{RISK[level]}</span>;
}
export function Risks({ items }) {
  if (!items?.length) return null;
  const order = ["critical", "high", "medium", "low", "info"];
  return <ul className="risks">{[...items].sort((a, b) => order.indexOf(a.level) - order.indexOf(b.level)).map((r, i) => <li key={i} className={r.level}><i aria-hidden="true">{r.level === "info" ? "i" : r.level === "critical" ? "✕" : "!"}</i><span>{r.text}</span></li>)}</ul>;
}
export function Empty({ title, children }) {
  return <div className="empty"><b>{title}</b><p>{children}</p></div>;
}
export function Panel({ title, right, children, className = "" }) {
  return <section className={"panel " + className}>{title && <header><h2>{title}</h2>{right}</header>}{children}</section>;
}
export function Field({ label, hint, bad, children }) {
  return <label className={"field" + (bad ? " bad" : "")}><span>{label}</span>{children}{hint && <small>{hint}</small>}</label>;
}
export function Check({ children, ...p }) {
  return <label className="check"><input type="checkbox" {...p} /><span>{children}</span></label>;
}
export const Select = ({ options, ...p }) => <select {...p}>{options.map((o) => (Array.isArray(o) ? <option key={o[0]} value={o[0]}>{o[1]}</option> : <option key={o}>{o}</option>))}</select>;

/** Вибір способів оплати дотиком. Порожній список — підходить будь-який. */
export function Pays({ fiats, value, onChange, hint }) {
  const { st } = useDesk(), [more, setMore] = useState(false);
  const all = [...new Set([...fiats.flatMap((x) => st.lists.payments[x] || []), ...value])], show = all.filter((p, i) => more || i < 8 || value.includes(p));
  const chip = (on, text, fn) => <button type="button" key={text} aria-pressed={on} onClick={fn}>{text}</button>;
  return <fieldset className="pays"><legend>Спосіб оплати</legend><div>{chip(!value.length, "Будь-який", () => onChange([]))}
    {show.map((p) => chip(value.includes(p), p, () => onChange(value.includes(p) ? value.filter((x) => x !== p) : [...value, p])))}
    {!more && all.length > show.length && <button type="button" className="link" onClick={() => setMore(true)}>Ще {all.length - show.length}</button>}</div>{value.includes("Баланс Bybit") && <small className="warn">Гроші лишаться на Bybit, а не прийдуть у банк. За довідкою Bybit EU, вивести можна лише євро, злоті — ні.</small>}{hint && <small>{hint}</small>}</fieldset>;
}

/** Кнопка з очікуванням і показом помилки поруч. */
export function useAct() {
  const { load, toast } = useDesk();
  const [busy, setBusy] = useState(false), [error, setError] = useState(null);
  const act = async (fn, ok) => {
    setBusy(true); setError(null);
    try {
      const r = await fn();
      await load();
      if (ok || r?.message) toast(r?.message || ok);
      return r ?? true;
    } catch (e) { setError(e); return null; } finally { setBusy(false); }
  };
  return { act, busy, error, setError };
}
export const Err = ({ e }) => (e ? <p className="err" role="alert">{e.message}</p> : null);

export function Dialog({ title, onClose, children, wide }) {
  const ref = useRef();
  useEffect(() => { const d = ref.current; d.showModal(); return () => d.close(); }, []);
  return <dialog ref={ref} className={wide ? "wide" : ""} onCancel={(e) => { e.preventDefault(); onClose(); }} onMouseDown={(e) => e.target === ref.current && onClose()}>
    <div className="dialog"><header><h2>{title}</h2><button type="button" className="icon" onClick={onClose} aria-label="Закрити">✕</button></header>{children}</div></dialog>;
}
export const formData = (e) => { e.preventDefault(); return Object.fromEntries(new FormData(e.currentTarget)); };
