"""python3 edges.py ПАПКА — кадры с чёрными полосами у края (камера вышла за рисунок)"""
import sys, glob, numpy as np
from PIL import Image
bad = []
for f in sorted(glob.glob(sys.argv[1] + '/*.jpg')):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int).max(2); h, w = a.shape; e = {'лево': a[:, :6], 'право': a[:, -6:], 'верх': a[:6], 'низ': a[-6:]}
    for k, v in e.items():
        if (v < 6).mean() > .5: bad.append((f.split('/')[-1], k, round(float((v < 6).mean()), 2)))
print(len(bad), bad)
