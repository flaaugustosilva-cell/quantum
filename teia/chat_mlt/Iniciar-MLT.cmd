@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where py >nul 2>&1
if errorlevel 1 (
    python -I -B .
) else (
    py -3 -I -B .
)
if errorlevel 1 pause
