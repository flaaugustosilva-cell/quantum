@echo off
rem Prototipo da janela unica. Na primeira vez prepara um Python so dele (pasta .venv daqui); nao mexe no QUANTUM.
cd /d "%~dp0"
set "PY=%USERPROFILE%\QUANTUM\.venv\Scripts\python.exe"
if not exist ".venv\pronto.txt" (
  echo Preparando, so na primeira vez...
  if exist "%PY%" ( "%PY%" -m venv .venv ) else ( py -3.14 -m venv .venv )
  if errorlevel 1 ( echo Nao achei o Python 3.14. & pause & exit /b 1 )
  .venv\Scripts\python.exe -m pip install -q --disable-pip-version-check --only-binary=:all: --require-hashes -r requirements.txt
  if errorlevel 1 ( echo Nao consegui baixar as pecas. Confira a internet. & pause & exit /b 1 )
  echo ok> .venv\pronto.txt
)
.venv\Scripts\python.exe janela_teste.py %*
if errorlevel 1 pause
