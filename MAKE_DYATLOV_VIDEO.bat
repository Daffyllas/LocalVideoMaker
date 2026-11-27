@echo off
cd /d "%~dp0"
title Dyatlov Pass - record and render (horror channel, INK look)
echo.
echo   Records Harrison Gale reading the Dyatlov Pass script and builds the video (about 12 minutes).
echo   About 9,000 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   Sound: a quiet dark drone behind the voice and the horror effects. No pictures are painted here.
echo.
python -c "import re,os,sys;t=open('plates/dyatlov.txt',encoding='utf-8').read();n=re.findall(r'^(dy_[a-z0-9_]+)\s*\|',t,re.M);m=[x for x in n if not os.path.exists('plates/dyatlov/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
if errorlevel 1 (
  echo.
  echo   Some pictures are missing - click PAINT_DYATLOV_PICTURES.bat first. Nothing was recorded, no credits used.
  echo.
  pause
  exit /b 1
)
echo.
REM 3 cores: all cores at once ran Windows out of memory (WinError 1450) on the Clancy video.
set VM_JOBS=3
call run.bat scripts\dyatlov.txt out\dyatlov
