# Um comando só para conferir o ambiente e rodar todas as suítes (rodada 004).
#   ferramentas\conferir-tudo.ps1 -SoAmbiente    só mostra o que está instalado e as versões
#   ferramentas\conferir-tudo.ps1                roda QUANTUM, TEIA, ponte e App e mostra uma tabela
#   ferramentas\conferir-tudo.ps1 -PrepararApp   antes, baixa as dependências de teste do App (npm e Chromium, grátis)
# Não junta, não envia, não publica, não apaga e não muda o Windows. Não lê .env nem as pastas pessoais.
# As chaves não chegam aos testes nem ao npm, e o proxy não chega aos testes. O que não rodou aparece como NÃO RODOU, nunca como certo.
# Os testes do App rodam numa cópia em TEMP: com node_modules dentro do projeto, a auditoria acusa arquivos de terceiros.
param([switch]$SoAmbiente, [switch]$PrepararApp)

$raiz = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $raiz
$python = Join-Path $raiz '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    Write-Host 'Falta o Python do projeto (.venv). Crie com: py -3.14 -m venv .venv'
    Write-Host 'Depois: .venv\Scripts\python.exe -m pip install -r requirements-lock.txt'
    exit 1
}
$oficina = Join-Path $env:TEMP 'quantum-conferir-app'
$so = Get-CimInstance Win32_OperatingSystem
$livreGB = [math]::Round($so.FreePhysicalMemory / 1MB, 1)
$discoGB = [math]::Round((Get-PSDrive -Name $raiz.Substring(0, 1)).Free / 1GB, 1)
$estado = Get-Content -LiteralPath 'docs\estado\ESTADO_ATUAL.json' -Raw -Encoding UTF8 | ConvertFrom-Json
$node = Get-Command node -ErrorAction SilentlyContinue

Write-Host "Ramo: $(git rev-parse --abbrev-ref HEAD)  Commit: $(git rev-parse --short HEAD)  Arquivos por salvar no Git: $(@(git status --porcelain).Count)"
Write-Host "Versões: QUANTUM $($estado.componentes.quantum.versao), Universidade $($estado.componentes.app.versao), TEIA $($estado.componentes.teia.versao)"
Write-Host "Python: $(& $python -c 'import platform; print(platform.python_version())')  Node: $(if ($node) { node --version } else { 'não instalado' })"
Write-Host "RAM livre: $livreGB GB  Disco livre: $discoGB GB"
if ($SoAmbiente) { exit 0 }

$chaves = 'TAVILY_API_KEY', 'OLLAMA_API_KEY', 'GROQ_API_KEY', 'JINA_API_KEY', 'OPENALEX_API_KEY', 'OLLAMA_NUVEM_MODELO', 'GROQ_MODELO', 'OLLAMA_HOST'
$proxies = 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY'
$semApp = ''; $semPonte = ''
if (-not $node) { $semApp = 'falta o Node'; $semPonte = $semApp }
else {
    New-Item -ItemType Directory -Force -Path $oficina | Out-Null
    foreach ($pasta in 'universidade', 'ponte') {
        # Espelha a pasta do projeto e preserva o node_modules que já estiver na cópia.
        robocopy (Join-Path $raiz $pasta) (Join-Path $oficina $pasta) /MIR /XD node_modules __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { if ($pasta -eq 'ponte') { $semPonte = 'a cópia falhou' } else { $semApp = 'a cópia falhou' } }
    }
    $app = Join-Path $oficina 'universidade'
    if ($PrepararApp -and -not $semApp) {
        # À parte e sem as chaves: pacote de terceiros não precisa delas. Scripts de instalação ficam desligados.
        Start-Job -ArgumentList $app, $chaves -ScriptBlock {
            param($pasta, $chaves)
            foreach ($n in $chaves) { [Environment]::SetEnvironmentVariable($n, $null, 'Process') }
            Set-Location -LiteralPath $pasta
            npm ci --ignore-scripts --no-audit --no-fund
            if ($LASTEXITCODE -eq 0) { npx playwright install chromium }
        } | Receive-Job -Wait -AutoRemoveJob
    }
    if (-not $semApp -and -not (Test-Path (Join-Path $app 'node_modules'))) { $semApp = 'rode uma vez com -PrepararApp' }
}

$trabalho = {
    param($pasta, $programa, $argumentos, $python, $chaves, $proxies)
    foreach ($n in $chaves + $proxies) { [Environment]::SetEnvironmentVariable($n, $null, 'Process') }
    $env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'; $env:PYTHON = $python
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
    Set-Location -LiteralPath $pasta
    $ErrorActionPreference = 'Continue'
    $relogio = [Diagnostics.Stopwatch]::StartNew()
    $saida = & $programa @argumentos 2>&1 | ForEach-Object { "$_" }
    [pscustomobject]@{ Codigo = $LASTEXITCODE; Segundos = [int]$relogio.Elapsed.TotalSeconds; Saida = $saida }
}
$suites = @(
    @('QUANTUM', $raiz, $python, @('-m', 'unittest', 'discover', '-s', 'tests', '-t', '.')),
    @('TEIA', (Join-Path $raiz 'teia'), $python, @('-m', 'unittest', 'discover')),
    @('Espelho', $raiz, $python, @('ferramentas\espelho_universidade.py', 'conferir')))
if (-not $semPonte) { $suites += , @('Ponte', (Join-Path $oficina 'ponte'), 'npm.cmd', @('test')) }
if (-not $semApp) { $suites += , @('App', (Join-Path $oficina 'universidade'), 'npm.cmd', @('test')) }

# Com pouca memória, uma suíte por vez: em paralelo o PC travaria e testes com relógio falhariam à toa.
$juntas = if ($livreGB -ge 3) { 2 } else { 1 }
Write-Host "Rodando $($suites.Count) conferências, $juntas por vez. Leva alguns minutos."
$resultados = @(); $fila = [Collections.Queue]::new(); $suites | ForEach-Object { $fila.Enqueue($_) }; $ativos = @{}
while ($fila.Count -or $ativos.Count) {
    while ($fila.Count -and $ativos.Count -lt $juntas) {
        $s = $fila.Dequeue()
        $ativos[$s[0]] = Start-Job -Name $s[0] -ScriptBlock $trabalho -ArgumentList $s[1], $s[2], $s[3], $python, $chaves, $proxies
    }
    $pronto = Wait-Job -Job @($ativos.Values) -Any
    $r = Receive-Job $pronto; $nome = $pronto.Name
    Remove-Job $pronto; $ativos.Remove($nome)
    $texto = ($r.Saida -join "`n")
    $total = if ($texto -match 'Ran (\d+) tests?') { $Matches[1] } elseif ($texto -match '(?m)^\S+ tests (\d+)\s*$') { $Matches[1] } else { '-' }
    $pulados = if ($texto -match 'skipped=(\d+)') { $Matches[1] } elseif ($texto -match '(?m)^\S+ skipped (\d+)\s*$') { $Matches[1] } else { '0' }
    $certo = $r.Codigo -eq 0
    $resultados += [pscustomobject]@{ Conferência = $nome; Resultado = $(if ($certo) { 'passou' } else { 'FALHOU' }); Testes = $total; Pulados = $pulados; Segundos = $r.Segundos }
    if (-not $certo) {
        Write-Host "--- $nome falhou. Linhas principais:"
        $r.Saida | Where-Object { $_ -match '^(FAIL|ERROR|AssertionError)|^\S+ .*\(\d+(\.\d+)?ms\)$' -and $_ -notmatch '^\u2714' } | Select-Object -Unique -First 20 | ForEach-Object { Write-Host "  $_" }
    }
}
if ($semPonte) { $resultados += [pscustomobject]@{ Conferência = 'Ponte'; Resultado = "NÃO RODOU: $semPonte"; Testes = '-'; Pulados = '-'; Segundos = 0 } }
if ($semApp) { $resultados += [pscustomobject]@{ Conferência = 'App'; Resultado = "NÃO RODOU: $semApp"; Testes = '-'; Pulados = '-'; Segundos = 0 } }
$resultados | Format-Table -AutoSize | Out-String | Write-Host
if (@($resultados | Where-Object { $_.Resultado -ne 'passou' }).Count) { Write-Host 'Ainda não está tudo certo.'; exit 1 }
Write-Host 'Tudo o que rodou passou. Isto não substitui o verificar-antes-de-juntar.ps1 nem o CI do commit.'
