"""python3 sheet.py DIR OUT.jpg — склейка кадров t*.jpg в одну полосу для проверки."""
import glob, sys
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + "/t*.jpg"), key=lambda f: float(f.split("/t")[-1][:-4]))
ims = [Image.open(f).resize((360, 640)) for f in fs]
s = Image.new("RGB", (360 * len(ims), 640)); [s.paste(im, (i * 360, 0)) for i, im in enumerate(ims)]; s.save(sys.argv[2], quality=88)
