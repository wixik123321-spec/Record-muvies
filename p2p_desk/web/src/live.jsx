import { useEffect, useState, useSyncExternalStore } from "react";
import { api, clock, Err, f, num, Panel, pct, tone, useAct, useDesk } from "./lib.jsx";

/* Живі ціни прямо з бірж у цю сторінку. Потоки публічні: без ключа і без входу в акаунт. */
const FEEDS = {
  Bybit: { url: "wss://stream.bybit.com/v5/public/spot", ping: '{"op":"ping"}',
    sub: (list) => list.map((s) => ({ op: "subscribe", args: ["tickers." + s] })),                      // по одній: через невідому монету біржа відхиляє весь запит
    read: (m) => (m.topic?.startsWith("tickers.") ? { s: m.data.symbol, p: m.data.lastPrice, ch: m.data.price24hPcnt * 100 } : null),
    none: (m) => (m.success === false ? /tickers\.(\w+)/.exec(m.ret_msg)?.[1] : null) },
  Binance: { url: "wss://data-stream.binance.vision/ws",
    sub: (list) => [{ method: "SUBSCRIBE", params: list.map((s) => s.toLowerCase() + "@ticker"), id: 1 }],
    read: (m) => (m.e === "24hrTicker" ? { s: m.s, p: m.c, ch: m.P } : null) },
};
const QUIET = 45000;                                                     // стільки тиші — і з'єднання вважаємо мертвим

let snap = { on: {}, q: {}, none: {} }, want = [], users = 0, draw = 0;
const hear = new Set(), line = {};
const put = (patch) => { snap = { ...snap, ...patch }; draw ||= setTimeout(() => { draw = 0; hear.forEach((fn) => fn()); }, 200); };      // не частіше 5 разів за секунду

function open(name) {
  const feed = FEEDS[name], l = (line[name] ||= { wait: 1000 });
  clearTimeout(l.t); clearInterval(l.beat); l.ws && (l.ws.onclose = null, l.ws.close());
  if (!users || !want.length) return;
  const ws = l.ws = new WebSocket(feed.url), list = l.list = want;
  l.at = Date.now();
  ws.onopen = () => feed.sub(list).forEach((m) => ws.send(JSON.stringify(m)));
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data), x = feed.read(m), no = feed.none?.(m);
    l.at = Date.now();
    if (no) put({ none: { ...snap.none, [name + no]: true } });
    if (!x || !(x.p > 0)) return;
    l.wait = 1000;
    const k = name + x.s, old = snap.q[k];
    put({ on: { ...snap.on, [name]: true }, q: { ...snap.q, [k]: { p: Number(x.p), ch: Number(x.ch), at: l.at, dir: old && old.p !== Number(x.p) ? Math.sign(x.p - old.p) : old?.dir || 0 } } });
  };
  ws.onclose = () => { put({ on: { ...snap.on, [name]: false } }); clearInterval(l.beat); l.t = setTimeout(open, l.wait, name); l.wait = Math.min(l.wait * 2, 30000); };
  l.beat = setInterval(() => { if (Date.now() - l.at > QUIET) ws.close(); else if (feed.ping && ws.readyState === 1) ws.send(feed.ping); }, 20000);
}
const all = () => Object.keys(FEEDS).forEach(open);
export const wake = () => { if (!document.hidden && users) Object.keys(FEEDS).forEach((n) => { const l = line[n]; if (!l?.ws || l.ws.readyState > 1 || Date.now() - l.at > 8000) { if (l) l.wait = 1000; open(n); } }); };
document.addEventListener("visibilitychange", wake); addEventListener("online", wake); addEventListener("pageshow", wake);      // айфон глушить з'єднання, щойно програму згорнули

/** Чи є така пара на Bybit: питаємо в самої біржі, до 3 секунд. */
const probe = (coins) => new Promise((ok) => {
  const feed = FEEDS.Bybit, yes = new Set(), ask = new Set(coins.map((c) => c + "USDT")), end = () => { clearTimeout(t); ws.onclose = null; ws.close(); ok([...yes]); }, ws = new WebSocket(feed.url), t = setTimeout(end, 3000);
  ws.onopen = () => feed.sub([...ask]).forEach((m) => ws.send(JSON.stringify(m)));
  ws.onclose = end;
  ws.onmessage = (e) => { const m = JSON.parse(e.data), x = feed.read(m), s = x?.s || feed.none(m); if (x) yes.add(x.s.slice(0, -4)); if (s && ask.delete(s) && !ask.size) end(); };
});

function useQuotes(symbols) {
  const key = symbols.join();
  useEffect(() => { users++; return () => { if (!--users) setTimeout(() => users || all(), 3000); }; }, []);
  useEffect(() => { if (key !== want.join()) { want = key ? key.split(",") : []; all(); } else wake(); }, [key]);
  return useSyncExternalStore((fn) => (hear.add(fn), () => hear.delete(fn)), () => snap);
}

const ago = (ms) => (ms < 3000 ? "щойно" : ms < 90000 ? Math.round(ms / 1000) + " с тому" : Math.round(ms / 60000) + " хв тому");

/** Монета → ціна. Головна Bybit; коли її немає, Binance; коли немає обох, останній орієнтир програми з його віком. */
function Coin({ m, snap }) {
  const s = m.asset + "USDT", by = snap.q["Bybit" + s], bn = snap.q["Binance" + s], now = Date.now(), ok = (q) => q && now - q.at < 60000;
  const q = ok(by) ? by : ok(bn) ? bn : null, name = q === by ? "Bybit" : "Binance", usdt = num(m.usdt);
  const [price, unit] = q ? (usdt ? [q.p * usdt, m.fiat] : [q.p, "USDT"]) : [num(m.fair), m.fiat];
  return <li><div><b>{m.asset}</b><strong key={q?.p} className={q?.dir > 0 ? "tick up" : q?.dir < 0 ? "tick down" : ""}>{f(price, unit)}</strong>{q && <span className={tone(q.ch)}>{pct(q.ch)}</span>}</div>
    <small>{m.asset === "USDT" ? "За курсом долара, не з P2P" : q ? <>{name} {f(q.p, "USDT")} · {ago(now - q.at)}{name === "Bybit" && ok(bn) && ` · Binance ${f(bn.p)}`}{snap.none["Bybit" + s] && " · на Bybit пари з USDT немає"}</> : price ? "Орієнтир програми, не наживо" : snap.none["Bybit" + s] && snap.on.Binance ? "Пари з USDT немає ні на Bybit, ні на Binance" : "Чекаю на ціну"}</small></li>;
}

export function Live() {
  const { st, go } = useDesk(), { act, busy, error, setError } = useAct(), [text, setText] = useState(""), [, tick] = useState(0);
  const rows = st.market.filter((m, i, a) => m.enabled && a.findIndex((x) => x.enabled && x.asset === m.asset) === i);
  const snap = useQuotes(rows.filter((m) => m.asset !== "USDT").map((m) => m.asset + "USDT").sort());
  useEffect(() => { const t = setInterval(() => tick((n) => n + 1), 1000); return () => clearInterval(t); }, []);
  const add = (e) => { e.preventDefault(); act(async () => { const c = [...new Set(text.toUpperCase().match(/[A-Z0-9]{2,12}/g) || [])].slice(0, 10); return api("/live", "POST", { text, bybit: c.length ? await probe(c) : [] }); }).then((r) => r && setText("")); };
  const on = snap.on.Bybit || snap.on.Binance, p2p = st.sources.find((s) => s.id === "bybit_p2p")?.status === "active";
  return <Panel title="Наживо" right={<small className={on ? "live" : "muted"}><i className={"dot " + (on ? "ok" : "warn")} />{snap.on.Bybit ? "Bybit, у реальному часі" : on ? "Binance, у реальному часі. Bybit не відповідає" : "З'єднуюся з біржею…"}</small>}>
    <form className="inline" onSubmit={add}><input value={text} onChange={(e) => { setText(e.target.value); setError(null); }} placeholder="Монета: BTC, SOL" aria-label="Монета" maxLength={80} autoCapitalize="characters" autoCorrect="off" /><button className="main" disabled={busy || !text.trim()}>Стежити</button></form>
    <Err e={error} />
    {rows.length > 0 && <ul className="live-list">{rows.map((m) => <Coin key={m.asset} m={m} snap={snap} />)}</ul>}
    <p className="hint">Відсоток: зміна за добу. Це ціни біржі. {p2p ? "Оголошення P2P теж оновлюються самі." : st.army.on ? <>Оголошення P2P приходять з P2P.Army: {st.army.last ? st.army.last.text + " (" + clock(st.army.last.at) + ")" : "фонова перевірка ще не починалася"}. <button type="button" className="link" onClick={() => go("market")}>Ринок P2P</button></> : <>Оголошення P2P Bybit віддає лише рекламодавцям, тому поки що їх треба <button type="button" className="link" onClick={() => go("market")}>вставляти</button> або <button type="button" className="link" onClick={() => go("security")}>підключити P2P.Army</button>.</>}</p></Panel>;
}
