@echo off
cd /d "%~dp0"
title How Did Ancient Humans Sleep - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the sleep script and builds the video (about 11 minutes).
echo   About 8,900 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted here.
echo.
python -c "import re,os,sys;t=open('scripts/sleep.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/sleep/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
if errorlevel 1 (
  echo.
  echo   Some pictures are missing - click PAINT_SLEEP_PICTURES.bat first. Nothing was recorded, no credits used.
  echo.
  pause
  exit /b 1
)
echo.
REM 3 cores: all cores at once ran Windows out of memory (WinError 1450) on the Clancy video.
set VM_JOBS=3
call run.bat scripts\sleep.txt out\sleep
