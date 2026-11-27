@echo off
cd /d "%~dp0"
title Video Maker - editor
where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: python is not on PATH. Install Python 3.9+ from python.org
  echo and tick "Add Python to PATH" during setup.
  pause & exit /b 1
)
python -c "import numpy, PIL, skia" >nul 2>&1
if errorlevel 1 (
  echo Installing numpy, Pillow and skia ^(one time^)...
  python -m pip install --quiet -r requirements.txt
)
python editor.py
pause
