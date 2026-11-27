@echo off
cd /d "%~dp0"
title Jeffrey Dahmer - paint the ink pictures
echo.
echo   Paints any Jeffrey Dahmer ink pictures that are still missing.
echo   Pictures already painted are skipped: if it stops, click this again and it carries on.
echo   No ElevenLabs credits are used.
echo.
pushd "..\ai_cartoon_lab"
python tools\make_plates.py "..\video_maker\plates\dahmer.txt" --look:ink --into:dahmer
set RC=%errorlevel%
popd
echo.
if not "%RC%"=="0" ( echo   It stopped before the end - see the messages above. Click this again to carry on. ) else ( echo   Done. Now click MAKE_DAHMER_VIDEO.bat )
echo.
pause
