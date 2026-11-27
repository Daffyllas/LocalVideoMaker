@echo off
cd /d "%~dp0"
title Video Maker - voice demo
echo   Speaking the same lines in the old voice, the mixed voices and the moods.
echo   About a minute. The result opens as out\voice_demo\video_16x9.mp4
call run.bat scripts\voice_demo.txt out\voice_demo
pause
