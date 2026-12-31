@echo off
title Faheem Video Studio - Extension Install
echo.
echo  Faheem Video Studio extension download ho raha hai...
set "DEST=%USERPROFILE%\FaheemStudioExtension"
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$ErrorActionPreference='Stop';$z=\"$env:TEMP\fvs.zip\";$x=\"$env:TEMP\fvs\";" ^
 "Invoke-WebRequest 'https://github.com/nazfaheem221-ops/faheem-video-studio/archive/refs/heads/main.zip' -OutFile $z;" ^
 "if(Test-Path $x){Remove-Item $x -Recurse -Force};Expand-Archive $z $x -Force;" ^
 "if(Test-Path '%DEST%'){Remove-Item '%DEST%' -Recurse -Force};" ^
 "Copy-Item \"$x\faheem-video-studio-main\extension\" '%DEST%' -Recurse;Set-Clipboard '%DEST%'"
if errorlevel 1 (echo Download nahi hua. Internet check karke dobara chalayein. & pause & exit /b)
echo.
echo  Tayyar! Folder: %DEST%  (yeh address copy ho gaya hai)
echo.
echo  Ab sirf 3 kaam:
echo   1. Chrome khul raha hai - upar daayein "Developer mode" ON karein
echo   2. "Load unpacked" dabayein
echo   3. Upar address bar mein Ctrl+V karke Enter, phir "Select Folder"
echo.
start "" chrome "chrome://extensions"
if errorlevel 1 start "" msedge "edge://extensions"
pause
