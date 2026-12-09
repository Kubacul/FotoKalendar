@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (
  echo Python neni nainstalovany. Nainstaluj ho z Microsoft Store ^(Python 3.12^) a spust znovu.
  pause
  exit /b
)
%PY% -c "import PIL, qrcode" 2>nul || %PY% -m pip install --user pillow qrcode
%PY% fotokalendar.py
pause
