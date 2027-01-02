@echo off
rem FVS-CONCAT-BAT
chcp 65001 >nul
cd /d "%~dp0"
echo === Concat mein episode (clips + awaaz + captions) ===
python -c "import sys" >nul 2>nul || (echo Python nahi mila. python.org se install karein, "Add to PATH" tick karein. & pause & exit /b)
set "RAW=https://raw.githubusercontent.com/nazfaheem221-ops/faheem-video-studio/main"
set "PY=pipeline\concat_project.py"
if not exist pipeline mkdir pipeline
if exist "%PY%.new" del "%PY%.new"
curl -fsSL --proto =https --tlsv1.2 "%RAW%/pipeline/concat_project.py" -o "%PY%.new" 2>nul
if exist "%PY%.new" (
  python -m py_compile "%PY%.new" 2>nul && findstr /c:"FVS-CONCAT" "%PY%.new" >nul 2>nul && (move /y "%PY%.new" "%PY%" >nul & echo Concat script updated.) || del "%PY%.new"
)
if not exist "%PY%" (echo %PY% nahi mili. GitHub se repo dobara download karein. & pause & exit /b)

rem Concat khula na ho to khol do (Settings > Automation > "Scripts and apps" ON hona chahiye)
set "CX=%LOCALAPPDATA%\Programs\Concat\concat.exe"
if not exist "%CX%" set "CX=%ProgramFiles%\Concat\concat.exe"
tasklist /fi "imagename eq concat.exe" 2>nul | find /i "concat.exe" >nul || (if exist "%CX%" (echo Concat khul raha hai... & start "" "%CX%" & timeout /t 8 >nul) else (echo Concat install nahi mila. Download: https://github.com/jub0t/Concat/releases/download/v0.2.15/Concat-0.2.15-windows-x86_64-setup.exe))

set "EP=%~1"
if "%EP%"=="" set /p "EP=Episode folder ka naam/path (jis mein clips\ aur voice\ hain): "
if "%EP%"=="" (echo Folder nahi diya. & pause & exit /b)
python "%PY%" "%EP%" %2 %3 %4 %5 %6 %7 %8 %9
echo.
echo Concat na mile to bhi "%EP%\concat" folder mein ordered_clips.txt, timeline.csv, .srt aur agent_task.md ban jate hain.
pause
