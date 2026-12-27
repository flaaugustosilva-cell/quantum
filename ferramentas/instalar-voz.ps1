# Instala o comando de voz do QUANTUM neste PC. Rode uma vez, com o QUANTUM fechado.
#   powershell -ExecutionPolicy Bypass -File ferramentas\instalar-voz.ps1            (instala; rodar de novo confere)
#   ... -Remover   (tira os pacotes e apaga os arquivos do modelo)
# Não pede administrador e não custa nada. Os 4 arquivos você baixa pelo navegador: por regra do projeto,
# script nenhum baixa arquivo da internet. Aqui eles são achados em Downloads, conferidos pelo SHA-256 e postos em
# %LOCALAPPDATA%\QUANTUM\voz (fora do Git e do OneDrive). O pip instala 5 pacotes, também conferidos, no .venv.
# Depois disso, a voz funciona sem internet. O microfone não é usado aqui.
param(
    [switch]$Remover,
    [string]$Downloads = (Join-Path $env:USERPROFILE 'Downloads'),     # mude se o navegador salva em outra pasta
    # Só mudam nos testes.
    [switch]$SemPacotes,
    [string]$Python = (Join-Path (Split-Path -Parent $PSScriptRoot) '.venv\Scripts\python.exe'),
    [string]$Pasta = (Join-Path $env:LOCALAPPDATA 'QUANTUM\voz')
)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$origem = 'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/'
$origemChamada = 'https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/'  # "Ei, Quantum"
$modelo = 'sherpa-onnx-nemo-transducer-stt_pt_fastconformer_hybrid_large_pc-int8'
$baixados = @(
    @{ Arquivo = "$modelo.tar.bz2"; Origem = $origem; Busca = "$modelo*.bz2"
       Soma = '870714949ac14c5a81a14e9f87f3e5e1bc81b127e23daff40c935de690a91bd2' }
    @{ Arquivo = 'silero_vad.onnx'; Origem = $origem; Busca = 'silero_vad*.onnx'
       Soma = '9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6' }
    @{ Arquivo = 'melspectrogram.onnx'; Origem = $origemChamada; Busca = 'melspectrogram*.onnx'
       Soma = 'ba2b0e0f8b7b875369a2c89cb13360ff53bac436f2895cced9f479fa65eb176f' }
    @{ Arquivo = 'embedding_model.onnx'; Origem = $origemChamada; Busca = 'embedding_model*.onnx'
       Soma = '70d164290c1d095d1d4ee149bc5e00543250a7316b59f31d056cff7bd3075c1f' }
)
$arquivos = @(
    @{ Nome = 'encoder.int8.onnx'; Hash = '6765b0fbe07f9912b8cc6d330c6cf6a7f98473b08df4d6054c43295da9b48d69' }
    @{ Nome = 'decoder.int8.onnx'; Hash = 'cbb4384f315043caec22a44e76739cd727a24ff61e0045f9cacf42e4f5e937f6' }
    @{ Nome = 'joiner.int8.onnx'; Hash = '443a0a9422bf0f679d74d5b22f1f6bd7f3ffef22b9fb621eadf27a6b6c45b812' }
    @{ Nome = 'simbolos.txt'; Hash = 'c79cd022b6b04e090901e1acce380ad9476bb6a3694112199b835256bb079b9b' }
    @{ Nome = 'silero_vad.onnx'; Hash = '9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6' }
    @{ Nome = 'chamada_som.onnx'; Hash = 'ba2b0e0f8b7b875369a2c89cb13360ff53bac436f2895cced9f479fa65eb176f' }
    @{ Nome = 'chamada_resumo.onnx'; Hash = '70d164290c1d095d1d4ee149bc5e00543250a7316b59f31d056cff7bd3075c1f' }
)

function Test-Arquivo([string]$caminho, [string]$hash) {
    (Test-Path -LiteralPath $caminho -PathType Leaf) -and ((Get-FileHash -LiteralPath $caminho -Algorithm SHA256).Hash -eq $hash)
}
function Invoke-Pip([string[]]$opcoes) {
    & $Python -m pip --disable-pip-version-check @opcoes
    if ($LASTEXITCODE -ne 0) { throw 'O pip falhou. Feche o QUANTUM e rode de novo.' }
}
function Test-Instalado {
    foreach ($a in $arquivos) { if (-not (Test-Arquivo (Join-Path $Pasta $a.Nome) $a.Hash)) { return $false } }
    $true
}
function Find-Baixado($b) {
    # O navegador pode ter escrito "nome (1)": o que vale é a soma, não o nome.
    foreach ($f in @(Get-ChildItem -LiteralPath $Downloads -Filter $b.Busca -File)) {
        if (Test-Arquivo $f.FullName $b.Soma) { return $f.FullName }
    }
}

$temporaria = Join-Path $Pasta 'preparando'
try {
    if (-not (Test-Path -LiteralPath $Python)) { throw "Não achei o Python do QUANTUM em $Python." }
    if ($Remover) {
        foreach ($a in $arquivos) {
            $caminho = Join-Path $Pasta $a.Nome
            if (Test-Path -LiteralPath $caminho) { Remove-Item -LiteralPath $caminho -Force }
        }
        if (Test-Path -LiteralPath $temporaria) { Remove-Item -LiteralPath $temporaria -Recurse -Force }
        if (-not $SemPacotes) { Invoke-Pip @('uninstall', '-y', 'sherpa-onnx', 'sherpa-onnx-core', 'sounddevice', 'onnxruntime', 'numpy') }
        Write-Host 'Comando de voz removido deste PC.'
        exit 0
    }
    if (-not (Test-Instalado)) {
        if (-not (Test-Path -LiteralPath $Downloads)) { throw "Não achei a pasta $Downloads. Rode com -Downloads e o caminho da pasta certa." }
        $achados = @{}
        $falta = $false
        foreach ($b in $baixados) {
            $achados[$b.Arquivo] = Find-Baixado $b
            if (-not $achados[$b.Arquivo]) { $falta = $true; Write-Host "Falta baixar pelo navegador: $($b.Origem)$($b.Arquivo)" }
        }
        if ($falta) {
            throw "Baixe o que falta para $Downloads, sem abrir nem renomear, e rode este comando de novo."
        }
        Write-Host 'Os arquivos baixados estão certos. Preparando o modelo...'
        New-Item -ItemType Directory -Path $temporaria -Force | Out-Null
        # O Python abre o .bz2 em qualquer Windows; o tar do sistema, nem sempre. A soma do pacote já foi conferida.
        & $Python -I -m tarfile -e $achados["$modelo.tar.bz2"] $temporaria
        if ($LASTEXITCODE -ne 0) { throw 'Não consegui abrir o arquivo do modelo.' }
        Move-Item -LiteralPath (Join-Path $temporaria "$modelo/tokens.txt") -Destination (Join-Path $temporaria "$modelo/simbolos.txt") -Force
        Copy-Item -LiteralPath $achados['silero_vad.onnx'] -Destination (Join-Path $temporaria "$modelo/silero_vad.onnx")
        Copy-Item -LiteralPath $achados['melspectrogram.onnx'] -Destination (Join-Path $temporaria "$modelo/chamada_som.onnx")
        Copy-Item -LiteralPath $achados['embedding_model.onnx'] -Destination (Join-Path $temporaria "$modelo/chamada_resumo.onnx")
        foreach ($a in $arquivos) {
            $novo = Join-Path $temporaria "$modelo/$($a.Nome)"
            if (-not (Test-Arquivo $novo $a.Hash)) { throw "O arquivo $($a.Nome) veio diferente do esperado." }
            Move-Item -LiteralPath $novo -Destination (Join-Path $Pasta $a.Nome) -Force
        }
        Remove-Item -LiteralPath $temporaria -Recurse -Force
    }
    if (-not $SemPacotes) {
        Write-Host 'Instalando os 5 pacotes...'
        Invoke-Pip @('install', '--no-deps', '--only-binary', ':all:', '--require-hashes', '-r', (Join-Path $raiz 'requirements-voz.txt'))
    }
    Write-Host 'Pronto. Abra o QUANTUM e clique em Falar ou em Chamar pela voz. Os 4 arquivos em Downloads já podem ser apagados.'
    exit 0
} catch {
    Write-Host "Não terminou: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
