@echo off
cd /d "%~dp0"
title Did Cavemen Have Pets - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the pets script and builds the video (about 9 minutes).
echo   About 7,400 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted: it reuses the cartoon backgrounds of the pleasure, after-death and sleep videos.
echo.
if not exist "plates\pets" mkdir "plates\pets"
if not exist "plates\pets\ad_cemetery.png" copy /y "plates\afterdeath\ad_cemetery.png" "plates\pets\" >nul
if not exist "plates\pets\ad_cemetery.json" if exist "plates\afterdeath\ad_cemetery.json" copy /y "plates\afterdeath\ad_cemetery.json" "plates\pets\" >nul
if not exist "plates\pets\ad_farm_field.png" copy /y "plates\afterdeath\ad_farm_field.png" "plates\pets\" >nul
if not exist "plates\pets\ad_farm_field.json" if exist "plates\afterdeath\ad_farm_field.json" copy /y "plates\afterdeath\ad_farm_field.json" "plates\pets\" >nul
if not exist "plates\pets\ad_forest_floor.png" copy /y "plates\afterdeath\ad_forest_floor.png" "plates\pets\" >nul
if not exist "plates\pets\ad_forest_floor.json" if exist "plates\afterdeath\ad_forest_floor.json" copy /y "plates\afterdeath\ad_forest_floor.json" "plates\pets\" >nul
if not exist "plates\pets\ad_meadow_green.png" copy /y "plates\afterdeath\ad_meadow_green.png" "plates\pets\" >nul
if not exist "plates\pets\ad_meadow_green.json" if exist "plates\afterdeath\ad_meadow_green.json" copy /y "plates\afterdeath\ad_meadow_green.json" "plates\pets\" >nul
if not exist "plates\pets\ad_meadow_night.png" copy /y "plates\afterdeath\ad_meadow_night.png" "plates\pets\" >nul
if not exist "plates\pets\ad_meadow_night.json" if exist "plates\afterdeath\ad_meadow_night.json" copy /y "plates\afterdeath\ad_meadow_night.json" "plates\pets\" >nul
if not exist "plates\pets\ad_winter_field.png" copy /y "plates\afterdeath\ad_winter_field.png" "plates\pets\" >nul
if not exist "plates\pets\ad_winter_field.json" if exist "plates\afterdeath\ad_winter_field.json" copy /y "plates\afterdeath\ad_winter_field.json" "plates\pets\" >nul
if not exist "plates\pets\pl_cave_slab.png" copy /y "plates\pleasure\pl_cave_slab.png" "plates\pets\" >nul
if not exist "plates\pets\pl_cave_slab.json" if exist "plates\pleasure\pl_cave_slab.json" copy /y "plates\pleasure\pl_cave_slab.json" "plates\pets\" >nul
if not exist "plates\pets\pl_cave_snow.png" copy /y "plates\pleasure\pl_cave_snow.png" "plates\pets\" >nul
if not exist "plates\pets\pl_cave_snow.json" if exist "plates\pleasure\pl_cave_snow.json" copy /y "plates\pleasure\pl_cave_snow.json" "plates\pets\" >nul
if not exist "plates\pets\pl_cave_sunset.png" copy /y "plates\pleasure\pl_cave_sunset.png" "plates\pets\" >nul
if not exist "plates\pets\pl_cave_sunset.json" if exist "plates\pleasure\pl_cave_sunset.json" copy /y "plates\pleasure\pl_cave_sunset.json" "plates\pets\" >nul
if not exist "plates\pets\pl_dig.png" copy /y "plates\pleasure\pl_dig.png" "plates\pets\" >nul
if not exist "plates\pets\pl_dig.json" if exist "plates\pleasure\pl_dig.json" copy /y "plates\pleasure\pl_dig.json" "plates\pets\" >nul
if not exist "plates\pets\pl_egypt_hall.png" copy /y "plates\pleasure\pl_egypt_hall.png" "plates\pets\" >nul
if not exist "plates\pets\pl_egypt_hall.json" if exist "plates\pleasure\pl_egypt_hall.json" copy /y "plates\pleasure\pl_egypt_hall.json" "plates\pets\" >nul
if not exist "plates\pets\pl_lab.png" copy /y "plates\pleasure\pl_lab.png" "plates\pets\" >nul
if not exist "plates\pets\pl_lab.json" if exist "plates\pleasure\pl_lab.json" copy /y "plates\pleasure\pl_lab.json" "plates\pets\" >nul
if not exist "plates\pets\pl_roman_bath.png" copy /y "plates\pleasure\pl_roman_bath.png" "plates\pets\" >nul
if not exist "plates\pets\pl_roman_bath.json" if exist "plates\pleasure\pl_roman_bath.json" copy /y "plates\pleasure\pl_roman_bath.json" "plates\pets\" >nul
if not exist "plates\pets\pl_tomb.png" copy /y "plates\pleasure\pl_tomb.png" "plates\pets\" >nul
if not exist "plates\pets\pl_tomb.json" if exist "plates\pleasure\pl_tomb.json" copy /y "plates\pleasure\pl_tomb.json" "plates\pets\" >nul
if not exist "plates\pets\pl_valdaro.png" copy /y "plates\pleasure\pl_valdaro.png" "plates\pets\" >nul
if not exist "plates\pets\pl_valdaro.json" if exist "plates\pleasure\pl_valdaro.json" copy /y "plates\pleasure\pl_valdaro.json" "plates\pets\" >nul
if not exist "plates\pets\pl_wheat.png" copy /y "plates\pleasure\pl_wheat.png" "plates\pets\" >nul
if not exist "plates\pets\pl_wheat.json" if exist "plates\pleasure\pl_wheat.json" copy /y "plates\pleasure\pl_wheat.json" "plates\pets\" >nul
if not exist "plates\pets\s_bedroom_night.png" copy /y "plates\sleep\s_bedroom_night.png" "plates\pets\" >nul
if not exist "plates\pets\s_bedroom_night.json" if exist "plates\sleep\s_bedroom_night.json" copy /y "plates\sleep\s_bedroom_night.json" "plates\pets\" >nul
if not exist "plates\pets\s_nile_marsh.png" copy /y "plates\sleep\s_nile_marsh.png" "plates\pets\" >nul
if not exist "plates\pets\s_nile_marsh.json" if exist "plates\sleep\s_nile_marsh.json" copy /y "plates\sleep\s_nile_marsh.json" "plates\pets\" >nul
if not exist "plates\pets\s_tundra_day.png" copy /y "plates\sleep\s_tundra_day.png" "plates\pets\" >nul
if not exist "plates\pets\s_tundra_day.json" if exist "plates\sleep\s_tundra_day.json" copy /y "plates\sleep\s_tundra_day.json" "plates\pets\" >nul
python -c "import re,os,sys;t=open('scripts/pets.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/pets/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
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
call run.bat scripts\pets.txt out\pets
