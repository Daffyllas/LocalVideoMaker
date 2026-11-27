@echo off
cd /d "%~dp0"
title Were Ancient Humans Jealous - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the jealousy script and builds the video (about 9 and a half minutes).
echo   About 8,126 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted: it reuses the cartoon backgrounds of the pleasure and after-death videos.
echo.
if not exist "plates\jealous" mkdir "plates\jealous"
if not exist "plates\jealous\ad_forest_floor.png" copy /y "plates\afterdeath\ad_forest_floor.png" "plates\jealous\" >nul
if not exist "plates\jealous\ad_forest_floor.json" if exist "plates\afterdeath\ad_forest_floor.json" copy /y "plates\afterdeath\ad_forest_floor.json" "plates\jealous\" >nul
if not exist "plates\jealous\ad_hospital_room.png" copy /y "plates\afterdeath\ad_hospital_room.png" "plates\jealous\" >nul
if not exist "plates\jealous\ad_hospital_room.json" if exist "plates\afterdeath\ad_hospital_room.json" copy /y "plates\afterdeath\ad_hospital_room.json" "plates\jealous\" >nul
if not exist "plates\jealous\ad_meadow_green.png" copy /y "plates\afterdeath\ad_meadow_green.png" "plates\jealous\" >nul
if not exist "plates\jealous\ad_meadow_green.json" if exist "plates\afterdeath\ad_meadow_green.json" copy /y "plates\afterdeath\ad_meadow_green.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_campfire.png" copy /y "plates\pleasure\pl_campfire.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_campfire.json" if exist "plates\pleasure\pl_campfire.json" copy /y "plates\pleasure\pl_campfire.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_cave_slab.png" copy /y "plates\pleasure\pl_cave_slab.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_cave_slab.json" if exist "plates\pleasure\pl_cave_slab.json" copy /y "plates\pleasure\pl_cave_slab.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_cave_sunset.png" copy /y "plates\pleasure\pl_cave_sunset.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_cave_sunset.json" if exist "plates\pleasure\pl_cave_sunset.json" copy /y "plates\pleasure\pl_cave_sunset.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_dig.png" copy /y "plates\pleasure\pl_dig.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_dig.json" if exist "plates\pleasure\pl_dig.json" copy /y "plates\pleasure\pl_dig.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_egypt_hall.png" copy /y "plates\pleasure\pl_egypt_hall.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_egypt_hall.json" if exist "plates\pleasure\pl_egypt_hall.json" copy /y "plates\pleasure\pl_egypt_hall.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_lab.png" copy /y "plates\pleasure\pl_lab.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_lab.json" if exist "plates\pleasure\pl_lab.json" copy /y "plates\pleasure\pl_lab.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_mesopotamia.png" copy /y "plates\pleasure\pl_mesopotamia.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_mesopotamia.json" if exist "plates\pleasure\pl_mesopotamia.json" copy /y "plates\pleasure\pl_mesopotamia.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_museum.png" copy /y "plates\pleasure\pl_museum.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_museum.json" if exist "plates\pleasure\pl_museum.json" copy /y "plates\pleasure\pl_museum.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_roman_bath.png" copy /y "plates\pleasure\pl_roman_bath.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_roman_bath.json" if exist "plates\pleasure\pl_roman_bath.json" copy /y "plates\pleasure\pl_roman_bath.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_sulawesi.png" copy /y "plates\pleasure\pl_sulawesi.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_sulawesi.json" if exist "plates\pleasure\pl_sulawesi.json" copy /y "plates\pleasure\pl_sulawesi.json" "plates\jealous\" >nul
if not exist "plates\jealous\pl_sumer_stage.png" copy /y "plates\pleasure\pl_sumer_stage.png" "plates\jealous\" >nul
if not exist "plates\jealous\pl_sumer_stage.json" if exist "plates\pleasure\pl_sumer_stage.json" copy /y "plates\pleasure\pl_sumer_stage.json" "plates\jealous\" >nul
python -c "import re,os,sys;t=open('scripts/jealous.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/jealous/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
if errorlevel 1 (
  echo.
  echo   Some pictures are missing - nothing was recorded, no credits used. Tell Claude which ones.
  echo.
  pause
  exit /b 1
)
echo.
REM 3 cores: all cores at once ran Windows out of memory (WinError 1450) on the Clancy video.
set VM_JOBS=3
call run.bat scripts\jealous.txt out\jealous
