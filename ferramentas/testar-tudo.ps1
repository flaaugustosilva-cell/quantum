# Testa de uma vez o QUANTUM, a TEIA, a Universidade e a ponte, um de cada vez, sem ninguém por perto.
# Usa uma cópia só para teste. Não junta, não publica, não envia nada e não toca no QUANTUM de uso diário.
# Não substitui ferramentas\verificar-antes-de-juntar.ps1: a junção continua pedindo a frase do Flavio.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File ferramentas\testar-tudo.ps1 [-Ramo main]
param(
    [string]$Ramo = 'main',
    [string]$Copia = 'C:\Projetos\QUANTUM\teste-automatico',
    [string]$Resultados = 'C:\Projetos\QUANTUM\resultados-testes',
    [string]$Python = 'C:\Users\flavi\QUANTUM\.venv\Scripts\python.exe',
    [string]$Node = "$env:LOCALAPPDATA\Programs\Microsoft VS Code\Code.exe",
    [string]$TeiaNativa = 'C:\Projetos\QUANTUM\_ferramentas\teia-nativa\build'
)
$ErrorActionPreference = 'Stop'
$marca = '.copia-so-para-teste'
$partes = New-Object System.Collections.ArrayList
$trava = $null

function Add-Parte($nome, $estado, $detalhe) {
    [void]$partes.Add([pscustomobject]@{ parte = $nome; estado = $estado; detalhe = $detalhe })
    Write-Host ("{0,-28} {1,-10} {2}" -f $nome, $estado, $detalhe)
}

# Roda um programa com prazo. Sem prazo, um teste preso deixaria a rotina presa para sempre.
function Invoke-Teste($programa, $argumentos, $pasta, $registro, $minutos) {
    $p = Start-Process -FilePath $programa -ArgumentList $argumentos -WorkingDirectory $pasta -PassThru -WindowStyle Hidden `
        -RedirectStandardOutput "$registro.saida.txt" -RedirectStandardError "$registro.erros.txt"
    $null = $p.Handle
    if (-not $p.WaitForExit($minutos * 60000)) {
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        return 'prazo'
    }
    $p.WaitForExit()
    return $p.ExitCode
}

function Read-Registro($registro) {
    return ((Get-Content -LiteralPath "$registro.saida.txt" -Raw -Encoding UTF8) + "`n" +
            (Get-Content -LiteralPath "$registro.erros.txt" -Raw -Encoding UTF8))
}

function Test-Python($nome, $pasta, $argumentos, $minimo, $minutos, $arquivo) {
    $registro = Join-Path $saida $arquivo
    $codigo = Invoke-Teste $Python $argumentos $pasta $registro $minutos
    if ($codigo -eq 'prazo') { Add-Parte $nome 'FALHOU' "passou do prazo de $minutos minutos"; return }
    $texto = Read-Registro $registro
    if ($texto -cnotmatch '(?m)^Ran (\d+) tests? in') {
        # Queda do próprio Python: nunca vira "passou" por repetição.
        Add-Parte $nome 'TRAVOU' "o Python fechou antes do fim (código $codigo)"; return
    }
    $feitos = [int]$Matches[1]
    $pulados = 0
    if ($texto -cmatch '(?m)^OK \(.*skipped=(\d+)') { $pulados = [int]$Matches[1] }
    if ($codigo -ne 0 -or $texto -cnotmatch '(?m)^OK( \(.*\))?\s*$') { Add-Parte $nome 'FALHOU' "$feitos testes rodados"; return }
    if ($feitos -lt $minimo) { Add-Parte $nome 'FALHOU' "só $feitos testes; o mínimo é $minimo"; return }
    Add-Parte $nome 'PASSOU' "$feitos testes, $pulados pulados"
}

function Test-Node($nome, $pasta, $arquivos, $arquivo) {
    if (-not (Test-Path -LiteralPath $Node)) { Add-Parte $nome 'NÃO RODOU' 'Node não encontrado'; return }
    if (-not $arquivos) { Add-Parte $nome 'FALHOU' 'nenhum arquivo de teste encontrado'; return }
    $registro = Join-Path $saida $arquivo
    $codigo = Invoke-Teste $Node (@('--test', '--test-reporter=tap') + $arquivos) $pasta $registro 10
    if ($codigo -eq 'prazo') { Add-Parte $nome 'FALHOU' 'passou do prazo de 10 minutos'; return }
    $texto = Read-Registro $registro
    $n = @{}
    foreach ($c in 'pass', 'fail', 'skipped', 'cancelled') {
        if ($texto -cnotmatch "(?m)^# $c (\d+)") { Add-Parte $nome 'TRAVOU' "sem resumo final (código $codigo)"; return }
        $n[$c] = [int]$Matches[1]
    }
    $detalhe = "$($n.pass) passaram, $($n.fail) falharam, $($n.skipped) pulados"
    if ($codigo -ne 0 -or $n.fail -gt 0 -or $n.cancelled -gt 0 -or $n.pass -eq 0) { Add-Parte $nome 'FALHOU' $detalhe }
    else { Add-Parte $nome 'PASSOU' $detalhe }
}

try {
    if ($Ramo -notmatch '^[A-Za-z0-9._/-]+$' -or $Ramo.StartsWith('-')) { throw 'Nome de ramo inválido.' }
    New-Item -ItemType Directory -Force $Resultados | Out-Null
    # Uma rodada por vez: duas juntas disputam memória e pasta.
    try { $trava = [IO.File]::Open((Join-Path $Resultados 'em-uso.trava'), 'OpenOrCreate', 'ReadWrite', 'None') }
    catch { throw 'Já existe uma rodada de testes em andamento.' }
    $saida = Join-Path $Resultados (Get-Date -Format 'yyyy-MM-dd_HH-mm-ss')
    New-Item -ItemType Directory $saida | Out-Null

    if (-not (Test-Path -LiteralPath $Copia)) {
        $origem = (& git -C $PSScriptRoot remote get-url origin)
        & git clone -q $origem $Copia
        if ($LASTEXITCODE -ne 0) { throw 'Não consegui criar a cópia de teste.' }
        Set-Content -LiteralPath (Join-Path $Copia ".git\$marca") -Value 'Cópia só para teste.' -Encoding UTF8
    }
    # Só troca de versão numa pasta que este programa criou.
    if (-not (Test-Path -LiteralPath (Join-Path $Copia ".git\$marca"))) { throw "A pasta $Copia não é a cópia de teste." }
    if (& git -C $Copia status --porcelain) { throw "A cópia de teste tem mudanças inesperadas: $Copia" }
    & git -C $Copia fetch -q origin "+refs/heads/${Ramo}:refs/remotes/origin/$Ramo"
    if ($LASTEXITCODE -ne 0) { throw 'Não consegui buscar a versão no GitHub.' }
    & git -C $Copia checkout -q --detach "refs/remotes/origin/$Ramo"
    if ($LASTEXITCODE -ne 0) { throw 'Não consegui preparar a versão.' }
    $commit = (& git -C $Copia rev-parse HEAD).Trim()
    Write-Host "Testando $Ramo ($($commit.Substring(0, 7))). Resultados em $saida"

    # Sem chaves nem proxy: os testes não falam com serviços de verdade.
    foreach ($v in (Get-ChildItem Env: | Where-Object { $_.Name -match '(_API_KEY|_TOKEN|_PROXY)$|^OLLAMA_|^GROQ_' })) {
        [Environment]::SetEnvironmentVariable($v.Name, $null, 'Process')
    }
    $env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'; $env:PYTHONUNBUFFERED = '1'; $env:PYTHONFAULTHANDLER = '1'
    $env:ELECTRON_RUN_AS_NODE = '1'; $env:PYTHON = $Python

    $minimo = [int]((Get-Content (Join-Path $Copia 'manifesto_governanca.json') -Raw -Encoding UTF8 | ConvertFrom-Json).testes_minimos)
    Test-Python 'QUANTUM' $Copia @('-m', 'unittest', 'discover', '-s', 'tests', '-t', '.', '-v') $minimo 20 'quantum'

    $env:TEIA_NATIVE = Join-Path $TeiaNativa 'paralelo260.dll'; $env:TEIA_NATIVE27 = Join-Path $TeiaNativa 'paralelo270.dll'
    $env:TEIA29_LIB = $env:TEIA_NATIVE27; $env:TEIA_NATIVE45 = Join-Path $TeiaNativa 'paralelo450.dll'
    Test-Python 'TEIA' (Join-Path $Copia 'teia') @('-m', 'unittest', '-v') 286 20 'teia'

    $u = Join-Path $Copia 'universidade'
    Test-Node 'Universidade (regras)' $u @(Get-ChildItem "$u\testes\unidade\*.test.js" | ForEach-Object { "testes/unidade/$($_.Name)" }) 'universidade'
    $w = Join-Path $Copia 'ponte'
    Test-Node 'Ponte do celular' $w @(Get-ChildItem "$w\testes\*.test.js" | ForEach-Object { "testes/$($_.Name)" }) 'ponte'

    # O que esta rotina não prova fica escrito, para ninguém ler "passou" como "testei tudo".
    Add-Parte 'Universidade (telas)' 'NÃO RODOU' 'precisa do Playwright; roda no teste do GitHub'
    Add-Parte 'Aplicativo do celular' 'NÃO RODOU' 'precisa do Android SDK ou do aparelho'

    if (& git -C $Copia status --porcelain) { Add-Parte 'Limpeza' 'FALHOU' 'os testes mudaram arquivos da cópia' }
    $ruins = @($partes | Where-Object { $_.estado -in 'FALHOU', 'TRAVOU' })
    $geral = if ($ruins.Count) { 'FALHOU' } else { 'PASSOU' }
    $json = [pscustomobject]@{ quando = (Get-Date -Format 's'); ramo = $Ramo; commit = $commit; resultado = $geral; partes = $partes; pasta = $saida } | ConvertTo-Json -Depth 4
    $json | Out-File (Join-Path $saida 'resultado.json') -Encoding UTF8
    $json | Out-File (Join-Path $Resultados 'ultimo.json') -Encoding UTF8
    Write-Host "RESULTADO: $geral no que rodou."
    if ($ruins.Count) { exit 1 } else { exit 0 }
}
catch {
    Write-Host "ERRO: $($_.Exception.Message)"
    Write-Host 'RESULTADO: não concluído.'
    exit 2
}
finally { if ($trava) { $trava.Close() } }
