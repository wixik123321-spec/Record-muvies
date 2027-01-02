@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=py -3
%PY% -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>nul || set PY=python
%PY% -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>nul || (
  echo Постав Python 3.10 або новіший: https://www.python.org/downloads/
  echo Під час встановлення постав галочку "Add python.exe to PATH".
  pause
  exit /b 1
)
if not exist .venv\ok (
  echo Перший запуск: ставлю потрібні пакети...
  %PY% -m venv .venv || (pause & exit /b 1)
  .venv\Scripts\python -m pip install -q --disable-pip-version-check -r requirements.txt || (pause & exit /b 1)
  echo ok> .venv\ok
)
.venv\Scripts\python -m desk %*
pause
