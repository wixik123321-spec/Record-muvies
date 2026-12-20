"""Библиотека синтезированных шумовых эффектов (не музыка) и финальной сборки звука для мультшортов.
Все сигналы — моно float32, 48 кГц. finish() нормализует до -14 LUFS (TP -1.5) и склеивает с видео."""
import json, os, subprocess, tempfile
import numpy as np

SR = 48000
rng = np.random.default_rng(3)


def load(f, ss=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f] + (["-t", str(dur)] if dur else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()


def put(buf, sig, t, gain=1.0):
    i = max(0, int(t * SR)); j = min(len(buf), i + len(sig))
    if j > i: buf[i:j] += sig[:j - i] * gain


def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)


def onepole(x, fc):  # ФНЧ с переменной частотой среза (массив или число)
    fc = np.broadcast_to(np.asarray(fc, np.float32), x.shape)
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


def norm(x): return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)


def env(d, att, rel, shape=2.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.minimum(1, t / max(att, 1e-3)) * np.clip((d - t) / max(rel, 1e-3), 0, 1) ** shape).astype(np.float32)


def whoosh(d, f0=300, f1=2500, peak=.8):
    n = noise(d); t = np.arange(len(n)) / SR / d
    fc = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / peak, 0, 1) / 2)
    lo = onepole(n, fc) - onepole(n, fc * .35)
    e = np.where(t < peak, (t / peak) ** 2, np.clip((1 - t) / (1 - peak), 0, 1) ** 1.5)
    return norm(lo * e)


def tone(d, f0, f1, decay, wave="sine", vib=0.0, vf=18):
    t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d) * (1 + vib * np.sin(2 * np.pi * vf * t))
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) if wave == "sine" else np.sign(np.sin(ph)) * .5
    return (s * np.exp(-t / decay) * np.minimum(1, t / .005)).astype(np.float32)


def splash(d=1.0):
    n = noise(d); t = np.arange(len(n)) / SR
    y = onepole(n, 4000 * np.exp(-t * 3) + 300) - onepole(n, 150)
    return norm(y * np.exp(-t * 3.2) * np.minimum(1, t / .01))


def shimmer(d=1.2):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * (.5 ** k) for k, f in enumerate([1318.5, 1975.5, 2637, 3951]))
    return (s * np.exp(-t * 3) * np.minimum(1, t / .01)).astype(np.float32) * .5


def inflate(d):  # надувание пузыря: тихий нарастающий «вууу»
    t = np.arange(int(d * SR)) / SR
    s = tone(d, 160, 420, 99, vib=.03, vf=7) * .6 + onepole(noise(d), 600) * 4
    return norm(s * (t / d) ** 1.5 * np.clip((d - t) / .05, 0, 1))


def pop():  # «пуф» лопнувшего пузыря
    n = noise(.18); t = np.arange(len(n)) / SR
    y = (onepole(n, 6000) - onepole(n, 500)) * np.exp(-t * 40)
    return norm(norm(y) + tone(.18, 260, 90, .04) * .8)


def gulp():  # «глык»: низкий спад тона с булькающим вибрато
    a = tone(.32, 340, 110, .12, vib=.18, vf=24); a[:int(.12 * SR)] += tone(.12, 900, 400, .03) * .3
    return norm(a)


def thud(d=.5):  # удар штампа
    t = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + onepole(noise(d), 900) * 6 * np.exp(-t * 30)
    return norm(s * np.minimum(1, t / .003))


def ding(f=1568, d=.7):  # «дзынь»
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) * a * np.exp(-t * (5 + 3 * k)) for k, a in [(1, 1), (2.76, .35), (5.4, .15)])
    return norm(s * np.minimum(1, t / .002)) * .8


def blip(f, d=.09):  # бульк кислоты
    return norm(tone(d, f, f * 1.8, d / 2.5))


def slide_whistle(d, f0, f1):
    t = np.arange(int(d * SR)) / SR; f = f0 + (f1 - f0) * (t / d) ** .8
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + .15 * onepole(noise(d), 3000) * 8
    return norm(s * env(d, .05, .15, 1.0))


def creak(d=.6):  # дверь
    t = np.arange(int(d * SR)) / SR
    f = 180 + 120 * np.sin(2 * np.pi * 1.3 * t) + 25 * np.sin(2 * np.pi * 31 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 9 * t) > -.2)
    return norm(onepole(s.astype(np.float32), 1800) * env(d, .05, .2, 1.0))


def beep(f=880, d=.16):
    return norm(tone(d, f, f, 99, wave="square") * env(d, .005, .03, 1.0))


def buzzer(d=.45):
    return norm(onepole(tone(d, 150, 140, 99, wave="square"), 2500) * env(d, .01, .08, 1.0))


def squish(d=.35):
    n = noise(d); t = np.arange(len(n)) / SR
    y = onepole(n, 1200 * np.exp(-t * 6) + 200) * np.exp(-t * 8)
    return norm(norm(y) + tone(d, 140, 60, .1) * .7)


def ptoo():  # плевок
    n = noise(.14); t = np.arange(len(n)) / SR
    return norm((onepole(n, 3500) - onepole(n, 700)) * np.exp(-t * 28) * np.minimum(1, t / .004))


def clang(d=.9):  # жвачка в металлической урне
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * dc) for f, a, dc in [(523, 1, 5), (1187, .6, 7), (1873, .4, 9), (2950, .25, 12)])
    return norm((s + onepole(noise(d), 4000) * 3 * np.exp(-t * 40)) * np.minimum(1, t / .002))


def finish(mix, video_f, out_f):
    """mix — моно float32 48 кГц. Двухпроходный loudnorm -14 LUFS / TP -1.5, AAC 256k, склейка с видео."""
    tmp = tempfile.mkdtemp(); raw = os.path.join(tmp, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", raw],
                   input=mix.astype(np.float32).tobytes(), check=True)
    m = subprocess.run(["ffmpeg", "-v", "info", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_f, "-i", raw, "-filter:a", af + ",aresample=48000", "-ac", "2",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out_f], check=True)
    os.remove(raw); os.rmdir(tmp)
