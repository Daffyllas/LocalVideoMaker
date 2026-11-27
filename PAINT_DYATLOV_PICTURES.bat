@echo off
cd /d "%~dp0"
title Dyatlov Pass - paint the ink pictures
echo.
echo   Paints any Dyatlov Pass ink pictures that are still missing (153 pictures, about 10 hours).
echo   Pictures already painted are skipped: if it stops, click this again and it carries on.
echo   No ElevenLabs credits are used.
echo.
pushd "..\ai_cartoon_lab"
python tools\make_plates.py "..\video_maker\plates\dyatlov.txt" --look:ink --into:dyatlov
set RC=%errorlevel%
popd
echo.
if not "%RC%"=="0" ( echo   It stopped before the end - see the messages above. Click this again to carry on. ) else ( echo   Done. Now click MAKE_DYATLOV_VIDEO.bat )
echo.
pause
