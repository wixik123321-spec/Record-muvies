"""python3 mix.py VOICE.wav VIDEO.mp4 OUT.mp4 STYLE MUSIC_FILE MUSIC_FROM WORDS.json
Сводит голос + фоновую музыку (настоящая PD-запись) + синтезированные шумовые эффекты (не музыка) под тайминги
анимации, нормализует громкость (-14 LUFS, TP -1.5) и склеивает с видео."""
import json, re, subprocess, sys, tempfile, os
import numpy as np

SR = 48000
voice_f, video_f, out_f, style, music_f, music_from, words_f = sys.argv[1:8]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f],
                           capture_output=True, text=True).stdout)
N = int(DUR * SR)
words = json.load(open(words_f, encoding="utf-8"))["words"]


def wt(rx, d, key="s"):
    for w in words:
        if re.search(rx, w["w"].lower()):
            return w[key]
    return d


T = {"m0": .2, "m1": wt("ближе", 2.44, "e"), "tide": wt("прилив", 2.86), "x8": wt("восемь", 3.66)}


def load(f, ss=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f] + (["-t", str(dur)] if dur else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()


def put(buf, sig, t, gain=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if j > i: buf[i:j] += sig[:j - i] * gain


rng = np.random.default_rng(3)


def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)


def onepole(x, fc):  # фильтр нижних частот с переменной частотой среза (массив или число)
    fc = np.broadcast_to(np.asarray(fc, np.float32), x.shape)
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


def env(d, att, rel, shape=2.0):
    n = int(d * SR); t = np.arange(n) / SR
    e = np.minimum(1, t / max(att, 1e-3)) * np.clip((d - t) / max(rel, 1e-3), 0, 1) ** shape
    return e.astype(np.float32)


def whoosh(d, f0=300, f1=2500, peak=.8):
    n = noise(d); t = np.arange(len(n)) / SR / d
    fc = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / peak, 0, 1) / 2)
    lo = onepole(n, fc) - onepole(n, fc * .35)
    e = np.where(t < peak, (t / peak) ** 2, np.clip((1 - t) / (1 - peak), 0, 1) ** 1.5)
    return (lo * e).astype(np.float32) / (np.abs(lo).max() + 1e-9)


def tone(d, f0, f1, decay, wave="sine", vib=0.0):
    t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d) * (1 + vib * np.sin(2 * np.pi * 18 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) if wave == "sine" else np.sign(np.sin(ph)) * .5
    return (s * np.exp(-t / decay) * np.minimum(1, t / .005)).astype(np.float32)


def splash(d=1.0):
    n = noise(d); t = np.arange(len(n)) / SR
    y = onepole(n, 4000 * np.exp(-t * 3) + 300) - onepole(n, 150)
    return (y * np.exp(-t * 3.2) * np.minimum(1, t / .01)).astype(np.float32) / (np.abs(y).max() + 1e-9)


def rumble(d=1.6):
    t = np.arange(int(d * SR)) / SR; n = onepole(noise(d), 90)
    s = .6 * np.sin(2 * np.pi * 42 * t) + .4 * np.sin(2 * np.pi * 61 * t) + n / (np.abs(n).max() + 1e-9)
    return (s * np.exp(-t * 2.2) * np.minimum(1, t / .02)).astype(np.float32)


def shimmer(d=1.2):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * (.5 ** k) for k, f in enumerate([1318.5, 1975.5, 2637, 3951]))
    return (s * np.exp(-t * 3) * np.minimum(1, t / .01)).astype(np.float32) * .5


def scribble(d):
    n = noise(d); t = np.arange(len(n)) / SR
    y = onepole(n, 5000) - onepole(n, 1400)
    mod = .55 + .45 * np.sin(2 * np.pi * 14 * t + 3 * np.sin(2 * np.pi * 2.3 * t))
    return (y * mod * env(d, .03, .06, 1.0)).astype(np.float32) / (np.abs(y).max() + 1e-9)


fx = np.zeros(N, np.float32)
if style == "cartoon":
    put(fx, whoosh(T["m1"] - T["m0"] + .3, 250, 2200, .85), T["m0"], .35)
    put(fx, tone(.35, 180, 120, .12, vib=.15), T["m1"] - .02, .35)           # «бум» при остановке Луны
    put(fx, splash(1.1), T["tide"], .45)
    put(fx, tone(.6, 420, 840, .25, vib=.06), T["x8"], .3)                     # «бойнг» на ×8
elif style == "space3d":
    put(fx, whoosh(T["m1"] - T["m0"] + .5, 120, 900, .8), T["m0"], .5)
    put(fx, rumble(1.8), T["tide"], .55)
    put(fx, splash(1.4), T["tide"] + .05, .2)
    put(fx, shimmer(1.2), T["x8"], .25)
elif style == "sketch":
    for a, b in [(0, .42), (.45, .85), (T["m1"] - .45, T["m1"] - .25), (T["m1"] - .25, T["m1"] + .1),
                 (T["tide"], T["tide"] + .5), (T["x8"], T["x8"] + .35), (T["x8"] + .25, T["x8"] + .6)]:
        put(fx, scribble(b - a), a, .16)
    put(fx, splash(.8), T["tide"] + .05, .25)
    put(fx, tone(.18, 900, 1300, .05), T["x8"], .18)

v = load(voice_f)[:N]
voice = np.zeros(N, np.float32); voice[:len(v)] = v
mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
vr = np.sqrt(np.mean(voice[voice != 0] ** 2)) if np.any(voice) else .1
t = np.arange(N) / SR
fade = np.minimum(1, t / .25) * np.clip((DUR - t) / .6, 0, 1)
mix = voice + music * vr * 10 ** (-17 / 20) * fade + fx * vr * 1.4
tmp = tempfile.mkdtemp()
raw = os.path.join(tmp, "mix.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", raw], input=mix.astype(np.float32).tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_f, "-i", raw, "-filter:a", af + ",aresample=48000", "-ac", "2",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out_f], check=True)
os.remove(raw); os.rmdir(tmp)
print("ok", out_f, round(DUR, 2), "s")
