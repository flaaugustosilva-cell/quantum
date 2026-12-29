param(
    [Parameter(Position = 0)]
    [string]$Ramo
)

try {
    Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot) -ErrorAction Stop
    $raiz = (Get-Location).Path
    $ErrorActionPreference = 'Stop'

    # Valida o ramo antes de buscar ou trocar referências.
    if (-not (Test-Path -LiteralPath (Join-Path $raiz 'main.py') -PathType Leaf)) {
        throw 'main.py não existe na raiz do projeto.'
    }

    if ([string]::IsNullOrWhiteSpace($Ramo)) {
        throw 'Informe um nome de ramo.'
    }

    if ($Ramo -notmatch '^[A-Za-z0-9._/-]+$' -or $Ramo.StartsWith('-')) {
        throw 'O nome do ramo contém caracteres inválidos ou começa com hífen.'
    }

    Write-Host 'Atualizando referências remotas: git fetch --prune'
    git fetch --prune
    if ($LASTEXITCODE -ne 0) {
        throw 'git fetch --prune falhou.'
    }

    Write-Host "Trocando para o ramo $Ramo."
    git checkout $Ramo --
    if ($LASTEXITCODE -ne 0) {
        throw "git checkout falhou para o ramo $Ramo."
    }

    Write-Host 'Executando python -m unittest discover -s tests -t . -v.'
    python -m unittest discover -s tests -t . -v
    if ($LASTEXITCODE -ne 0) {
        throw 'Os testes falharam.'
    }

    $linhaVersao = Get-Content -LiteralPath (Join-Path $raiz 'versao.py') -Encoding UTF8 |
        Where-Object { $_ -match '^VERSAO\s*=\s*".*"$' } |
        Select-Object -First 1
    if (-not $linhaVersao) {
        throw 'Não foi encontrada a linha VERSAO em versao.py.'
    }

    Write-Host "Versão em versao.py: $linhaVersao"
}
catch {
    Write-Host "ERRO: $($_.Exception.Message)"
    exit 1
}
