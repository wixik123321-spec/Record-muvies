"""python3 photo_clip.py IN.jpg OUT.mp4 DUR [--fit 16:9|4:3] [--from Z,CX,CY] [--to Z,CX,CY]
Фото → плавный «Кен Бёрнс» 1920x1080, 30 fps (дальше идёт в fetch.py как обычный {"file": ...} источник).
--fit 16:9 — фото обрезается под кадр целиком; 4:3 — фото обрезается до 4:3 и ставится в центр
(1440x1080, ровно то, что видно в полосе ріл шорта), по бокам — размытое оно же.
Z — приближение (1 = весь кадр), CX/CY — центр в долях кадра. Движение с плавным разгоном и торможением."""
import subprocess, sys
from PIL import Image, ImageFilter

W, H, FPS = 1920, 1080, 30


def crop_to(im, ar, cy=0.5):
    w, h = im.size
    if w / h > ar:
        nw = round(h * ar); x = (w - nw) // 2
        return im.crop((x, 0, x + nw, h))
    nh = round(w / ar); y = round((h - nh) * cy)
    return im.crop((0, y, w, y + nh))


def canvas(path, fit, cy):
    im = Image.open(path).convert("RGB")
    S = 2                                        # холст в 2 раза больше кадра — движение без «ступенек»
    if fit == "4:3":
        ph = crop_to(im, 4 / 3, cy).resize((1440 * S, 1080 * S), Image.LANCZOS)
        bg = crop_to(im, 16 / 9, 0.5).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10))
        cv = bg.resize((W * S, H * S), Image.BICUBIC)
        cv = Image.blend(cv, Image.new("RGB", cv.size, (0, 0, 0)), 0.35)
        cv.paste(ph, (240 * S, 0))
        return cv, S
    return crop_to(im, 16 / 9, cy).resize((W * S, H * S), Image.LANCZOS), S


def main():
    a = sys.argv[1:]
    src, out, dur = a[0], a[1], float(a[2])
    opt = {a[i]: a[i + 1] for i in range(3, len(a) - 1, 2)}
    fit = opt.get("--fit", "16:9")
    z0, x0, y0 = map(float, opt.get("--from", "1,0.5,0.5").split(","))
    z1, x1, y1 = map(float, opt.get("--to", "1.08,0.5,0.5").split(","))
    cv, S = canvas(src, fit, float(opt.get("--cy", 0.5)))
    n = round(dur * FPS)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out],
                           stdin=subprocess.PIPE)
    for i in range(n):
        u = i / max(1, n - 1); e = u * u * (3 - 2 * u)
        z = z0 + (z1 - z0) * e; cx = x0 + (x1 - x0) * e; cy = y0 + (y1 - y0) * e
        cw, ch = W / z, H / z
        l = min(max(cx * W - cw / 2, 0), W - cw); t = min(max(cy * H - ch / 2, 0), H - ch)
        k = cw * S / W                           # пикселей холста на пиксель кадра
        fr = cv.transform((W, H), Image.AFFINE, (k, 0, l * S, 0, k, t * S), resample=Image.BICUBIC)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
