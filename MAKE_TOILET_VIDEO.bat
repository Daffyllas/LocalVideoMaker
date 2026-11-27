@echo off
cd /d "%~dp0"
title How Did Ancient Humans Go to the Toilet - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the toilet script and builds the video (about 10 minutes).
echo   About 8,600 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted: it reuses the cartoon backgrounds of the pleasure and after-death videos.
echo.
if not exist "plates\toilet" mkdir "plates\toilet"
if not exist "plates\toilet\ad_forest_floor.png" copy /y "plates\afterdeath\ad_forest_floor.png" "plates\toilet\" >nul
if not exist "plates\toilet\ad_forest_floor.json" if exist "plates\afterdeath\ad_forest_floor.json" copy /y "plates\afterdeath\ad_forest_floor.json" "plates\toilet\" >nul
if not exist "plates\toilet\ad_hospital_room.png" copy /y "plates\afterdeath\ad_hospital_room.png" "plates\toilet\" >nul
if not exist "plates\toilet\ad_hospital_room.json" if exist "plates\afterdeath\ad_hospital_room.json" copy /y "plates\afterdeath\ad_hospital_room.json" "plates\toilet\" >nul
if not exist "plates\toilet\ad_meadow_green.png" copy /y "plates\afterdeath\ad_meadow_green.png" "plates\toilet\" >nul
if not exist "plates\toilet\ad_meadow_green.json" if exist "plates\afterdeath\ad_meadow_green.json" copy /y "plates\afterdeath\ad_meadow_green.json" "plates\toilet\" >nul
if not exist "plates\toilet\ad_winter_field.png" copy /y "plates\afterdeath\ad_winter_field.png" "plates\toilet\" >nul
if not exist "plates\toilet\ad_winter_field.json" if exist "plates\afterdeath\ad_winter_field.json" copy /y "plates\afterdeath\ad_winter_field.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_campfire.png" copy /y "plates\pleasure\pl_campfire.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_campfire.json" if exist "plates\pleasure\pl_campfire.json" copy /y "plates\pleasure\pl_campfire.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_cave_fire.png" copy /y "plates\pleasure\pl_cave_fire.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_cave_fire.json" if exist "plates\pleasure\pl_cave_fire.json" copy /y "plates\pleasure\pl_cave_fire.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_cave_slab.png" copy /y "plates\pleasure\pl_cave_slab.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_cave_slab.json" if exist "plates\pleasure\pl_cave_slab.json" copy /y "plates\pleasure\pl_cave_slab.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_dig.png" copy /y "plates\pleasure\pl_dig.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_dig.json" if exist "plates\pleasure\pl_dig.json" copy /y "plates\pleasure\pl_dig.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_egypt_hall.png" copy /y "plates\pleasure\pl_egypt_hall.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_egypt_hall.json" if exist "plates\pleasure\pl_egypt_hall.json" copy /y "plates\pleasure\pl_egypt_hall.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_great_bath.png" copy /y "plates\pleasure\pl_great_bath.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_great_bath.json" if exist "plates\pleasure\pl_great_bath.json" copy /y "plates\pleasure\pl_great_bath.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_jiahu.png" copy /y "plates\pleasure\pl_jiahu.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_jiahu.json" if exist "plates\pleasure\pl_jiahu.json" copy /y "plates\pleasure\pl_jiahu.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_lab.png" copy /y "plates\pleasure\pl_lab.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_lab.json" if exist "plates\pleasure\pl_lab.json" copy /y "plates\pleasure\pl_lab.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_mesopotamia.png" copy /y "plates\pleasure\pl_mesopotamia.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_mesopotamia.json" if exist "plates\pleasure\pl_mesopotamia.json" copy /y "plates\pleasure\pl_mesopotamia.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_museum.png" copy /y "plates\pleasure\pl_museum.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_museum.json" if exist "plates\pleasure\pl_museum.json" copy /y "plates\pleasure\pl_museum.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_roman_bath.png" copy /y "plates\pleasure\pl_roman_bath.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_roman_bath.json" if exist "plates\pleasure\pl_roman_bath.json" copy /y "plates\pleasure\pl_roman_bath.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_sumer_stage.png" copy /y "plates\pleasure\pl_sumer_stage.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_sumer_stage.json" if exist "plates\pleasure\pl_sumer_stage.json" copy /y "plates\pleasure\pl_sumer_stage.json" "plates\toilet\" >nul
if not exist "plates\toilet\pl_wheat.png" copy /y "plates\pleasure\pl_wheat.png" "plates\toilet\" >nul
if not exist "plates\toilet\pl_wheat.json" if exist "plates\pleasure\pl_wheat.json" copy /y "plates\pleasure\pl_wheat.json" "plates\toilet\" >nul
python -c "import re,os,sys;t=open('scripts/toilet.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/toilet/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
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
call run.bat scripts\toilet.txt out\toilet
