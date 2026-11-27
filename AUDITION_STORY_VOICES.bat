@echo off
cd /d "%~dp0"
title Voice audition - pick the storyteller voice
echo.
echo   Records the same short paragraph in 8 narrator voices so you can compare them
echo   with the Stickstory narrator. About 2,000 ElevenLabs characters in total, once.
echo   Files go to video_maker\out\voice_audition\
echo.
python tools\voice_audition.py
start "" "%~dp0out\voice_audition"
pause
