@echo off
cd /d "%~dp0"
title How Did Ancient Humans Sleep - paint the ink pictures
echo.
echo   Paints the pictures for the sleep video (Hypothesis.Animated, flat cartoon look like the pleasure video).
echo   Pictures already painted are skipped: if it stops, click this again and it carries on.
echo   No ElevenLabs credits are used.
echo.
if not exist "plates\sleep" mkdir "plates\sleep"
echo   Copying the cave, lab, museum and tomb pictures from the pleasure video...
for %%P in (pl_cave_fire pl_cave_slab pl_cave_snow pl_dig pl_lab pl_mesopotamia pl_museum pl_tomb) do (
  if not exist "plates\sleep\%%P.png" if exist "plates\pleasure\%%P.png" copy /y "plates\pleasure\%%P.png" "plates\sleep\" >nul
  if not exist "plates\sleep\%%P.json" if exist "plates\pleasure\%%P.json" copy /y "plates\pleasure\%%P.json" "plates\sleep\" >nul
)
echo.
pushd "..\ai_cartoon_lab"
python tools\make_plates.py "..\video_maker\plates\sleep.txt" --look:simplebg --into:sleep
set RC=%errorlevel%
popd
echo.
if not "%RC%"=="0" ( echo   It stopped before the end - see the messages above. Click this again to carry on. ) else ( echo   Done. Now click MAKE_SLEEP_VIDEO.bat )
echo.
pause
