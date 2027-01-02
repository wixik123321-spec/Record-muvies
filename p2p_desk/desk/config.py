"""Шляхи, .env і стандартні налаштування."""
import os
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
PHONE = os.environ.get("DESK_PHONE") == "1"          # працює в браузері телефона, без сервера й ключів


def load_env(path: Path = APP / ".env") -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


def data_dir() -> Path:
    p = Path(os.environ.get("DESK_DATA") or Path.home() / ".p2p_desk")
    p.mkdir(parents=True, exist_ok=True, mode=0o700)
    return p


EEA = set("AT BE BG HR CY CZ DK EE FI FR DE GR HU IS IE IT LV LI LT LU MT NL NO PL PT RO SK SI ES SE".split())
EEA_LIMITS = {"Binance": "Binance з літа 2026 обмежив послуги для країн ЄЕЗ, зокрема Польщі, включно з P2P",
              "Bybit": "Bybit переводить клієнтів з ЄЕЗ, зокрема Польщі, на bybit.eu і обмежує старі акаунти"}
STABLE = {"USDT", "USDC", "FDUSD", "DAI", "EURC", "EURI"}
ASSETS = ["USDT", "USDC", "BTC", "ETH", "BNB", "SOL", "XRP", "DOGE", "ADA", "TRX", "LTC", "TON"]
FIATS = ["PLN", "EUR", "USD", "UAH", "GBP", "CZK", "RON", "HUF", "CHF", "SEK", "NOK", "DKK", "TRY"]
RISK_ORDER = ["low", "medium", "high", "critical"]

DEFAULTS = {
    "base_fiat": "PLN",
    "country": "PL",
    "mode": "semi",                 # analysis | semi | auto
    "min_profit": 1.0,              # %, від якого показуємо можливість
    "max_risk": "medium",
    "min_amount": 200.0,            # у базовій валюті; для інших перераховується за курсом
    "max_amount": 5000.0,
    "payments": [],                 # порожньо = будь-які
    "hold_hours": 1.0,              # скільки монета зазвичай «висить» у тебе між купівлею і продажем
    "warn_margin": 0.5,             # %, нижче якого угода «наближається до збитку»
    "costs_confirmed": False,
    "costs": {"buy_fee_pct": 0.2, "sell_fee_pct": 0.2, "bank_buy_fixed": 0, "bank_buy_pct": 0,
              "bank_sell_fixed": 0, "bank_sell_pct": 0, "fx_pct": 0.5, "other_fixed": 0},
    "transfer_fee": {"USDT": 1.5, "USDC": 1.5, "BTC": 0.0001, "ETH": 0.001, "BNB": 0.001, "SOL": 0.01, "XRP": 0.25},
    "max_age_api": 90,              # секунд, поки ціна з API вважається свіжою
    "max_age_user": 900,            # те саме для цін, внесених вручну
    "spot_interval": 15,
    "p2p_interval": 30,
    "min_orders": 50,
    "min_rate": 95.0,
    "bank_month_limit": 30000.0,    # орієнтир обороту через банк за 30 днів, базова валюта
    "platform_ok": {},              # {"Binance": true}: власник підтвердив, що P2P у його акаунті працює
    "c2c_legal": "",                # правова підстава роботи з клієнтами; порожньо = тільки розрахунки
    "claude_model": "",
    "notify": {"opportunity": True, "price": True, "trade": True, "risk": True, "telegram": False},
    "price_alert_pct": 2.0,
    "relay": {},                    # {"url", "token"}: твій сервер для P2P.Army; назовні не віддаємо
}
