@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Faheem Video Studio: Cinematic Islamic video ===
where python >nul 2>nul || (echo Python nahi mila. python.org se install karein, "Add to PATH" tick karein. & pause & exit /b)
where ffmpeg >nul 2>nul || (echo ffmpeg install ho raha hai... & winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements & echo Ab yeh window band kar ke cinematic.bat dobara chalayein. & pause & exit /b)
python -c "import edge_tts" 2>nul || python -m pip install edge-tts
python pipeline\cinematic_episode.py latest %*
echo.
echo Video Downloads folder mein hai. Ruk gaya ho to dobara chalayein, wahin se shuru hoga.
pause
