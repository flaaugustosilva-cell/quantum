# Verificador local antes de juntar no main (Etapa 02, pacote 02.0; decisão 3 do Flavio, 10/12/2026).
# NÃO junta nada, NÃO faz push, NÃO apaga nada. Só confere e diz "pode" ou "não pode".
# 1. pasta do projeto, ramo de tarefa (nunca o main) e nada por commitar;
# 2. suíte oficial SEM chaves e SEM proxy neste processo (o resultado não pode depender do PC);
# 3. número de testes não cai abaixo de testes_minimos do manifesto_governanca.json;
# 4. lista os arquivos que governam o sistema mudados em relação ao main; se houver algum, só
#    passa com a frase digitada pelo Flavio, que inclui o commit verificado;
# 5. (02.1) mostra aprovados, pulados, reprovados e erros separados; depois da suíte confere de novo
#    que nada mudou no repositório e que o commit e o ramo são os mesmos do início; confere outra vez
#    depois da frase. Acentos em UTF-8 também no Windows PowerShell 5.1.
# Este script está no manifesto: mudá-lo sem atualizar o manifesto quebra a suíte.

$frase = 'CONFIRMO ARQUIVOS QUE GOVERNAM'
# Base fixa (revisão M2): sem parâmetro, ninguém troca a base para esconder arquivos mudados.
$Base = 'origin/main'
$pastaOriginal = (Get-Location).Path
$variaveis = @('TAVILY_API_KEY', 'OLLAMA_API_KEY', 'GROQ_API_KEY', 'JINA_API_KEY', 'OPENALEX_API_KEY',
    'OLLAMA_NUVEM_MODELO', 'GROQ_MODELO', 'OLLAMA_HOST',
    'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY')
$guardadas = @{}
# Observação 1 do Flavio (02.1): no Windows PowerShell 5.1 o console usa a página 850 e o Python, em
# pipe, escreve na página do Windows; os dois passam a usar UTF-8 só durante este script.
$codificacaoConsole = [Console]::OutputEncoding
$codificacaoSaida = $OutputEncoding
$pythonUtf8 = [Environment]::GetEnvironmentVariable('PYTHONUTF8', 'Process')
$pythonIo = [Environment]::GetEnvironmentVariable('PYTHONIOENCODING', 'Process')
$pythonSemBuffer = [Environment]::GetEnvironmentVariable('PYTHONUNBUFFERED', 'Process')

try {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    # Sem console de verdade (saída redirecionada) o 5.1 pode recusar a troca; aí segue como está.
    try { [Console]::OutputEncoding = $utf8 } catch { }
    $OutputEncoding = $utf8
    [Environment]::SetEnvironmentVariable('PYTHONUTF8', '1', 'Process')
    [Environment]::SetEnvironmentVariable('PYTHONIOENCODING', 'utf-8', 'Process')
    # Revisão 02.1, B8: sem buffer, a saída dos testes não chega depois do resumo final.
    [Environment]::SetEnvironmentVariable('PYTHONUNBUFFERED', '1', 'Process')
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

    # Observação 3 do Flavio (02.1): o commit e o ramo do início ficam guardados e são conferidos
    # de novo depois da suíte e depois da frase.
    $commitInicio = (git rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'git rev-parse HEAD falhou.' }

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

    $linhaRan = $saida | Where-Object { $_ -cmatch '^Ran (\d+) tests? in' } | Select-Object -Last 1
    if (-not $linhaRan -or $linhaRan -cnotmatch '^Ran (\d+) tests? in') {
        throw 'Não achei a linha "Ran N tests" da suíte.'
    }
    $total = [int]$Matches[1]

    # Observação 2 do Flavio (02.1): contagens separadas, lidas da linha final do unittest
    # ("OK", "OK (skipped=3)", "FAILED (failures=1, errors=2, skipped=3)").
    $linhaFim = $saida | Where-Object { $_ -cmatch '^(OK|FAILED)( \(.*\))?\s*$' } | Select-Object -Last 1
    if (-not $linhaFim) { throw 'Não achei a linha final (OK ou FAILED) da suíte.' }
    $contagem = @{ failures = 0; errors = 0; skipped = 0; 'expected failures' = 0; 'unexpected successes' = 0 }
    foreach ($parte in [regex]::Matches($linhaFim, '([a-z ]+)=(\d+)')) {
        $chave = $parte.Groups[1].Value.Trim()
        if (-not $contagem.ContainsKey($chave)) { throw "Contagem desconhecida na suíte: $chave." }
        $contagem[$chave] = [int]$parte.Groups[2].Value
    }
    $reprovados = $contagem['failures'] + $contagem['unexpected successes']
    $erros = $contagem['errors']
    $pulados = $contagem['skipped'] + $contagem['expected failures']
    $aprovados = $total - $reprovados - $erros - $pulados
    Write-Host "Testes: $total no total | aprovados: $aprovados | pulados: $pulados | reprovados: $reprovados | erros: $erros"
    if ($codigoSuite -ne 0 -or $reprovados -gt 0 -or $erros -gt 0 -or $aprovados -lt 0) {
        throw 'A suíte falhou: não junte.'
    }
    $manifesto = Get-Content -LiteralPath $manifestoCaminho -Raw -Encoding UTF8 | ConvertFrom-Json
    $minimo = [int]$manifesto.testes_minimos
    if ($total -lt $minimo) {
        throw "A suíte rodou $total testes, menos que o mínimo de ${minimo}: algum teste sumiu."
    }
    Write-Host "Suíte: $total testes (mínimo $minimo)."

    # A suíte não pode ter mudado o repositório, o commit nem o ramo.
    $pendente = git status --porcelain
    if ($LASTEXITCODE -ne 0) { throw 'git status falhou depois da suíte.' }
    if ($pendente) {
        $pendente | ForEach-Object { Write-Host "  $_" }
        throw 'O repositório mudou durante a suíte: não junte.'
    }
    if ((git rev-parse HEAD).Trim() -ne $commitInicio) { throw 'O commit mudou durante a suíte: não junte.' }
    if ((git rev-parse --abbrev-ref HEAD).Trim() -ne $ramo) { throw 'O ramo mudou durante a suíte: não junte.' }
    $commitCurto = $commitInicio.Substring(0, 7)
    Write-Host "Repositório limpo; commit verificado: $commitInicio (ramo $ramo)."

    $mudados = git diff --name-only "$Base...HEAD"
    if ($LASTEXITCODE -ne 0) { throw "git diff contra $Base falhou." }
    $governados = @($manifesto.arquivos.PSObject.Properties.Name) + @('manifesto_governanca.json')
    $tocados = @($mudados | Where-Object { $governados -contains $_ })
    if ($tocados.Count -gt 0) {
        Write-Host ''
        Write-Host 'Este ramo muda arquivos que governam o sistema:'
        $tocados | ForEach-Object { Write-Host "  - $_" }
        Write-Host 'Só junte se o Flavio pediu esta mudança e a revisão independente não deixou achado crítico ou alto.'
        # A confirmação fica ligada ao commit verificado: a frase leva os 7 primeiros caracteres dele.
        $fraseCommit = "$frase $commitCurto"
        $resposta = Read-Host "Flavio, para liberar o commit $commitCurto, digite exatamente: $fraseCommit"
        if ($resposta -cne $fraseCommit) {
            throw 'Frase não confere: não junte.'
        }
    }

    # Nada pode ter mudado enquanto a frase era digitada.
    $pendente = git status --porcelain
    if ($LASTEXITCODE -ne 0) { throw 'git status falhou no fim.' }
    if ($pendente) { throw 'O repositório mudou antes da aprovação final: não junte.' }
    if ((git rev-parse HEAD).Trim() -ne $commitInicio) { throw 'O commit mudou antes da aprovação final: não junte.' }
    if ((git rev-parse --abbrev-ref HEAD).Trim() -ne $ramo) { throw 'O ramo mudou antes da aprovação final: não junte.' }

    Write-Host ''
    Write-Host "VERIFICADO: o ramo $ramo (commit $commitInicio), comparado com $Base, pode ser juntado."
    Write-Host 'Junte exatamente este commit; se surgir commit novo no ramo, rode o verificador de novo.'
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
    [Environment]::SetEnvironmentVariable('PYTHONUTF8', $pythonUtf8, 'Process')
    [Environment]::SetEnvironmentVariable('PYTHONIOENCODING', $pythonIo, 'Process')
    [Environment]::SetEnvironmentVariable('PYTHONUNBUFFERED', $pythonSemBuffer, 'Process')
    try { [Console]::OutputEncoding = $codificacaoConsole } catch { }
    $OutputEncoding = $codificacaoSaida
}
