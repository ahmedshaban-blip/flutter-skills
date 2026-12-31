@echo off
rem sp2 - SpecPilot v2 bootstrap wrapper for Windows.
rem Runs specpilot-core\scripts\sp_init.py with whatever arguments you give it:
rem   sp2.cmd --project C:\code\app
setlocal
set "HERE=%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%HERE%specpilot-core\scripts\sp_init.py" %*
) else (
  python "%HERE%specpilot-core\scripts\sp_init.py" %*
)
exit /b %errorlevel%
