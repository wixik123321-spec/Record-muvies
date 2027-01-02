import "@fontsource-variable/onest";
import { Component, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { api, Ctx, day, newer, PHONE, useLive, view } from "./lib.jsx";
import { wake } from "./live.jsx";
import { Arbitrage, Dashboard, Market, Signals } from "./market.jsx";
import { Clients, History, Portfolio, Security, Settings, Trades } from "./work.jsx";
import { Intro } from "./intro.jsx";
import { Boot, Install, needInstall } from "./phone.jsx";
import { Pull } from "./pull.jsx";
import "./style.css";

const TABS = [["dashboard", "Огляд", Dashboard], ["market", "Ринок P2P", Market], ["arbitrage", "Арбітраж", Arbitrage], ["clients", "Клієнти", Clients], ["trades", "Угоди", Trades],
  ["signals", "Сигнали", Signals], ["portfolio", "Портфель", Portfolio], ["history", "Історія", History], ["settings", "Налаштування", Settings], ["security", "Безпека й API", Security]];
const BAR = ["dashboard", "market", "arbitrage", "trades"];
const ICON = {
  dashboard: "M4 13h7V4H4zM13 20h7v-9h-7zM4 20h7v-5H4zM13 4v5h7V4z", market: "M4 7h16M4 12h16M4 17h10", arbitrage: "M5 9h13l-4-4M19 15H6l4 4", clients: "M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM3 19c0-3 3-5 6-5s6 2 6 5M16 5.5a3 3 0 0 1 0 5.500M18 14.500c2 .6 3 2.300 3 4.500",
  trades: "M5 4h14v16H5zM9 9h6M9 13h6", signals: "M4 18l5-6 4 3 7-9", portfolio: "M4 8h16v11H4zM8 8V5h8v3M15 13.500h2", history: "M12 7v5l3 2M4 12a8 8 0 1 0 2.500-5.800M4 4v4h4", settings: "M4 7h9M17 7h3M4 17h3M11 17h9M15 4.500v5M9 14.500v5", security: "M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z",
};
const Icon = ({ id }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path d={ICON[id]} /></svg>;
const MODE = { analysis: "Аналіз", semi: "Напівавтомат", auto: "Автоматизація" };

function Assistant({ go, desk }) {
  const [log, setLog] = useState([]), [text, setText] = useState(""), [busy, setBusy] = useState(false), [open, setOpen] = useState(false);
  const end = useRef(), input = useRef();
  useEffect(() => { end.current?.scrollIntoView({ block: "end" }); }, [log, open]);  // новий Chrome повертає звідси Promise
  useEffect(() => {
    const k = (e) => { if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { e.preventDefault(); input.current.focus(); } };
    addEventListener("keydown", k); return () => removeEventListener("keydown", k);
  }, []);
  const send = async (q) => {
    if (!q.trim() || busy) return;
    setText(""); setOpen(true); setBusy(true); setLog((l) => [...l, { me: true, text: q }]);
    try { const r = await api("/ask", "POST", { text: q }); setLog((l) => [...l, r]); desk.load(); } catch (e) { setLog((l) => [...l, { text: e.message, bad: true }]); } finally { setBusy(false); }
  };
  desk.ask = send;
  return <div className={"assistant" + (open && log.length ? " open" : "")}>
    {open && log.length > 0 && <div className="talk" role="log"><button type="button" className="icon fold" onClick={() => setOpen(false)} aria-label="Згорнути розмову">✕</button>
      {log.map((m, i) => <div key={i} className={m.me ? "me" : "it" + (m.bad ? " bad" : "")}><p>{m.text.replace(/(\d) (?=\d{3})/g, "$1\u00a0")}</p>
        {!m.me && (m.opps?.length > 0 || m.trades?.length > 0 || m.tab) && <div className="row">
          {m.opps?.length > 0 && <button type="button" onClick={() => { go("arbitrage"); setOpen(false); }}>Відкрити в «Арбітраж»</button>}
          {m.trades?.length > 0 && <button type="button" onClick={() => { go("trades"); setOpen(false); }}>До угоди</button>}
          {!m.opps?.length && !m.trades?.length && m.tab && <button type="button" onClick={() => { go(m.tab); setOpen(false); }}>{TABS.find((t) => t[0] === m.tab)?.[1]}</button>}</div>}</div>)}
      {busy && <div className="it"><p className="muted">Рахую…</p></div>}<div ref={end} /></div>}
    <form onSubmit={(e) => { e.preventDefault(); send(text); }}><input ref={input} value={text} onChange={(e) => setText(e.target.value)} onFocus={() => setOpen(true)} placeholder="Скажи, що зробити: «Знайди найвигіднішу купівлю USDT за PLN»" aria-label="Команда" maxLength={1000} /><button className="main" disabled={busy || !text.trim()}>Надіслати</button></form>
  </div>;
}

function Bell({ st, load }) {
  const [open, setOpen] = useState(false);
  const toggle = () => { setOpen(!open); if (!open && st.unread) api("/notifications/read", "POST", {}).then(load); };
  return <div className="bell"><button type="button" className="icon" onClick={toggle} aria-label={`Сповіщення, нових: ${st.unread}`} aria-expanded={open}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 16V11a6 6 0 0 1 12 0v5l1.500 2h-15zM10 20.500h4" /></svg>{st.unread > 0 && <b>{st.unread > 99 ? "99+" : st.unread}</b>}</button>
    {open && <div className="pop"><h3>Сповіщення</h3>{st.notifications.length ? st.notifications.slice(0, 30).map((n) => <article key={n.id} className={n.level}><b>{n.title}</b><p>{n.text}</p><small>{day(n.ts)}</small></article>) : <p className="muted">Поки тихо.</p>}</div>}</div>;
}

/** Помилка однієї вкладки не повинна гасити всю програму. */
class Guard extends Component {
  state = {};
  static getDerivedStateFromError(e) { return { e }; }
  render() { return this.state.e ? <div className="empty"><b>Ця сторінка не відкрилася</b><p>{String(this.state.e.message)}</p><button type="button" onClick={() => location.reload()}>Перезавантажити</button></div> : this.props.children; }
}

function App() {
  const { st, online, err, load, step } = useLive();
  const [tab, setTab] = useState(() => location.hash.slice(1) || "dashboard"), [more, setMore] = useState(false), [msg, setMsg] = useState(null);
  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "dark");
  const go = useCallback((t) => { location.hash = t; setMore(false); scrollTo(0, 0); }, []);
  useEffect(() => { const h = () => setTab(location.hash.slice(1) || "dashboard"); addEventListener("hashchange", h); return () => removeEventListener("hashchange", h); }, []);
  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem("theme", theme); }, [theme]);
  useEffect(() => { if (msg) { const t = setTimeout(() => setMsg(null), 5000); return () => clearTimeout(t); } }, [msg]);
  const [intro, setIntro] = useState(PHONE);
  const renew = async (say) => {
    wake();
    const pair = view.pair || (location.hash === "#arbitrage" && { asset: "USDT", fiat: st.settings.base_fiat }) || {};
    const [up, got] = await Promise.all([newer(() => say("Ставлю нову версію…")).catch(() => false), api("/refresh", "POST", pair).catch((e) => e)]);
    if (up) return location.reload();
    await load(); setMsg(got.message);
  };
  const desk = useMemo(() => ({}), []);
  Object.assign(desk, { st, load, go, toast: setMsg });
  const value = useMemo(() => ({ ...desk, ask: (q) => desk.ask?.(q) }), [st, load, go]);
  if (PHONE && !st && err) return <Boot err={err} />;
  if (intro) return <Intro step={step} ready={!!st} done={() => setIntro(false)} />;
  if (!st) return <main className="boot"><p>{err ? (err.status === 401 ? err.message : "Програма не відповідає. Перевір, чи відкрите вікно запуску.") : "Завантажую…"}</p></main>;
  const cur = TABS.find((t) => t[0] === tab) || TABS[0], Page = cur[2], count = { trades: st.trades.length, arbitrage: st.opps.filter((o) => o.ok).length };
  const age = st.now - st.spot_ts, stale = age > 120;
  const nav = ([id, name]) => <button type="button" key={id} className={"tab" + (id === cur[0] ? " on" : "")} aria-current={id === cur[0] ? "page" : undefined} onClick={() => go(id)}><Icon id={id} /><span>{name}</span>{count[id] > 0 && <b>{count[id]}</b>}</button>;
  return <Ctx.Provider value={value}>
    <nav className="side" aria-label="Розділи"><div className="brand"><img src={import.meta.env.BASE_URL + "favicon.svg"} alt="" />P2P Desk</div>{TABS.map(nav)}</nav>
    <div className="body">
      <header className="top"><h1>{cur[1]}</h1>
        <div className="status"><span className={"dot " + (!online ? "down" : stale ? "warn" : "ok")} /><span>{!online ? (PHONE ? "Немає інтернету" : "Немає зв'язку з програмою") : stale ? (st.spot_ts ? "Ціни застаріли" : "Чекаю на ціни") : "Ціни оновлюються"}</span><span className="mode" title="Режим роботи">{MODE[st.settings.mode]}</span></div>
        <button type="button" className="icon" onClick={() => setTheme(theme === "dark" ? "light" : "dark")} aria-label="Світла або темна тема"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4a8 8 0 1 0 0 16zM12 4a8 8 0 0 1 0 16" /><path d="M12 4a8 8 0 0 0 0 16z" fill="currentColor" /></svg></button><Bell st={st} load={load} /></header>
      {PHONE && <Pull run={renew} />}
      {st.banner && <div className="banner" role="note"><p>{st.banner}</p><button type="button" onClick={() => go("security")}>Безпека й API</button></div>}
      <main key={cur[0]}><Guard><Page /></Guard></main>
      <Assistant go={go} desk={desk} />
    </div>
    <nav className="phone" aria-label="Розділи">{TABS.filter((t) => BAR.includes(t[0])).map(nav)}<button type="button" className={"tab" + (BAR.includes(cur[0]) ? "" : " on")} onClick={() => setMore(!more)} aria-expanded={more}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h.01M12 12h.01M19 12h.01" /></svg><span>Ще</span></button></nav>
    {more && <div className="sheet" onClick={() => setMore(false)}><div>{TABS.filter((t) => !BAR.includes(t[0])).map(nav)}</div></div>}
    {msg && <div className="toast" role="status">{msg}</div>}
  </Ctx.Provider>;
}

function Start() {
  const [ask, setAsk] = useState(() => PHONE && needInstall());
  return ask ? <Install skip={() => setAsk(false)} /> : <App />;
}
createRoot(document.getElementById("root")).render(<Start />);
