#!/bin/bash
# Музыкальная подложка: Григ «В пещере горного короля» (Musopen Symphony Orchestra, Public Domain), 46–110 с записи.
# Запись разгоняется от тихого фагота к оркестровой кульминации (≈99 с записи = 53 с ролика — удар судна о скалы).
# Разница громкости в записи ~22 дБ, поэтому огибающая выравнивается: тихое начало поднято, кульминация приглушена,
# но подъём сохраняется (≈ −30 → −20 дБ).
set -e
M=/home/user/Record-muvies/whatif_sun/assets/music/mountain_king_musopen.ogg
cd "$(dirname "$0")"
ffmpeg -v error -y -ss 46 -t 64 -i "$M" -ac 2 -ar 44100 -f f32le build/mk_raw.f32
python3 - <<'PY'
import numpy as np, subprocess
x = np.fromfile("build/mk_raw.f32", np.float32).reshape(-1, 2); sr = 44100
hop = sr // 10; n = len(x) // hop
rms = np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) + 1e-6 for i in range(n)])
db = 20 * np.log10(rms)
k = 31; sm = np.convolve(np.pad(db, (k//2, k//2), mode="edge"), np.ones(k) / k, mode="valid")  # ~3 с сглаживание
t = np.arange(n) / 10
target = -30 + 10 * np.clip((t - 5) / 50, 0, 1) ** 1.3          # плавный подъём −30 → −20 дБ к 55 с
gain_db = np.clip(target - sm, -12, 12)
g = np.interp(np.arange(len(x)) / sr, t + 0.05, 10 ** (gain_db / 20)).astype(np.float32)
y = x * g[:, None]; y /= max(1.0, np.abs(y).max() / 0.98)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-i", "-", "-c:a", "pcm_s16le",
                "build/music_bed.wav"], input=y.tobytes(), check=True)
print("gain dB at 0/20/40/55 s:", [round(float(np.interp(s, t, gain_db)), 1) for s in (0, 20, 40, 55)])
PY
rm -f build/mk_raw.f32
