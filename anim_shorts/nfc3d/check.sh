#!/bin/bash
# bash check.sh — мгновенная проверка: все скрипты сцены одним файлом (синтаксис и повторные имена)
cd "$(dirname "$0")"; python3 - <<'P'
import re
h = open('scene.html').read(); o = []
for m in re.finditer(r'<script(?: src="([^"]+)")?>(.*?)</script>', h, re.S):
    if m.group(1) and 'three.min' in m.group(1): continue
    o.append(open(m.group(1)).read() if m.group(1) else m.group(2))
open('build/all.js', 'w').write('\n;\n'.join(o))
P
node --check build/all.js && echo "синтаксис в порядке"
