@echo off
cd /d "%~dp0"
title How Did Cavemen Stay Clean - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the clean script and builds the video (about 10 and a half minutes).
echo   About 8,900 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted: it reuses the cartoon backgrounds of the pleasure, after-death and sleep videos.
echo.
if not exist "plates\clean" mkdir "plates\clean"
if not exist "plates\clean\ad_forest_floor.png" copy /y "plates\afterdeath\ad_forest_floor.png" "plates\clean\" >nul
if not exist "plates\clean\ad_forest_floor.json" if exist "plates\afterdeath\ad_forest_floor.json" copy /y "plates\afterdeath\ad_forest_floor.json" "plates\clean\" >nul
if not exist "plates\clean\ad_meadow_green.png" copy /y "plates\afterdeath\ad_meadow_green.png" "plates\clean\" >nul
if not exist "plates\clean\ad_meadow_green.json" if exist "plates\afterdeath\ad_meadow_green.json" copy /y "plates\afterdeath\ad_meadow_green.json" "plates\clean\" >nul
if not exist "plates\clean\pl_cave_slab.png" copy /y "plates\pleasure\pl_cave_slab.png" "plates\clean\" >nul
if not exist "plates\clean\pl_cave_slab.json" if exist "plates\pleasure\pl_cave_slab.json" copy /y "plates\pleasure\pl_cave_slab.json" "plates\clean\" >nul
if not exist "plates\clean\pl_cave_snow.png" copy /y "plates\pleasure\pl_cave_snow.png" "plates\clean\" >nul
if not exist "plates\clean\pl_cave_snow.json" if exist "plates\pleasure\pl_cave_snow.json" copy /y "plates\pleasure\pl_cave_snow.json" "plates\clean\" >nul
if not exist "plates\clean\pl_dig.png" copy /y "plates\pleasure\pl_dig.png" "plates\clean\" >nul
if not exist "plates\clean\pl_dig.json" if exist "plates\pleasure\pl_dig.json" copy /y "plates\pleasure\pl_dig.json" "plates\clean\" >nul
if not exist "plates\clean\pl_egypt_hall.png" copy /y "plates\pleasure\pl_egypt_hall.png" "plates\clean\" >nul
if not exist "plates\clean\pl_egypt_hall.json" if exist "plates\pleasure\pl_egypt_hall.json" copy /y "plates\pleasure\pl_egypt_hall.json" "plates\clean\" >nul
if not exist "plates\clean\pl_great_bath.png" copy /y "plates\pleasure\pl_great_bath.png" "plates\clean\" >nul
if not exist "plates\clean\pl_great_bath.json" if exist "plates\pleasure\pl_great_bath.json" copy /y "plates\pleasure\pl_great_bath.json" "plates\clean\" >nul
if not exist "plates\clean\pl_hotspring.png" copy /y "plates\pleasure\pl_hotspring.png" "plates\clean\" >nul
if not exist "plates\clean\pl_hotspring.json" if exist "plates\pleasure\pl_hotspring.json" copy /y "plates\pleasure\pl_hotspring.json" "plates\clean\" >nul
if not exist "plates\clean\pl_lab.png" copy /y "plates\pleasure\pl_lab.png" "plates\clean\" >nul
if not exist "plates\clean\pl_lab.json" if exist "plates\pleasure\pl_lab.json" copy /y "plates\pleasure\pl_lab.json" "plates\clean\" >nul
if not exist "plates\clean\pl_mesopotamia.png" copy /y "plates\pleasure\pl_mesopotamia.png" "plates\clean\" >nul
if not exist "plates\clean\pl_mesopotamia.json" if exist "plates\pleasure\pl_mesopotamia.json" copy /y "plates\pleasure\pl_mesopotamia.json" "plates\clean\" >nul
if not exist "plates\clean\pl_museum.png" copy /y "plates\pleasure\pl_museum.png" "plates\clean\" >nul
if not exist "plates\clean\pl_museum.json" if exist "plates\pleasure\pl_museum.json" copy /y "plates\pleasure\pl_museum.json" "plates\clean\" >nul
if not exist "plates\clean\pl_roman_bath.png" copy /y "plates\pleasure\pl_roman_bath.png" "plates\clean\" >nul
if not exist "plates\clean\pl_roman_bath.json" if exist "plates\pleasure\pl_roman_bath.json" copy /y "plates\pleasure\pl_roman_bath.json" "plates\clean\" >nul
if not exist "plates\clean\pl_sumer_stage.png" copy /y "plates\pleasure\pl_sumer_stage.png" "plates\clean\" >nul
if not exist "plates\clean\pl_sumer_stage.json" if exist "plates\pleasure\pl_sumer_stage.json" copy /y "plates\pleasure\pl_sumer_stage.json" "plates\clean\" >nul
if not exist "plates\clean\s_bedroom_night.png" copy /y "plates\sleep\s_bedroom_night.png" "plates\clean\" >nul
if not exist "plates\clean\s_bedroom_night.json" if exist "plates\sleep\s_bedroom_night.json" copy /y "plates\sleep\s_bedroom_night.json" "plates\clean\" >nul
if not exist "plates\clean\s_nile_marsh.png" copy /y "plates\sleep\s_nile_marsh.png" "plates\clean\" >nul
if not exist "plates\clean\s_nile_marsh.json" if exist "plates\sleep\s_nile_marsh.json" copy /y "plates\sleep\s_nile_marsh.json" "plates\clean\" >nul
if not exist "plates\clean\s_savanna_dusk.png" copy /y "plates\sleep\s_savanna_dusk.png" "plates\clean\" >nul
if not exist "plates\clean\s_savanna_dusk.json" if exist "plates\sleep\s_savanna_dusk.json" copy /y "plates\sleep\s_savanna_dusk.json" "plates\clean\" >nul
if not exist "plates\clean\s_tundra_day.png" copy /y "plates\sleep\s_tundra_day.png" "plates\clean\" >nul
if not exist "plates\clean\s_tundra_day.json" if exist "plates\sleep\s_tundra_day.json" copy /y "plates\sleep\s_tundra_day.json" "plates\clean\" >nul
python -c "import re,os,sys;t=open('scripts/clean.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/clean/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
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
call run.bat scripts\clean.txt out\clean
