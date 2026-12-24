@echo off
rem Etapa 02.3 (P9): abre o guardiao na conta quantum-exec, numa janela propria (pede a senha dessa conta).
rem As respostas sao por BOTAO, na janela "QUANTUM: guardiao". A janela preta pode ser minimizada, mas nao fechada.
rem Emergencia (se os botoes nao funcionarem): guardiao-isolado.cmd digitar
set "MODO="
if /i "%~1"=="digitar" set "MODO= digitar"
runas /user:quantum-exec "cmd /k C:\QuantumExec\iniciar.cmd%MODO%"
