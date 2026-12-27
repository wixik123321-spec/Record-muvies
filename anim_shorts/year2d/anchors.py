"""python3 anchors.py — все ли слова-якоря сцен и звука есть в репликах"""
import re, json
L = {}
for l in open("lines.txt"):
    p = l.rstrip("\n").split("|")
    if len(p) == 3 and l[0] != "#" and p[0] != "CARD": L[p[0]] = [w.lower() for w in p[2].replace("*", "").split()]
bad = 0
def t(i, rx, src):
    global bad
    if i in L and not any(re.search(rx, w) for w in L[i]): bad += 1; print("НЕТ", src, i, rx, L[i])
for f in ("shots_1.js", "shots_2.js", "shots_3.js"):
    s = open(f).read()
    for m in re.finditer(r"wd\('(\w+)', /([^/]+)/", s): t(m[1], m[2], f)
    for b in re.split(r"\n(?=SHOTS\.)", s):
        m = re.match(r"SHOTS\.(\w+) = ", b)
        if m:
            for r in re.finditer(r"[\[ ]\[/([^/]+)/, \(t", b): t(m[1], r[1], f + " кадр")
s = open("mix.py").read()
for m in re.finditer(r'W\("(\w+)", "([^"]+)"', s): t(m[1], m[2], "mix")
print("плохих:", bad)
