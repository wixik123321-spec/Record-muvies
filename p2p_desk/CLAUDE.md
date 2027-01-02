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
Телефонна версія: те саме ядро в браузері (Pyodide), `phone/` (запуск, сховище, замінники пакетів). Після змін у `desk/`, `phone/` чи `web/src`: `cd web && npm run phone`, вона збирає сайт GitHub Pages у `../docs`. Даних і ключів там немає.
- Панель «Наживо» (`web/src/live.jsx`) бере ціни прямо з браузера: WebSocket `stream.bybit.com` і `data-stream.binance.vision`. Адреси дозволено в CSP (`desk/server.py`). Звичайний REST Bybit блокує США (CloudFront 403), тому з хмарної сесії його не перевірити.
- Оголошення Bybit: `relay/` — сервер у Cloudflare власника (Durable Object, розклад, Web Push), `desk/sources/p2parmy.py` — клієнт. Ключ P2P.Army живе лише на сервері, у програмі тільки його відбиток (`settings.relay`, назовні не віддається). Сирі оголошення не можна викладати публічно: це умова P2P.Army. Тести: `cd relay && npm install && npm test`. P2P.Army віддає помилки з кодом 200 і полем `errText`, а на Bybit трапляються десятки однакових пасток: середину ринку рахуємо лише за досвідченими людьми. Кнопка встановлення бере гілку `relay`, вона має збігатися з папкою `relay/`.
- Жест «потягни донизу»: `web/src/pull.jsx`, що саме оновлює: `Desk.pull` у `desk/core.py`. Запит із ліміту P2P.Army іде, лише коли оголошенням понад 5 хв; нову версію програми ставить `newer` у `web/src/lib.jsx`
