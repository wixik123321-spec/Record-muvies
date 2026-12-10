"""Свой фонк-бит в духе drift phonk: ковбелл-мелодия, дисторшн-808, клэп, быстрые хэты, тёмный пэд.
Без сэмплов и чужой музыки — всё синтезируется, поэтому трек свободен от авторских прав.
Длина — целое число тактов, поэтому ролик зацикливается без шва.

python3 phonk.py OUT.wav [тактов=6] [bpm=144] [seed=7]
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
MINOR = [0, 2, 3, 5, 7, 8, 10]


def _f(x, kind, f):
    return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)


def cowbell(freq, dur):
    """808-ковбелл: два квадрата с отношением ≈ 1,48, полосовой фильтр, быстрый спад + хвост."""
    t = np.arange(int(dur * SR)) / SR
    sq = lambda f: np.sign(np.sin(2 * np.pi * f * t))
    x = 0.65 * sq(freq) + 0.45 * sq(freq * 1.4815)
    x = _f(x, "band", [freq * 0.8, min(freq * 6, 16000)])
    return x * (0.75 * np.exp(-t * 34) + 0.3 * np.exp(-t * 6))


def bass808(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    f = freq * (1 + 1.5 * np.exp(-t * 45))            # «панч» в атаке
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    x = np.tanh(x * 3.2)                               # перегруз: гармоники слышно даже в телефоне
    a, r = int(0.003 * SR), int(0.03 * SR)
    x[:a] *= np.linspace(0, 1, a)
    x[-r:] *= np.linspace(1, 0, r)
    return x


def kick(rng):
    t = np.arange(int(0.16 * SR)) / SR
    x = np.sin(2 * np.pi * np.cumsum(55 + 140 * np.exp(-t * 60)) / SR) * np.exp(-t * 18)
    return x + _f(rng.standard_normal(len(t)), "high", 3000) * np.exp(-t * 300) * 0.3


def clap(rng):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 16)
    for d in (0.0, 0.011, 0.022):                      # три коротких «хлопка» подряд, как у 808
        j = int(d * SR)
        env[j:j + int(0.006 * SR)] += 0.9
    return _f(rng.standard_normal(n), "band", [900, 5200]) * env


def hat(rng, open_=False):
    n = int((0.22 if open_ else 0.045) * SR)
    t = np.arange(n) / SR
    return _f(rng.standard_normal(n), "high", 7500) * np.exp(-t * (14 if open_ else 95))


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    x = sum(2 * ((t * f * 2 ** (d / 12)) % 1) - 1 for f in freqs for d in (-0.1, 0.1))
    return _f(x / (2 * len(freqs)), "low", 700)


def put(out, x, t, g):
    j = int(round(t * SR))
    if j >= len(out):
        return
    k = min(len(x), len(out) - j)
    out[j:j + k] += x[:k] * g


def phonk(bars=6, bpm=144, seed=7):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    s16 = beat / 4
    n = int(round(bars * 4 * beat * SR))
    drums, bass, bell, pads = (np.zeros(n) for _ in range(4))
    key_bell, key_bass = 440.0, 55.0                   # ля минор: ковбелл от A4, 808 от A1
    roots = [0, -4, -2, 0, -4, -2]                     # i – VI – VII, последний такт ведёт обратно в первый
    riff_a = {0: 12, 3: 12, 6: 10, 8: 8, 10: 7, 12: 8, 14: 10}
    riff_b = {0: 12, 3: 12, 6: 10, 8: 8, 10: 7, 11: 5, 12: 3, 14: 5}
    for b in range(bars):
        t0 = b * 16 * s16
        r = roots[b % len(roots)]
        # 808: на 1, на «и» второй доли и на 3+ — держится до следующего удара
        hits = [0, 6, 10]
        for i, st in enumerate(hits):
            nxt = hits[i + 1] if i + 1 < len(hits) else 16
            semi = r + (12 if st == 10 and b % 2 else 0)
            put(bass, bass808(key_bass * 2 ** (semi / 12), (nxt - st) * s16), t0 + st * s16, 1.0)
        for st in (0, 10):
            put(drums, kick(rng), t0 + st * s16, 0.55)
        for st in (4, 12):
            put(drums, clap(rng), t0 + st * s16, 0.55)
        for st in range(16):
            acc = 1.0 if st % 4 == 2 else (0.7 if st % 2 == 0 else 0.45)
            put(drums, hat(rng), t0 + st * s16, 0.16 * acc)
        if b % 2 == 1:                                 # дробь хэтов 1/32 в конце каждого второго такта
            for k in range(8):
                put(drums, hat(rng), t0 + (12 + k / 2) * s16, 0.11 + 0.01 * k)
        else:
            put(drums, hat(rng, True), t0 + 14 * s16, 0.12)
        riff = riff_a if b % 2 == 0 else riff_b
        for st, semi in riff.items():
            put(bell, cowbell(key_bell * 2 ** ((semi - 12) / 12), 0.42), t0 + st * s16, 1.0)
        third = [r + 12, r + 15, r + 19]
        put(pads, pad([key_bass * 2 * 2 ** (s / 12) for s in third], 16 * s16), t0, 1.0)
    # лёгкий «пампинг»: пэд и ковбелл приседают под 808
    duck = 1 - 0.45 * np.clip(np.abs(_f(bass, "low", 8)) * 3, 0, 1)
    bell = bell + 0.35 * np.roll(_f(bell, "low", 3000), int(0.165 * SR))   # эхо ковбелла на 3/8
    mix = _f(drums * 1.0 + bass * 0.5 + bell * 0.62 * duck + pads * 0.12 * duck, "high", 28)
    mix = np.tanh(mix * 1.1)
    return mix / (np.max(np.abs(mix)) + 1e-9) * 0.9


def save(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    a = sys.argv[1:]
    x = phonk(int(a[1]) if len(a) > 1 else 6, float(a[2]) if len(a) > 2 else 144, int(a[3]) if len(a) > 3 else 7)
    save(a[0], x)
    print(a[0], f"{len(x) / SR:.2f} с")
