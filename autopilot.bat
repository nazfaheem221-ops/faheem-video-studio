@echo off
rem Auto-Pilot: Downloads ki har baqi cinematic project.json ki video, phir har video ke Shorts/Reels/TikTok clips
cd /d "%~dp0"
call cinematic.bat all %*
call shorts.bat all
