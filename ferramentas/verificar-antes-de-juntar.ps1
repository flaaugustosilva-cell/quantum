# Verificador local antes de juntar no main (Etapa 02, pacote 02.0; decisão 3 do Flavio, 10/12/2026).
# NÃO junta nada, NÃO faz push, NÃO apaga nada. Só confere e diz "pode" ou "não pode".
# 1. pasta do projeto, ramo de tarefa (nunca o main) e nada por commitar;
# 2. suíte oficial SEM chaves e SEM proxy neste processo (o resultado não pode depender do PC);
# 3. número de testes não cai abaixo de testes_minimos do manifesto_governanca.json;
# 4. lista os arquivos que governam o sistema mudados em relação ao main; se houver algum, só
#    passa com a frase digitada pelo Flavio.
# Este script está no manifesto: mudá-lo sem atualizar o manifesto quebra a suíte.

$frase = 'CONFIRMO ARQUIVOS QUE GOVERNAM'
# Base fixa (revisão M2): sem parâmetro, ninguém troca a base para esconder arquivos mudados.
$Base = 'origin/main'
$pastaOriginal = (Get-Location).Path
$variaveis = @('TAVILY_API_KEY', 'OLLAMA_API_KEY', 'GROQ_API_KEY', 'JINA_API_KEY', 'OPENALEX_API_KEY',
    'OLLAMA_NUVEM_MODELO', 'GROQ_MODELO', 'OLLAMA_HOST',
    'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY')
$guardadas = @{}

try {
    Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot) -ErrorAction Stop
    $raiz = (Get-Location).Path
    $ErrorActionPreference = 'Stop'

    if (-not (Test-Path -LiteralPath (Join-Path $raiz 'main.py') -PathType Leaf)) {
        throw 'main.py não existe na raiz do projeto.'
    }
    $manifestoCaminho = Join-Path $raiz 'manifesto_governanca.json'
    if (-not (Test-Path -LiteralPath $manifestoCaminho -PathType Leaf)) {
        throw 'manifesto_governanca.json não existe.'
    }

    $ramo = (git rev-parse --abbrev-ref HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'git rev-parse falhou.' }
    if ($ramo -eq 'main' -or $ramo -eq 'HEAD') {
        throw "Rode no ramo da tarefa, não em '$ramo'."
    }
    $pendente = git status --porcelain
    if ($LASTEXITCODE -ne 0) { throw 'git status falhou.' }
    if ($pendente) {
        throw 'Há mudanças sem commit. Faça o commit (ou guarde) antes de verificar.'
    }

    Write-Host 'Atualizando a referência do main: git fetch origin main'
    git fetch origin main
    if ($LASTEXITCODE -ne 0) { throw 'git fetch origin main falhou.' }
    # O ramo precisa conter o main atual: assim a suíte roda no que de fato vai ser juntado.
    git merge-base --is-ancestor $Base HEAD
    if ($LASTEXITCODE -ne 0) {
        throw "O ramo está atrás de $Base. Atualize o ramo com o main e verifique de novo."
    }

    # Suíte sem chaves e sem proxy: as variáveis saem só deste processo e voltam no fim.
    foreach ($nome in $variaveis) {
        $valor = [Environment]::GetEnvironmentVariable($nome, 'Process')
        if ($null -ne $valor) {
            $guardadas[$nome] = $valor
            [Environment]::SetEnvironmentVariable($nome, $null, 'Process')
        }
    }
    Write-Host 'Rodando a suíte oficial sem chaves e sem proxy: python -m unittest discover -s tests -t .'
    # O unittest escreve o relatório no stderr. No Windows PowerShell 5.1, com 'Stop', cada linha
    # do stderr com 2>&1 vira erro e pararia o script (revisão M1): só aqui vale 'Continue'.
    $ErrorActionPreference = 'Continue'
    $saida = & python -m unittest discover -s tests -t . 2>&1 | ForEach-Object { "$_" }
    $codigoSuite = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    $saida | Select-Object -Last 4 | ForEach-Object { Write-Host $_ }
    if ($codigoSuite -ne 0) { throw 'A suíte falhou: não junte.' }

    $linhaRan = $saida | Where-Object { $_ -match '^Ran (\d+) tests? in' } | Select-Object -Last 1
    if (-not $linhaRan -or $linhaRan -notmatch '^Ran (\d+) tests? in') {
        throw 'Não achei a linha "Ran N tests" da suíte.'
    }
    $total = [int]$Matches[1]
    $manifesto = Get-Content -LiteralPath $manifestoCaminho -Raw -Encoding UTF8 | ConvertFrom-Json
    $minimo = [int]$manifesto.testes_minimos
    if ($total -lt $minimo) {
        throw "A suíte rodou $total testes, menos que o mínimo de ${minimo}: algum teste sumiu."
    }
    Write-Host "Suíte: $total testes (mínimo $minimo)."

    $mudados = git diff --name-only "$Base...HEAD"
    if ($LASTEXITCODE -ne 0) { throw "git diff contra $Base falhou." }
    $governados = @($manifesto.arquivos.PSObject.Properties.Name) + @('manifesto_governanca.json')
    $tocados = @($mudados | Where-Object { $governados -contains $_ })
    if ($tocados.Count -gt 0) {
        Write-Host ''
        Write-Host 'Este ramo muda arquivos que governam o sistema:'
        $tocados | ForEach-Object { Write-Host "  - $_" }
        Write-Host 'Só junte se o Flavio pediu esta mudança e a revisão independente não deixou achado crítico ou alto.'
        $resposta = Read-Host "Flavio, para liberar, digite exatamente: $frase"
        if ($resposta -cne $frase) {
            throw 'Frase não confere: não junte.'
        }
    }

    $commit = (git rev-parse --short HEAD).Trim()
    Write-Host ''
    Write-Host "VERIFICADO: o ramo $ramo (commit $commit), comparado com $Base, pode ser juntado."
    exit 0
}
catch {
    # Write-Host, não Write-Error: com ErrorActionPreference Stop, o Write-Error encerraria
    # o script antes do aviso abaixo.
    Write-Host "ERRO: $($_.Exception.Message)"
    Write-Host 'NÃO VERIFICADO: não junte este ramo.'
    exit 1
}
finally {
    Set-Location -LiteralPath $pastaOriginal
    foreach ($nome in $guardadas.Keys) {
        [Environment]::SetEnvironmentVariable($nome, $guardadas[$nome], 'Process')
    }
}
