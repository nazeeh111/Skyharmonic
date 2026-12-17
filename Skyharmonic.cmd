@echo off
cd /d "%~dp0"
echo Keep this window open while using Live. Press Ctrl-C to stop.
where py >nul 2>nul
if errorlevel 1 (
  python -m sky --port 0 --open --live
) else (
  py -3 -m sky --port 0 --open --live
)
if errorlevel 1 pause
