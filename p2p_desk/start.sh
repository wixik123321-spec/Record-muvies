#!/bin/sh
# Запуск на macOS і Linux: sh start.sh
cd "$(dirname "$0")" || exit 1
PY=$(command -v python3 || command -v python) || { echo "Постав Python 3.10 або новіший: https://www.python.org/downloads/"; exit 1; }
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "Потрібен Python 3.10 або новіший: https://www.python.org/downloads/"; exit 1; }
if [ ! -f .venv/ok ]; then
  echo "Перший запуск: ставлю потрібні пакети…"
  "$PY" -m venv .venv && .venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt && touch .venv/ok || exit 1
fi
exec .venv/bin/python -m desk "$@"
