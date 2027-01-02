import assert from "node:assert/strict";
import { test } from "node:test";
import * as ece from "http_ece";
import { createECDH, createPublicKey, randomBytes, verify } from "node:crypto";
import { createServer } from "node:http";
import { newKeys, push, seal, sign } from "../src/push.js";
import { slim, spread, why } from "../src/spread.js";

const c = { min_amount: 200, max_amount: 5000, min_orders: 50, min_rate: 95, buy_pct: 0.2, sell_pct: 0.2, fixed: 0 };
const ad = (user_name, price, o = {}) => ({ user_name, price: String(price), min_fiat: "100", max_fiat: "9000", surplus_amount: "5000", user_orders: 300, user_rate: 99, ...o });

test("телефон розшифрує сповіщення", async () => {
  const me = createECDH("prime256v1"), auth = randomBytes(16); me.generateKeys();
  const body = await seal({ p256dh: me.getPublicKey("base64url"), auth: auth.toString("base64url") }, "привіт, +1,6%");
  assert.equal(ece.decrypt(Buffer.from(body), { version: "aes128gcm", privateKey: me, authSecret: auth.toString("base64url") }).toString(), "привіт, +1,6%");
});
test("підпис VAPID справжній", async () => {
  const k = await newKeys(), h = await sign(k, "https://web.push.apple.com/abc", "https://x.example"), [, t, pub] = /^vapid t=([^,]+), k=(.+)$/.exec(h), [a, b, s] = t.split(".");
  assert.equal(pub, k.pub); assert.equal(JSON.parse(Buffer.from(b, "base64url")).aud, "https://web.push.apple.com");
  const { d, ...open } = k.priv;
  assert.ok(d && verify("sha256", Buffer.from(a + "." + b), { key: createPublicKey({ key: open, format: "jwk" }), dsaEncoding: "ieee-p1363" }, Buffer.from(s, "base64url")));
});
test("сповіщення доходить цілим і з правильними заголовками", async () => {
  const me = createECDH("prime256v1"), auth = randomBytes(16); me.generateKeys();
  let got; const srv = createServer((q, r) => { const c = []; q.on("data", (x) => c.push(x)); q.on("end", () => { got = { h: q.headers, b: Buffer.concat(c) }; r.writeHead(201).end(); }); });
  await new Promise((r) => srv.listen(0, "127.0.0.1", r));
  const sub = { endpoint: `http://127.0.0.1:${srv.address().port}/x`, keys: { p256dh: me.getPublicKey("base64url"), auth: auth.toString("base64url") } };
  assert.equal(await push(await newKeys(), sub, "https://x.example", { title: "USDT" }), 201); srv.close();
  assert.equal(got.h["content-encoding"], "aes128gcm"); assert.ok(got.h.ttl && got.h.authorization.startsWith("vapid t="));
  assert.deepEqual(JSON.parse(ece.decrypt(got.b, { version: "aes128gcm", privateKey: me, authSecret: auth.toString("base64url") })), { title: "USDT" });
});
test("різниця рахується після комісій", () => {
  const r = spread([ad("A", 4.05), ad("B", 4.02)], [ad("C", 4.1), ad("D", 4.08)], c);
  assert.deepEqual([r.from, r.to, r.sum], ["B", "C", 5000]); assert.ok(Math.abs(r.pct - 1.586) < 0.01, String(r.pct));
});
test("пастки, новачки, чужі ліміти й сам із собою не рахуються", () => {
  const sell = [ad("trap", 3.6), ad("new", 4.0, { user_orders: 2 }), ad("tiny", 4.0, { max_fiat: "12" }), ad("me", 4.01), ad("ok", 4.05), ad("x", 4.06), ad("y", 4.06)];
  const r = spread(sell, [ad("me", 4.1), ad("low", 4.07), ad("z", 4.06)], c);
  assert.deepEqual([r.from, r.to], ["me", "low"]);                 // 4,01 → 4,07; «me» → «me» було б більше, але це та сама людина
});
test("порожньо — немає відповіді", () => { assert.equal(spread([], [ad("a", 4)], c), null); });
test("стіна однакових пасток не зсуває середину ринку", () => {
  const traps = Array.from({ length: 30 }, (_, i) => ad("trap" + i, 5.05, { user_orders: 23 })), pros = Array.from({ length: 30 }, (_, i) => ad("pro" + i, 5.05));
  assert.equal(spread([ad("s", 4.15)], [...traps, ad("b", 4.2)], c).to, "b");
  assert.equal(spread([ad("s", 4.15)], [...pros, ad("b", 4.2)], c), null);                          // навіть якщо пастки мають «досвід»
});
test("покупці, що платять із чужих рахунків, відсіюються, заборони продавців — ні", () => {
  for (const t of ["Third-party payment", "might send using friend acc", "may be processed through a partner account", "Working as a  Group.", "accept 3rd party", "оплата от третьих лиц"]) assert.equal(slim({ text: t }, true).why, "third", t);
  for (const t of ["fast payment", "no blik", "ZEN, Revolut only", "", null]) assert.equal(slim({ text: t }, true).why, "", t);
  assert.equal(slim({ text: "No third party payments" }, false).why, "");
  assert.equal(spread([ad("s", 4.1)], [ad("b", 4.2, { why: "third" }), ad("d", 4.15)], c).to, "d");
});
test("гривневі оголошення: відраховані «витрати», чужі картки, лише фірмам", () => {
  const is = (want, buyer, list) => list.forEach((x) => assert.equal(why(x, buyer), want, x));
  is("cost", true, ["Онлайн. При межбанковском переводе банковские расходы около 390-790", "На інші банки витрати становлять близько 390", "Meжбaнк Pacxoды 6О-24О,оплата 2 мин", "комісія ваша повністю", "Якщо є комісія вона на вас"]);
  is("third", true, ["оплачую швидко від дoв осіб", "Иногда оплата от доверенных лиц", "Оплата від 3-х осіб через банківські ліміти", "с карты родственников", "як від 1 так і від 3 особи", "через рахунки наших партнерів", "с карт третьих лиц"]);
  is("firm", true, ["оплата тільки на ФОП або ТОВ квед: 92", "В этом оплата только на ТОВ", "Оплата лише за фоп!"]);
  is("", true, ["С 3 лицами не работаю ! Не перевожу!", "Оплата з картки моно банку", "Не переводжу на картки 3-х осіб", "Плачу без додаткових витрат", "без комиссий, с личной карты", "Мінімум 300 осіб онлайн"]);
  is("", false, ["Третіх осіб не приймаю", "Не від довіреної і не від однофамільців", "ПРИНИМАЮ ТОЛЬКО от первых лиц", "Комісія на вас"]);
  is("third", false, ["оплата на довірену особу", "оплату принимаю на доверенное лицо", "картка моєї дівчини", "можу прийняти на картки родичів"]);
  for (const x of ["sepa instant eur 0.86-0.91 (for USDT amount)", "I WILL PAY IN EURO", "eur", "Оплата в євро"]) assert.deepEqual([why(x, true, "PLN"), why(x, true, "EUR"), why(x, false, "PLN")], ["euro", "", ""], x);
  is("outside", true, ["TG FOR QUESTIONS: @nick", "📲 TG: @nick", "Тг для вопросов:@nick"]); is("", true, ["Neurobank ok", "ТГ немає"]);
  is("outside", false, ["High-volume welcome. WhatsApp: +100"]); is("outside", true, ["Telegram: @someone"]);
});
test("у сповіщенні лише обрані способи", () => {
  const r = spread([ad("s", 4.1, { payment_methods: ["Revolut", "BLIK"] })], [ad("b", 4.2, { payment_methods: ["ZEN", "BLIK"] })], { ...c, payments: ["blik"] });
  assert.deepEqual([r.payFrom, r.payTo], [["BLIK"], ["BLIK"]]);
});
test("лише мої способи оплати", () => {
  const s = [ad("s", 4.1, { payment_methods: ["BLIK"] })], b = [ad("r", 4.2, { payment_methods: ["Revolut"] }), ad("k", 4.15, { payment_methods: ["BLIK", "ZEN"] })];
  assert.equal(spread(s, b, { ...c, payments: ["blik"] }).to, "k"); assert.equal(spread(s, b, c).to, "r");
});
test("рідкий ринок — не обман, а покупці дорожчі за продавців — обман", () => {
  const many = (n, p) => Array.from({ length: n }, (_, i) => ad("x" + p + i, p));
  const r = spread([ad("cheap", 4.25), ...many(5, 4.36)], [ad("top", 4.28), ...many(5, 4.17)], c);
  assert.deepEqual([r.from, r.to], ["cheap", "top"]);
  assert.equal(spread(many(5, 4.1), many(5, 4.3), c), null);
});
test("звичайна ціна від програми: дешевий, але чесний продавець лишається, пастка ні", () => {
  const many = (n, p) => Array.from({ length: n }, (_, i) => ad("x" + p + i, p)), S = [ad("trap", 3.9), ad("cheap", 4.13), ...many(6, 4.37)], B = [ad("trap2", 4.4), ad("top", 4.26), ...many(6, 4.19)];
  const r = spread(S, B, { ...c, ref: 4.184 }); assert.deepEqual([r.from, r.to], ["cheap", "top"]);
  assert.equal(spread(S, B, { ...c, ref: 9 }).from, spread(S, B, c).from);
});
test("баланс біржі — лише за явним вибором", () => {
  const S = [ad("s", 4.1)], B = [ad("bal", 4.2, { payment_methods: ["Balance"] }), ad("bank", 4.18)];
  assert.equal(spread(S, B, { ...c, payments: [] }).to, "bank");
  assert.equal(spread([ad("s", 4.1, { payment_methods: ["BLIK"] })], B, { ...c, payments: ["blik", "balance"] }).to, "bal");
});
