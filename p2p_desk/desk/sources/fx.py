"""Курси валют: НБП (таблиця A, раз на робочий день) + ЄЦБ через Frankfurter як запасний варіант."""
from decimal import Decimal

from ..money import dec
from .base import Source


class Nbp(Source):
    id, name = "nbp", "НБП: офіційні курси валют"
    role = "Конвертація PLN, EUR, USD, UAH та інших. Без ключа"
    docs = "https://api.nbp.pl/en.html"
    limits = "Курс оновлюється раз на робочий день: це орієнтир, а не курс твого банку"

    async def rates(self) -> tuple[dict[str, Decimal], str]:
        t = (await self.req("GET", "https://api.nbp.pl/api/exchangerates/tables/A/", params={"format": "json"})).json()[0]
        return {"PLN": Decimal(1), **{r["code"]: dec(r["mid"]) for r in t["rates"]}}, "НБП " + t["effectiveDate"]


class Ecb(Source):
    id, name = "ecb", "ЄЦБ (Frankfurter): запасні курси"
    role = "Вмикається, якщо НБП не відповідає"
    docs = "https://frankfurter.dev"

    async def rates(self) -> tuple[dict[str, Decimal], str]:
        t = (await self.req("GET", "https://api.frankfurter.dev/v1/latest", params={"base": "EUR"})).json()
        pln = dec(t["rates"]["PLN"])
        return {"EUR": pln, "PLN": Decimal(1), **{k: pln / dec(v) for k, v in t["rates"].items() if k != "PLN"}}, "ЄЦБ " + t["date"]
