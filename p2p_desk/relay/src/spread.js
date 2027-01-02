/** Чи є зараз різниця, яку варто показати. Та сама логіка, що в програмі, але без жодних порад: рішення приймається вже в програмі. */
const median = (a) => { const s = a.toSorted((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/** sellers — де ти купуєш, buyers — кому продаєш. Ціни, що відстають від середини ринку більш як на 3%, — майже завжди пастка, їх не рахуємо. */
export function spread(sellers, buyers, c) {
  const pick = (ads, best) => {
    const all = ads.map((a) => ({ nick: a.user_name || "", price: +a.price, lo: +a.min_fiat || 0, hi: Math.min(+a.max_fiat || Infinity, +a.surplus_amount ? a.surplus_amount * a.price : Infinity), n: +a.user_orders || 0, rate: +a.user_rate || 0 })).filter((a) => a.price > 0);
    if (!all.length) return [];
    const mid = median(all.map((a) => a.price));
    return all.filter((a) => a.n >= c.min_orders && a.rate >= c.min_rate && Math.abs(a.price / mid - 1) <= 0.03).sort((x, y) => best * (x.price - y.price));
  };
  let top = null;
  for (const a of pick(sellers, 1)) for (const b of pick(buyers, -1)) {
    const lo = Math.max(a.lo, b.lo, c.min_amount), sum = Math.min(a.hi, b.hi, c.max_amount);
    if (sum < lo || a.nick === b.nick) continue;
    const pct = ((sum / a.price) * b.price * (1 - c.sell_pct / 100) - sum * (1 + c.buy_pct / 100) - c.fixed) / sum * 100;
    if (!top || pct > top.pct) top = { buy: a.price, from: a.nick, sell: b.price, to: b.nick, sum, pct };
  }
  return top;
}
