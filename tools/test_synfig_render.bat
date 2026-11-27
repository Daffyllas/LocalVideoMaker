@echo off
cd /d "%~dp0\.."
python tools\test_synfig_render.py
echo.
pause
