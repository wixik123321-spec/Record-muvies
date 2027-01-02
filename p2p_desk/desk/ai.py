"""Claude (необов'язково): перекладає вільну фразу в одну з команд програми. Цін, угод і клієнтів він не бачить і нічого не рахує."""
import logging
import os
from typing import Literal

from pydantic import BaseModel, ValidationError

from .config import FIATS, PHONE
from .sources.base import SourceError

log = logging.getLogger("desk")
SYSTEM = """You translate one message from the owner of a P2P crypto trading desk into one command of the app. The message may be in Ukrainian, Russian, Polish or English.
Fill only what the message states. Never invent numbers, coins or currencies. If no command fits, use intent "none".
Commands: watch (start monitoring coins), unwatch (stop), scan_all (overview of all coins), best_buy, best_sell (best P2P price), find_arbitrage (buy cheap, resell), cross (arbitrage between two fiat currencies),
clients (match orders between clients), list_profit (opportunities above a percent), recalc (re-evaluate open trades), advise (what to do right now), close_trade (how to close a trade), earn (how much will I earn),
price (exchange price), portfolio (balances), trades (list open trades), help.
assets are tickers such as USDT or BTC. fiats are ISO codes such as PLN."""


class Command(BaseModel):
    intent: Literal["watch", "unwatch", "scan_all", "best_buy", "best_sell", "find_arbitrage", "cross", "clients", "list_profit", "recalc", "advise", "close_trade", "earn", "price", "portfolio", "trades", "help", "none"]
    assets: list[str]
    fiats: list[str]
    percent: float | None
    trade_number: int | None


def status(desk) -> dict:
    if PHONE:
        return {"id": "claude", "name": "Claude: розуміння складних фраз", "role": "Команди розбирає вбудований розбірник", "docs": "https://platform.claude.com/docs", "limits": "", "status": "unavailable", "why": "Є лише у версії для комп'ютера: ключі на телефоні не зберігаються", "last_ok": None, "needs": []}
    key, model = desk.vault.get("ANTHROPIC_API_KEY"), desk.s["claude_model"] or os.environ.get("CLAUDE_MODEL", "")
    try:
        import anthropic  # noqa: F401
        lib = True
    except ImportError:
        lib = False
    miss = [n for n, ok in (("ANTHROPIC_API_KEY", key), ("назва моделі в «Налаштуваннях»", model), ("пакет anthropic (pip install anthropic)", lib)) if not ok]
    return {"id": "claude", "name": "Claude: розуміння складних фраз", "role": "Перекладає вільний текст у команду програми. Отримує лише текст твого повідомлення", "docs": "https://platform.claude.com/docs", "limits": "Платний API. Без нього працює вбудований розбірник команд",
            "status": "inactive" if miss else "ready", "why": "Не вистачає: " + ", ".join(miss) if miss else "", "last_ok": None, "needs": ["ANTHROPIC_API_KEY"]}


async def understand(desk, text: str, client=None) -> dict | None:
    if client is None:
        if status(desk)["status"] != "ready":
            return None
        import anthropic
        client = anthropic.AsyncAnthropic(api_key=desk.vault.get("ANTHROPIC_API_KEY"), timeout=40, max_retries=2)
    import anthropic
    try:
        r = await client.beta.messages.parse(model=desk.s["claude_model"] or os.environ.get("CLAUDE_MODEL", ""), max_tokens=16000, betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                                             output_config={"effort": "low"}, output_format=Command, system=SYSTEM, messages=[{"role": "user", "content": text}])
    except anthropic.AuthenticationError:
        raise SourceError("Claude: ключ не підходить") from None
    except anthropic.NotFoundError:
        raise SourceError("Claude: такої моделі немає, перевір назву в налаштуваннях") from None
    except anthropic.RateLimitError:
        raise SourceError("Claude: вичерпано ліміт запитів, спробуй за хвилину") from None
    except anthropic.APIStatusError as e:
        raise SourceError(f"Claude: помилка HTTP {e.status_code}") from None
    except anthropic.APIConnectionError:
        raise SourceError("Claude: немає зв'язку") from None
    except (ValidationError, ValueError):            # відповідь не за схемою (schema_enforcement_failed)
        log.info("Claude: відповідь не за схемою")
        return None
    if r.stop_reason != "end_turn" or r.parsed_output is None or r.parsed_output.intent == "none":
        return None
    c = r.parsed_output
    return {"intent": c.intent, "assets": [x.upper() for x in c.assets if desk.known(x.upper())], "fiats": [f.upper() for f in c.fiats if f.upper() in FIATS], "pct": c.percent, "trade": c.trade_number,
            "qty": None, "buy": None, "sell": None, "amount": None, "set": {}}
