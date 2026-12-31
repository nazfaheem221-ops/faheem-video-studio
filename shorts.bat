@echo off
rem FVS-SHORTS-BAT
chcp 65001 >nul
cd /d "%~dp0"
echo === Shorts / Reels / TikTok clips ===
set "RAW=https://raw.githubusercontent.com/nazfaheem221-ops/faheem-video-studio/main"
set "PY=pipeline\make_shorts.py"
if not exist pipeline mkdir pipeline
if exist "%PY%.new" del "%PY%.new"
curl -fsSL --proto =https --tlsv1.2 "%RAW%/pipeline/make_shorts.py" -o "%PY%.new" 2>nul
if exist "%PY%.new" (
  python -m py_compile "%PY%.new" 2>nul && findstr /c:"FVS-SHORTS" "%PY%.new" >nul 2>nul && (move /y "%PY%.new" "%PY%" >nul & echo Shorts script updated.) || del "%PY%.new"
)
if "%~1"=="" (python "%PY%" all) else (python "%PY%" %*)
echo.
echo Clips har video ke folder mein "shorts" ke andar hain, captions.txt ke saath.
pause
