@echo off
cd /d "%~dp0"
if exist FotoKalendar.exe (FotoKalendar.exe --local) else (python fotokalendar.py --local)
pause
