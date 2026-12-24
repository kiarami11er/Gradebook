@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python gradebook.py
) else (
  py -3 gradebook.py
)
if errorlevel 1 pause
