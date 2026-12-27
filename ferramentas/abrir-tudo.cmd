@echo off
rem O que o icone QUANTUM faz: mostra UMA janela, a do QUANTUM (janela.py). Se o guardiao estiver fechado, abre-o tambem:
rem uma caixa pede a senha, e depois ele fica escondido ate haver um pedido. O App nao abre junto: ele fica no menu Iniciar.
rem Crie o icone com ferramentas\icone-unico.ps1 -Instalar. O guardiao continua na conta dele e pede a senha.
rem Opcoes: inicio = ao entrar no Windows, minimizado; estudar = so o App; guardiao = so o painel do guardiao; simular = so mostra o que abriria (testes).
setlocal
cd /d "%~dp0.."
set "ABRIR=start """
set "JANELA=--sempre --visivel"
set "ESPERAR=/wait"
set "SO_APP="
set "SO_GUARDIAO="
set "SIMULAR="
for %%o in (%*) do (
  if /i "%%o"=="simular" set "ABRIR=echo abrir"
  if /i "%%o"=="simular" set "SIMULAR=1"
  if /i "%%o"=="inicio" set "JANELA=--sempre"
  if /i "%%o"=="inicio" set "ESPERAR="
  if /i "%%o"=="estudar" set "SO_APP=1"
  if /i "%%o"=="guardiao" set "SO_GUARDIAO=1"
)
if defined SO_APP goto app
if defined SO_GUARDIAO goto guardiao
rem Codigo de saida: 10 nada aberto, 11 sistema, 12 guardiao, 13 os dois, 20 a pergunta da senha ja esta na tela. Outro codigo e erro: tenta abrir os dois.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0icone-unico.ps1" -Estado
set "ESTADO=%ERRORLEVEL%"
if "%ESTADO%"=="20" exit /b 0
rem No clique, a senha vem primeiro e a janela do QUANTUM so depois: ela nunca cobre a pergunta da senha.
rem cmd /c: sem ele, o start deixaria uma janela preta vazia aberta depois da senha.
if not "%ESTADO%"=="12" if not "%ESTADO%"=="13" %ABRIR% /min %ESPERAR% cmd /c call "%~dp0guardiao-isolado.cmd"
if errorlevel 1 goto sistema
rem Senha certa: espera o guardiao ficar pronto, para o QUANTUM ja nascer conectado a ele.
if defined ESPERAR if not defined SIMULAR if not "%ESTADO%"=="12" if not "%ESTADO%"=="13" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0icone-unico.ps1" -Esperar
:sistema
if "%ESTADO%"=="11" goto mostrar
if "%ESTADO%"=="13" goto mostrar
%ABRIR% "%CD%\.venv\Scripts\pythonw.exe" "%CD%\janela.py" %JANELA%
exit /b 0
:mostrar
if "%JANELA%"=="--sempre" exit /b 0
if defined SIMULAR echo mostrar a janela do QUANTUM
if not defined SIMULAR powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0icone-unico.ps1" -Mostrar
exit /b 0
:guardiao
if defined SIMULAR echo mostrar o painel do guardiao
if not defined SIMULAR powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0icone-unico.ps1" -Guardiao
exit /b 0
:app
if not defined GUARDADOS set "GUARDADOS=%LOCALAPPDATA%\QUANTUM\atalhos-antigos"
set "APP=%GUARDADOS%\app.lnk"
if exist "%APP%" %ABRIR% "%APP%"
if not exist "%APP%" %ABRIR% cmd /c call "%~dp0Quantum.cmd"
exit /b 0
