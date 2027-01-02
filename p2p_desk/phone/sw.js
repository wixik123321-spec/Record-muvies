// Тримає програму на телефоні, щоб відкривалась швидко й без інтернету. Ціни біржі ніколи не кешує.
const V = "%V%", FILES = %FILES%;
self.addEventListener("install", (e) => e.waitUntil((async () => {
  const c = await caches.open(V);
  for (const f of FILES) {                                  // рушій беремо з попередньої версії, щоб не качати знову
    const old = f.startsWith("py/") && await caches.match(f);
    await (old ? c.put(f, old) : c.add(new Request(f, { cache: /^(py|app|assets)\//.test(f) ? "default" : "reload" })));
  }
  await self.skipWaiting();
})()));
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("p2p-") && k !== V) await caches.delete(k);
  await self.clients.claim();
})()));
// Сповіщення від твого сервера приходить, навіть коли програма закрита
self.addEventListener("push", (e) => { let m = {}; try { m = e.data.json(); } catch {} e.waitUntil(self.registration.showNotification(m.title || "P2P Desk", { body: m.body || "Відкрий програму", tag: m.tag, icon: "icon-180.png" })); });
self.addEventListener("notificationclick", (e) => { e.notification.close(); e.waitUntil((async () => {
  const w = (await self.clients.matchAll({ type: "window" }))[0];
  return w ? w.focus() : self.clients.openWindow("./#market");
})()); });
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  if (e.request.mode === "navigate") {                      // спершу свіжа сторінка, без інтернету — збережена
    e.respondWith(fetch(e.request, { signal: AbortSignal.timeout(6000) }).then((r) => (r.ok ? r : Promise.reject())).catch(async () => (await caches.match("./")) || Response.error()));
  } else e.respondWith(caches.match(e.request, { ignoreSearch: true }).then((r) => r || fetch(e.request)));
});
