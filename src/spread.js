/** Чи є зараз різниця, яку варто показати. Та сама логіка, що в програмі, але без жодних порад: рішення приймається вже в програмі. */
const median = (a) => { const s = a.toSorted((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/** Умови з тексту оголошення, через які гроші або прибуток несправжні. Дехто ховає слова від фільтрів: «Pacxoды 18О-6ОО» латинськими літерами, тому спершу зводимо схожі літери до кирилиці. */
const LOOK = { a: "а", b: "в", c: "с", e: "е", h: "н", i: "і", k: "к", m: "м", o: "о", p: "р", t: "т", x: "х", y: "у" };
const fold = (t) => t.toLowerCase().replace(/[abcehikmoptxy]/g, (c) => LOOK[c]).replace(/['ʼ’`]/g, "");
const L = "[а-яіїєґё]", NO = `(?!${L}*[\\s-]*(осіб|особ|лиц)?${L}*[\\s,:-]*не\\s)`;
const RULES = {
  /** Покупець платить не зі свого рахунку: це шахрайство або заблокований банком переказ. */
  third: [/(third|3\s?rd)[\s-]*part|friend|partner\W+account|team\W+member|as\W+(a\W+)?group|other\W+account|osób trzecich|trzeci|znajom/i,
    RegExp(`(?<!(на|даних|данных)\\s(${L}+\\s)?)(трет(ь|і)${NO}|(?<!\\d)3\\s*-?\\s*(х|ти|іх|их)?\\s*(осіб|особ|лиц)${NO})|друга|друзів|партн[её]р|дов[іе]р${L}*н|дов\\s*\\.?\\s*ос[оі]б|родич|родств`)],
  /** Покупець відніме від твоїх грошей «банківські витрати»: ціна гарна лише на вигляд. */
  cost: [/deduct|(transfer|bank)\s+(fee|charge|cost)s?\s+(on|by|from)\s+(you|seller)/i, RegExp(`(?<!без\\s(${L}+\\s)?)(витрат|расход)|комі?и?сс?${L}*\\s+(вона\\s+|она\\s+)?(ваша|на\\s+вас|[зс]\\s+вас)`)],
  /** Платить лише на рахунок фірми або підприємця. */
  firm: [RegExp(`квед|(тільки|только|лише|лишь|виключно|исключительно)[^.!\\n]{0,45}(?<!${L})(тов|фоп|ооо)(?!${L})`)],
};
/** Продавець просить платити на чужу картку або виманює за межі біржі. */
const PAYEE = [RegExp(`(?<!${L})на\\s+(${L}+\\s+){0,2}(дов[іе]р${L}*н|родич|родств|друга|знаком)|картк?${L}*\\s+(моє|мое|родич|родств|друга|дівчин|девушк)`)], OUTSIDE = /whats\s?app|t\.me\/|telegram\s*[:@]|viber|(?<![a-zа-яіїє])(tg|тг)(?![a-zа-яіїє])[^@\n]{0,30}@\w/iu;
/** Ціна в злотих чи гривнях, а платить євро: справжній курс буде інший. */
const EURO = /(?<![a-z])euros?(?![a-z])|(?<![a-z])eur(?![a-z])|💶|(?<![а-яіїє])(євро|евро)(?![а-яіїє])/iu;

/** Чому це оголошення не показувати: third, cost, firm, euro, outside або порожньо. */
export function why(text, buyer, fiat = "EUR") {
  const t = text || "", f = fold(t), hit = ([a, b]) => a.test(b ? t : f) || !!b?.test(f);
  if (OUTSIDE.test(t)) return "outside";
  if (!buyer) return hit(PAYEE) ? "third" : "";
  return Object.keys(RULES).find((k) => hit(RULES[k])) || (fiat !== "EUR" && EURO.test(t) ? "euro" : "");
}

/** Лише те, що потрібно програмі: тексти оголошень великі, далі сервера вони не йдуть. */
export const slim = (a, buyer) => { const w = why(a.text, buyer, a.fiat); return { adv_id: a.adv_id, user_name: a.user_name || "", price: a.price, surplus_amount: a.surplus_amount, min_fiat: a.min_fiat, max_fiat: a.max_fiat, payment_methods: a.payment_methods || [], user_orders: a.user_orders, user_rate: a.user_rate, updated_at: a.updated_at, why: w }; };

/** sellers — де ти купуєш, buyers — кому продаєш. Ціни, вигідніші за звичайну більш як на 3%, — майже завжди пастка.
 *  Звичайну ціну (ref) надсилає програма: вона знає курс. Якщо її немає або вона застаріла, беремо середину боку за досвідченими людьми:
 *  шахраї ставлять десятки однакових оголошень, тому середина за всіма зсувається до них. */
export function spread(sellers, buyers, c) {
  const mine = (a) => (c.payments?.length ? a.pays.filter((p) => c.payments.includes(p.toLowerCase())) : a.pays.filter((p) => p !== "Balance"));                  // Balance — баланс біржі, не банк: лише за явним вибором
  const known = (ads) => ads.map((a) => ({ nick: a.user_name || "", price: +a.price, lo: +a.min_fiat || 0, hi: Math.min(+a.max_fiat || Infinity, +a.surplus_amount ? a.surplus_amount * a.price : Infinity), pays: a.payment_methods || [], why: a.why, n: +a.user_orders || 0, rate: +a.user_rate || 0 }))
    .filter((a) => a.price > 0 && a.n >= c.min_orders && a.rate >= c.min_rate);
  const S = known(sellers), B = known(buyers);
  if (!S.length || !B.length) return null;
  const sm = median(S.map((a) => a.price)), bm = median(B.map((a) => a.price)), gap = bm / sm - 1;
  if (gap > 0.04 || gap < -0.1) return null;                            // покупці разом не платять на 4% більше, ніж просять продавці: хтось фальшивий. Навпаки буває: це просто рідкий ринок
  const ref = Math.abs(c.ref / ((sm + bm) / 2) - 1) <= 0.06 ? c.ref : 0, ok = (a) => !a.why && (mine(a).length || (!c.payments?.length && !a.pays.length));
  const from = S.filter((a) => ok(a) && a.price >= (ref || sm) * 0.97), to = B.filter((a) => ok(a) && a.price <= (ref || bm) * 1.03);
  let top = null;
  for (const a of from) for (const b of to) {
    const lo = Math.max(a.lo, b.lo, c.min_amount), sum = Math.min(a.hi, b.hi, c.max_amount);
    if (sum < lo || a.nick === b.nick) continue;
    const pct = ((sum / a.price) * b.price * (1 - c.sell_pct / 100) - sum * (1 + c.buy_pct / 100) - c.fixed) / sum * 100;
    if (!top || pct > top.pct) top = { buy: a.price, from: a.nick, payFrom: mine(a), sell: b.price, to: b.nick, payTo: mine(b), sum, pct };
  }
  return top;
}
