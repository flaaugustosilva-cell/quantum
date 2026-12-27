@echo off
rem Etapa 02.3 (P9): abre o guardiao na conta quantum-exec. Uma caixa do Windows pede a senha dessa conta; nenhum terminal fica aberto.
rem As respostas sao por BOTAO, no cartao do guardiao. Volta depois da senha: codigo 0 se ele abriu, 1 se nao.
rem Emergencia (se a caixa ou os botoes nao funcionarem): guardiao-isolado.cmd digitar
if /i "%~1"=="digitar" goto digitar
if not exist C:\QuantumExec\abrir-guardiao.ps1 goto antigo
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File C:\QuantumExec\abrir-guardiao.ps1
exit /b %ERRORLEVEL%
:antigo
rem O guardiao antigo nao conversa com esta versao do QUANTUM.
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command "[void](New-Object -ComObject WScript.Shell).Popup('O guardiao instalado precisa ser atualizado. Avise o Claude: falta rodar ferramentas\preparar-conta-guardiao.ps1 como administrador.', 0, 'QUANTUM', 4160)"
exit /b 1
:digitar
rem /c, nunca /k: ao fechar o guardiao nao pode sobrar um terminal aberto na conta dele.
runas /user:quantum-exec "cmd /c C:\QuantumExec\iniciar.cmd digitar"
