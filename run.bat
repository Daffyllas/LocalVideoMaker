@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title Video Maker

REM  Just double-click this file. It renders script.txt.
REM
REM  Or from a terminal:
REM     run.bat                              renders script.txt
REM     run.bat myscript.txt                 renders your own file
REM     run.bat myscript.txt out\myvideo     ...into a folder you choose
REM     run.bat --style pastel script.txt out\pastel_version
REM     run.bat --style pixel scripts\example_pixel.py out\scapula

REM No style is passed unless you ask for one, so the STYLE: line at the top
REM of the script decides how the video is drawn.
set "STYLEARG="
set "STYLE=(from the script)"
set "SCRIPT=%~1"
set "OUTDIR=%~2"
if /i "%~1"=="--style" (
  set "STYLEARG=--style %~2"
  set "STYLE=%~2"
  set "SCRIPT=%~3"
  set "OUTDIR=%~4"
)
if "%SCRIPT%"=="" set "SCRIPT=script.txt"
if "%OUTDIR%"=="" set "OUTDIR=out\video"

if not exist "%SCRIPT%" (
  echo.
  echo   ERROR: cannot find "%SCRIPT%".
  echo   Open script.txt, paste your script, save, then run this again.
  echo.
  pause & exit /b 1
)

echo ============================================================
echo   VIDEO MAKER
echo   script=%SCRIPT%   style=%STYLE%   out=%OUTDIR%
echo ============================================================
echo.

echo [1/4] Locating python...
where python >nul 2>&1
if errorlevel 1 (
  echo    ERROR: python is not on PATH. Install Python 3.9+ from python.org
  echo    and tick "Add Python to PATH" during setup.
  pause & exit /b 1
)
for /f "delims=" %%i in ('python -c "import sysconfig,os;print(sysconfig.get_path('scripts', os.name+'_user'))" 2^>nul') do set "PYUSER=%%i"
for /f "delims=" %%i in ('python -c "import sysconfig;print(sysconfig.get_path('scripts'))" 2^>nul') do set "PYSYS=%%i"
set "PATH=%PATH%;%PYUSER%;%PYSYS%"
python -c "import numpy, PIL, skia" >nul 2>&1
if errorlevel 1 (
  echo    Installing numpy, Pillow and skia...
  python -m pip install --quiet -r requirements.txt
)
echo    OK.

echo [2/4] Checking ffmpeg...
if not exist "tools\ffmpeg\bin\ffmpeg.exe" (
  where ffmpeg >nul 2>&1
  if errorlevel 1 (
    echo    Downloading ffmpeg ^(one time, ~80 MB^)...
    if not exist tools mkdir tools
    curl -L -o tools\ffmpeg.zip https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip
    if errorlevel 1 ( echo    ERROR: download failed - check your internet connection. & pause & exit /b 1 )
    echo    Extracting...
    tar -xf tools\ffmpeg.zip -C tools
    for /d %%d in (tools\ffmpeg-*) do move "%%d" tools\ffmpeg >nul
    del tools\ffmpeg.zip
  )
)
if exist "tools\ffmpeg\bin\ffmpeg.exe" set "PATH=%PATH%;%CD%\tools\ffmpeg\bin"
where ffmpeg >nul 2>&1
if errorlevel 1 ( echo    ERROR: ffmpeg still missing. & pause & exit /b 1 )
echo    OK.

echo [3/4] Checking voices...
REM Nothing is downloaded here any more. Every part is spoken in a voice you
REM recorded yourself, so what this checks is that the engine is installed and
REM that there is at least one recording for it to work from.
if not exist voices mkdir voices
if not exist "tools\voice_env" if not exist "voices\custom" (
  echo.
  echo    No voices yet. Voices are recorded, not downloaded:
  echo      1. run  tools\install_voice_cloning.bat   ^(one time^)
  echo      2. open edit.bat, go to the Voices tab, record yourself
  echo.
  echo    Name a voice after a character ^(sam^) and it is used for them
  echo    automatically. Name one 'narrator' for the narration.
  echo.
  pause & exit /b 1
)
echo    OK.

echo [4/4] Making the video...
echo.
echo.
echo   SAID vs SHOWN - every line, who does what. [!!] is a line with nobody doing it.
python tools\coverage.py "%SCRIPT%"
echo.
echo   BEAT SHEET - one frame per line, the line and the actions under it. Check it before the render.
if not exist "%OUTDIR%" mkdir "%OUTDIR%"
python tools\beat_sheet.py "%SCRIPT%" "%OUTDIR%\beats"
echo   ^(open  %OUTDIR%\beats_1.png  - a beat whose picture is not what the line says is a beat to fix in the script^)
echo.
set "JOBSARG="
if defined VM_JOBS set "JOBSARG=--jobs %VM_JOBS%"
python make_video.py %STYLEARG% %JOBSARG% --script "%SCRIPT%" --out "%OUTDIR%"
if errorlevel 1 ( echo. & echo Something went wrong above. & pause & exit /b 1 )

echo.
echo ============================================================
echo   DONE!  Files are in the  %OUTDIR%  folder.
echo ============================================================
explorer "%OUTDIR%"
pause
