import { useState } from "react";
import { api, day, Dialog, Err, f, Field, formData, Panel, PHONE, useAct, useDesk } from "./lib.jsx";

const bytes = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));

const DEPLOY = "https://deploy.workers.cloudflare.com/?url=https://github.com/wixik123321-spec/Record-muvies/tree/relay";          // гілка relay = вміст папки relay: назв зі скісною рискою Cloudflare не розуміє

/** Дозвіл питаємо лише після дотику: інакше айфон відмовляє мовчки. */
async function subscribe(vapid) {
  if (!("Notification" in window) || !("PushManager" in window)) throw new Error("Сповіщення працюють лише в програмі, відкритій з іконки на екрані «Додому»");
  if ((await Notification.requestPermission()) !== "granted") throw new Error("Айфон не дозволив сповіщення. Увімкни їх: «Параметри» → «Сповіщення» → «P2P Desk»");
  const reg = await navigator.serviceWorker.ready, old = await reg.pushManager.getSubscription();
  if (old) await old.unsubscribe();                                     // підписка могла лишитися від іншого сервера
  return (await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: bytes(vapid) })).toJSON();
}

export function Army() {
  const { st } = useDesk(), a = st.army, { act, busy, error } = useAct(), [off, setOff] = useState(false), [key, setKey] = useState(""), [show, setShow] = useState(false), k = key.replace(/\s+/g, "");
  if (!a.on) return <Panel title="Автоматичні оголошення"><p className="hint">Оголошення Bybit може збирати P2P.Army. Це сторонній сервіс, не Bybit; безкоштовно він дає 1000 запитів на місяць. Ключ програма передасть твоєму серверу і в себе не збереже.</p>
    <ol><li>Зареєструйся на <a href="https://p2p.army/en/p2p-api" target="_blank" rel="noreferrer">P2P.Army</a>, обери тариф Free і скопіюй ключ.</li><li><a href={DEPLOY} target="_blank" rel="noreferrer">Створи свій безкоштовний сервер</a> у Cloudflare: увійди, дозволь доступ до GitHub і натисни Deploy. Потім відкрий там Domains, увімкни Production і скопіюй адресу з цього рядка: вона закінчується на workers.dev.</li><li>Встав адресу й ключ сюди.</li></ol>
    <form onSubmit={(e) => { const d = formData(e); act(() => api("/army/connect", "POST", d)); }}><Field label="Адреса сервера"><input name="url" inputMode="url" autoCapitalize="none" autoCorrect="off" spellCheck={false} placeholder="https://….workers.dev" required /></Field>
      <Field label="Ключ P2P.Army" hint="Не пароль від біржі. Пароль, коди й seed-фразу сюди не вводь."><input name="key" className={show ? "" : "secret"} value={key} onChange={(e) => setKey(e.target.value)} autoComplete="off" autoCapitalize="none" autoCorrect="off" spellCheck={false} required /></Field>
      <div className="row">{navigator.clipboard?.readText && <button type="button" onClick={() => navigator.clipboard.readText().then((t) => setKey(t.trim()), () => {})}>Вставити ключ</button>}<button type="button" onClick={() => setShow(!show)}>{show ? "Сховати" : "Показати"}</button>{k && <small className="muted">Символів: {k.length}, закінчується на {k.slice(-4)}</small>}</div><Err e={error} />
      {/не прийняв ключ/.test(error?.message) && <p className="hint">Сервер працює, не підійшов саме ключ. Відкрий P2P.Army, скопіюй ключ кнопкою копіювання й звір кількість символів і кінець. Айфон міг сам підставити сюди збережений пароль.</p>}<button className="main" disabled={busy}>{busy ? "Підключаю…" : "Підключити"}</button></form></Panel>;
  return <Panel title="Автоматичні оголошення" right={<small className={a.error ? "down" : "up"}>{a.error ? "Є проблема" : "Працює"}</small>}>
    {a.error && <p className="err">{a.error}</p>}
    {a.v === 1 && <p className="err">Сервер старої версії: у гривнях він не шукає, бо не бачить пасток у тексті оголошень. Його треба оновити.</p>}
    <p>{a.last ? `Остання перевірка у фоні, ${day(a.last.at)}: ${a.last.text}` : "Перша перевірка у фоні буде протягом двох годин, удень."}</p>
    <p className="hint">Раз на дві години, з ранку до вечора, сервер сам перевіряє {a.pairs.length > 1 ? "по черзі " : ""}{a.pairs.map((p) => `${p.asset} за ${p.fiat} до ${f(p.max_amount, "", 0)}`).join(", ") || "нічого: усі пари вимкнено"}{a.month && `. Витрачено запитів цього місяця: ${a.used} з ${a.month}`}. Умови бере з «Налаштувань»: сума, мінімальний прибуток, комісії, досвід людини.</p>
    <Err e={error} /><div className="row">{PHONE && a.vapid && (a.push ? <button type="button" disabled={busy} onClick={() => act(() => api("/army/push", "POST", { sub: null }), "Сповіщення вимкнено")}>Вимкнути сповіщення</button> : <button type="button" className="main" disabled={busy} onClick={() => act(async () => api("/army/push", "POST", { sub: await subscribe(a.vapid) }), "Зараз прийде перше сповіщення")}>Увімкнути сповіщення</button>)}
      <button type="button" className="danger" disabled={busy} onClick={() => setOff(true)}>Відключити</button></div>
    {off && <Dialog title="Відключити P2P.Army?" onClose={() => setOff(false)}><p>Оголошення звідти зникнуть, сповіщення припиняться. Підключити знову можна тим самим ключем.</p><div className="row"><button type="button" className="danger" disabled={busy} onClick={() => act(() => api("/army", "DELETE"), "Відключено").then((r) => r && setOff(false))}>Відключити</button><button type="button" onClick={() => setOff(false)}>Скасувати</button></div></Dialog>}</Panel>;
}
