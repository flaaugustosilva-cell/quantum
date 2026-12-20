@echo off
rem Etapa 02.3 (P9): abre o guardiao na conta quantum-exec, numa janela propria (pede a senha dessa conta).
rem Responda as perguntas e use delegar/revogar/parar NESSA janela.
cd /d "%~dp0.."
runas /user:quantum-exec "cmd /k cd /d \"%CD%\" && .venv\Scripts\python.exe iniciar_guardiao.py"
