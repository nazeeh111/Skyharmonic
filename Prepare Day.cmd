@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -m sky.day
) else (
  py -3 -m sky.day
)
set "exitCode=%errorlevel%"
pause
exit /b %exitCode%
