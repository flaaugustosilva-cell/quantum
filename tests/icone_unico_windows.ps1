# Teste do ícone único num Windows de verdade, com pastas de mentira e sem abrir nada:
#   powershell -ExecutionPolicy Bypass -File tests\icone_unico_windows.ps1
$ErrorActionPreference = 'Stop'
$ferramentas = Join-Path (Split-Path -Parent $PSScriptRoot) 'ferramentas'
$script = Join-Path $ferramentas 'icone-unico.ps1'
$abrir = Join-Path $ferramentas 'abrir-tudo.cmd'
$shell = New-Object -ComObject WScript.Shell
$base = Join-Path ([IO.Path]::GetTempPath()) ('icone unico ' + [Guid]::NewGuid())
$pastas = @{}
foreach ($n in 'Desktop', 'Inicializar', 'MenuIniciar', 'Guardados') { $pastas[$n] = Join-Path $base $n }
foreach ($n in 'Desktop', 'Inicializar', 'MenuIniciar') { New-Item -ItemType Directory -Path $pastas[$n] -Force | Out-Null }
$env:GUARDADOS = $pastas.Guardados

function New-Atalho($pasta, $nome, $destino, $argumentos) {
    $a = $shell.CreateShortcut((Join-Path $pastas[$pasta] $nome)); $a.TargetPath = $destino
    if ($argumentos) { $a.Arguments = $argumentos }
    $a.Save()
}
function Assert-Nomes($pasta, $esperado) {
    $tem = @(Get-ChildItem -LiteralPath $pastas[$pasta] -Filter *.lnk -Recurse | Sort-Object Name | ForEach-Object { $_.Name }) -join ', '
    if ($tem -ne $esperado) { throw "${pasta}: esperava [$esperado], achei [$tem]" }
    "ok ${pasta}: $tem"
}
function Assert-Abre($opcoes, [string[]]$tem, [string[]]$naoTem) {
    $saida = (& cmd /c $abrir simular $opcoes) -join "`n"
    if ($LASTEXITCODE -ne 0) { throw "abrir-tudo.cmd saiu com $LASTEXITCODE" }
    foreach ($t in $tem) { if (-not $saida.Contains($t)) { throw "faltou [$t] em:`n$saida" } }
    foreach ($t in $naoTem) { if ($saida.Contains($t)) { throw "sobrou [$t] em:`n$saida" } }
    "ok abrir: $saida"
}

try {
    Assert-Abre $null @('janela.py" --sempre --visivel', '/wait cmd /c call', 'guardiao-isolado.cmd') @('Quantum.cmd')
    Assert-Abre 'estudar' @('Quantum.cmd') @('--sempre', 'guardiao-isolado.cmd')     # sem App instalado
    New-Atalho 'Desktop' 'Quantum.lnk' 'C:\Edge\msedge_proxy.exe' '--profile-directory=Default --app-id=abc'
    New-Atalho 'Desktop' 'Guardiao.lnk' 'C:\QUANTUM\ferramentas\guardiao-isolado.cmd'
    New-Atalho 'Desktop' 'Jogo.lnk' 'C:\Jogos\main.exe'
    New-Atalho 'Inicializar' 'QUANTUM.lnk' 'C:\Windows\explorer.exe' 'C:\Projetos'     # desconhecido: guardado, nunca sobrescrito
    New-Atalho 'Inicializar' 'QUANTUM-janela.py.lnk' 'C:\QUANTUM\.venv\Scripts\pythonw.exe' 'janela.py --sempre'
    New-Atalho 'Inicializar' 'z.lnk' 'C:\Windows\System32\runas.exe' '/savecred /user:quantum-exec C:\QuantumExec\iniciar.cmd'
    New-Atalho 'MenuIniciar' 'antigo.lnk' 'C:\QUANTUM\.venv\Scripts\python.exe' 'janela.py'
    New-Atalho 'MenuIniciar' 'Universidade.lnk' 'C:\Chrome\chrome_proxy.exe' '--profile-directory=Default --app-id=abc'     # o do App fica
    foreach ($vez in 1, 2) {
        $saida = (& $script -Instalar @pastas 6>&1) -join "`n"
        if (($vez -eq 1) -ne $saida.Contains('cmdkey')) { throw "aviso da senha guardada errado na vez $vez" }
        Assert-Nomes 'Desktop' 'Jogo.lnk, QUANTUM.lnk'
        Assert-Nomes 'Inicializar' 'QUANTUM.lnk'
        Assert-Nomes 'Guardados' 'antigo.lnk, app.lnk, Guardiao.lnk, QUANTUM.lnk, Quantum.lnk, QUANTUM-janela.py.lnk, z.lnk'
    }
    $novo = $shell.CreateShortcut((Join-Path $pastas.Desktop 'QUANTUM.lnk'))
    if ($novo.TargetPath -ne $abrir) { throw "o ícone aponta para $($novo.TargetPath)" }
    Assert-Nomes 'MenuIniciar' 'QUANTUM Estudar.lnk, QUANTUM Guardião.lnk, Universidade.lnk'
    Assert-Abre 'guardiao' @('mostrar o painel do guardiao') @('--sempre', 'guardiao-isolado.cmd', 'app.lnk')
    Assert-Abre $null @('--sempre --visivel', 'guardiao-isolado.cmd') @('app.lnk', 'Quantum.cmd')
    Assert-Abre 'estudar' @('app.lnk') @('Quantum.cmd', '--sempre', 'guardiao-isolado.cmd')
    Assert-Abre 'inicio' @('--sempre', 'guardiao-isolado.cmd') @('app.lnk', 'Quantum.cmd', '--visivel', '/wait')

    # Com o sistema e o guardião abertos, só a janela do QUANTUM volta para a frente.
    $trava = [IO.File]::Open((Join-Path $ferramentas 'trava_instancia.txt'), 'Open', 'Read', 'ReadWrite')
    $trava.Lock(0, 1)
    Assert-Abre $null @('mostrar a janela', 'guardiao-isolado.cmd') @('--sempre', 'app.lnk')
    $canal = New-Object IO.Pipes.NamedPipeServerStream('quantum-guardiao-isolado')
    Assert-Abre $null @('mostrar a janela') @('--sempre', 'guardiao-isolado.cmd', 'app.lnk')
    & $script -Mostrar     # sem janela aberta ou com ela, não pode falhar
    if ($canal.IsConnected) { throw 'a conferência gastou a vaga do guardião' }
    $trava.Dispose()
    Assert-Abre $null @('--sempre --visivel') @('guardiao-isolado.cmd', 'mostrar a janela', 'app.lnk')
    $canal.Dispose()

    & $script -Desfazer @pastas | Out-Null
    Assert-Nomes 'Desktop' 'Guardiao.lnk, Jogo.lnk, Quantum.lnk'
    Assert-Nomes 'Inicializar' 'QUANTUM.lnk, QUANTUM-janela.py.lnk, z.lnk'
    Assert-Nomes 'Guardados' ''
    Assert-Nomes 'MenuIniciar' 'antigo.lnk, Universidade.lnk'
    'TUDO CERTO'
} finally { Remove-Item -LiteralPath $base -Recurse -Force }
