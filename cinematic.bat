@echo off
rem FVS-CINEMATIC-BAT  (yeh line update jaanch ke liye zaroori hai, mat hatayein)
chcp 65001 >nul
cd /d "%~dp0"
echo === Faheem Video Studio: Cinematic Islamic video ===
python -c "import sys" >nul 2>nul || (echo Python nahi mila. python.org se install karein, "Add to PATH" tick karein. & pause & exit /b)
where ffmpeg >nul 2>nul || (echo ffmpeg install ho raha hai... & winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements & echo Ab yeh window band kar ke cinematic.bat dobara chalayein. & pause & exit /b)
python -c "import edge_tts" 2>nul || python -m pip install edge-tts

rem --- Auto update: sirf is repo ki main branch se, sirf https par ---
rem Nayi script tabhi lagti hai jab (1) poori download ho, (2) python -m py_compile pass ho,
rem (3) us mein FVS-CINEMATIC-PIPELINE nishaan ho. Warna purani script hi chalti hai (backup: .bak).
set "RAW=https://raw.githubusercontent.com/nazfaheem221-ops/faheem-video-studio/main"
set "PY=pipeline\cinematic_episode.py"
if not exist pipeline mkdir pipeline
if exist "%PY%.new" del "%PY%.new"
curl -fsSL --proto =https --tlsv1.2 "%RAW%/pipeline/cinematic_episode.py" -o "%PY%.new" 2>nul
if not exist "%PY%.new" goto noupdate
python -m py_compile "%PY%.new" 2>nul || goto badupdate
findstr /b /c:"# FVS-CINEMATIC-PIPELINE" "%PY%.new" >nul 2>nul || goto badupdate
if exist "%PY%" copy /y "%PY%" "%PY%.bak" >nul
move /y "%PY%.new" "%PY%" >nul
echo Script updated: GitHub ka naya version (purani: %PY%.bak).
goto updated
:badupdate
echo Nayi script jaanch mein fail, purani hi chal rahi hai.
del "%PY%.new" 2>nul
goto updated
:noupdate
echo Update nahi hua (internet?), purani script chal rahi hai.
:updated
if exist "cinematic.bat.new" del "cinematic.bat.new"
curl -fsSL --proto =https --tlsv1.2 "%RAW%/cinematic.bat" -o "cinematic.bat.new" 2>nul
if exist "cinematic.bat.new" (findstr /c:"FVS-CINEMATIC-BAT" "cinematic.bat.new" >nul 2>nul || del "cinematic.bat.new")

if not exist "%PY%" (echo %PY% nahi mili. GitHub se repo dobara download karein. & pause & exit /b)
set "MODE=latest"
if /i "%~1"=="all" (set "MODE=" & echo Auto-Pilot: saari baqi episodes...)
python "%PY%" %MODE% %*
echo.
echo Video Downloads folder mein hai. Ruk gaya ho to dobara chalayein, wahin se shuru hoga.
if exist "cinematic.bat.new" (for %%A in ("cinematic.bat.new") do if %%~zA GTR 300 (copy /y "cinematic.bat" "cinematic.bat.bak" >nul & copy /y "cinematic.bat.new" "cinematic.bat" >nul & del "cinematic.bat.new" & pause & exit /b))
pause
