@echo off
cd /d "%~dp0"
title How Did Cavemen Survive Injuries - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the injuries script and builds the video (about 10 minutes).
echo   About 8,087 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted: it reuses the cartoon backgrounds of the pleasure and after-death videos.
echo.
if not exist "plates\injury" mkdir "plates\injury"
if not exist "plates\injury\ad_forest_floor.png" copy /y "plates\afterdeath\ad_forest_floor.png" "plates\injury\" >nul
if not exist "plates\injury\ad_forest_floor.json" if exist "plates\afterdeath\ad_forest_floor.json" copy /y "plates\afterdeath\ad_forest_floor.json" "plates\injury\" >nul
if not exist "plates\injury\ad_hospital_room.png" copy /y "plates\afterdeath\ad_hospital_room.png" "plates\injury\" >nul
if not exist "plates\injury\ad_hospital_room.json" if exist "plates\afterdeath\ad_hospital_room.json" copy /y "plates\afterdeath\ad_hospital_room.json" "plates\injury\" >nul
if not exist "plates\injury\ad_meadow_green.png" copy /y "plates\afterdeath\ad_meadow_green.png" "plates\injury\" >nul
if not exist "plates\injury\ad_meadow_green.json" if exist "plates\afterdeath\ad_meadow_green.json" copy /y "plates\afterdeath\ad_meadow_green.json" "plates\injury\" >nul
if not exist "plates\injury\ad_meadow_night.png" copy /y "plates\afterdeath\ad_meadow_night.png" "plates\injury\" >nul
if not exist "plates\injury\ad_meadow_night.json" if exist "plates\afterdeath\ad_meadow_night.json" copy /y "plates\afterdeath\ad_meadow_night.json" "plates\injury\" >nul
if not exist "plates\injury\ad_winter_field.png" copy /y "plates\afterdeath\ad_winter_field.png" "plates\injury\" >nul
if not exist "plates\injury\ad_winter_field.json" if exist "plates\afterdeath\ad_winter_field.json" copy /y "plates\afterdeath\ad_winter_field.json" "plates\injury\" >nul
if not exist "plates\injury\pl_campfire.png" copy /y "plates\pleasure\pl_campfire.png" "plates\injury\" >nul
if not exist "plates\injury\pl_campfire.json" if exist "plates\pleasure\pl_campfire.json" copy /y "plates\pleasure\pl_campfire.json" "plates\injury\" >nul
if not exist "plates\injury\pl_cave_fire.png" copy /y "plates\pleasure\pl_cave_fire.png" "plates\injury\" >nul
if not exist "plates\injury\pl_cave_fire.json" if exist "plates\pleasure\pl_cave_fire.json" copy /y "plates\pleasure\pl_cave_fire.json" "plates\injury\" >nul
if not exist "plates\injury\pl_cave_hands.png" copy /y "plates\pleasure\pl_cave_hands.png" "plates\injury\" >nul
if not exist "plates\injury\pl_cave_hands.json" if exist "plates\pleasure\pl_cave_hands.json" copy /y "plates\pleasure\pl_cave_hands.json" "plates\injury\" >nul
if not exist "plates\injury\pl_cave_slab.png" copy /y "plates\pleasure\pl_cave_slab.png" "plates\injury\" >nul
if not exist "plates\injury\pl_cave_slab.json" if exist "plates\pleasure\pl_cave_slab.json" copy /y "plates\pleasure\pl_cave_slab.json" "plates\injury\" >nul
if not exist "plates\injury\pl_dig.png" copy /y "plates\pleasure\pl_dig.png" "plates\injury\" >nul
if not exist "plates\injury\pl_dig.json" if exist "plates\pleasure\pl_dig.json" copy /y "plates\pleasure\pl_dig.json" "plates\injury\" >nul
if not exist "plates\injury\pl_egypt_healer.png" copy /y "plates\pleasure\pl_egypt_healer.png" "plates\injury\" >nul
if not exist "plates\injury\pl_egypt_healer.json" if exist "plates\pleasure\pl_egypt_healer.json" copy /y "plates\pleasure\pl_egypt_healer.json" "plates\injury\" >nul
if not exist "plates\injury\pl_lab.png" copy /y "plates\pleasure\pl_lab.png" "plates\injury\" >nul
if not exist "plates\injury\pl_lab.json" if exist "plates\pleasure\pl_lab.json" copy /y "plates\pleasure\pl_lab.json" "plates\injury\" >nul
if not exist "plates\injury\pl_museum.png" copy /y "plates\pleasure\pl_museum.png" "plates\injury\" >nul
if not exist "plates\injury\pl_museum.json" if exist "plates\pleasure\pl_museum.json" copy /y "plates\pleasure\pl_museum.json" "plates\injury\" >nul
if not exist "plates\injury\pl_raqefet.png" copy /y "plates\pleasure\pl_raqefet.png" "plates\injury\" >nul
if not exist "plates\injury\pl_raqefet.json" if exist "plates\pleasure\pl_raqefet.json" copy /y "plates\pleasure\pl_raqefet.json" "plates\injury\" >nul
if not exist "plates\injury\pl_sulawesi.png" copy /y "plates\pleasure\pl_sulawesi.png" "plates\injury\" >nul
if not exist "plates\injury\pl_sulawesi.json" if exist "plates\pleasure\pl_sulawesi.json" copy /y "plates\pleasure\pl_sulawesi.json" "plates\injury\" >nul
python -c "import re,os,sys;t=open('scripts/injury.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/injury/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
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
call run.bat scripts\injury.txt out\injury
