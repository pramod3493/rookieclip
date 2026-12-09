@echo off
cd /d "%~dp0"
set PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe
if not exist "%PY%" set PY=python
start "" http://127.0.0.1:5055
"%PY%" app.py
pause
