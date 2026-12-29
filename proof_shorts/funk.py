"""Свой бит в стиле «бразильского фонка» (funk / montagem) — самый трендовый фонк в Shorts и TikTok 2025–2026:
130 BPM, перегруженный 808-бас-кик в ритме funk carioca (3+3+2), клэп на 2 и 4, «тамборзан»-перкуссия,
высокая «колокольная» мелодия, вокальные чопы «ай» (формантный синтез) и ковбелл.
Без сэмплов и чужой музыки — всё синтезируется, поэтому трек свободен от авторских прав.
Длина — целое число тактов, ролик зацикливается без шва.

python3 funk.py OUT.wav [тактов=6] [bpm=130] [seed=5] [вариант=0]   (вариант 0/1/2: другая тональность, хук и чопы)
"""
import sys

import numpy as np

from phonk import SR, _f, clap, cowbell, hat, put, save


def kick808(freq, dur):
    """Бас-кик «мандела̃о»: щелчок + падение тона + очень сильный перегруз (основа бразильского фонка)."""
    t = np.arange(int(dur * SR)) / SR
    f = freq * (1 + 3.0 * np.exp(-t * 38))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    x = np.tanh(x * 6.0)                                   # жёсткий клиппинг — «рваный» бас как в montagem
    x = _f(x, "low", 2600)
    a, r = int(0.002 * SR), int(0.02 * SR)
    x[:a] *= np.linspace(0, 1, a)
    x[-r:] *= np.linspace(1, 0, r)
    return x


def tom(rng, freq):
    """«Тамборзан»: короткий тональный удар с шумом — фирменная перкуссия funk carioca."""
    t = np.arange(int(0.18 * SR)) / SR
    x = np.sin(2 * np.pi * np.cumsum(freq * (1 + 0.6 * np.exp(-t * 50))) / SR) * np.exp(-t * 22)
    return x + _f(rng.standard_normal(len(t)), "band", [300, 2500]) * np.exp(-t * 60) * 0.35


def bell(freq, dur):
    """Высокий «колокольчик» (FM): яркая атака и короткий хвост — мелодия-хук."""
    t = np.arange(int(dur * SR)) / SR
    mod = 2.4 * np.exp(-t * 9) * np.sin(2 * np.pi * freq * 3.5 * t)
    x = np.sin(2 * np.pi * freq * t + mod) * (np.exp(-t * 7) * 0.8 + 0.2 * np.exp(-t * 2))
    x += 0.35 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 14)
    a = int(0.002 * SR)
    x[:a] *= np.linspace(0, 1, a)
    return x


def vox(freq, dur, vowel="a"):
    """Вокальный чоп без слов: импульсы голосовых связок через форманты гласной (а / э / о)."""
    F = {"a": [(800, 80, 1.0), (1150, 90, 0.5), (2900, 120, 0.25)],
         "e": [(500, 70, 1.0), (1750, 100, 0.45), (2500, 120, 0.3)],
         "o": [(450, 70, 1.0), (800, 80, 0.6), (2830, 120, 0.15)]}[vowel]
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = freq * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t)) * (1 - 0.06 * np.clip(t / dur, 0, 1))   # вибрато + спад
    ph = np.cumsum(f0) / SR
    src = 2 * (ph % 1) - 1                                  # пила ≈ голосовой источник
    x = sum(g * _f(src, "band", [fc - bw, fc + bw]) for fc, bw, g in F)
    env = np.minimum(1, t / 0.012) * np.exp(-t * 5)
    return np.tanh(x * env * 3)


def funk(bars=6, bpm=130, seed=5, variant=0):
    rng = np.random.default_rng(seed)
    s16 = 60 / bpm / 4
    n = int(round(bars * 16 * s16 * SR))
    tail = int(1.5 * SR)                                    # хвосты последних ударов переносим в начало — цикл без щелчка
    drums, bass, lead, voc = (np.zeros(n + tail) for _ in range(4))
    A1 = 55.0                                               # ля минор
    roots = [0, 0, -4, -2, 0, -2]                           # i – i – VI – VII – i – VII (последний ведёт в первый)
    hook = [(0, 24), (2, 22), (3, 24), (6, 19), (8, 20), (10, 19), (11, 15), (14, 17)]   # полутона от A1
    hook2 = [(0, 24), (2, 22), (3, 24), (6, 27), (8, 24), (10, 22), (12, 20), (14, 19)]
    if variant == 1:                                        # фа-диез минор, «тревожный» хук с малой секундой
        A1 = 55.0 * 2 ** (-3 / 12)
        roots = [0, 0, 1, 1, 0, -2]                         # i – i – bII – bII – i – VII (фригийский оттенок)
        hook = [(0, 24), (1, 25), (3, 24), (6, 19), (7, 20), (8, 19), (10, 15), (12, 17), (14, 19)]
        hook2 = [(0, 24), (1, 25), (3, 27), (6, 25), (8, 24), (10, 20), (11, 19), (14, 17)]
    if variant == 2:                                        # соль минор, «взлетающий» хук: i – i – III – iv – i – VII
        A1 = 55.0 * 2 ** (-2 / 12)
        roots = [0, 0, 3, 5, 0, -2]
        hook = [(0, 24), (3, 27), (6, 26), (8, 24), (10, 19), (12, 22), (14, 24)]
        hook2 = [(0, 24), (3, 27), (6, 31), (8, 29), (10, 27), (12, 26), (14, 22)]
    for b in range(bars):
        t0 = b * 16 * s16
        r = roots[b]
        last = b == bars - 1
        # бас-кик funk carioca: 3+3+2 (шаги 0, 3, 6) + 10; в чётных тактах ещё «подхват» на 13
        hits = [0, 3, 6, 10] + ([13] if b % 2 else [])
        if last:
            hits = [0, 3, 6, 8, 10, 12, 14]                 # сбивка перед повтором
        for i, st in enumerate(hits):
            nxt = hits[i + 1] if i + 1 < len(hits) else 16
            semi = r + (12 if st in (10, 13) else 0)
            put(bass, kick808(A1 * 2 ** (semi / 12), min(nxt - st, 3) * s16), t0 + st * s16, 1.0)
        for st in (4, 12):
            put(drums, clap(rng), t0 + st * s16, 0.6)
        if b % 2:
            put(drums, clap(rng), t0 + 15 * s16, 0.25)
        for st in (2, 7, 9, 14):                            # тамборзан
            put(drums, tom(rng, 180 if st in (2, 9) else 140), t0 + st * s16, 0.32)
        for st in range(0, 16, 2):
            put(drums, hat(rng), t0 + st * s16, 0.14 if st % 4 else 0.09)
        put(drums, hat(rng, True), t0 + 14 * s16, 0.1)
        # хук: колокольчик в 2 октавы + ковбелл в унисон для «фонкового» звона
        for st, semi in (hook if b % 2 == 0 else hook2):
            f = A1 * 2 ** ((semi + 12) / 12)
            put(lead, bell(f, 0.32), t0 + st * s16, 0.8)
            put(lead, bell(f * 2, 0.2), t0 + st * s16, 0.25)
            put(lead, cowbell(f / 2, 0.3), t0 + st * s16, 0.3)
        # вокальные чопы «ай» / «э» / «о» — на сильные доли, в тактах 3–6 гуще
        chops = [(0, "a", 12), (6, "e", 15)] if b < 2 else [(0, "a", 12), (3, "o", 12), (6, "e", 15), (10, "a", 10)]
        for st, v, semi in chops:
            put(voc, vox(A1 * 2 ** ((semi + r) / 12) * 2, 0.22 if st else 0.32, v), t0 + st * s16, 0.55)
    lead = lead + 0.3 * np.roll(_f(lead, "low", 5000), int(3 * s16 * SR))    # эхо хука на 3/16
    for bus in (drums, bass, lead, voc):
        bus[:tail] += bus[n:]
    drums, bass, lead, voc = (bus[:n] for bus in (drums, bass, lead, voc))
    duck = 1 - 0.5 * np.clip(np.abs(_f(bass, "low", 8)) * 3, 0, 1)
    mix = _f(drums * 0.9 + bass * 0.62 + lead * 0.62 * duck + voc * 0.4 * duck, "high", 30)
    mix = np.tanh(mix * 1.4)                               # общий «перегруз» — громко и жирно, как в трендовых треках
    return mix / (np.max(np.abs(mix)) + 1e-9) * 0.9


if __name__ == "__main__":
    a = sys.argv[1:]
    x = funk(int(a[1]) if len(a) > 1 else 6, float(a[2]) if len(a) > 2 else 130, int(a[3]) if len(a) > 3 else 5,
             int(a[4]) if len(a) > 4 else 0)
    save(a[0], x)
    print(a[0], f"{len(x) / SR:.3f} с")
