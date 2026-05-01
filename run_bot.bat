@echo off
echo ================================================
echo   Naukri Job Bot - Starting...
echo ================================================
cd /d "%~dp0"
python main.py --schedule
pause
