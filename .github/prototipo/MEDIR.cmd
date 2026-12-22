@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0medir.ps1"
if not "%~1"=="sem-pausa" pause
