import { useRef, useState } from "react";
import { call, day, Dialog, Err, give, Panel } from "./lib.jsx";

/** Safari тримає дані іконки окремо від вкладки, а дані вкладки стирає після 7 днів без відвідин. Тому спершу іконка. */
export const needInstall = () => navigator.standalone === false && !sessionStorage.getItem("skip-install");

const Logo = () => <img className="logo" src={import.meta.env.BASE_URL + "favicon.svg"} alt="" />;

export function Install({ skip }) {
  return <main className="boot first"><Logo /><h1>Постав P2P Desk на телефон</h1><p>Це займе три дотики. Програма відкриватиметься з іконки, а Safari не зітре твої дані.</p>
    <ol><li>Натисни «Поділитися» <svg viewBox="0 0 24 24" aria-label="квадрат зі стрілкою вгору"><path d="M12 15V3M8 7l4-4 4 4M7 11H5v10h14V11h-2" /></svg>. Якщо кнопки не видно, вона під трьома крапками.</li><li>Прогорни вниз і обери «На початковий екран» (Add to Home Screen).</li><li>Натисни «Додати», закрий цю сторінку й відкрий програму з нової іконки.</li></ol>
    <button type="button" className="link" onClick={() => { sessionStorage.setItem("skip-install", "1"); skip(); }}>Лише подивитися, без встановлення</button>
    <small>Те, що введеш тут без встановлення, в іконці не з'явиться.</small></main>;
}

export function Boot({ err, step }) {
  return <main className="boot first"><Logo /><h1>{err ? "Не вдалося відкрити" : "P2P Desk"}</h1>
    <p role="status">{err ? err.message : step || "Запускаю…"}</p>
    {err ? <><button type="button" className="main" onClick={() => location.reload()}>Спробувати ще раз</button><Files /></> : <><div className="bar-wait" aria-hidden="true"><i /></div><small>Першого разу це довше: програма завантажується на телефон.</small></>}</main>;
}

function Files() {
  const pick = useRef(), [file, setFile] = useState(null), [e, setE] = useState(null), [busy, setBusy] = useState(false);
  const run = async (fn) => { setBusy(true); setE(null); try { await fn(); } catch (x) { setE(x); } finally { setBusy(false); } };
  const save = () => run(async () => {
    const { file: b } = await call("backup");
    if (!b) throw new Error("Даних на цьому телефоні ще немає");
    const d = new Date(), two = (n) => String(n).padStart(2, "0");
    await give(`p2p-desk-${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}.db`, "application/octet-stream", b);
    localStorage.setItem("copy", Date.now() / 1000);
  });
  const load = () => run(async () => { await call("restore", { file: new Uint8Array(await file.arrayBuffer()) }); location.reload(); });
  return <><div className="row"><button type="button" disabled={busy} onClick={save}>Зберегти копію</button><button type="button" disabled={busy} onClick={() => pick.current.click()}>Відновити з копії</button></div>
    <input ref={pick} type="file" hidden onChange={(x) => { setFile(x.target.files[0] || null); x.target.value = ""; }} />{!file && <Err e={e} />}
    {file && <Dialog title="Відновити з копії?" onClose={() => { setFile(null); setE(null); }}><p>Усі поточні дані програми заміняться даними з файлу «{file.name}».</p><Err e={e} /><div className="row"><button type="button" className="main" disabled={busy} onClick={load}>Замінити</button><button type="button" disabled={busy} onClick={() => { setFile(null); setE(null); }}>Скасувати</button></div></Dialog>}</>;
}

export function Copy() {
  const last = Number(localStorage.getItem("copy"));
  return <Panel title="Копія даних"><p className="hint">Дані живуть лише на цьому телефоні. Якщо видалити іконку або загубити телефон, вони зникнуть. Час від часу зберігай копію, наприклад у «Файли» чи iCloud. У ній є імена клієнтів і суми, тому нікому її не надсилай.</p><Files />
    <small>{last ? "Остання копія: " + day(last) : "Копій ще не було"}</small></Panel>;
}
