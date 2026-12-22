@echo off
rem O que o icone QUANTUM faz: abre o App, o sistema (janela.py) e o guardiao, so o que ainda nao estiver aberto.
rem Crie o icone com ferramentas\icone-unico.ps1 -Instalar. O guardiao continua na conta dele e pede a senha.
rem Opcoes: inicio = ao entrar no Windows, sem abrir o App; simular = so mostra o que abriria (testes).
setlocal
cd /d "%~dp0.."
set "ABRIR=start """
set "COM_APP=1"
for %%o in (%*) do (
  if /i "%%o"=="simular" set "ABRIR=echo abrir"
  if /i "%%o"=="inicio" set "COM_APP="
)
if not defined GUARDADOS set "GUARDADOS=%LOCALAPPDATA%\QUANTUM\atalhos-antigos"
set "APP=%GUARDADOS%\app.lnk"
if not exist "%APP%" set "APP=%~dp0Quantum.cmd"
if defined COM_APP %ABRIR% "%APP%"
rem Codigo de saida: 0 nada aberto, 1 sistema, 2 guardiao, 3 os dois.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0icone-unico.ps1" -Estado
set "ESTADO=%ERRORLEVEL%"
if not "%ESTADO%"=="1" if not "%ESTADO%"=="3" %ABRIR% "%CD%\.venv\Scripts\pythonw.exe" "%CD%\janela.py" --sempre
if not "%ESTADO%"=="2" if not "%ESTADO%"=="3" %ABRIR% "%~dp0guardiao-isolado.cmd"
exit /b 0
