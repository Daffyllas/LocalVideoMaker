@echo off
cd /d "%~dp0"
title Jeffrey Dahmer - record and render (horror channel, INK look)
echo.
echo   Records Harrison Gale reading the Jeffrey Dahmer script and builds the video.
echo   About 15,700 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   Sound: a quiet dark drone behind the voice and the horror effects. No pictures are painted here.
echo.
python -c "import re,os,sys;t=open('plates/dahmer.txt',encoding='utf-8').read();n=re.findall(r'^(d_[a-z0-9_]+)\s*\|',t,re.M);m=[x for x in n if not os.path.exists('plates/dahmer/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
if errorlevel 1 (
  echo.
  echo   Some pictures are missing - click PAINT_DAHMER_PICTURES.bat first. Nothing was recorded, no credits used.
  echo.
  pause
  exit /b 1
)
echo.
REM The engine stops any render over 15,000 characters; this one needs about 15,700.
set ELEVEN_MAX_CHARS=17000
REM 3 cores: all cores at once ran Windows out of memory (WinError 1450) on the Clancy video.
set VM_JOBS=3
call run.bat scripts\dahmer.txt out\dahmer
