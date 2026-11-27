@echo off
cd /d "%~dp0"
title When Did Humans First Get High - record and render (Hypothesis.Animated)
echo.
echo   Records Eric reading the high script and builds the video (about 12 minutes).
echo   About 11,100 ElevenLabs characters, spent once. The voice is saved, so rendering again later is free.
echo   No pictures are painted: it reuses the cartoon backgrounds of the pleasure, after-death and sleep videos.
echo.
if not exist "plates\high" mkdir "plates\high"
if not exist "plates\high\ad_farm_field.png" copy /y "plates\afterdeath\ad_farm_field.png" "plates\high\" >nul
if not exist "plates\high\ad_farm_field.json" if exist "plates\afterdeath\ad_farm_field.json" copy /y "plates\afterdeath\ad_farm_field.json" "plates\high\" >nul
if not exist "plates\high\ad_forest_floor.png" copy /y "plates\afterdeath\ad_forest_floor.png" "plates\high\" >nul
if not exist "plates\high\ad_forest_floor.json" if exist "plates\afterdeath\ad_forest_floor.json" copy /y "plates\afterdeath\ad_forest_floor.json" "plates\high\" >nul
if not exist "plates\high\ad_meadow_green.png" copy /y "plates\afterdeath\ad_meadow_green.png" "plates\high\" >nul
if not exist "plates\high\ad_meadow_green.json" if exist "plates\afterdeath\ad_meadow_green.json" copy /y "plates\afterdeath\ad_meadow_green.json" "plates\high\" >nul
if not exist "plates\high\pl_cave_fire.png" copy /y "plates\pleasure\pl_cave_fire.png" "plates\high\" >nul
if not exist "plates\high\pl_cave_fire.json" if exist "plates\pleasure\pl_cave_fire.json" copy /y "plates\pleasure\pl_cave_fire.json" "plates\high\" >nul
if not exist "plates\high\pl_cave_hands.png" copy /y "plates\pleasure\pl_cave_hands.png" "plates\high\" >nul
if not exist "plates\high\pl_cave_hands.json" if exist "plates\pleasure\pl_cave_hands.json" copy /y "plates\pleasure\pl_cave_hands.json" "plates\high\" >nul
if not exist "plates\high\pl_cave_slab.png" copy /y "plates\pleasure\pl_cave_slab.png" "plates\high\" >nul
if not exist "plates\high\pl_cave_slab.json" if exist "plates\pleasure\pl_cave_slab.json" copy /y "plates\pleasure\pl_cave_slab.json" "plates\high\" >nul
if not exist "plates\high\pl_dig.png" copy /y "plates\pleasure\pl_dig.png" "plates\high\" >nul
if not exist "plates\high\pl_dig.json" if exist "plates\pleasure\pl_dig.json" copy /y "plates\pleasure\pl_dig.json" "plates\high\" >nul
if not exist "plates\high\pl_egypt_hall.png" copy /y "plates\pleasure\pl_egypt_hall.png" "plates\high\" >nul
if not exist "plates\high\pl_egypt_hall.json" if exist "plates\pleasure\pl_egypt_hall.json" copy /y "plates\pleasure\pl_egypt_hall.json" "plates\high\" >nul
if not exist "plates\high\pl_jiahu.png" copy /y "plates\pleasure\pl_jiahu.png" "plates\high\" >nul
if not exist "plates\high\pl_jiahu.json" if exist "plates\pleasure\pl_jiahu.json" copy /y "plates\pleasure\pl_jiahu.json" "plates\high\" >nul
if not exist "plates\high\pl_lab.png" copy /y "plates\pleasure\pl_lab.png" "plates\high\" >nul
if not exist "plates\high\pl_lab.json" if exist "plates\pleasure\pl_lab.json" copy /y "plates\pleasure\pl_lab.json" "plates\high\" >nul
if not exist "plates\high\pl_lascaux.png" copy /y "plates\pleasure\pl_lascaux.png" "plates\high\" >nul
if not exist "plates\high\pl_lascaux.json" if exist "plates\pleasure\pl_lascaux.json" copy /y "plates\pleasure\pl_lascaux.json" "plates\high\" >nul
if not exist "plates\high\pl_mesopotamia.png" copy /y "plates\pleasure\pl_mesopotamia.png" "plates\high\" >nul
if not exist "plates\high\pl_mesopotamia.json" if exist "plates\pleasure\pl_mesopotamia.json" copy /y "plates\pleasure\pl_mesopotamia.json" "plates\high\" >nul
if not exist "plates\high\pl_museum.png" copy /y "plates\pleasure\pl_museum.png" "plates\high\" >nul
if not exist "plates\high\pl_museum.json" if exist "plates\pleasure\pl_museum.json" copy /y "plates\pleasure\pl_museum.json" "plates\high\" >nul
if not exist "plates\high\pl_raqefet.png" copy /y "plates\pleasure\pl_raqefet.png" "plates\high\" >nul
if not exist "plates\high\pl_raqefet.json" if exist "plates\pleasure\pl_raqefet.json" copy /y "plates\pleasure\pl_raqefet.json" "plates\high\" >nul
if not exist "plates\high\pl_rooftop.png" copy /y "plates\pleasure\pl_rooftop.png" "plates\high\" >nul
if not exist "plates\high\pl_rooftop.json" if exist "plates\pleasure\pl_rooftop.json" copy /y "plates\pleasure\pl_rooftop.json" "plates\high\" >nul
if not exist "plates\high\pl_sulawesi.png" copy /y "plates\pleasure\pl_sulawesi.png" "plates\high\" >nul
if not exist "plates\high\pl_sulawesi.json" if exist "plates\pleasure\pl_sulawesi.json" copy /y "plates\pleasure\pl_sulawesi.json" "plates\high\" >nul
if not exist "plates\high\pl_wheat.png" copy /y "plates\pleasure\pl_wheat.png" "plates\high\" >nul
if not exist "plates\high\pl_wheat.json" if exist "plates\pleasure\pl_wheat.json" copy /y "plates\pleasure\pl_wheat.json" "plates\high\" >nul
if not exist "plates\high\s_bedroom_night.png" copy /y "plates\sleep\s_bedroom_night.png" "plates\high\" >nul
if not exist "plates\high\s_bedroom_night.json" if exist "plates\sleep\s_bedroom_night.json" copy /y "plates\sleep\s_bedroom_night.json" "plates\high\" >nul
if not exist "plates\high\s_nile_marsh.png" copy /y "plates\sleep\s_nile_marsh.png" "plates\high\" >nul
if not exist "plates\high\s_nile_marsh.json" if exist "plates\sleep\s_nile_marsh.json" copy /y "plates\sleep\s_nile_marsh.json" "plates\high\" >nul
if not exist "plates\high\s_savanna_dusk.png" copy /y "plates\sleep\s_savanna_dusk.png" "plates\high\" >nul
if not exist "plates\high\s_savanna_dusk.json" if exist "plates\sleep\s_savanna_dusk.json" copy /y "plates\sleep\s_savanna_dusk.json" "plates\high\" >nul
if not exist "plates\high\s_tundra_day.png" copy /y "plates\sleep\s_tundra_day.png" "plates\high\" >nul
if not exist "plates\high\s_tundra_day.json" if exist "plates\sleep\s_tundra_day.json" copy /y "plates\sleep\s_tundra_day.json" "plates\high\" >nul
if not exist "plates\high\s_tundra_night.png" copy /y "plates\sleep\s_tundra_night.png" "plates\high\" >nul
if not exist "plates\high\s_tundra_night.json" if exist "plates\sleep\s_tundra_night.json" copy /y "plates\sleep\s_tundra_night.json" "plates\high\" >nul
python -c "import re,os,sys;t=open('scripts/high.txt',encoding='utf-8').read();n=sorted(set(re.findall(r'^\[plate (\w+)\]',t,re.M)));m=[x for x in n if not os.path.exists('plates/high/'+x+'.png')];print('  Pictures: %%d of %%d ready'%%(len(n)-len(m),len(n)));[print('   missing:',x) for x in m];sys.exit(1 if m else 0)"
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
call run.bat scripts\high.txt out\high
