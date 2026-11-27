@echo off
REM Does this machine have Synfig, and will it run?
REM Double-click this, or run it from a terminal in the project folder.
cd /d "%~dp0\.."
python -c "import sys; sys.path.insert(0,'vm'); from synfig import adapter; s=adapter.check(); print(); print('Synfig found :', s['ok']); print('Binary       :', s.get('exe')); print('Version      :', s.get('version')); print(); print(s.get('message','')) if not s['ok'] else print('Ready. Animated [synfig] scenes will render.')"
echo.
pause
