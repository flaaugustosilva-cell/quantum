# Um comando só para conferir o ambiente e rodar todas as suítes (rodada 004).
#   ferramentas\conferir-tudo.ps1 -SoAmbiente    só mostra o que está instalado e as versões
#   ferramentas\conferir-tudo.ps1                roda QUANTUM, TEIA, ponte e App e mostra uma tabela
#   ferramentas\conferir-tudo.ps1 -PrepararApp   antes, baixa as dependências de teste do App (npm e Chromium, grátis)
# Não junta, não envia, não publica, não apaga e não muda o Windows. Não lê .env nem as pastas pessoais.
# As chaves não chegam aos testes nem ao npm, e o proxy não chega aos testes. O que não rodou aparece como NÃO RODOU, nunca como certo.
# Os testes do App rodam numa cópia em TEMP: com node_modules dentro do projeto, a auditoria acusa arquivos de terceiros.
# Numa árvore de trabalho do Git (worktree), a suíte do QUANTUM roda numa cópia fiel em TEMP: a auditoria precisa do índice comum.
#   ferramentas\conferir-tudo.ps1 -Publico <pasta>   usa essa cópia do App público na barreira de vazamento
param([switch]$SoAmbiente, [switch]$PrepararApp, [string]$Publico = '')

$raiz = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $raiz
$python = Join-Path $raiz '.venv\Scripts\python.exe'
$principal = Split-Path -Parent (git rev-parse --path-format=absolute --git-common-dir)
if (-not (Test-Path -LiteralPath $python) -and (Test-Path -LiteralPath (Join-Path $principal '.venv\Scripts\python.exe'))) {
    $python = Join-Path $principal '.venv\Scripts\python.exe'
    Write-Host "Esta pasta não tem .venv. Usando o Python da cópia principal: $python"
}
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
        robocopy (Join-Path $raiz $pasta) (Join-Path $oficina $pasta) /MIR /XD node_modules __pycache__ /XF .env* .dev.vars /NFL /NDL /NJH /NJS /NP | Out-Null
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
    if (-not $semApp) {
        # Ter node_modules não basta: abre e fecha o navegador antes, para não descobrir isso depois de minutos.
        Push-Location -LiteralPath $app
        $navegador = "$(node (Join-Path $PSScriptRoot 'navegador-teste.cjs'))".Trim()
        Pop-Location
        if ($navegador -notin 'chromium', 'chrome', 'msedge') { $semApp = 'nenhum navegador de teste abriu; rode com -PrepararApp' }
        elseif ($navegador -eq 'chromium') { Write-Host 'Navegador do App: Chromium de teste.' }
        else { Write-Host "Navegador do App: $navegador do PC, em perfil temporário (o Chromium de teste não abriu)." }
    }
}

# Numa worktree, .git é um arquivo e a auditoria não acha o índice. A cópia leva o commit e o que ainda não foi salvo no Git,
# menos o que o .gitignore protege (pastas pessoais, .env). O índice daqui não muda; arquivo novo fica no banco local do Git.
$raizTestes = $raiz; $semSuite = ''
if (Test-Path -LiteralPath (Join-Path $raiz '.git') -PathType Leaf) {
    $marca = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($raiz.ToLower())), 0, 4) -replace '-'
    $raizTestes = Join-Path $env:TEMP "quantum-conferir-arvore-$marca"
    $novos = @(git ls-files --others --exclude-standard)
    if ($novos) { Write-Host "Arquivos novos que também vão para a cópia: $($novos -join ', ')" }
    # Cada passo é conferido: uma cópia pela metade testaria o código antigo e mostraria "passou".
    $indiceAntes = $env:GIT_INDEX_FILE; $certoAteAqui = $true; $arvore = ''
    try {
        $env:GIT_INDEX_FILE = Join-Path $env:TEMP "quantum-conferir-indice-$marca"
        git read-tree HEAD; $certoAteAqui = $LASTEXITCODE -eq 0
        if ($certoAteAqui) { git -c core.safecrlf=false add -A; $certoAteAqui = $LASTEXITCODE -eq 0 }
        if ($certoAteAqui) { $arvore = "$(git write-tree)"; $certoAteAqui = $LASTEXITCODE -eq 0 -and $arvore -match '^[0-9a-f]{40,64}$' }
    } finally { $env:GIT_INDEX_FILE = $indiceAntes }
    if ($certoAteAqui -and -not (Test-Path -LiteralPath (Join-Path $raizTestes '.git'))) {
        # A limpeza do Windows pode ter levado parte da cópia; nesse caso ela é refeita numa pasta nova.
        if (Test-Path -LiteralPath $raizTestes) { $raizTestes += '-' + (Get-Date -Format 'yyyyMMddHHmmss') }
        git clone --quiet --shared --no-checkout $raiz $raizTestes; $certoAteAqui = $LASTEXITCODE -eq 0
    }
    if ($certoAteAqui) { git -C $raizTestes update-ref --no-deref HEAD (git rev-parse HEAD); $certoAteAqui = $LASTEXITCODE -eq 0 }
    if ($certoAteAqui) { git -C $raizTestes read-tree --reset -u $arvore; $certoAteAqui = $LASTEXITCODE -eq 0 }
    # A prova final: o que está na pasta da cópia é a árvore que foi pedida.
    if ($certoAteAqui) { git -C $raizTestes diff --quiet $arvore; $certoAteAqui = $LASTEXITCODE -eq 0 }
    if ($certoAteAqui) { Write-Host "Árvore de trabalho do Git: suíte do QUANTUM em $raizTestes" } else { $semSuite = 'a cópia da árvore falhou' }
}

$trabalho = {
    param($pasta, $programa, $argumentos, $python, $chaves, $proxies, $navegador, $gancho)
    foreach ($n in $chaves + $proxies) { [Environment]::SetEnvironmentVariable($n, $null, 'Process') }
    $env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'; $env:PYTHON = $python
    if ($navegador -in 'chrome', 'msedge') { $env:QUANTUM_NAVEGADOR = $navegador; $env:NODE_OPTIONS = "--require `"$gancho`"" }
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
    Set-Location -LiteralPath $pasta
    $ErrorActionPreference = 'Continue'
    $relogio = [Diagnostics.Stopwatch]::StartNew()
    $saida = & $programa @argumentos 2>&1 | ForEach-Object { "$_" }
    [pscustomobject]@{ Codigo = $LASTEXITCODE; Segundos = [int]$relogio.Elapsed.TotalSeconds; Saida = $saida }
}
$resultados = @()
# Build igual ao guardado e barreira de vazamento, como no CI. Vem antes, porque usa a mesma cópia que os testes do App.
function Conferir-Passos($nome, $passos) {
    $relogio = [Diagnostics.Stopwatch]::StartNew(); $falha = ''
    foreach ($p in $passos) { if (-not $falha) {
        $r = Start-Job -ScriptBlock $trabalho -ArgumentList $p[0], $python, $p[1], $python, $chaves, $proxies | Receive-Job -Wait -AutoRemoveJob
        if ($r.Codigo -ne 0) { $falha = $(if ($p[1][0] -eq '-c') { $nome } else { "$($p[1][0])" }); $r.Saida | Select-Object -Last 12 | ForEach-Object { Write-Host "  $_" } }
    } }
    [pscustomobject]@{ Conferência = $nome; Resultado = $(if ($falha) { "FALHOU: $falha" } else { 'passou' }); Testes = '-'; Pulados = '0'; Segundos = [int]$relogio.Elapsed.TotalSeconds }
}
New-Item -ItemType Directory -Force -Path $oficina, (Join-Path $oficina 'vazia') | Out-Null
$copiaBuild = Join-Path $oficina 'build'; $exportado = Join-Path $oficina 'exportado'
robocopy (Join-Path $raiz 'universidade') $copiaBuild /MIR /XD node_modules __pycache__ /XF .env* .dev.vars /NFL /NDL /NJH /NJS /NP | Out-Null
$b = Conferir-Passos 'Build' @(, @($copiaBuild, @('fonte\build_app.py')))
foreach ($f in 'index.html', 'sw.js', 'conteudo\ids-publicados.json') {
    if ((Get-FileHash (Join-Path $copiaBuild $f)).Hash -ne (Get-FileHash (Join-Path $raiz "universidade\$f")).Hash) { $b.Resultado = "FALHOU: refaça o build ($f)" }
}
$resultados += $b
if (-not $Publico) { $Publico = Join-Path (Split-Path -Parent $principal) 'universidade-pessoal-app' }
if (Test-Path -LiteralPath (Join-Path $Publico 'index.html')) {
    robocopy (Join-Path $oficina 'vazia') $exportado /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
    $resultados += Conferir-Passos 'Vazamento' @(
        @($raiz, @('ferramentas\espelho_universidade.py', 'exportar', $exportado, $Publico)),
        @($exportado, @('fonte\build_app.py')),
        @($raiz, @('ferramentas\verificar_vazamento.py', $exportado)))
} else { $semPublico = 'falta a cópia do App público; use -Publico <pasta>' }

if (-not $semSuite) {
    # A mesma árvore conferida pela suíte, com seu índice Git. Falta de cobertura também reprova.
    $auditar = 'from auditoria_codigo import auditar; r=auditar(); print(r[''contagem'']); raise SystemExit(int(any(r[''incompleto''].values()) or any(r[''contagem''].values())))'
    $resultados += Conferir-Passos 'Auditoria R1-R5' @(, @($raizTestes, @('-c', $auditar)))
}
$suites = @(
    @('TEIA', (Join-Path $raiz 'teia'), $python, @('-m', 'unittest', 'discover')),
    @('Espelho', $raiz, $python, @('ferramentas\espelho_universidade.py', 'conferir')))
if (-not $semSuite) { $suites = , @('QUANTUM', $raizTestes, $python, @('-m', 'unittest', 'discover', '-s', 'tests', '-t', '.')) + $suites }
if (-not $semPonte) { $suites += , @('Ponte', (Join-Path $oficina 'ponte'), 'npm.cmd', @('test')) }
if (-not $semApp) {
    # Pouca RAM: evitar vários navegadores ao mesmo tempo. Mesmo conjunto do package.json.
    if ($livreGB -lt 3) { $suites += , @('App', $app, 'node', @('--test', '--test-concurrency=1', 'testes/**/*.test.js')) }
    else { $suites += , @('App', $app, 'npm.cmd', @('test')) }
}

# Com pouca memória, uma suíte por vez: em paralelo o PC travaria e testes com relógio falhariam à toa.
$juntas = if ($livreGB -ge 3) { 2 } else { 1 }
Write-Host "Rodando $($suites.Count) conferências, $juntas por vez. Leva alguns minutos."
$fila = [Collections.Queue]::new(); $suites | ForEach-Object { $fila.Enqueue($_) }; $ativos = @{}
while ($fila.Count -or $ativos.Count) {
    while ($fila.Count -and $ativos.Count -lt $juntas) {
        # A ponte testa envios ao mesmo tempo: com o PC ocupado ela falha à toa. Fica para o fim, sozinha.
        if ($fila.Peek()[0] -eq 'Ponte') {
            if ($fila.Count -gt 1) { $fila.Enqueue($fila.Dequeue()) } elseif ($ativos.Count) { break }
        }
        $s = $fila.Dequeue()
        $ativos[$s[0]] = Start-Job -Name $s[0] -ScriptBlock $trabalho -ArgumentList $s[1], $s[2], $s[3], $python, $chaves, $proxies, $navegador, (Join-Path $PSScriptRoot 'navegador-teste.cjs').Replace('\', '/')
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
foreach ($n in @(@('QUANTUM', $semSuite), @('Auditoria R1-R5', $semSuite), @('Vazamento', $semPublico))) {
    if ($n[1]) { $resultados += [pscustomobject]@{ Conferência = $n[0]; Resultado = "NÃO RODOU: $($n[1])"; Testes = '-'; Pulados = '-'; Segundos = 0 } }
}
if ($semPonte) { $resultados += [pscustomobject]@{ Conferência = 'Ponte'; Resultado = "NÃO RODOU: $semPonte"; Testes = '-'; Pulados = '-'; Segundos = 0 } }
if ($semApp) { $resultados += [pscustomobject]@{ Conferência = 'App'; Resultado = "NÃO RODOU: $semApp"; Testes = '-'; Pulados = '-'; Segundos = 0 } }
$resultados | Format-Table -AutoSize | Out-String | Write-Host
if (@($resultados | Where-Object { $_.Resultado -ne 'passou' }).Count) { Write-Host 'Ainda não está tudo certo.'; exit 1 }
Write-Host 'Tudo o que rodou passou. Isto não substitui o verificar-antes-de-juntar.ps1 nem o CI do commit.'
