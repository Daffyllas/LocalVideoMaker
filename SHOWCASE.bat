@echo off
cd /d "%~dp0"
echo.
echo   SHOWCASE - the reader, roles and sets, the beat sheet.
echo   Not one [do] in this script: every action is read off the sentence.
echo   About three minutes. Look at out\showcase\beats_1.png while it renders.
echo   The result opens as out\showcase\video_16x9.mp4
echo.
call run.bat scripts\showcase_reader.txt out\showcase
