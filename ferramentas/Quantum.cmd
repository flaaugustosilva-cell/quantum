@echo off
rem Abre o Quantum como app no PC (janela própria, sem barra do navegador).
rem Mesmo app do Android e do site; os estudos ficam salvos neste PC, no navegador.
set "URL=https://flaaugustosilva-cell.github.io/universidade-pessoal-app/"
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if exist "%EDGE%" ( start "" "%EDGE%" --app=%URL% ) else ( start "" %URL% )
