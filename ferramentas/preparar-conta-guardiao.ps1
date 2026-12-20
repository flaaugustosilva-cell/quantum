# Etapa 02.3 (P9): prepara a conta restrita do guardião. Rode UMA vez, num PowerShell "Executar como administrador",
# na pasta do QUANTUM:   powershell -ExecutionPolicy Bypass -File ferramentas\preparar-conta-guardiao.ps1
# O que faz (e só isso):
#   1. cria a conta local padrão `quantum-exec` (sem administrador; a senha você digita e só você sabe);
#   2. dá à conta só LEITURA na pasta do QUANTUM e no Python, e escrita só em notas\ (o que o guardião executa);
#   3. tranca dados_guardiao\: só `quantum-exec` escreve; a sua conta só lê (chave, auditoria, delegações);
#   4. grava o SID da sua conta em dados_guardiao\cliente_sid.txt (o guardião usa para a DACL do canal).
# Desfazer tudo: ferramentas\desfazer-conta-guardiao.ps1 (também como administrador).
$ErrorActionPreference = 'Stop'
$conta = 'quantum-exec'
$raiz = Split-Path -Parent $PSScriptRoot
$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell com "Executar como administrador" e rode de novo. Nada foi alterado.'
}
if (-not (Test-Path -LiteralPath (Join-Path $raiz 'iniciar_guardiao.py'))) { throw 'Rode de dentro da pasta do QUANTUM.' }
$python = Join-Path $raiz '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Não achei .venv\Scripts\python.exe.' }
$basePython = (& $python -c "import sys; print(sys.base_prefix)").Trim()
$sidFlavio = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value

if (-not (Get-LocalUser -Name $conta -ErrorAction SilentlyContinue)) {
    Write-Host "Crie uma senha para a conta $conta (você vai digitá-la ao abrir o guardião):"
    $senha = Read-Host -AsSecureString
    New-LocalUser -Name $conta -Password $senha -AccountNeverExpires -UserMayNotChangePassword `
        -Description 'QUANTUM: guardiao isolado (Etapa 02.3)' | Out-Null
    Add-LocalGroupMember -SID 'S-1-5-32-545' -Member $conta    # grupo Usuários (nome muda com o idioma)
    Write-Host "Conta $conta criada (usuário padrão)."
} else { Write-Host "Conta $conta já existe: mantida." }

function Conceder($caminho, $regra) {
    & icacls $caminho /grant $regra /C | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "icacls falhou em $caminho" }
}
Conceder $raiz "${conta}:(OI)(CI)RX"
Conceder $basePython "${conta}:(OI)(CI)RX"
$notas = Join-Path $raiz 'notas'
if (-not (Test-Path -LiteralPath $notas)) { New-Item -ItemType Directory -Path $notas | Out-Null }
Conceder $notas "${conta}:(OI)(CI)M"

$pasta = Join-Path $raiz 'dados_guardiao'
if (-not (Test-Path -LiteralPath $pasta)) { New-Item -ItemType Directory -Path $pasta | Out-Null }
& icacls $pasta /inheritance:r /grant:r "${conta}:(OI)(CI)F" "*${sidFlavio}:(OI)(CI)RX" '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' /T /C | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'icacls falhou em dados_guardiao' }
& icacls $pasta /setowner $conta /T /C | Out-Null
[IO.File]::WriteAllText((Join-Path $pasta 'cliente_sid.txt'), $sidFlavio)
& icacls (Join-Path $pasta 'cliente_sid.txt') /setowner $conta | Out-Null

Write-Host ''
Write-Host 'Pronto. Para abrir o guardião isolado, use ferramentas\guardiao-isolado.cmd (pede a senha da conta).'
Write-Host 'Para conferir: ferramentas\guardiao-isolado.cmd e depois o roteiro docs\roteiro_p9_windows.md.'
