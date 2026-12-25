@echo off
cd /d "%~dp0"
python local_app.py --setup %*
if errorlevel 1 pause
