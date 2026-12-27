@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
echo Atualizacao opcional do MLT pelo GitHub privado do Quantum.
echo Precisa de Git para Windows e acesso autorizado. Nenhum estudo sera enviado.
echo Sera criada uma copia nova nesta pasta. O programa anterior sera preservado.
choice /C SN /N /M "Consultar a main privada agora? [S/N] "
if errorlevel 2 exit /b 0
if not errorlevel 1 exit /b 1
where git >nul 2>&1 || goto erro
set "origem=https://github.com/flaaugustosilva-cell/quantum.git"
set "pasta=Quantum-MLT-revisao-%RANDOM%-%RANDOM%"
mkdir "%pasta%" || goto erro
git clone --quiet --filter=blob:none --no-checkout --single-branch --branch main --depth 1 --no-tags "%origem%" "%pasta%\fonte" || goto erro
pushd "%pasta%\fonte" || goto erro
git cat-file -e HEAD:teia/chat_mlt/catalogo.py 2>nul || goto indisponivel
git log -1 --format="Commit %%h - %%cs"
git show HEAD:teia/chat_mlt/catalogo.py | findstr /B /C:"VERSAO_MLT = " /C:"APROVADAS = "
if errorlevel 1 goto erro
choice /C SN /N /M "Extrair o laboratorio desta revisao em um novo ZIP privado? [S/N] "
if errorlevel 2 exit /b 0
if not errorlevel 1 exit /b 1
git archive --format=zip --output=..\MLT-privado.zip HEAD -- teia/chat_mlt/ "teia/teia13?0.py" "teia/auditoria13?/pesos.json" teia/auditoria131/modelo.json.gz || goto erro
popd
echo Extraia "%pasta%\MLT-privado.zip" em pasta privada.
echo Abra teia\chat_mlt\Iniciar-MLT.cmd dentro da copia extraida.
echo O diario local sera o mesmo. Mantenha a versao anterior para voltar.
pause
exit /b 0
:indisponivel
echo O chat ainda nao esta na main privada. Continue usando o pacote atual.
pause
exit /b 1
:erro
echo Atualizacao incompleta. Verifique o Git, sua conta e a conexao. Use a versao anterior.
pause
exit /b 1
