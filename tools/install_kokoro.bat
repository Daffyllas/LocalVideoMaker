@echo off
setlocal
cd /d "%~dp0\.."
title Install the built-in voices
echo ============================================================
echo   BUILT-IN VOICES (Kokoro) - one time setup
echo.
echo   Free, Apache-licensed American and British English voices
echo   that need no recording. About 400 MB; the model itself
echo   (330 MB) downloads the first time a script uses one.
echo   Installs into tools\voice_env next to voice cloning.
echo ============================================================
echo.
where python >nul 2>&1
if errorlevel 1 ( echo ERROR: python is not on PATH. & pause & exit /b 1 )

if not exist "tools\voice_env" (
  echo [1/2] Creating an isolated environment...
  python -m venv tools\voice_env
  if errorlevel 1 ( echo ERROR: could not create the environment. & pause & exit /b 1 )
  tools\voice_env\Scripts\python.exe -m pip install --quiet --upgrade pip
  tools\voice_env\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0
)

echo [2/2] Installing Kokoro...
tools\voice_env\Scripts\python.exe -m pip install kokoro soundfile
if errorlevel 1 ( echo ERROR: the install failed - see above. & pause & exit /b 1 )
echo.
echo Done. In a script:   VOICE: narrator ^| am_michael
echo Voices: af_heart af_bella af_sarah af_nicole am_michael am_adam am_fenrir am_liam bm_george bf_emma
echo.
echo If a word is spoken as letters, install espeak-ng (https://github.com/espeak-ng/espeak-ng/releases)
echo and Kokoro will use it for words it does not know.
pause
