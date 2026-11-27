@echo off
cd /d "%~dp0"
title Horror style test - 1 minute (Lindsay Clancy opening, INK look)
echo.
echo   1-MINUTE TEST of the horror channel look: the opening of the Lindsay Clancy video.
echo   Only the AI ink pictures on screen, Harrison Gale's voice, dread music.
echo.
echo   STEP 1 of 2: 10 ink pictures in AI Cartoon Lab (about 15 to 20 minutes).
echo   They are saved in plates\clancy, so the full video will not paint them again.
echo   Close games and other GPU programs first.
echo.
pushd "..\ai_cartoon_lab"
python tools\make_plates.py "..\video_maker\plates\clancy_test.txt" --look:ink --into:clancy
if errorlevel 1 ( popd & echo. & echo   The pictures did not finish - see the messages above. & pause & exit /b 1 )
popd
echo.
echo   STEP 2 of 2: Harrison Gale reads the opening and the video is put together.
echo   About 1,080 ElevenLabs characters. About 870 of them are saved and re-used
echo   by the full Clancy video, so the test really costs about 200.
echo.
call run.bat scripts\clancy_test.txt out\clancy_test
