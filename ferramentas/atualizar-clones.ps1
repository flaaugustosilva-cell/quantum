$pastas = @(
    'C:\Users\flavi\quantum-gemini',
    'C:\Users\flavi\QUANTUM'
)

$problemas = 0

foreach ($pasta in $pastas) {
    Write-Host "== $pasta"
    try {
        if (-not (Test-Path -LiteralPath (Join-Path $pasta '.git'))) {
            throw 'A pasta não é um clone do Git.'
        }

        $ramo = (git -C $pasta branch --show-current).Trim()
        if ($LASTEXITCODE -ne 0) {
            throw 'Não foi possível ler o ramo atual.'
        }

        if ($ramo -ne 'main') {
            Write-Host "AVISO: o ramo atual é '$ramo', não main. Pasta pulada."
            $problemas++
            continue
        }

        git -C $pasta fetch --prune
        if ($LASTEXITCODE -ne 0) {
            throw 'git fetch --prune falhou.'
        }

        git -C $pasta pull --ff-only
        if ($LASTEXITCODE -ne 0) {
            throw 'git pull --ff-only falhou.'
        }

        git -C $pasta log -1 --oneline
        if ($LASTEXITCODE -ne 0) {
            throw 'git log falhou.'
        }
    }
    catch {
        Write-Host "ERRO: $($_.Exception.Message)"
        $problemas++
    }
}

if ($problemas -gt 0) {
    Write-Host "Terminou com $problemas aviso(s) ou erro(s)."
    exit 1
}
Write-Host 'Os dois clones estão atualizados.'
