@echo off
rem sp - SpecPilot bootstrap wrapper for Windows.
rem Runs scripts\sp_init.py with whatever arguments you give it, so
rem   sp.cmd --project C:\code\app
rem does the same thing ./sp-install.sh --project does on POSIX.
setlocal
set "HERE=%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%HERE%scripts\sp_init.py" %*
) else (
  python "%HERE%scripts\sp_init.py" %*
)
exit /b %errorlevel%
