// Програма працює тут, окремо від екрана. Сервера немає: дані лише в сховищі цього телефона.
import { loadPyodide } from "../../py/314.0.8/pyodide.mjs";

const say = (m, t) => postMessage(m, t || []);
const idb = (mode, fn) => new Promise((ok, no) => {
  const o = indexedDB.open("p2p-desk", 1);
  o.onupgradeneeded = () => o.result.createObjectStore("kv");
  o.onerror = () => no(o.error);
  o.onsuccess = () => {
    const t = o.result.transaction("kv", mode), r = fn(t.objectStore("kv"));
    t.oncomplete = () => { o.result.close(); ok(r.result); };
    t.onabort = t.onerror = () => { o.result.close(); no(t.error); };
  };
});
const read = (k) => idb("readonly", (s) => s.get(k)), write = (k, v) => idb("readwrite", (s) => s.put(v, k));

// Дві відкриті копії затирали б дані одна одній
const alone = () => new Promise((ok, no) => {
  const stop = new AbortController(), t = setTimeout(() => stop.abort(), 4000);
  navigator.locks.request("p2p-desk", { signal: stop.signal }, () => { clearTimeout(t); ok(); return new Promise(() => {}); }).catch(() => no(new Error("Програма вже відкрита в іншій вкладці. Закрий її там і онови цю сторінку.")));
});

const clean = (e) => (/PythonError/.test(e.name) ? e.message.trim().split("\n").pop().replace(/^[\w.]+: /, "") : e.message);

const DIR = new URL("../../py/314.0.8/", import.meta.url).href;
const get = async (url) => {
  const r = await fetch(url).catch(() => null), b = r?.ok && await r.arrayBuffer().catch(() => null);
  if (!b) throw new Error("Не вдалося завантажити програму. Перевір інтернет.");
  return b;
};

let phone, frozen = false;
const engine = (async () => {
  await alone();
  say({ event: "step", text: "Завантажую програму…" });
  // Pyodide мовчки зависає, якщо рушій не завантажився чи не підходить, тому перевіряємо файли самі
  const [zip, wasm] = await Promise.all([get(new URL("desk.zip", import.meta.url)), get(DIR + "pyodide.asm.wasm"), get(DIR + "python_stdlib.zip")]);
  if (!WebAssembly.validate(wasm)) throw new Error("Програма потребує новішої iOS. Онови айфон у «Параметри» → «Загальні» → «Оновлення ПЗ».");
  say({ event: "step", text: "Запускаю…" });
  const late = new Promise((_, no) => setTimeout(no, 60000, new Error("Програма не запустилася вчасно. Спробуй ще раз.")));
  const py = await Promise.race([late, loadPyodide({ indexURL: DIR, env: { DESK_PHONE: "1", DESK_DATA: "/data", HOME: "/home/pyodide" }, stdout: () => {}, stderr: (t) => console.warn(t) })]);
  py.unpackArchive(zip, "zip", { extractDir: "/app" });
  py.runPython("import sys; sys.path[:0] = ['/app/shims', '/app']");
  return py.pyimport("boot");
})();
const ready = engine.then(async (boot) => {
  say({ event: "step", text: "Відкриваю твої дані…" });
  phone = await boot.start(await read("db"), (b) => (frozen ? undefined : write("db", b)), (t) => say({ event: t }));
});
ready.then(() => say({ event: "ready" }), (e) => { console.error(e); say({ event: "fatal", text: clean(e) }); });

const act = {
  async api({ method, path, body }) { await ready; const [status, text] = await phone.call(method, path, body); return { status, text }; },
  async backup() { return { file: await ready.then(() => phone.backup(), () => read("db")) }; },       // база є, навіть якщо програма не відкрилась
  async restore({ file }) {
    (await engine).check(file);
    frozen = true;                                  // далі сторінка перезавантажиться вже з новою базою
    const now = await read("db");
    if (now) await write("before-restore", now);
    await write("db", file);
    return {};
  },
};
onmessage = async ({ data }) => {
  try { const r = await act[data.cmd](data); say({ id: data.id, ...r }); } catch (e) { say({ id: data.id, error: clean(e) }); }
};
