try {
    Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot) -ErrorAction Stop
    $raiz = (Get-Location).Path
    $ErrorActionPreference = 'Stop'

    # Executa as ações de limpeza na ordem definida para a classe A.
    if (-not (Test-Path -LiteralPath (Join-Path $raiz 'main.py') -PathType Leaf)) {
        throw 'main.py não existe na raiz do projeto.'
    }

    Write-Host 'A1: git fetch --prune'
    git fetch --prune
    if ($LASTEXITCODE -ne 0) {
        throw 'git fetch --prune falhou.'
    }

    Write-Host 'A2: git branch --show-current'
    $ramoAtual = git branch --show-current
    if ($LASTEXITCODE -ne 0) {
        throw 'git branch --show-current falhou.'
    }

    Write-Host 'A2: git branch --merged main'
    $ramosUnidos = git branch --merged main
    if ($LASTEXITCODE -ne 0) {
        throw 'git branch --merged main falhou.'
    }

    $ramosApagados = New-Object System.Collections.Generic.List[string]
    $shasRamos = @{}
    foreach ($linha in $ramosUnidos) {
        $ramo = $linha.Trim()
        if ($ramo.StartsWith('* ')) {
            $ramo = $ramo.Substring(2)
        }
        elseif ($ramo.StartsWith('+ ')) {
            $ramo = $ramo.Substring(2)
        }

        $ramo = $ramo.Trim()
        if (-not $ramo -or $ramo -eq 'main' -or $ramo -eq $ramoAtual) {
            continue
        }

        Write-Host "A2: git rev-parse --verify refs/heads/$ramo"
        $shaLocal = git rev-parse --verify "refs/heads/$ramo"
        if ($LASTEXITCODE -ne 0) {
            throw "git rev-parse --verify falhou para o ramo $ramo."
        }
        $shasRamos[$ramo] = $shaLocal.Trim()

        Write-Host "A2: git branch -d $ramo"
        git branch -d $ramo
        if ($LASTEXITCODE -ne 0) {
            throw "git branch -d falhou para o ramo $ramo."
        }

        $ramosApagados.Add($ramo)
    }

    foreach ($ramo in $ramosApagados) {
        Write-Host "A3: git ls-remote --heads origin $ramo"
        $referenciasRemotas = git ls-remote --heads origin $ramo
        if ($LASTEXITCODE -ne 0) {
            throw "git ls-remote falhou ao verificar o ramo $ramo."
        }

        $referenciaEsperada = "refs/heads/$ramo"
        $shaRemoto = $null
        foreach ($referencia in $referenciasRemotas) {
            $colunas = $referencia -split '\s+'
            if ($colunas.Count -gt 1 -and $colunas[1] -eq $referenciaEsperada) {
                $shaRemoto = $colunas[0]
                break
            }
        }

        if ($shaRemoto) {
            if ($shaRemoto -eq $shasRamos[$ramo]) {
                Write-Host "A3: git push origin --delete $ramo"
                git push origin --delete $ramo
                if ($LASTEXITCODE -ne 0) {
                    throw "git push origin --delete falhou para o ramo $ramo."
                }
            }
            else {
                Write-Warning "o ramo $ramo no GitHub tem commits que o main não tem: NÃO foi apagado"
            }
        }
    }

    $caminhoCache = Join-Path $raiz '__pycache__'
    if (Test-Path -LiteralPath $caminhoCache -PathType Container) {
        Write-Host "A4: removendo $caminhoCache"
        Remove-Item -LiteralPath (Join-Path $raiz '__pycache__') -Recurse
    }

    if (Test-Path -LiteralPath (Join-Path $raiz 'tests\__pycache__') -PathType Container) {
        Write-Host "A4: removendo $(Join-Path $raiz 'tests\__pycache__')"
        Remove-Item -LiteralPath (Join-Path $raiz 'tests\__pycache__') -Recurse
    }

    Write-Host 'A4: pip cache purge'
    # python -m pip: o pip.exe do .venv guarda o caminho de onde o ambiente foi criado
    # e quebra se a pasta foi copiada ou movida.
    $pythonVenv = Join-Path $raiz '.venv\Scripts\python.exe'
    if (Test-Path -LiteralPath $pythonVenv -PathType Leaf) { & $pythonVenv -m pip cache purge } else { python -m pip cache purge }
    if ($LASTEXITCODE -ne 0) {
        throw 'pip cache purge falhou.'
    }

    $modelosParaRemover = @(
        'qwen3:4b',
        'phi4-mini:latest',
        'qwen3:0.6b',
        'qwen3:1.7b',
        'llama3.2:3b',
        'gemma4:e4b',
        'minicpm5:2b',
        'hf.co/openbmb/MiniCPM5-2B-GGUF:Q4_K_M',
        'qwen3.5:2b'
    )
    $modelosProtegidos = @('gemma4:e2b', 'gemma3:1b')
    foreach ($modeloProtegido in $modelosProtegidos) {
        if ($modelosParaRemover -contains $modeloProtegido) {
            throw "A lista fixa de remoção contém o modelo protegido $modeloProtegido."
        }
    }

    if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
        Write-Warning 'A5 ignorada: o comando ollama não está disponível.'
    }
    else {
        Write-Host 'A5: ollama list'
        $listaModelos = ollama list
        if ($LASTEXITCODE -ne 0) {
            Write-Warning 'A5 ignorada: ollama list falhou.'
        }
        else {
            foreach ($modelo in $modelosParaRemover) {
                $modeloInstalado = $false
                foreach ($linhaModelo in $listaModelos) {
                    $nomeModelo = ($linhaModelo.Trim() -split '\s+')[0]
                    if ($nomeModelo -eq $modelo) {
                        $modeloInstalado = $true
                        break
                    }
                }

                if (-not $modeloInstalado) {
                    continue
                }

                Write-Host "A5: ollama rm $modelo"
                ollama rm $modelo
                if ($LASTEXITCODE -ne 0) {
                    Write-Warning "A5 interrompida: ollama rm $modelo falhou."
                    break
                }
            }
        }
    }
}
catch {
    Write-Host "ERRO: $($_.Exception.Message)"
    exit 1
}
