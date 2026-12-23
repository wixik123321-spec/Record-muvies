"""python3 rms.py FILE [шаг] — громкость по отрезкам (дБ, моно) — быстрая проверка баланса."""
import sys, subprocess, numpy as np
f, st = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 2
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); n = int(st * 48000)
print(" ".join(f"{i * st:.0f}:{20 * np.log10(np.sqrt(np.mean(x[i * n:(i + 1) * n] ** 2)) + 1e-9):.0f}" for i in range(len(x) // n)), "| пик", round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1))
