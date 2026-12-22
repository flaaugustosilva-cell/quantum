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
rem Codigo de saida: 10 nada aberto, 11 sistema, 12 guardiao, 13 os dois. Outro codigo e erro: tenta abrir os dois.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0icone-unico.ps1" -Estado
set "ESTADO=%ERRORLEVEL%"
if not "%ESTADO%"=="11" if not "%ESTADO%"=="13" %ABRIR% "%CD%\.venv\Scripts\pythonw.exe" "%CD%\janela.py" --sempre
if not "%ESTADO%"=="12" if not "%ESTADO%"=="13" %ABRIR% "%~dp0guardiao-isolado.cmd"
exit /b 0
