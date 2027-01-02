"""У телефонній версії ключів немає зовсім, тож шифрувати нічого. Спроба зберегти ключ зупиняється."""


class InvalidToken(Exception): pass


class Fernet:
    def __init__(self, key): pass

    @staticmethod
    def generate_key(): return b"-"

    def encrypt(self, data): raise ValueError("На телефоні ключі не зберігаються: вони працюють лише у версії для комп'ютера")

    def decrypt(self, blob): raise InvalidToken
