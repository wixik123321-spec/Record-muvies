/**
 * P2P Desk: посередник між програмою на телефоні та P2P.Army. Живе в ТВОЄМУ безкоштовному акаунті Cloudflare.
 * Навіщо: браузер не може сам звертатися до P2P.Army, а айфон зупиняє програму у фоні.
 * Ключ P2P.Army програма передає сюди один раз, далі він лежить лише тут. Ключів біржі, паролів і доступу до грошей тут немає.
 */
import { DurableObject } from "cloudflare:workers";
import { newKeys, push } from "./push.js";
import { slim, spread } from "./spread.js";

const API = "https://p2p.army/v1/api/get_p2p_order_book", MONTH = 1000, SPARE = 300, V = 2;       // 300 запитів на місяць лишаються для кнопки «Оновити»
const CODE = /^[A-Z0-9]{2,12}$/, fmt = (n, d = 4) => n.toLocaleString("uk-UA", { maximumFractionDigits: d }), month = () => new Date().toISOString().slice(0, 7), sum = (x) => (+x > 0 && +x < 1e9 ? Math.round(+x) : 0);

export class Desk extends DurableObject {
  async used() { return (await this.ctx.storage.get("used:" + month())) || 0; }

  /** amount — лише оголошення, що приймають саме цю суму: для малих сум у загальному списку майже нічого немає. */
  async load(asset, fiat, amount) {
    const sides = [];
    for (const side of ["BUY", "SELL"]) {
      if ((await this.used()) >= MONTH) throw new Error(`Ліміт P2P.Army на цей місяць вичерпано (${MONTH})`);
      await this.ctx.storage.put("used:" + month(), (await this.used()) + 1);
      const r = await fetch(this.env.P2PARMY_API || API, { method: "POST", headers: { "X-APIKEY": await this.ctx.storage.get("key"), "content-type": "application/json" }, body: JSON.stringify({ market: "bybit", asset, fiat, side, limit: 100, ...(amount && { amount }) }), signal: AbortSignal.timeout(15000) })
        .catch(() => { throw new Error("P2P.Army не відповідає. Спробуй за хвилину"); });
      const d = await r.json().catch(() => null);
      const why = String(d?.errText || "").slice(0, 200);                    // помилки приходять із кодом 200 і полем errText
      if (r.status === 401 || r.status === 403 || /apikey/i.test(why)) {
        await this.ctx.storage.delete("good");
        throw new Error("P2P.Army не прийняв ключ. Перевір його в кабінеті P2P.Army і підключи сервер знову");
      }
      if (r.status === 429) throw new Error("P2P.Army просить зачекати: забагато запитів або ліміт вичерпано");
      if (!r.ok || !Array.isArray(d?.ads)) throw new Error(why ? `P2P.Army відповів: ${why}` : `P2P.Army відповів незрозуміло (HTTP ${r.status})`);
      sides.push(d.ads.map((a) => slim(a, side === "SELL")));
    }
    const res = { v: V, asset, fiat, amount, at: Math.floor(Date.now() / 1000), BUY: sides[0], SELL: sides[1] };
    await this.ctx.storage.put({ [`pair:${asset}:${fiat}`]: res, good: true });
    return res;
  }

  /** Перший ключ, який прийняв P2P.Army, закріплює сервер за власником. Одрук ні за ким нічого не закріплює. Далі кожен запит має нести відбиток цього ключа, а змінити ключ може лише той, хто знає старий. */
  async call(path, b, origin) {
    const s = this.ctx.storage, key = await s.get("key"), mine = !!key && same(await token(key), String(b.token || ""));
    if (path === "/setup") {
      const next = String(b.key || "").trim();
      if (!/^[\x21-\x7e]{8,300}$/.test(next)) throw new Error("Це не схоже на ключ P2P.Army");
      if (key && key !== next && !mine && await s.get("good")) throw new Error("Сервер уже підключено з іншим ключем P2P.Army. Введи той самий ключ");
      await s.put("key", next);
      return this.info();
    }
    if (!key) throw new Error("Сервер ще не підключено: введи ключ P2P.Army у програмі");
    if (!mine) throw new Error("Ключ не збігається з тим, що на сервері. Підключи сервер знову");
    if ((await s.get("origin")) !== origin) await s.put("origin", origin);
    if (path === "/load") {
      if (!CODE.test(b.asset) || !CODE.test(b.fiat)) throw new Error("Невідома монета або валюта");
      const old = await s.get(`pair:${b.asset}:${b.fiat}`), amount = sum(b.amount);
      return { pairs: [old?.v === V && old.amount === amount && Date.now() / 1000 - old.at < 60 ? old : await this.load(b.asset, b.fiat, amount)], ...(await this.info()) };     // подвійний дотик не витрачає ліміт
    }
    if (path === "/sync") {
      const list = Array.isArray(b.watches) ? b.watches : b.watch ? [b.watch] : null;
      if (list) {
        const w = list.slice(0, 4).filter((x) => CODE.test(x?.asset) && CODE.test(x?.fiat)).map((x) => ({ asset: x.asset, fiat: x.fiat, amount: sum(x.amount), ...Object.fromEntries(["min_amount", "max_amount", "min_profit", "min_orders", "min_rate", "buy_pct", "sell_pct", "fixed", "ref"].map((k) => [k, +x[k] || 0])), payments: (Array.isArray(x.payments) ? x.payments : []).slice(0, 200).map((p) => String(p).toLowerCase().slice(0, 40)) }));
        if (JSON.stringify(await s.get("watch")) !== JSON.stringify(w)) await s.put("watch", w);
      }
      const pairs = [...(await s.list({ prefix: "pair:" })).values()].filter((p) => p.v === V && p.at > (+b.since || 0))         /* зібране старою версією не має позначок про пастки */;
      return { pairs, ...(await this.info()) };
    }
    if (path === "/push") {
      if (!b.sub) await s.delete("sub");
      else {
        if (!/^https:\/\//.test(b.sub.endpoint) || !b.sub.keys?.p256dh || !b.sub.keys?.auth) throw new Error("Телефон дав неправильну підписку");
        await s.put("sub", { endpoint: b.sub.endpoint, keys: { p256dh: b.sub.keys.p256dh, auth: b.sub.keys.auth } });
        await this.say({ title: "P2P Desk", body: "Сповіщення працюють. Напишу, коли з'явиться вигідна різниця.", tag: "hello" });
      }
      return this.info();
    }
    throw new Error("Невідома дія. Онови сервер");
  }

  async run(path, b, origin) { try { return await this.call(path, b, origin); } catch (e) { return { error: e.message || "Збій сервера" }; } }

  async keys() {
    let k = await this.ctx.storage.get("vapid");
    if (!k) await this.ctx.storage.put("vapid", k = await newKeys());
    return k;
  }

  async info() {
    const s = this.ctx.storage;
    return { v: V, used: await this.used(), month: MONTH, vapid: (await this.keys()).pub, push: !!(await s.get("sub")), last: (await s.get("last")) || null };
  }

  async say(msg) {
    const sub = await this.ctx.storage.get("sub");
    if (!sub) return;
    const code = await push(await this.keys(), sub, await this.ctx.storage.get("origin"), msg);
    if (code === 404 || code === 410) await this.ctx.storage.delete("sub");
    if (code >= 300) throw new Error(`Сповіщення не доставлено (${code})`);
  }

  /** Фонова перевірка за розкладом. Будь-яка невдача потрапляє в last, щоб програма її показала. */
  async check() {
    const s = this.ctx.storage, list = [(await s.get("watch")) || []].flat(), turn = (await s.get("turn")) || 0, at = Math.floor(Date.now() / 1000);
    if (!list.length) return;
    const w = list[turn % list.length], name = `${w.asset} · ${w.fiat}`, last = (text) => s.put("last", { at, text: `${name}. ${text}` });           // пари чекають по черзі: ліміт на місяць один на всіх
    await s.put("turn", (turn + 1) % list.length);
    try {
      if ((await this.used()) >= MONTH - SPARE) return await last("Фонові перевірки зупинено до кінця місяця: ліміт майже вичерпано");
      const p = await this.load(w.asset, w.fiat, w.amount), top = spread(p.BUY, p.SELL, w);
      if (!top || top.pct < w.min_profit) return await last(top ? `Найкраще зараз ${top.pct > 0 ? "+" : "−"}${fmt(Math.abs(top.pct), 2)}%, це менше за твої ${fmt(w.min_profit, 2)}%` : "Підхожих оголошень немає");
      const pay = (p) => (p.length ? ` (${p.slice(0, 3).join(", ")})` : ""), text = `Купити ${fmt(top.buy)} у «${top.from}»${pay(top.payFrom)}, продати ${fmt(top.sell)} «${top.to}»${pay(top.payTo)}, до ${fmt(top.sum, 0)} ${w.fiat}. Відкрий програму й перевір.`, memo = `sent:${w.asset}:${w.fiat}`, was = await s.get(memo), who = top.from + "|" + top.to;
      await last(`+${fmt(top.pct, 2)}%. ${text}`);
      if (was && was.who === who && Math.abs(was.pct - top.pct) < 0.5 && at - was.at < 6 * 3600) return;                 // про те саме двічі не пишемо
      await this.say({ title: `${name}: різниця +${fmt(top.pct, 2)}%`, body: text, tag: "spread" + w.fiat });
      await s.put(memo, { at, who, pct: top.pct });
    } catch (e) { await last(e.message); }
  }
}

const desk = (env) => env.DESK.get(env.DESK.idFromName("one"));
/** Програма знає лише відбиток ключа, не сам ключ. */
const token = async (key) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("p2p-desk:" + key)))].map((x) => x.toString(16).padStart(2, "0")).join("");
const same = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i % (b.length || 1)); return d === 0; };

export default {
  async fetch(req, env) {
    const u = new URL(req.url), out = (d) => Response.json(d, { headers: { "access-control-allow-origin": "*", "cache-control": "no-store" } });
    if (req.method !== "POST") return new Response("P2P Desk: сервер працює.\nСкопіюй адресу цієї сторінки й встав її в програмі: «Безпека й API» → «Автоматичні оголошення».\n", { headers: { "content-type": "text/plain; charset=utf-8" } });
    try {
      const text = await req.text();
      if (text.length > 10000) throw new Error("Завеликий запит");
      let b = null;
      try { b = JSON.parse(text); } catch {}
      if (!b || typeof b !== "object") throw new Error("Незрозумілий запит");
      return out(await desk(env).run(u.pathname, b, u.origin));
    } catch (e) { return out({ error: e.message || "Збій сервера" }); }
  },
  async scheduled(_, env, ctx) { ctx.waitUntil(desk(env).check()); },
};
