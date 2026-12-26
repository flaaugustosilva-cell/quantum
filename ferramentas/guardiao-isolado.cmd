@echo off
rem Etapa 02.3 (P9): abre o guardiao na conta quantum-exec. Uma caixa do Windows pede a senha dessa conta; nenhum terminal fica aberto.
rem As respostas sao por BOTAO, na janela "QUANTUM: guardiao".
rem Emergencia (se a caixa ou os botoes nao funcionarem): guardiao-isolado.cmd digitar
if /i "%~1"=="digitar" goto terminal
if not exist C:\QuantumExec\abrir-guardiao.ps1 goto terminal
start "" /min powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File C:\QuantumExec\abrir-guardiao.ps1
exit /b 0
:terminal
rem Com "digitar", ou com o guardiao antigo ainda instalado. /c, nunca /k: ao fechar o guardiao nao pode sobrar um terminal aberto na conta dele.
set "MODO="
if /i "%~1"=="digitar" set "MODO= digitar"
runas /user:quantum-exec "cmd /c C:\QuantumExec\iniciar.cmd%MODO%"
