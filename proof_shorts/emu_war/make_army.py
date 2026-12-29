"""Коллаж «армия эму» 4×4 → src/army.jpg (кадр 2). Исходники — фото Flickr (Mathias Appel, CC0; wwarby, CC BY 2.0),
список и ссылки — в sources.md; C1/C2 — папки, куда скачаны оригиналы (_b, 1024 px).
python3 make_army.py src/army.jpg
"""
from PIL import Image, ImageOps
import sys
import os
C1=os.environ.get('C1','c/'); C2=os.environ.get('C2','c2/')
# (файл, cx, cy, сторона квадрата в px, зеркалить)
T=[(C2+'6192b0b0.jpg',384,330,700,0),(C1+'0a57c39a.jpg',650,330,640,0),(C1+'60e1172f.jpg',360,340,660,0),(C2+'b0f0e57e.jpg',480,330,620,0),
   (C2+'14384e55.jpg',470,330,640,1),(C2+'f93f0239.jpg',360,520,600,0),(C1+'77589f7f.jpg',300,420,660,1),(C2+'c625b664.jpg',360,440,720,0),
   (C2+'12219518.jpg',520,330,700,0),(C2+'ad92b4bf.jpg',450,330,600,1),(C2+'4d1ed689.jpg',330,330,640,0),(C2+'72ae3f79.jpg',340,480,620,0),
   (C2+'091eef18.jpg',560,260,420,1),(C1+'0a57c39a.jpg',650,330,640,1),(C2+'6192b0b0.jpg',384,330,700,1),(C1+'60e1172f.jpg',360,340,660,1)]
N=4; S=520; G=8
out=Image.new('RGB',(N*S+(N+1)*G,)*2,(20,20,20))
for i,(f,cx,cy,s,fl) in enumerate(T):
    im=Image.open(f).convert('RGB'); W,H=im.size
    s=min(s,W,H); x0=min(max(cx-s//2,0),W-s); y0=min(max(cy-s//2,0),H-s)
    t=im.crop((x0,y0,x0+s,y0+s)).resize((S,S),Image.LANCZOS)
    if fl: t=ImageOps.mirror(t)
    out.paste(t,(G+(i%N)*(S+G),G+(i//N)*(S+G)))
out.save(sys.argv[1],quality=92)
print(out.size)
