import { useEffect, useState } from "react";
import Chart from "./chart.jsx";
import { api, Check, day, Dialog, Empty, Err, f, Field, formData, give, money, num, Panel, pct, PHONE, Risk, Risks, Select, signed, tone, useAct, useDesk } from "./lib.jsx";
import { Army } from "./army.jsx";
import { Breakdown, Kind, pair } from "./market.jsx";
import { Copy } from "./phone.jsx";

/* ---------- Угоди ---------- */
const STEPS = ["found", "awaiting", "buying", "paid", "received", "ready", "selling", "verifying", "completed"];
const STEP_NAME = { found: "Знайдено", awaiting: "Підтвердження", buying: "Купівля", paid: "Оплачено", received: "Отримано", ready: "До продажу", selling: "Продаж", verifying: "Перевірка", completed: "Готово" };
const ACTION = { awaiting: "Готую угоду", buying: "Починаю купівлю", paid: "Оплачено", received: "Монети отримано", ready: "Готую продаж", selling: "Починаю продаж", verifying: "Покупець оплатив", completed: "Гроші в банку, закрити угоду", cancelled: "Скасувати", disputed: "Суперечка", resume: "Продовжити" };

function Move({ t, step, onClose }) {
  const { act, busy, error } = useAct(), to = step.to, bad = (k) => error?.field === k;
  const submit = (e) => { const raw = formData(e), form = { ...raw }; step.confirm.forEach((c) => (form[c.id] = raw[c.id] === "on")); form.accept_loss = raw.accept_loss === "on"; act(() => api(`/trades/${t.id}/move`, "POST", { to, form }), "Записано").then((r) => r && onClose()); };
  const inp = (k, label, val, hint, mode = "decimal") => <Field label={label} hint={hint} bad={bad(k)}><input name={k} inputMode={mode} defaultValue={val ?? ""} /></Field>;
  return <Dialog title={`№${t.id}: ${ACTION[to]}`} onClose={onClose}><form onSubmit={submit}>
    {to === "buying" && <div className="grid2">{inp("buy_price", `Ціна в ордері, ${t.fiat}`, t.buy_price, "Якщо змінилась, впиши нову")}{inp("qty", `Кількість, ${t.asset}`, t.qty)}</div>}
    {to === "received" && inp("qty", `Скільки прийшло, ${t.asset}`, t.qty)}
    {to === "selling" && <div className="grid2">{inp("sell_price", `Ціна продажу, ${t.sell_fiat}`, t.sell_price, "Нуль: " + f(t.advice.break_even, t.sell_fiat))}{inp("buyer_name", "Ім'я покупця на платформі", t.data.buyer_name, "Для звірки з платежем", "text")}</div>}
    {to === "completed" && <>{inp("buyer_name", "Ім'я покупця на платформі", t.data.buyer_name, "", "text")}{inp("payer_name", "Від кого прийшли гроші (як у банку)", "", "Має збігатися з покупцем", "text")}{inp("amount", `Скільки прийшло, ${t.sell_fiat}`, "", `Має бути ${money(t.calc.sell_sum_local, t.sell_fiat)}`)}</>}
    {to === "cancelled" && t.data.invested && inp("refund", `Скільки повернулося, ${t.fiat}`, "", `Було вкладено ${money(t.data.invested, t.fiat)}`)}
    {step.confirm.map((c) => <Check key={c.id} name={c.id}>{c.text}</Check>)}
    {to === "selling" && bad("accept_loss") && <Check name="accept_loss">Погоджуюсь на збиток</Check>}
    <Field label={to === "disputed" ? "Що сталося" : "Примітка"} bad={bad("note")}><input name="note" maxLength={300} /></Field>
    <Err e={error} /><button className={to === "cancelled" || to === "disputed" ? "danger" : "main"} disabled={busy}>{ACTION[to]}</button></form></Dialog>;
}

function Trade({ t }) {
  const [step, setStep] = useState(null), a = t.advice, cur = t.status === "disputed" ? t.data.before_dispute : t.status, at = STEPS.indexOf(cur), ev = t.data.eval;
  return <article className="trade">
    <header><div><small>№{t.id} · {{ p2p: "P2P", client: "Клієнти", manual: "Вручну" }[t.kind]}</small><h2>{pair(t)}</h2></div><span className={"state " + t.status}>{t.label}</span><Risk level={t.risk} /></header>
    <ol className="steps" aria-label="Етапи">{STEPS.map((s, i) => <li key={s} className={i < at ? "done" : i === at ? "now" : ""} aria-current={i === at ? "step" : undefined}>{STEP_NAME[s]}</li>)}</ol>
    <div className="cols wide"><div>
      <p className="eyebrow">Зроблено</p><p>{a.done}</p>
      <p className="eyebrow">Зробити зараз</p><ol>{a.now.map((s, i) => <li key={i}>{s}</li>)}</ol>
      <div className="row">{t.flow.map((s) => <button type="button" key={s.to} className={s.to === "cancelled" || s.to === "disputed" ? "" : "main"} onClick={() => setStep(s)}>{ACTION[s.to]}</button>)}</div>
      <p className="eyebrow">Потім</p><p>{a.next}</p>
      <p className="eyebrow">Якщо ринок змінився</p><p className={ev?.state === "loss" ? "down" : ev?.state === "near" ? "warn" : ""}>{a.market}</p>
      <p className="eyebrow">Як вийти безпечно</p><p>{a.exit}</p>
    </div><div>
      <Breakdown c={t.calc} fiat={t.fiat} sell={t.sell_fiat} />
      <dl className="sum"><div><dt>Коли продавати</dt><dd>{a.when_sell}</dd></div><div><dt>Не дешевше</dt><dd>{f(a.break_even, t.sell_fiat)}</dd></div>{ev?.price && <div><dt>Ціна зараз</dt><dd>{f(ev.price, t.sell_fiat)}{ev.net && <> · <span className={tone(ev.net)}>{signed(ev.net, t.fiat)}</span></>}</dd></div>}</dl>
      <p className="eyebrow">Ризики, що лишились</p>{a.risks.length ? <Risks items={a.risks} /> : <p className="muted">Помітних немає.</p>}
    </div></div>
    {step && <Move t={t} step={step} onClose={() => setStep(null)} />}</article>;
}

function NewTrade({ onClose }) {
  const { st } = useDesk(), { act, busy, error } = useAct(), b = st.settings.base_fiat;
  return <Dialog title="Угода вручну" onClose={onClose}><form onSubmit={(e) => { const d = formData(e); act(() => api("/trades", "POST", d), "Картку створено").then((r) => r && onClose()); }}><div className="grid2">
    <Field label="Монета"><Select name="asset" options={st.lists.assets} /></Field><Field label="Кількість"><input name="qty" inputMode="decimal" required /></Field><Field label="Купую за"><Select name="fiat" defaultValue={b} options={st.lists.fiats} /></Field><Field label="Ціна купівлі"><input name="buy" inputMode="decimal" required /></Field>
    <Field label="Продаю за"><Select name="sell_fiat" defaultValue={b} options={st.lists.fiats} /></Field><Field label="Ціна продажу"><input name="sell" inputMode="decimal" required /></Field><Field label="Продавець"><input name="seller" /></Field><Field label="Покупець"><input name="buyer" /></Field><Field label="Біржа"><input name="venue" defaultValue="Binance" /></Field></div>
    <Err e={error} /><button className="main" disabled={busy}>Створити</button></form></Dialog>;
}

export function Trades() {
  const { st, go } = useDesk(), [add, setAdd] = useState(false);
  return <><div className="bar"><button type="button" onClick={() => setAdd(true)}>Угода вручну</button></div>
    {st.trades.length ? st.trades.map((t) => <Trade key={t.id} t={t} />) : <Empty title="Активних угод немає">Обери пару в <button type="button" className="link" onClick={() => go("arbitrage")}>«Арбітраж»</button> і натисни «Готую угоду», або створи вручну.</Empty>}
    {add && <NewTrade onClose={() => setAdd(false)} />}</>;
}

/* ---------- Клієнти ---------- */
function ClientForm({ c, onClose }) {
  const { st } = useDesk(), { act, busy, error } = useAct();
  const submit = (e) => { const d = formData(e), kyc = Object.fromEntries(st.kyc.map((k) => [k.id, d[k.id] === "on"])); act(() => api("/clients" + (c.id ? "/" + c.id : ""), c.id ? "PATCH" : "POST", { ...d, kyc, blocked: d.blocked === "on" }), "Збережено").then((r) => r && onClose()); };
  return <Dialog title={c.id ? c.name : "Новий клієнт"} onClose={onClose}><form onSubmit={submit}><div className="grid2"><Field label="Ім'я"><input name="name" defaultValue={c.name} required /></Field><Field label="Контакт"><input name="contact" defaultValue={c.contact} /></Field>
    <Field label="Власник рахунку (як у банку)" hint="З цим ім'ям звіряється платіж"><input name="payer_name" defaultValue={c.payer_name} /></Field><Field label="Країна"><input name="country" maxLength={2} defaultValue={c.country} placeholder="PL" /></Field></div>
    <fieldset><legend>Перевірка клієнта (KYC/AML)</legend>{st.kyc.map((k) => <Check key={k.id} name={k.id} defaultChecked={c.kyc?.[k.id]}>{k.text}</Check>)}</fieldset>
    <Field label="Нотатки" hint="Не зберігай тут номери документів чи карток"><textarea name="notes" rows={2} defaultValue={c.notes} /></Field><Check name="blocked" defaultChecked={!!c.blocked}>Заблокувати: з цим клієнтом не працюю</Check>
    <Err e={error} /><button className="main" disabled={busy}>Зберегти</button></form></Dialog>;
}

export function Clients() {
  const { st, go } = useDesk(), { act, busy, error } = useAct(), [edit, setEdit] = useState(null), open = st.requests.filter((r) => r.status === "open" || r.status === "matched");
  return <>
    {!st.legal_ok && <div className="banner"><p>Поки це лише розрахунок. Купувати й продавати криптовалюту для клієнтів у ЄС — послуга, на яку потрібен дозвіл CASP (MiCA). Якщо маєш правову підставу, впиши її.</p><button type="button" onClick={() => go("security")}>Безпека й API</button></div>}
    <Err e={error} />
    <Panel title="Зустрічні заявки">{st.matches.length ? <div className="cards">{st.matches.map((m) => <article key={m.key} className={"opp" + (m.risk === "critical" ? " blocked" : "")}><header><h3>{pair(m)}</h3><Risk level={m.risk} /></header>
      <div className="flow"><div><small>Продає</small><b>{f(m.seller.price)} <em>{m.fiat}</em></b><span>{m.seller.name}</span></div><i aria-hidden="true">→</i><div><small>Купує</small><b>{f(m.buyer.price)} <em>{m.sell_fiat}</em></b><span>{m.buyer.name}</span></div></div>
      <div className="big"><strong className={tone(m.calc.net)}>{signed(m.calc.net, m.fiat)}</strong><span>моя маржа, {pct(m.calc.net_pct)}</span></div>
      <ol><li>Купую {f(m.calc.qty, m.asset)} у клієнта «{m.seller.name}» за власні {money(m.pay_seller, m.fiat)} зі свого рахунку.</li><li>Продаю їх клієнту «{m.buyer.name}», отримую {money(m.get_buyer, m.sell_fiat)} на свій рахунок.</li></ol><Risks items={m.risks} />
      <button type="button" className={m.risk === "critical" ? "" : "main"} disabled={busy || num(m.calc.net) <= 0} onClick={() => act(() => api("/trades", "POST", { match: m.key }), "Картку угоди створено").then((r) => r && go("trades"))}>Створити угоду</button></article>)}</div>
      : <Empty title="Збігів немає">Додай заявку «продає» одного клієнта і «купує» іншого на ту саму монету.</Empty>}</Panel>
    <div className="cols"><Panel title="Клієнти" right={<button type="button" onClick={() => setEdit({})}>Додати</button>}>{st.clients.length ? <ul className="list">{st.clients.map((c) => <li key={c.id}><button type="button" className="link strong" onClick={() => setEdit(c)}>{c.name}</button><span className={c.blocked ? "down" : c.verified ? "up" : "warn"}>{c.blocked ? "✕ заблоковано" : c.verified ? "✓ перевірено" : `! лишилось перевірити: ${c.missing.length}`}</span></li>)}</ul> : <p className="muted">Ще нікого.</p>}</Panel>
      <Panel title="Заявки">{st.clients.length > 0 && <form className="grid2" onSubmit={(e) => { const d = formData(e), el = e.currentTarget; act(() => api("/requests", "POST", { ...d, payments: d.payments.split(/,\s*/).filter(Boolean) }), "Заявку додано").then((r) => r && el.reset()); }}>
        <Field label="Клієнт"><Select name="client_id" options={st.clients.map((c) => [c.id, c.name])} /></Field><Field label="Хоче"><Select name="side" options={[["sell", "продати"], ["buy", "купити"]]} /></Field><Field label="Монета"><Select name="asset" options={st.lists.assets} /></Field><Field label="Валюта"><Select name="fiat" defaultValue={st.settings.base_fiat} options={st.lists.fiats} /></Field>
        <Field label="Кількість"><input name="qty" inputMode="decimal" required /></Field><Field label="Ціна"><input name="price" inputMode="decimal" required /></Field><Field label="Оплата"><input name="payments" placeholder="BLIK, SEPA" /></Field><div className="end"><button className="main" disabled={busy}>Додати заявку</button></div></form>}
        {open.length ? <ul className="list">{open.map((r) => <li key={r.id}><span><b>{r.name}</b> {r.side === "sell" ? "продає" : "купує"} {f(r.qty, r.asset)} по {f(r.price, r.fiat)}</span>{r.status === "matched" ? <small>в угоді №{r.trade_id}</small> : <button type="button" className="icon" aria-label="Закрити заявку" onClick={() => act(() => api("/requests/" + r.id, "DELETE"))}>✕</button>}</li>)}</ul> : <p className="muted">{st.clients.length ? "Відкритих заявок немає." : "Спершу додай клієнта."}</p>}</Panel></div>
    <p className="hint">Схема прозора: дві окремі угоди на власні гроші. Програма не дозволяє переказувати гроші одного клієнта іншому, приймати платежі від третіх осіб і закривати угоду за скриншотом.</p>
    {edit && <ClientForm c={edit} onClose={() => setEdit(null)} />}</>;
}

/* ---------- Портфель ---------- */
export function Portfolio() {
  const { st } = useDesk(), { act, busy, error } = useAct(), p = st.portfolio, [bal, setBal] = useState(null), acc = st.sources.find((s) => s.id === "binance_account");
  return <><dl className="kpis">{[["Капітал", money(p.total, p.base)], ["Вільно", money(p.available, p.base)], ["В угодах", money(p.locked, p.base)], ["Зароблено", signed(p.realized, p.base), tone(p.realized)]].map(([k, v, c]) => <div key={k}><dt>{k}</dt><dd className={c}>{v}</dd></div>)}</dl>
    {p.unknown.length > 0 && <p className="hint">Без оцінки (немає свіжої ціни): {p.unknown.join(", ")}.</p>}
    <div className="cols"><Panel title="Залишки">{p.rows.length ? <table><thead><tr><th>Валюта</th><th className="n">Кількість</th><th className="n">Вартість</th></tr></thead><tbody>{p.rows.map((r) => <tr key={r.currency}><td>{r.currency}</td><td className="n">{f(r.amount)}</td><td className="n">{money(r.value, p.base)}</td></tr>)}</tbody></table> : <p className="muted">Порожньо. Впиши, скільки грошей і монет маєш для торгівлі.</p>}</Panel>
      <Panel title="Поповнити або зняти"><form onSubmit={(e) => { const d = formData(e), el = e.currentTarget; act(() => api("/ledger", "POST", d), "Записано").then((r) => r && el.reset()); }}><div className="grid2"><Field label="Валюта або монета"><input name="currency" defaultValue={p.base} required maxLength={12} /></Field><Field label="Сума" hint="З мінусом, якщо забираєш"><input name="amount" inputMode="text" required /></Field></div><Field label="Примітка"><input name="note" /></Field><Err e={error} /><button className="main" disabled={busy}>Записати</button></form><p className="hint">Це облік у програмі. На біржі чи в банку нічого не відбувається.</p></Panel></div>
    <Panel title="Зароблено за весь час">{p.curve.length > 1 ? <Chart label="Накопичений прибуток" unit={p.base} gap={1e12} series={[{ name: "Прибуток", color: "var(--s1)", pts: p.curve.map(([t, v]) => [t, num(v)]) }]} /> : <p className="muted">Графік з'явиться після двох закритих угод.</p>}</Panel>
    {!PHONE && <Panel title="Баланси Binance">{acc.status === "inactive" ? <p className="muted">Не підключено. Потрібен ключ лише для читання, його вводять у «Безпека й API».</p> : <><button type="button" disabled={busy} onClick={() => act(() => api("/binance/balances")).then((r) => r && setBal(r))}>Показати</button>{bal && <ul className="list">{Object.entries(bal).map(([k, v]) => <li key={k}><span>{k}</span><b>{f(v)}</b></li>)}</ul>}</>}</Panel>}</>;
}

/* ---------- Історія ---------- */
const ST = { found: "Знайдено", completed: "Завершено", cancelled: "Скасовано", disputed: "Суперечка" };
export function History() {
  const { st } = useDesk(), { act, busy, error } = useAct(), [d, setD] = useState(null), [v, setV] = useState("trades"), acc = st.sources.find((s) => s.id === "binance_account");
  const load = () => api("/history").then(setD);
  useEffect(() => { load(); }, [st.now]);
  const T = ({ head, rows }) => rows.length ? <div className="scroll tall"><table><thead><tr>{head.map((h) => <th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody></table></div> : <p className="muted">Записів немає.</p>;
  const views = { trades: "Угоди", events: "Етапи", ledger: "Рух грошей", ...(PHONE ? {} : { imported: "Ордери Binance" }), signals: "Сигнали", audit: "Журнал дій" };
  return <><div className="tabs" role="tablist">{Object.entries(views).map(([k, n]) => <button type="button" role="tab" aria-selected={v === k} key={k} className={v === k ? "on" : ""} onClick={() => setV(k)}>{n}</button>)}</div>
    <Panel right={["trades", "ledger", "imported", "audit"].includes(v) && (PHONE ? <button type="button" disabled={busy} onClick={() => act(async () => { await give(v + ".csv", "text/csv", await api(`/export/${v}.csv`)); })}>Зберегти CSV</button> : <a className="button" href={`/api/export/${v}.csv`} download>Завантажити CSV</a>)} title={views[v]}>
      {v === "imported" && <div className="row"><button type="button" disabled={busy || acc.status === "inactive"} onClick={() => act(() => api("/sync/binance", "POST", {})).then(load)}>Імпортувати за 90 днів</button>{acc.status === "inactive" && <small className="muted">Потрібен ключ Binance лише для читання</small>}<Err e={error} /></div>}
      {!d ? <p className="muted">Завантажую…</p> : v === "trades" ? <T head={["№", "Пара", "Кількість", "Купівля", "Продаж", "Стан", "Результат", "Закрито"]} rows={d.trades.map((t) => [t.id, pair(t), f(t.qty), f(t.buy_price), f(t.sell_price), ST[t.status] || "Активна", t.net ? <span className={tone(t.net)}>{signed(t.net, t.fiat)}</span> : "—", t.closed ? day(t.closed) : "—"])} />
        : v === "events" ? <T head={["Час", "Угода", "Етап", "Примітка"]} rows={d.events.map((e) => [day(e.ts), "№" + e.trade_id, (STEP_NAME[e.src] || ST[e.src] || "") + " → " + (STEP_NAME[e.dst] || ST[e.dst] || e.dst), e.note])} />
        : v === "ledger" ? <T head={["Час", "Сума", "Причина"]} rows={d.ledger.map((e) => [day(e.ts), <span className={tone(e.amount)}>{(num(e.amount) > 0 ? "+" : "") + f(e.amount, e.currency)}</span>, e.reason])} />
        : v === "imported" ? <T head={["Час", "Тип", "Кількість", "Ціна", "Сума", "Контрагент", "Стан"]} rows={d.imported.map((o) => [day(o.ts), o.side === "BUY" ? "Купівля" : "Продаж", f(o.qty, o.asset), f(o.price, o.fiat), money(o.total, o.fiat), o.nick, o.status])} />
        : v === "signals" ? <T head={["Час", "Сигнал", "Пара", "Чистими", "Причина"]} rows={d.signals.map((s) => [day(s.ts), <Kind t={s.type} />, s.asset + " · " + s.fiat, `${s.key?.startsWith("px:") ? "за орієнтиром " : ""}${signed(s.net, s.fiat)} (${pct(s.net_pct)})`, s.reason])} />
        : <T head={["Час", "Дія", "Деталі"]} rows={d.audit.map((a) => [day(a.ts), a.action, a.detail])} />}</Panel></>;
}

/* ---------- Налаштування ---------- */
const COSTS = [["buy_fee_pct", "Комісія платформи за купівлю, %"], ["sell_fee_pct", "Комісія платформи за продаж, %"], ["bank_buy_fixed", "Банк за мій переказ, фіксовано"], ["bank_buy_pct", "Банк за мій переказ, %"], ["bank_sell_fixed", "Банк за отримання, фіксовано"], ["bank_sell_pct", "Банк за отримання, %"], ["fx_pct", "Втрати на обміні валют, %"], ["other_fixed", "Інші витрати на угоду"]];
export function Settings() {
  const { st } = useDesk(), { act, busy, error } = useAct(), s = st.settings, b = s.base_fiat;
  const save = (e) => {
    const d = formData(e), N = (k) => num(String(d[k]).replace(/\s/g, "").replace(",", "."));
    const p = { base_fiat: d.base_fiat, country: d.country.toUpperCase(), mode: d.mode, max_risk: d.max_risk, payments: d.payments.split(/,\s*/).filter(Boolean), claude_model: d.claude_model ?? s.claude_model, costs_confirmed: d.costs_confirmed === "on", costs: Object.fromEntries(COSTS.map(([k]) => [k, N(k)])), transfer_fee: Object.fromEntries(Object.keys(s.transfer_fee).map((k) => [k, N("tf_" + k)])), notify: Object.fromEntries(Object.keys(s.notify).map((k) => [k, d["n_" + k] === "on"])) };
    for (const k of ["min_profit", "min_amount", "max_amount", "warn_margin", "hold_hours", "min_orders", "min_rate", "bank_month_limit", "price_alert_pct", "spot_interval", "p2p_interval", "max_age_api"]) if (k in d) p[k] = N(k);
    p.max_age_user = N("max_age_user") * 60;
    act(() => api("/settings", "PATCH", p), "Налаштування збережено");
  };
  const n = (k, label, hint, v = s[k]) => <Field label={label} hint={hint} bad={error?.message.startsWith(k + ":")}><input name={k} inputMode="decimal" defaultValue={v} required /></Field>;
  return <form className="settings" onSubmit={save} key={JSON.stringify(s)}>
    <Panel title="Режим роботи"><div className="modes">{[["analysis", "Аналіз", "Лише дивиться на ринок. Угоди не створює."], ["semi", "Напівавтомат", "Готує розрахунок і кроки. Кожну дію підтверджуєш ти."], ...(PHONE ? [] : [["auto", "Автоматизація", "Те саме, плюс сам оновлює історію ордерів Binance. Гроші не рухає."]])].map(([v, t, h]) => <label key={v}><input type="radio" name="mode" value={v} defaultChecked={s.mode === v} /><b>{t}</b><span>{h}</span></label>)}</div></Panel>
    <Panel title="Умови угод"><div className="grid3"><Field label="Моя валюта"><Select name="base_fiat" defaultValue={b} options={st.lists.fiats} /></Field><Field label="Країна акаунта біржі (KYC)" hint="Від неї залежать обмеження бірж"><input name="country" defaultValue={s.country} maxLength={2} required /></Field><Field label="Макс. ризик"><Select name="max_risk" defaultValue={s.max_risk} options={[["low", "Низький"], ["medium", "Середній"], ["high", "Високий"]]} /></Field>
      {n("min_profit", "Мін. чистий прибуток, %")}{n("min_amount", `Сума угоди від, ${b}`)}{n("max_amount", `Сума угоди до, ${b}`)}{n("hold_hours", "Скільки триває угода, год", "Для оцінки ризику ціни")}{n("warn_margin", "Попередити, коли лишилось, %")}<Field label="Способи оплати" hint="Через кому. Порожньо: будь-які"><input name="payments" defaultValue={s.payments.join(", ")} list="pays" /><datalist id="pays">{st.lists.payments.map((p) => <option key={p}>{p}</option>)}</datalist></Field></div></Panel>
    <Panel title="Мої витрати"><p className="hint">Стандартні цифри приблизні. Подивись справжні комісії у своєму акаунті й банку, впиши їх і постав позначку.</p><div className="grid3">{COSTS.map(([k, l]) => <Field key={k} label={l}><input name={k} inputMode="decimal" defaultValue={s.costs[k]} required /></Field>)}</div>
      <h3>Комісія мережі за переказ між біржами, у монетах</h3><div className="grid4">{Object.entries(s.transfer_fee).map(([k, v]) => <Field key={k} label={k}><input name={"tf_" + k} inputMode="decimal" defaultValue={v} required /></Field>)}</div><Check name="costs_confirmed" defaultChecked={s.costs_confirmed}>Це мої справжні комісії</Check></Panel>
    <Panel title="Захист"><div className="grid3">{n("min_orders", "Мін. ордерів у контрагента")}{n("min_rate", "Мін. виконання, %")}{n("bank_month_limit", `Орієнтир обороту через банк за 30 днів, ${b}`, "Твій власний ліміт обережності")}</div></Panel>
    <Panel title="Оновлення даних"><div className="grid4">{n("spot_interval", "Біржові ціни, раз на, с")}{!PHONE && n("p2p_interval", "P2P через API, раз на, с")}{!PHONE && n("max_age_api", "Ціна з API дійсна, с")}{n("max_age_user", "Вставлена ціна дійсна, хв", "", s.max_age_user / 60)}</div></Panel>
    <Panel title="Сповіщення"><div className="grid3">{[["opportunity", "Нові й зниклі можливості"], ["price", "Різкі зміни ціни"], ["trade", "Етапи угод"], ["risk", "Ризики та збитки"], ...(PHONE ? [] : [["telegram", "Дублювати в Telegram"]])].map(([k, l]) => <Check key={k} name={"n_" + k} defaultChecked={s.notify[k]}>{l}</Check>)}{n("price_alert_pct", "Різка зміна ціни, %")}</div></Panel>
    {!PHONE && <Panel title="Claude (необов'язково)"><Field label="Назва моделі" hint="Потрібна лише разом із ключем Claude API. Без неї команди розбирає сама програма."><input name="claude_model" defaultValue={s.claude_model} /></Field></Panel>}
    <div className="savebar"><Err e={error} /><button className="main" disabled={busy}>Зберегти</button></div></form>;
}

/* ---------- Безпека й API ---------- */
const STATE = { on: ["✓", "увімкнено", "up"], off: ["○", "не підключено", "muted"], error: ["!", "помилка", "warn"], never: ["✕", "не запитую", "muted"] };
const SRC = { active: ["✓", "працює", "up"], ready: ["○", "готове", "muted"], error: ["!", "помилка", "warn"], inactive: ["○", "неактивне", "muted"], unavailable: ["✕", "недоступне", "muted"] };
const KEYS = [["Binance, лише читання", ["BINANCE_API_KEY", "BINANCE_API_SECRET"], "Binance → API Management → створити ключ, лишити тільки «Enable Reading», додати свою IP-адресу. Ключ із торгівлею чи виведенням програма видалить."], ["Bybit P2P", ["BYBIT_API_KEY", "BYBIT_API_SECRET"], "Працює лише для акаунтів зі статусом P2P-рекламодавця (General Advertiser)."], ["Telegram-бот", ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"], "Створи бота в @BotFather, натисни в ньому Start, впиши токен та ID свого чату."], ["Claude API", ["ANTHROPIC_API_KEY"], "Платно. Також впиши назву моделі в «Налаштуваннях»."]];
export function Security() {
  const { st } = useDesk(), { act, busy, error } = useAct(), [which, setWhich] = useState(null), sec = Object.fromEntries(st.secrets.map((s) => [s.name, s]));
  return <>
    <Panel title="Мої підтвердження">{["Binance", "Bybit"].map((v) => <Check key={v} checked={!!st.settings.platform_ok[v]} onChange={(e) => act(() => api("/settings", "PATCH", { platform_ok: { [v]: e.target.checked } }))}>P2P на {v} працює в моєму акаунті й дозволений для моєї країни ({st.settings.country})</Check>)}
      <form onSubmit={(e) => { const d = formData(e); act(() => api("/settings", "PATCH", d), "Збережено"); }}><Field label="Правова підстава роботи з клієнтами" hint="Наприклад номер дозволу CASP або висновок юриста. Порожньо: модуль «Клієнти» лише рахує."><input name="c2c_legal" defaultValue={st.settings.c2c_legal} maxLength={300} key={st.settings.c2c_legal} /></Field><button disabled={busy}>Зберегти</button></form></Panel>
    <Army />
    {PHONE && <Copy />}
    <Panel title="Які доступи потрібні">{st.permissions.map((g) => <div key={g.id} className="perm"><h3><b>{g.id}</b>{g.title}</h3>{g.items.map((i) => <div key={i.name}><span className={"st " + STATE[i.state][2]}><i aria-hidden="true">{STATE[i.state][0]}</i>{STATE[i.state][1]}</span><div><b>{i.name}</b><p>{i.why}. {i.rights}.</p></div></div>)}</div>)}</Panel>
    {!PHONE && <Panel title="Ключі"><p className="hint">Зберігаються зашифрованими на цьому комп'ютері й назад не показуються. Ніколи не вводь сюди seed-фразу, пароль або код 2FA: програмі вони не потрібні.</p>
      {KEYS.map(([name, ks, help], gi) => <form key={name} className="keys" onSubmit={(e) => { const d = formData(e), el = e.currentTarget; setWhich(gi); act(() => api("/secrets", "POST", d)).then((r) => r && el.reset()); }}><h3>{name}</h3><p className="hint">{help}</p>
        <div className="grid2">{ks.map((k) => <Field key={k} label={k} hint={sec[k].set ? `Збережено ${sec[k].hint}` : ""}><input name={k} type="password" autoComplete="off" spellCheck={false} placeholder={sec[k].set ? "Введи новий, щоб замінити" : ""} /></Field>)}</div>
        {which === gi && <Err e={error} />}<div className="row"><button disabled={busy}>Зберегти</button>{ks.some((k) => sec[k].set && !sec[k].from_env) && <button type="button" className="danger" disabled={busy} onClick={() => { setWhich(gi); act(async () => { for (const k of ks) await api("/secrets/" + k, "DELETE"); return true; }, "Доступ відкликано"); }}>Відкликати</button>}
          {name === "Telegram-бот" && ks.every((k) => sec[k].set) && <button type="button" disabled={busy} onClick={() => { setWhich(gi); act(() => api("/telegram/test", "POST", {})); }}>Надіслати тест</button>}</div></form>)}</Panel>}
    <Panel title="Джерела даних"><div className="perm">{st.sources.map((s) => <div key={s.id}><span className={"st " + SRC[s.status][2]}><i aria-hidden="true">{SRC[s.status][0]}</i>{SRC[s.status][1]}</span><div><b>{s.name}</b><p>{s.role}.{s.why && " " + s.why + "."}{s.limits && " " + s.limits + "."} <a href={s.docs} target="_blank" rel="noreferrer">Документація</a></p></div></div>)}</div></Panel></>;
}
