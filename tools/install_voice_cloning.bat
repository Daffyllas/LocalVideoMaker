@echo off
setlocal
cd /d "%~dp0\.."
title Install voice cloning
echo ============================================================
echo   VOICE CLONING - one time setup
echo.
echo   This downloads about 2 GB and takes several minutes.
echo   It installs into tools\voice_env and does NOT touch the
echo   rest of the app, so nothing can break if it goes wrong.
echo ============================================================
echo.
where python >nul 2>&1
if errorlevel 1 ( echo ERROR: python is not on PATH. & pause & exit /b 1 )

if not exist "tools\voice_env" (
  echo [1/3] Creating an isolated environment...
  python -m venv tools\voice_env
  if errorlevel 1 ( echo ERROR: could not create the environment. & pause & exit /b 1 )
)

echo [2/3] Installing PyTorch ^(CPU build - much smaller than the CUDA one^)...
tools\voice_env\Scripts\python.exe -m pip install --quiet --upgrade pip
tools\voice_env\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0 torchaudio==2.6.0
if errorlevel 1 (
  echo    CPU index failed, falling back to the default one...
  tools\voice_env\Scripts\python.exe -m pip install torch==2.6.0 torchaudio==2.6.0
)

echo [3/3] Installing Chatterbox...
tools\voice_env\Scripts\python.exe -m pip install chatterbox-tts
if errorlevel 1 ( echo ERROR: install failed - see the messages above. & pause & exit /b 1 )

tools\voice_env\Scripts\python.exe -c "import chatterbox; print('OK')" >nul 2>&1
if errorlevel 1 ( echo ERROR: chatterbox will not import. & pause & exit /b 1 )

echo.
echo ============================================================
echo   DONE. Open edit.bat, go to the Voices tab and record.
echo   The first voice you generate downloads the model
echo   ^(about 1 GB, one time^) so it will be slow once.
echo ============================================================
pause
