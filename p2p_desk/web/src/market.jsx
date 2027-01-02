import { useEffect, useState } from "react";
import Chart from "./chart.jsx";
import { Live } from "./live.jsx";
import { api, clock, Dialog, Empty, Err, f, Field, formData, left, money, num, Panel, Pays, pct, PHONE, round, Risk, Risks, Select, signed, tone, useAct, useDesk, view } from "./lib.jsx";

export const pair = (o) => `${o.asset} · ${o.fiat}${o.sell_fiat && o.sell_fiat !== o.fiat ? " → " + o.sell_fiat : ""}`;

/* ---------- Огляд ---------- */
function Advice() {
  const { st, go } = useDesk(), a = st.advice, [deal, setDeal] = useState(null);
  const opp = a.opp && st.opps.find((o) => o.key === a.opp);
  return <section className="advice">
    <div><p className="eyebrow">Що зробити зараз</p><h2>{a.title}</h2><p>{a.text}</p>
      {a.steps.length > 0 && <ol>{a.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>}
      <div className="row">{opp && <button type="button" className="main" onClick={() => setDeal(opp)}>Готую угоду</button>}{a.trade && <button type="button" className="main" onClick={() => go("trades")}>До угоди №{a.trade}</button>}
        {a.kind === "client" && <button type="button" className="main" onClick={() => go("clients")}>До клієнтів</button>}{["nodata", "wait", "maker"].includes(a.kind) && <button type="button" className="main" onClick={() => go("market")}>До ринку P2P</button>}</div></div>
    {a.net !== null && <div className="net"><small>Чистими</small><strong className={tone(a.net)}>{signed(a.net, a.fiat)}</strong></div>}
    {deal && <StartDeal o={deal} onClose={() => setDeal(null)} />}
  </section>;
}

export function Dashboard() {
  const { st, go } = useDesk(), p = st.portfolio, b = p.base;
  const spreads = st.market.filter((m) => m.pair).sort((x, y) => num(y.pair.calc.net_pct) - num(x.pair.calc.net_pct)).slice(0, 6);
  const risks = [...st.trades.flatMap((t) => t.advice.risks.filter((r) => r.level !== "info").map((r) => ({ ...r, text: `Угода №${t.id}: ${r.text}` }))), ...st.sources.filter((s) => s.status === "error").map((s) => ({ level: "medium", text: s.why }))];
  const sig = st.signals.filter((s) => s.type !== "HOLD").slice(0, 4);
  return <>
    <Live />
    <Advice />
    <dl className="kpis">
      {[["Капітал", round(p.total, b)], ["Вільно", round(p.available, b)], ["В угодах", round(p.locked, b)], ["Зароблено", signed(p.realized, b), tone(p.realized)], ["Очікується", signed(p.potential, b), tone(p.potential)], ["Активні угоди", st.trades.length], ["Можливості", st.opps.filter((o) => o.ok).length]].map(([k, v, c]) => <div key={k}><dt>{k}</dt><dd className={c}>{v}</dd></div>)}
    </dl>
    {!p.rows.length && !p.closed && <p className="hint">Капітал поки нульовий. <button type="button" className="link" onClick={() => go("portfolio")}>Впиши, скільки маєш</button>, і програма стежитиме за залишком.</p>}
    <div className="cols">
      <Panel title="Найкращі спреди P2P" right={<button type="button" className="link" onClick={() => go("market")}>Увесь ринок</button>}>
        {spreads.length ? <table><thead><tr><th>Пара</th><th className="n">Купити</th><th className="n">Продати</th><th className="n">Після витрат</th></tr></thead><tbody>{spreads.map((m) => <tr key={m.id}><td>{m.asset} · {m.fiat}</td><td className="n">{f(m.pair.calc.buy_price)}</td><td className="n">{f(m.pair.calc.sell_price)}</td><td className={"n " + tone(m.pair.calc.net_pct)}>{pct(m.pair.calc.net_pct)}</td></tr>)}</tbody></table>
          : <Empty title="Спредів ще немає">Потрібні свіжі оголошення і продавців, і покупців.</Empty>}
      </Panel>
      <Panel title="Ризики зараз">{risks.length ? <Risks items={risks.slice(0, 7)} /> : <p className="muted">Відкритих ризиків немає.</p>}</Panel>
      <Panel title="Свіжі сигнали" right={<button type="button" className="link" onClick={() => go("signals")}>Усі</button>}>{sig.length ? sig.map((s) => <div className="line" key={s.key}><Kind t={s.type} /><span>{s.asset} · {s.fiat}</span><b className={tone(s.net)}>{signed(s.net, s.fiat)}</b></div>) : <p className="muted">Сигналів немає: або ціни звичайні, або бракує свіжих даних.</p>}</Panel>
      <Panel title="Найприбутковіші монети">{p.by_asset.length ? p.by_asset.slice(0, 6).map(([a, v]) => <div className="line" key={a}><span>{a}</span><b className={tone(v)}>{signed(v, b)}</b></div>) : <p className="muted">З'являться після першої закритої угоди.</p>}</Panel>
    </div>
  </>;
}

/* ---------- Ринок ---------- */
const HEAD = { nick: "Нік", price: "Ціна", available: "Монет", min_fiat: "Ліміт від", max_fiat: "Ліміт до", orders: "Ордерів", rate: "Виконання, %" };
function Paste({ onClose, start }) {
  const { st } = useDesk(), { act, busy, error, setError } = useAct(), [items, setItems] = useState(null), [closed, setClosed] = useState([]);
  const [q, setQ] = useState({ venue: localStorage.getItem("venue") || "Binance", asset: start?.asset || "USDT", fiat: start?.fiat || st.settings.base_fiat, side: "ask", text: "" });
  const up = (k) => (e) => setQ({ ...q, [k]: e.target.value });
  const blank = { asset: q.asset, fiat: q.fiat, side: q.side, price: "", available: "", min_fiat: "", max_fiat: "", nick: "", orders: "", rate: "", payments: [] };
  const edit = (i, k, v) => setItems(items.map((x, j) => (j === i ? { ...x, [k]: v } : x)));
  const assets = [...new Set([...st.lists.assets, ...st.market.map((m) => m.asset)])];
  const read = (x) => act(() => api("/offers/parse", "POST", x)).then((r) => { if (r) { setItems(r.items.length || r.closed.length ? r.items : [blank]); setClosed(r.closed); localStorage.setItem("venue", x.venue); } });
  /** Один дотик: буфер → монета, валюта й бік зі самого тексту → список на перевірку. Бік не видно — питаємо, а не вгадуємо. */
  const grab = async () => {
    setError(null);
    let text;
    try { text = await navigator.clipboard.readText(); } catch { return setError(new Error("Телефон не дав прочитати скопійоване. Встав текст у поле нижче.")); }
    if (!text.trim()) return setError(new Error("Нічого не скопійовано."));
    const g = await act(() => api("/offers/guess", "POST", { text })); if (!g) return;
    const x = { ...q, text, asset: g.asset || q.asset, fiat: g.fiat || q.fiat, side: g.side || q.side };
    setQ(x);
    if (g.side || /^\s*https?:/.test(text)) read(x); else setError(new Error("З тексту не видно, продавці це чи покупці. Обери «Хто в списку» і натисни «Розпізнати»."));
  };
  return <Dialog title="Оголошення з P2P" onClose={onClose} wide>
    {!items ? <form onSubmit={(e) => { e.preventDefault(); read(q); }}>
      {PHONE && <p className="hint">Зроби знімок екрана зі списком на біржі й відкрий його у «Фото». Затримай палець на тексті → «Вибрати все» → «Копіювати», і встав сюди. Далі перевіриш, чи програма все правильно прочитала.</p>}
      {navigator.clipboard?.readText && <button type="button" className="main" disabled={busy} onClick={grab}>Вставити скопійоване</button>}
      <div className="grid4"><Field label="Біржа"><input value={q.venue} onChange={up("venue")} list="venues" /><datalist id="venues"><option>Binance</option><option>Bybit</option><option>OKX</option></datalist></Field>
        <Field label="Монета"><Select value={q.asset} onChange={up("asset")} options={assets} /></Field><Field label="Валюта"><Select value={q.fiat} onChange={up("fiat")} options={st.lists.fiats} /></Field>
        <Field label="Хто в списку"><Select value={q.side} onChange={up("side")} options={[["ask", "Продавці (вкладка «Купити»)"], ["bid", "Покупці (вкладка «Продати»)"]]} /></Field></div>
      <Field label="Скопійований список або CSV" hint={PHONE ? "" : "Відкрий P2P на біржі, виділи кілька оголошень, скопіюй і встав сюди. Далі перевіриш, чи програма все правильно прочитала."}><textarea rows={PHONE ? 6 : 10} value={q.text} onChange={up("text")} placeholder={"CryptoKing\n1254 orders  99.20% completion\nzł 4.215\nAvailable 5,230.55 USDT\nLimit 500.00 - 20,000.00 PLN\nBLIK"} /></Field>
      <Err e={error} /><div className="row"><button disabled={busy || !q.text.trim()}>Розпізнати</button><button type="button" onClick={() => setItems([blank])}>Ввести вручну</button></div>
    </form> : <form onSubmit={(e) => { e.preventDefault(); act(() => api("/offers", "POST", { venue: q.venue, items: items.filter((x) => String(x.price).trim()) }), "Оголошення збережено").then((r) => r && onClose()); }}>
      <p className="hint">Звір ціни й ліміти з біржею: від них залежить увесь розрахунок. {q.side === "ask" ? "Це продавці: ти купуєш у них." : "Це покупці: ти продаєш їм."} <button type="button" className="link" onClick={() => { const side = q.side === "ask" ? "bid" : "ask"; setQ({ ...q, side }); setItems(items.map((x) => ({ ...x, side }))); }}>Навпаки</button></p>
      {closed.length > 0 && <p className="hint">Пропущено: {closed.join(", ")}. Біржа пише «ineligible»: твій акаунт не підходить під умови цих людей, купити чи продати їм не вийде.</p>}
      <div className="scroll"><table className="edit"><thead><tr><th>Нік</th><th>Ціна, {q.fiat}</th><th>Монет</th><th>Ліміт від</th><th>Ліміт до</th><th>Ордерів</th><th>Виконання, %</th><th>Оплата</th><th /></tr></thead>
        <tbody>{items.map((x, i) => <tr key={i}>{["nick", "price", "available", "min_fiat", "max_fiat", "orders", "rate"].map((k) => <td key={k} data-l={HEAD[k]}><input aria-label={HEAD[k]} className={k === "nick" ? "" : "n"} inputMode={k === "nick" ? "text" : "decimal"} value={x[k] ?? ""} onChange={(e) => edit(i, k, e.target.value)} /></td>)}
          <td data-l="Оплата"><input aria-label="Оплата" value={x.payments.join(", ")} onChange={(e) => edit(i, "payments", e.target.value.split(/,\s*/))} /></td><td><button type="button" className="icon" aria-label="Прибрати рядок" onClick={() => setItems(items.filter((_, j) => j !== i))}>✕</button></td></tr>)}</tbody></table></div>
      <Err e={error} /><div className="row"><button className="main" disabled={busy || !items.length}>Зберегти {items.length}</button><button type="button" onClick={() => setItems([...items, blank])}>Ще рядок</button><button type="button" onClick={() => setItems(null)}>Назад</button></div>
    </form>}
  </Dialog>;
}

function WatchForm({ w, onClose }) {
  const { st } = useDesk(), { act, busy, error } = useAct(), o = w.own, [pays, setPays] = useState(w.pays);
  const submit = (e) => { const d = formData(e); act(() => api("/watch/" + w.id, "PATCH", { ...d, max_risk: d.max_risk || null, ...(String(pays) !== String(w.pays) && { payments: pays.length ? pays : ["*"] }) }), "Збережено").then((r) => r && onClose()); };
  return <Dialog title={`${w.asset} · ${w.fiat}: умови`} onClose={onClose}><form onSubmit={submit}>
    <p className="hint">Порожнє поле бере загальне значення з «Налаштувань».</p>
    <div className="grid2"><Field label="Мін. прибуток, %"><input name="min_profit" inputMode="decimal" defaultValue={o.min_profit ?? ""} placeholder={st.settings.min_profit} /></Field>
      <Field label="Макс. ризик"><Select name="max_risk" defaultValue={o.max_risk ?? ""} options={[["", "Загальний"], ["low", "Низький"], ["medium", "Середній"], ["high", "Високий"]]} /></Field>
      <Field label={`Сума від, ${w.fiat}`}><input name="min_amount" inputMode="decimal" defaultValue={o.min_amount ?? ""} placeholder={w.min_amount} /></Field><Field label={`Сума до, ${w.fiat}`}><input name="max_amount" inputMode="decimal" defaultValue={o.max_amount ?? ""} placeholder={w.max_amount} /></Field>
      <Field label="Оновлювати раз на, с" hint="Для джерел з API"><input name="interval" inputMode="numeric" defaultValue={o.interval ?? ""} placeholder={st.settings.p2p_interval} /></Field></div>
    <Pays fiats={[w.fiat]} value={pays} onChange={setPays} />
    <Err e={error} /><div className="row"><button className="main" disabled={busy}>Зберегти</button><button type="button" className="danger" onClick={() => act(() => api("/watch/" + w.id, "DELETE"), "Прибрано").then((r) => r && onClose())}>Прибрати пару</button></div></form></Dialog>;
}

function Book({ w, side }) {
  const { st } = useDesk(), { act, error } = useAct();
  const rows = st.offers.filter((o) => o.asset === w.asset && o.fiat === w.fiat && o.side === side).sort((a, b) => (b.fresh - a.fresh) || (side === "ask" ? num(a.price) - num(b.price) : num(b.price) - num(a.price))).slice(0, 25);
  return <div><h3>{side === "ask" ? "Продавці: тут купую" : "Покупці: тут продаю"}</h3><Err e={error} />
    {rows.length ? <ul className="book">{rows.map((o) => <li key={o.id} className={o.fresh ? "" : "old"}><div><b>{f(o.price)}</b><span>{o.nick || "без ніка"} · {o.venue}</span></div>
      <div><span>{f(o.min_fiat)}–{o.max_fiat ? f(o.max_fiat) : "?"} {o.fiat}</span><small>{o.available ? f(o.available, o.asset) : "обсяг невідомий"} · {o.orders ?? "?"} орд. · {o.rate ?? "?"}%{o.payments.length ? " · " + o.payments.join(", ") : ""}</small></div>
      <div className="row"><small className={o.fresh ? "" : "down"}>{o.fresh ? "ще " + left(o.valid_until - st.now) : "застаріло"}</small>{o.origin === "user" && <><button type="button" className="mini" title="На біржі перевірено: ціна та сама" onClick={() => act(() => api(`/offers/${o.id}/confirm`, "POST", {}), "Ціну підтверджено")}>Актуально</button><button type="button" className="icon" aria-label="Видалити" onClick={() => act(() => api("/offers/" + o.id, "DELETE"))}>✕</button></>}</div></li>)}</ul>
      : <p className="muted">Оголошень немає.</p>}</div>;
}

function PairChart({ w }) {
  const { st } = useDesk(), [d, setD] = useState(null);
  useEffect(() => setD(null), [w.asset, w.fiat]);
  useEffect(() => { let on = true; api(`/chart/${w.asset}/${w.fiat}`).then((x) => on && setD(x), () => on && setD((o) => o || { ref: [], p2p: [] })); return () => { on = false; }; }, [w.asset, w.fiat, Math.floor(st.now / 60)]);
  if (!d) return <div className="chart-wait muted">Малюю графік…</div>;
  const pts = (k) => d.p2p.filter((p) => p[k]).map((p) => [p.ts, num(p[k])]);
  return <><Chart label={`Ціна ${w.asset} у ${w.fiat} за 3 доби`} unit={w.fiat} series={[{ name: "Біржовий орієнтир", color: "var(--s1)", pts: d.ref.map(([t, v]) => [t, num(v)]) }, { name: "P2P: купити", color: "var(--s2)", pts: pts("ask") }, { name: "P2P: продати", color: "var(--s3)", pts: pts("bid") }]} />{d.note && <p className="hint">{d.note}</p>}</>;
}

export function Market() {
  const { st, load } = useDesk(), { act, busy, error } = useAct(), [sel, setSel] = useState(st.market[0]?.id), [dlg, setDlg] = useState(null);
  const w = st.market.find((m) => m.id === sel) || st.market[0];
  useEffect(() => { view.pair = w ? { asset: w.asset, fiat: w.fiat } : null; return () => { view.pair = null; }; }, [w?.asset, w?.fiat]);
  return <>
    <div className="bar"><button type="button" className="main" onClick={() => setDlg("paste")}>Вставити оголошення</button>
      <form className="inline" onSubmit={(e) => { const d = formData(e), el = e.currentTarget; act(() => api("/watch", "POST", d), "Додано").then((r) => r && (setSel(r.id), el.reset())); }}><input name="asset" placeholder="Монета, напр. SOL" aria-label="Монета" required maxLength={12} /><Select name="fiat" aria-label="Валюта" defaultValue={st.settings.base_fiat} options={st.lists.fiats} /><button disabled={busy}>Додати</button></form>
      <button type="button" disabled={busy} onClick={() => act(() => api("/refresh", "POST", {}))}>Оновити все</button></div>
    {st.army.on && w && <div className="row"><button type="button" disabled={busy} onClick={() => act(() => api("/army/refresh", "POST", { asset: w.asset, fiat: w.fiat }))}>Свіжі оголошення Bybit: {w.asset} за {w.fiat}</button>{st.army.month && <small className="muted">Лишилося цього місяця: {Math.floor((st.army.month - st.army.used) / 2)}</small>}</div>}
    <Err e={error} />
    <Panel><div className="scroll"><table className="pick"><thead><tr><th>Стежу</th><th>Пара</th><th className="n">Біржа</th><th className="n">P2P купити</th><th className="n">P2P продати</th><th className="n">Оголошень</th><th className="n">Ліквідність</th><th className="n">Після витрат</th><th /></tr></thead>
      <tbody>{st.market.map((m) => <tr key={m.id} className={(m.id === w?.id ? "sel " : "") + (m.enabled ? "" : "off")} onClick={() => setSel(m.id)}>
        <td><input type="checkbox" role="switch" aria-label={`Стежити за ${m.asset} ${m.fiat}`} checked={!!m.enabled} onClick={(e) => e.stopPropagation()} onChange={(e) => act(() => api("/watch/" + m.id, "PATCH", { enabled: e.target.checked }))} /></td>
        <td><button type="button" className="link strong" onClick={() => setSel(m.id)}>{m.asset} · {m.fiat}</button></td><td className="n">{f(m.fair)}</td><td className="n">{f(m.ask?.price)}</td><td className="n">{f(m.bid?.price)}</td><td className="n">{m.ask_n} / {m.bid_n}</td>
        <td className="n">{num(m.ask_liq) || num(m.bid_liq) ? f(Math.min(num(m.ask_liq) || Infinity, num(m.bid_liq) || Infinity), m.asset) : "—"}</td><td className={"n " + tone(m.pair?.calc.net_pct)}>{m.pair ? pct(m.pair.calc.net_pct) : "—"}</td>
        <td><button type="button" className="mini" onClick={(e) => { e.stopPropagation(); setDlg(m); }}>Умови</button></td></tr>)}</tbody></table></div>
      {!st.market.length && <Empty title="Список порожній">Додай монету вище або скажи: «Стеж за USDT, BTC, ETH».</Empty>}
      <p className="hint">«Біржа» — орієнтир зі спотового ринку Binance і курсу {st.fx.label || "НБП"}. Ціни P2P беруться лише з оголошень: вставлених, від P2P.Army або з офіційного API.</p></Panel>
    {w && <Panel title={`${w.asset} · ${w.fiat}`} right={w.adverse && <small className="muted">за час угоди ціна може піти проти на {f(w.adverse, "", 2)}%</small>}>
      <PairChart w={w} /><div className="cols"><Book w={w} side="ask" /><Book w={w} side="bid" /></div>
      {w.maker && <p className="hint">Спред для власних оголошень: {pct(w.maker.spread_pct)}. Купувати по {f(w.maker.buy_at)}, продавати по {f(w.maker.sell_at)} {w.fiat} дало б {pct(w.maker.calc.net_pct)} чистими, якщо обидва виконають. Цього ніхто не гарантує.</p>}
      {st.offers.some((o) => !o.fresh) && <button type="button" onClick={() => act(() => api("/offers/stale", "DELETE"), "Прибрано")}>Прибрати застарілі</button>}</Panel>}
    {dlg === "paste" && <Paste onClose={() => { setDlg(null); load(); }} start={w} />}{dlg?.own && <WatchForm w={dlg} onClose={() => setDlg(null)} />}
  </>;
}

/* ---------- Арбітраж ---------- */
export function Breakdown({ c, fiat, sell = fiat }) {
  const k = c.costs, rows = [["Сума купівлі", c.buy_sum, fiat, -1], ["Сума продажу", c.sell_sum, fiat, 1], ["Комісія платформи", k.platform, fiat, -1], ["Банк", k.bank, fiat, -1], ["Конвертація валют", k.conversion, fiat, -1], ["Переказ між біржами", k.network, fiat, -1], ["Інше", k.other, fiat, -1]];
  return <dl className="sum">{rows.filter((r, i) => i < 2 || num(r[1])).map(([n, v, u, s]) => <div key={n}><dt>{n}</dt><dd>{s < 0 ? "−" : ""}{money(v, u)}</dd></div>)}<div className="total"><dt>Чистий прибуток</dt><dd className={tone(c.net)}>{signed(c.net, fiat)} · {pct(c.net_pct)}</dd></div><div><dt>Ціна беззбитковості</dt><dd>{f(c.break_even, sell)}</dd></div></dl>;
}

export function StartDeal({ o, onClose }) {
  const { st, go } = useDesk(), { act, busy, error } = useAct();
  const ro = st.settings.mode === "analysis";
  return <Dialog title={`Угода: ${pair(o)}`} onClose={onClose}><form onSubmit={(e) => { const d = formData(e); act(() => api("/trades", "POST", { opp: o.key, amount: d.amount }), "Картку угоди створено").then((r) => r && (onClose(), go("trades"))); }}>
    <ol><li>Купити у «{o.ask.nick || "продавця"}» ({o.ask.venue}) по <b>{f(o.calc.buy_price, o.fiat)}</b>{o.pay_from.length > 0 && ", оплата " + o.pay_from.join(", ")}.</li><li>Продати «{o.bid.nick || "покупцю"}» ({o.bid.venue}) по <b>{f(o.calc.sell_price, o.sell_fiat)}</b>{o.pay_to.length > 0 && ", оплата " + o.pay_to.join(", ")}.</li></ol>
    <Breakdown c={o.calc} fiat={o.fiat} sell={o.sell_fiat} /><Risks items={o.risks} />
    <Field label={`Скільки вкладаю, ${o.fiat}`} hint={`Максимум ${money(o.calc.buy_sum)}: ${o.limited_by}`} bad={error?.field === "amount"}><input name="amount" inputMode="decimal" defaultValue={Number(num(o.calc.buy_sum).toFixed(2))} /></Field>
    {ro && <p className="hint">Режим «Аналіз»: угоди не створюються. Перемкни режим у «Налаштуваннях».</p>}
    {!o.ok && <p className="err">Ризик вищий за твій ліміт. Картку створити можна, але критичний ризик не пустить далі.</p>}
    <Err e={error} /><button className="main" disabled={busy || ro}>Створити картку угоди</button><p className="hint">Гроші ніхто не переказує: усі платежі робиш ти на біржі.</p></form></Dialog>;
}

function Calculator() {
  const { st } = useDesk(), s = st.settings, [r, setR] = useState(null), [e, setE] = useState(null);
  const [q, setQ] = useState({ qty: "1000", buy: "", sell: "", fiat: s.base_fiat, sell_fiat: s.base_fiat, transfer: "0" });
  useEffect(() => { if (!num(q.buy.replace(",", ".")) || !num(q.sell.replace(",", "."))) { setR(null); return; } const t = setTimeout(() => api("/calc", "POST", q).then((x) => (setR(x), setE(null)), setE), 200); return () => clearTimeout(t); }, [q, s.costs]);
  const inp = (k, label, hint) => <Field label={label} hint={hint}><input inputMode="decimal" value={q[k]} onChange={(ev) => setQ({ ...q, [k]: ev.target.value })} /></Field>;
  return <Panel title="Калькулятор чистого прибутку"><div className="cols"><div className="grid2">{inp("qty", "Кількість монет")}{inp("transfer", "Комісія мережі, монет", "Якщо продаєш на іншій біржі")}{inp("buy", "Ціна купівлі")}{inp("sell", "Ціна продажу")}
    <Field label="Плачу у"><Select value={q.fiat} onChange={(ev) => setQ({ ...q, fiat: ev.target.value })} options={st.lists.fiats} /></Field><Field label="Отримую у"><Select value={q.sell_fiat} onChange={(ev) => setQ({ ...q, sell_fiat: ev.target.value })} options={st.lists.fiats} /></Field></div>
    <div>{r ? <><Breakdown c={r} fiat={q.fiat} sell={q.sell_fiat} /><p className="hint">Щоб мати {s.min_profit}% чистими, продавай від {f(r.target, q.sell_fiat)}.{!s.costs_confirmed && " Комісії поки типові, впиши свої в «Налаштуваннях»."}</p></> : <p className="muted">Впиши ціни купівлі та продажу.</p>}<Err e={e} /></div></div></Panel>;
}

/** Пошук угоди під валюту, суму і способи оплати. Вибір лишається за парою: за ним шукає і сервер. */
function Find() {
  const { st, ask } = useDesk(), pair = (x) => st.market.find((m) => m.asset === "USDT" && m.fiat === x);
  const [fiat, setFiat] = useState(() => st.market.find((m) => m.asset === "USDT" && m.enabled && m.own.max_amount)?.fiat || st.settings.base_fiat), [pays, setPays] = useState(pair(fiat)?.pays ?? st.settings.payments);
  const pick = (x) => { setFiat(x); setPays(pair(x)?.pays ?? st.settings.payments.filter((p) => st.lists.payments[x].includes(p))); };
  return <Panel title="Знайти угоду"><form className="find" onSubmit={(e) => { const d = formData(e); ask(`Знайди угоду USDT за ${fiat} до ${d.max.replace(/[^\d.,]/g, "")} ${fiat}, оплата${pays.length ? ": " + pays.join(", ") : " будь-яка"}`); }}>
    <Field label="Валюта"><Select value={fiat} onChange={(e) => pick(e.target.value)} options={st.lists.fiats} /></Field><Field label="Сума до"><input key={fiat} name="max" inputMode="decimal" defaultValue={pair(fiat)?.max_amount ?? ""} pattern=".*\d.*" required /></Field>
    <Pays key={"p" + fiat} fiats={[fiat]} value={pays} onChange={setPays} hint="Обери свої банки: через них платиш і отримуєш." /><button className="main">Знайти</button></form></Panel>;
}

const via = (p) => p.length > 0 && <small className="via">{p.slice(0, 3).join(", ")}{p.length > 3 && ` і ще ${p.length - 3}`}</small>;

export function Arbitrage() {
  const { st, go } = useDesk(), [deal, setDeal] = useState(null), [min, setMin] = useState(""), [fx, setFx] = useState("all");
  const rows = st.opps.filter((o) => num(o.calc.net_pct) >= (num(min.replace(",", ".")) || 0) && (fx === "all" || (fx === "cross") === (o.fiat !== o.sell_fiat)));
  return <>
    <Find />
    <div className="bar"><Field label="Прибуток від, %"><input inputMode="decimal" value={min} onChange={(e) => setMin(e.target.value)} placeholder={st.settings.min_profit} /></Field><Field label="Валюти"><Select value={fx} onChange={(e) => setFx(e.target.value)} options={[["all", "Усі пари"], ["same", "В одній валюті"], ["cross", "Між валютами"]]} /></Field></div>
    {rows.length ? <div className="cards">{rows.map((o) => <article key={o.key} className={"opp" + (o.ok ? "" : " blocked")}>
      <header><h3>{pair(o)}</h3><Risk level={o.risk} /></header>
      <div className="flow"><div><small>Купити · {o.ask.venue}</small><b>{f(o.calc.buy_price)} <em>{o.fiat}</em></b><span>{o.ask.nick || "без ніка"}</span>{via(o.pay_from)}</div><i aria-hidden="true">→</i><div><small>Продати · {o.bid.venue}</small><b>{f(o.calc.sell_price)} <em>{o.sell_fiat}</em></b><span>{o.bid.nick || "без ніка"}</span>{via(o.pay_to)}</div></div>
      <div className="big"><strong className={tone(o.calc.net)}>{signed(o.calc.net, o.fiat)}</strong><span>{pct(o.calc.net_pct)} від {money(o.calc.buy_sum, o.fiat)}</span></div>
      <p className="hint">Обсяг обмежує: {o.limited_by}. Якщо ринок піде проти: {signed(o.net_worst, o.fiat)}. Ціни діють ще {left(o.valid_until - st.now)}.</p>
      <Risks items={o.risks.filter((r) => r.level !== "info")} /><button type="button" className={o.ok ? "main" : ""} onClick={() => setDeal(o)}>{o.ok ? "Готую угоду" : "Переглянути"}</button></article>)}</div>
      : <Empty title={st.offers.some((o) => o.fresh) ? "Вигідних пар зараз немає" : "Немає свіжих оголошень"}>{st.offers.some((o) => o.fresh) ? `Після всіх витрат жодна пара не дає твоїх ${min || st.settings.min_profit}%. Це нормально: більшість часу ринок рівний.` : <>Програма не вигадує цін. <button type="button" className="link" onClick={() => go("market")}>Встав оголошення</button> з P2P{PHONE ? "." : " або підключи Bybit P2P API."}</>}</Empty>}
    <Calculator />{deal && <StartDeal o={deal} onClose={() => setDeal(null)} />}
  </>;
}

/* ---------- Сигнали ---------- */
export const Kind = ({ t }) => <span className={"kind " + { "STRONG BUY": "buy", BUY: "buy", "STRONG SELL": "sell", SELL: "sell", "HIGH RISK": "bad", "EXIT TRADE": "exit", "ARBITRAGE OPPORTUNITY": "arb" }[t]}>{t === "ARBITRAGE OPPORTUNITY" ? "ARBITRAGE" : t}</span>;

export function Signals() {
  const { st } = useDesk(), [hold, setHold] = useState(false);
  const rows = st.signals.filter((s) => hold || s.type !== "HOLD");
  return <><div className="bar"><label className="check"><input type="checkbox" checked={hold} onChange={(e) => setHold(e.target.checked)} /><span>Показувати HOLD</span></label></div>
    {rows.length ? <div className="cards">{rows.map((s) => <article key={s.key} className="signal"><header><Kind t={s.type} /><b>{s.asset} · {s.fiat}{s.data.sell_fiat && s.data.sell_fiat !== s.fiat ? " → " + s.data.sell_fiat : ""}</b><Risk level={s.risk} /></header>
      <p>{s.reason}</p>
      <dl>{[["Ринкова ціна", f(s.price)], [s.data.side === "bid" ? "Купити за орієнтиром" : "Ціна купівлі", f(s.buy)], [s.data.side === "ask" ? "Продати за орієнтиром" : "Ціна продажу", f(s.sell)], ["Сума", money(s.size, s.fiat)], [s.data.side ? "Тоді вийшло б" : "Чистими", `${signed(s.net, s.fiat)} (${pct(s.net_pct)})`], ["Упевненість", s.confidence + "%"]].map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
      {s.data.side && <small>Це оцінка за курсом біржі: {s.data.side === "ask" ? "покупця на P2P" : "продавця на P2P"} ще треба знайти.</small>}
      <small className="muted">Створено {clock(s.ts)} · діє ще {left(s.valid_until - st.now)}{s.confidence_why && " · " + s.confidence_why}</small></article>)}</div>
      : <Empty title="Сигналів немає">Сигнал з'являється лише тоді, коли є свіжі P2P-ціни. Без них програма мовчить.</Empty>}
    <p className="hint">Упевненість — це якість даних (звідки ціна, наскільки свіжа, чи відомий контрагент), а не ймовірність заробити.</p></>;
}
