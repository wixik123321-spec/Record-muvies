"""Демо «Свои»: синтезированный бум-бэп 88 BPM + начитка ElevenLabs, разложенная по тактам.
python3 song.py takeB.mp3 takeA.mp3 OUT_DIR"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
BPM = 88
BEAT = 60 / BPM
BAR = BEAT * 4
STEP = BEAT / 4
SWING = 0.57                     # доля чётной 16-й (0.5 = ровно)
rng = np.random.default_rng(7)
MAIN, DBL, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)

# ---------- структура (в тактах) ----------
INTRO, VERSE, BREAK, HOOK, OUTRO = 2, 16, 1, 4, 2
B_VERSE = INTRO
B_BREAK = B_VERSE + VERSE
B_HOOK = B_BREAK + BREAK
B_OUTRO = B_HOOK + HOOK
NBARS = B_OUTRO + OUTRO
TOTAL = NBARS * BAR + 2.5
N = int(TOTAL * SR)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x, axis=0)


def bp(x, f1, f2, order=2):
    return sosfilt(butter(order, [f1, f2], "band", fs=SR, output="sos"), x, axis=0)


def env(n, tau, att=0.002):
    t = np.arange(n) / SR
    return np.minimum(1, t / att) * np.exp(-t / tau)


def add(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i >= len(buf):
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: len(buf) - i]
    if sig.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        sig = np.stack([sig * l, sig * r], 1) * np.sqrt(2)
    buf[i:i + len(sig)] += sig * gain


def step_time(bar, step):
    t = bar * BAR + (step // 2) * 2 * STEP
    if step % 2:
        t += 2 * STEP * SWING
    return t + rng.normal(0, 0.003)


mid = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- инструменты ----------
def kick():
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 48 + 75 * np.exp(-t / 0.035)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.22, 0.001)
    click = hp(rng.standard_normal(n), 2500) * env(n, 0.004, 0.0005) * 0.35
    return np.tanh((body + click) * 1.6) * 0.9


def snare():
    n = int(0.5 * SR)
    noise = bp(rng.standard_normal(n), 1200, 7500) * env(n, 0.11, 0.001)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 185 * t) * env(n, 0.05, 0.001) * 0.8
    s = noise * 0.9 + body
    room = fftconvolve(s, hp(rng.standard_normal(int(0.35 * SR)), 600) * env(int(0.35 * SR), 0.09) * 0.05)[:n]
    return np.tanh((s + room) * 1.3) * 0.75


def hat(open_=False):
    n = int((0.35 if open_ else 0.08) * SR)
    return hp(rng.standard_normal(n), 7000, 4) * env(n, 0.16 if open_ else 0.022, 0.0005) * 0.5


def rhodes(m, dur, vel=1.0):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR; f = mid(m)
    idx = 1.6 * np.exp(-t / 0.25) + 0.25
    car = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t / 0.03) * 0.12
    a = np.minimum(1, t / 0.004) * np.exp(-t / 1.6)
    rel = np.clip(1 - (t - dur) / 0.25, 0, 1)
    return np.tanh((car + tine) * a * rel * vel * 1.3) * 0.22


def bass(m, dur, vel=1.0):
    n = int((dur + 0.08) * SR); t = np.arange(n) / SR; f = mid(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    a = np.minimum(1, t / 0.006) * np.exp(-t / 0.9) * np.clip(1 - (t - dur) / 0.06, 0, 1)
    return np.tanh(s * a * vel * 1.4) * 0.55


def pad(ms, dur):
    n = int((dur + 0.6) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for m in ms:
        for det in (-0.07, 0.07):
            ph = 2 * np.pi * mid(m + det) * t
            s += 2 * ((ph / (2 * np.pi)) % 1) - 1          # пила
    a = np.clip(t / 0.5, 0, 1) * np.clip(1 - (t - dur) / 0.6, 0, 1)
    return lp(s * a, 1400, 2) * 0.035


def crackle(n):
    c = np.zeros(n)
    pos = rng.integers(0, n, n // 900)
    c[pos] = rng.standard_normal(len(pos)) * rng.random(len(pos)) ** 3
    c = bp(c, 900, 9000) * 1.4
    hiss = lp(hp(rng.standard_normal(n), 2500), 9000) * 0.004
    return c + hiss


# ---------- гармония: Am9 | Fmaj7 | Dm9 | E7b9 ----------
CHORDS = [[57, 60, 64, 67, 71], [53, 57, 60, 64, 69], [50, 53, 57, 60, 64], [52, 56, 59, 62, 65]]
ROOTS = [33, 29, 38, 40]

drums = np.zeros((N, 2)); keys = np.zeros((N, 2)); low = np.zeros((N, 2)); pads = np.zeros((N, 2))
K, S = kick(), snare()
for bar in range(NBARS):
    ch, root = CHORDS[bar % 4], ROOTS[bar % 4]
    sec = ("intro" if bar < B_VERSE else "verse" if bar < B_BREAK else "break" if bar < B_HOOK
           else "hook" if bar < B_OUTRO else "outro")
    punch = bar == B_BREAK - 1                       # последняя строка куплета — бит замирает
    # клавиши
    if sec != "outro" or bar == B_OUTRO:
        for st, ln, v in ((0, 6, 1.0), (7, 3, 0.7), (10, 6, 0.85)):
            for k, m in enumerate(ch):
                add(keys, rhodes(m, ln * STEP, v * rng.uniform(0.9, 1.05)), step_time(bar, st) + k * 0.006,
                    pan=(-0.35 + 0.7 * k / (len(ch) - 1)))
    elif bar == NBARS - 1:
        for k, m in enumerate(CHORDS[0]):
            add(keys, rhodes(m, 2.5, 0.8), bar * BAR + k * 0.01, pan=(-0.35 + 0.7 * k / 4))
    if sec == "hook":
        add(pads, pad(ch[:4], BAR), bar * BAR)
    # ударные и бас
    if sec in ("verse", "hook", "break") and not (punch):
        kp = [0, 7, 10] if bar % 2 == 0 else [0, 3, 7, 10, 14]
        if sec == "break":
            kp = [0, 10]
        for st in kp:
            add(drums, K, step_time(bar, st), rng.uniform(0.85, 1.0))
        for st in (4, 12):
            add(drums, S, step_time(bar, st), rng.uniform(0.9, 1.0))
        if bar % 4 == 3:
            add(drums, S, step_time(bar, 15), 0.25)
        for st in range(0, 16, 2):
            op = st == 6 and bar % 2 == 1
            add(drums, hat(op), step_time(bar, st), (0.55 if st % 4 == 0 else 0.35) * rng.uniform(0.8, 1.1), pan=0.25)
        if bar % 4 == 3:
            add(drums, hat(), step_time(bar, 15), 0.2, pan=0.25)
        for st, ln in zip(kp, np.diff(kp + [16])):
            add(low, bass(root + (12 if st == 14 else 0), ln * STEP * 0.92, 0.9), step_time(bar, st))
    elif sec == "intro" and bar == B_VERSE - 1:
        for st in range(8, 16, 2):
            add(drums, hat(), step_time(bar, st), 0.25, pan=0.25)
    elif punch:                                   # только первая доля, потом тишина под панчлайн
        add(drums, K, step_time(bar, 0)); add(low, bass(root, BAR * 0.9), step_time(bar, 0))
    elif sec == "outro" and bar == B_OUTRO:
        add(drums, K, step_time(bar, 0)); add(drums, S, step_time(bar, 4), 0.8)
        add(low, bass(root, BAR * 0.8), step_time(bar, 0))

# фильтр на интро (как будто бит из соседнего подъезда)
iend = int(B_VERSE * BAR * SR)
keys[:iend] = lp(keys[:iend], 700, 2) * 1.4

# ---------- голос ----------
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).astype(np.float64)


def squeeze(x, keep=0.11):
    fr = int(0.01 * SR)
    r = np.sqrt(np.convolve(x ** 2, np.ones(fr) / fr, "same"))
    q = r < r.max() * 10 ** (-34 / 20)
    out, i, k = [], 0, int(keep * SR)
    while i < len(x):
        if q[i]:
            j = i
            while j < len(x) and q[j]:
                j += 1
            if j - i > k and i > 0 and j < len(x):
                xf = int(0.006 * SR)
                a = x[i:i + k // 2].copy(); b = x[j - k // 2:j].copy()
                a[-xf:] *= np.linspace(1, 0, xf); b[:xf] *= np.linspace(0, 1, xf)
                out += [a, b]
            else:
                out.append(x[i:j])
            i = j
        else:
            j = i
            while j < len(x) and not q[j]:
                j += 1
            out.append(x[i:j]); i = j
    return np.concatenate(out)


def segments(audio, lines):
    """Нарезка по строкам: граница — первая пауза после конца строки."""
    fr = int(0.01 * SR)
    rms = np.sqrt(np.convolve(audio ** 2, np.ones(fr) / fr, "same"))
    thr = rms.max() * 10 ** (-38 / 20)
    cuts = [0]
    for a, b in zip(lines[:-1], lines[1:]):
        i0, i1 = int(a["end"] * SR), int(b["start"] * SR)
        cut = None
        quiet = rms[i0:i1] < thr
        run = 0
        for k, q in enumerate(quiet):
            run = run + 1 if q else 0
            if run >= int(0.05 * SR):
                cut = i0 + k - run // 2
                break
        cuts.append(cut if cut else min(i1, i0 + int(0.04 * SR)))
    cuts.append(len(audio))
    segs = []
    for s, e in zip(cuts[:-1], cuts[1:]):
        x = audio[s:e]
        loud = np.where(rms[s:e] > thr)[0]
        if len(loud):
            x = x[max(0, loud[0] - int(0.02 * SR)): loud[-1] + int(0.06 * SR)]
        x = squeeze(x)                    # длинные паузы внутри строки (тире, точки) — короче
        fade = int(0.008 * SR)
        x = x.copy(); x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        segs.append(x)
    return segs


def stretch(x, factor):
    if abs(factor - 1) < 0.01:
        return x
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"rubberband=tempo={factor:.4f}:transients=mixed", "-f", "f64le", "-"],
                       input=x.tobytes(), capture_output=True)
    return np.frombuffer(p.stdout, np.float64)


main_lines = json.loads(MAIN.with_name(MAIN.stem + "_lines.json").read_text())
dbl_lines = json.loads(DBL.with_name(DBL.stem + "_lines.json").read_text())
vm, vd = segments(load(MAIN), main_lines), segments(load(DBL), dbl_lines)
# строка -> такт
plan = {0: 0, 1: 1}
plan.update({2 + k: B_VERSE + k for k in range(VERSE)})
plan.update({18 + k: B_HOOK + k for k in range(HOOK)})
plan[22] = B_OUTRO
vox = np.zeros((N, 2)); dbl = np.zeros((N, 2))
TARGET = 3.55 * BEAT                       # строка занимает ~3.5 доли, рифма падает на 4-ю
report = []
for i, x in enumerate(vm):
    bar = plan[i]
    f = np.clip(len(x) / SR / TARGET, 0.9, 1.3)   # >1 — ускорить
    y = stretch(x, f)
    t0 = bar * BAR + 0.03 + max(0.0, TARGET - len(y) / SR) * 0.5   # короткие строки центрируем внутри окна
    add(vox, y, t0)
    report.append((i, bar, round(len(x) / SR, 2), round(float(f), 3), round(t0, 2), round(t0 + len(y) / SR, 2)))
    if 18 <= i <= 21:                      # дабл в припеве — второй дубль, тот же тайминг
        z = vd[i]
        z = stretch(z, len(z) / len(y))
        z = z[: len(y)]
        add(dbl, z, t0 + 0.012, 0.5, pan=-0.55)
        add(dbl, z, t0 + 0.024, 0.35, pan=0.55)
for r in report:
    print("line %2d bar %2d len %.2fs x%.3f  %.2f-%.2f" % r)

# ---------- скретч «свои» в брейке ----------
word = vm[18][: int(0.42 * SR)]
scr = np.zeros(int(BAR * SR))
t = np.arange(len(scr)) / SR
pos = (0.5 - 0.5 * np.cos(2 * np.pi * t / (BEAT / 2))) * (len(word) - 2)   # «бэйби-скретч» по восьмым
pos[t > BAR * 0.75] = (np.linspace(0, 1, (t > BAR * 0.75).sum()) * (len(word) - 2))  # последний — вперёд
scr = np.interp(pos, np.arange(len(word)), word)
gate = ((t / STEP) % 1 < 0.8).astype(float)
scr = hp(scr * gate, 300) * 1.3
add(vox, np.tanh(scr * 1.5) * 0.7, B_BREAK * BAR, pan=0.15)

# ---------- сведение ----------
vox_all = vox + dbl
v_env = np.convolve(np.abs(vox_all).mean(1), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
duck = 1 - 0.25 * np.clip(v_env / (v_env.max() * 0.3), 0, 1)     # бит чуть уходит под голос
music = drums * 0.9 + keys * 0.75 + low * 0.8 + pads
music = music * duck[:, None] + crackle(N)[:, None] * 0.9
fade = int(2.0 * SR)
music[-fade:] *= np.linspace(1, 0, fade)[:, None]
for name, sig in (("music", music), ("vocals", vox_all)):
    (OUT / f"{name}.f32").write_bytes(sig.astype(np.float32).tobytes())
print("bars", NBARS, "duration", round(TOTAL, 1))
