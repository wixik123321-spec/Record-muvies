# P2P Desk

Особиста програма для P2P-арбітражу. Коли власник питає про ціни, можливості, угоди чи прибуток, відповідай через програму, а не з пам'яті:

    .venv/bin/python -m desk ask "Що зараз найвигідніше зробити?"     (Windows: .venv\Scripts\python)

Правила:
- Числа бери лише з відповіді програми. Немає свіжих оголошень — так і кажи.
- Ніколи не проси в чаті ключі, паролі, коди 2FA чи seed-фрази. Ключі вводять у вкладці «Безпека й API».
- Не додавай виклики, які переказують гроші, підтверджують платежі чи відпускають монети. Не використовуй недокументовані ендпоїнти бірж.
- Дані власника лежать у `~/.p2p_desk`, у git їх не клади. Репозиторій публічний.

Код: `desk/money.py` (розрахунок), `arbitrage.py` (пари), `risk.py`, `signals.py`, `trades.py` (етапи угоди), `clients.py`, `commands.py` (мова), `core.py` (цикл), `sources/` (біржі), `server.py`, `web/src`.
Нова біржа: клас `Source` у `desk/sources/` з методом `offers(asset, fiat)`, потім додай його в `Desk.__init__` і `refresh`.
Тести: `pip install -r requirements-dev.txt`, `python -m pytest`, живі джерела `python -m pytest -m live`. Після змін у `web/src`: `cd web && npm install && npm run build`.
