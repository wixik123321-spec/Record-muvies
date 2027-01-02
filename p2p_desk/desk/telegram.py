"""Telegram: лише вихідні сповіщення у твій чат. Команд бот не приймає, тож через нього нічого не натиснути."""
import time

import httpx

from .sources.base import Source, SourceError


class Telegram(Source):
    id, name = "telegram", "Telegram-сповіщення"
    role = "Надсилає важливі події на телефон"
    docs = "https://core.telegram.org/bots/api#sendmessage"
    needs = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")

    async def send(self, text: str) -> None:
        tok, chat = (self.secret(n) for n in self.needs)
        if not tok or not chat:
            raise SourceError("Telegram: не підключено")
        try:                              # адреса містить токен, тому в помилку її не пишемо
            r = await self.desk.http.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": chat, "text": text[:4000]})
        except httpx.HTTPError as e:
            raise self._fail(f"Telegram: немає зв'язку ({type(e).__name__})") from None
        if r.status_code != 200:
            raise self._fail(f"Telegram: HTTP {r.status_code}. Перевір токен, ID чату і чи натиснуто Start у бота")
        self.error, self.last_ok = "", time.time()
