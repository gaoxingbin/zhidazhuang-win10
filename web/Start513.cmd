@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 start513.py) || python start513.py
pause
