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
const PAYEE = [RegExp(`(?<!${L})на\\s+(${L}+\\s+){0,2}(дов[іе]р${L}*н|родич|родств|друга|знаком)|картк?${L}*\\s+(моє|мое|родич|родств|друга|дівчин|девушк)`)], OUTSIDE = /whats\s?app|t\.me\/|telegram\s*[:@]|viber/i;

/** Чому це оголошення не показувати: third, cost, firm, outside або порожньо. */
export function why(text, buyer) {
  const t = text || "", f = fold(t), hit = ([a, b]) => a.test(b ? t : f) || !!b?.test(f);
  if (OUTSIDE.test(t)) return "outside";
  if (!buyer) return hit(PAYEE) ? "third" : "";
  return Object.keys(RULES).find((k) => hit(RULES[k])) || "";
}

/** Лише те, що потрібно програмі: тексти оголошень великі, далі сервера вони не йдуть. */
export const slim = (a, buyer) => { const w = why(a.text, buyer); return { adv_id: a.adv_id, user_name: a.user_name || "", price: a.price, surplus_amount: a.surplus_amount, min_fiat: a.min_fiat, max_fiat: a.max_fiat, payment_methods: a.payment_methods || [], user_orders: a.user_orders, user_rate: a.user_rate, updated_at: a.updated_at, why: w }; };

/** sellers — де ти купуєш, buyers — кому продаєш. Ціни, що відстають від середини ринку більш як на 3%, — майже завжди пастка.
 *  Середину беремо за досвідченими людьми: шахраї ставлять десятки однакових оголошень, тому звичайна середина зсувається до них. */
export function spread(sellers, buyers, c) {
  const pick = (ads, best) => {
    const all = ads.map((a) => ({ nick: a.user_name || "", price: +a.price, lo: +a.min_fiat || 0, hi: Math.min(+a.max_fiat || Infinity, +a.surplus_amount ? a.surplus_amount * a.price : Infinity), pays: a.payment_methods || [], why: a.why, n: +a.user_orders || 0, rate: +a.user_rate || 0 })).filter((a) => a.price > 0);
    const good = all.filter((a) => a.n >= c.min_orders && a.rate >= c.min_rate), mid = good.length && median(good.map((a) => a.price));
    return Object.assign(good.filter((a) => !a.why && (!c.payments?.length || a.pays.some((p) => c.payments.includes(p.toLowerCase()))) && Math.abs(a.price / mid - 1) <= 0.03).sort((x, y) => best * (x.price - y.price)), { mid });
  };
  const from = pick(sellers, 1), to = pick(buyers, -1);
  if (!from.length || !to.length || Math.abs(to.mid / from.mid - 1) > 0.04) return null;               // середини двох боків так не розходяться: хтось із них фальшивий
  let top = null;
  for (const a of from) for (const b of to) {
    const lo = Math.max(a.lo, b.lo, c.min_amount), sum = Math.min(a.hi, b.hi, c.max_amount);
    if (sum < lo || a.nick === b.nick) continue;
    const pct = ((sum / a.price) * b.price * (1 - c.sell_pct / 100) - sum * (1 + c.buy_pct / 100) - c.fixed) / sum * 100;
    if (!top || pct > top.pct) top = { buy: a.price, from: a.nick, payFrom: a.pays, sell: b.price, to: b.nick, payTo: b.pays, sum, pct };
  }
  return top;
}
