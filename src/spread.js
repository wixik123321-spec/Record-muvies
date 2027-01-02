/** Чи є зараз різниця, яку варто показати. Та сама логіка, що в програмі, але без жодних порад: рішення приймається вже в програмі. */
const median = (a) => { const s = a.toSorted((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/** Покупець, який сам пише про чужі рахунки: гроші прийдуть не від нього, а це шахрайство або заблокований рахунок. Продавці такі слова зазвичай пишуть як заборону, тому їх не чіпаємо. */
const THIRD = /(third|3\s?rd)[\s-]*part|friend|partner\W+account|team\W+member|as\W+(a\W+)?group|other\W+account|трет(ь|і)|друга|друзів|партн[её]р|osób trzecich|trzeci|znajom/i;

/** Лише те, що потрібно програмі: тексти оголошень великі, далі сервера вони не йдуть. */
export const slim = (a, buyer) => ({ adv_id: a.adv_id, user_name: a.user_name || "", price: a.price, surplus_amount: a.surplus_amount, min_fiat: a.min_fiat, max_fiat: a.max_fiat, payment_methods: a.payment_methods || [], user_orders: a.user_orders, user_rate: a.user_rate, updated_at: a.updated_at, third: buyer && THIRD.test(a.text || "") });

/** sellers — де ти купуєш, buyers — кому продаєш. Ціни, що відстають від середини ринку більш як на 3%, — майже завжди пастка.
 *  Середину беремо за досвідченими людьми: шахраї ставлять десятки однакових оголошень, тому звичайна середина зсувається до них. */
export function spread(sellers, buyers, c) {
  const pick = (ads, best) => {
    const all = ads.map((a) => ({ nick: a.user_name || "", price: +a.price, lo: +a.min_fiat || 0, hi: Math.min(+a.max_fiat || Infinity, +a.surplus_amount ? a.surplus_amount * a.price : Infinity), pays: a.payment_methods || [], third: a.third, n: +a.user_orders || 0, rate: +a.user_rate || 0 })).filter((a) => a.price > 0);
    const good = all.filter((a) => a.n >= c.min_orders && a.rate >= c.min_rate), mid = good.length && median(good.map((a) => a.price));
    return Object.assign(good.filter((a) => !a.third && (!c.payments?.length || a.pays.some((p) => c.payments.includes(p.toLowerCase()))) && Math.abs(a.price / mid - 1) <= 0.03).sort((x, y) => best * (x.price - y.price)), { mid });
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
