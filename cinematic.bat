@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Faheem Video Studio: Cinematic Islamic video ===
where python >nul 2>nul || (echo Python nahi mila. python.org se install karein, "Add to PATH" tick karein. & pause & exit /b)
where ffmpeg >nul 2>nul || (echo ffmpeg install ho raha hai... & winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements & echo Ab yeh window band kar ke cinematic.bat dobara chalayein. & pause & exit /b)
python -c "import edge_tts" 2>nul || python -m pip install edge-tts

rem --- Auto update: GitHub se nayi script (internet na ho to purani hi chalegi) ---
set "RAW=https://raw.githubusercontent.com/nazfaheem221-ops/faheem-video-studio/main"
if not exist pipeline mkdir pipeline
curl -fsSL "%RAW%/pipeline/cinematic_episode.py" -o "pipeline\cinematic_episode.py.new" 2>nul
if exist "pipeline\cinematic_episode.py.new" (
  python -m py_compile "pipeline\cinematic_episode.py.new" 2>nul && (
    move /y "pipeline\cinematic_episode.py.new" "pipeline\cinematic_episode.py" >nul
    echo Script updated: GitHub ka naya version.
  ) || del "pipeline\cinematic_episode.py.new"
) else (
  echo Update nahi hua, purani script chal rahi hai.
)
curl -fsSL "%RAW%/cinematic.bat" -o "cinematic.bat.new" 2>nul

python pipeline\cinematic_episode.py latest %*
echo.
echo Video Downloads folder mein hai. Ruk gaya ho to dobara chalayein, wahin se shuru hoga.
if exist "cinematic.bat.new" (for %%A in ("cinematic.bat.new") do if %%~zA GTR 300 (copy /y "cinematic.bat.new" "cinematic.bat" >nul & del "cinematic.bat.new" & pause & exit /b))
pause
