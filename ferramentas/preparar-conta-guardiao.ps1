# Etapa 02.3 (P9): prepara o guardião isolado. Rode como administrador, na pasta do QUANTUM:
#   powershell -ExecutionPolicy Bypass -File ferramentas\preparar-conta-guardiao.ps1
# Rode de novo depois de cada atualização do guardião (recopia o programa).
# O que faz (e só isso):
#   1. cria a conta local padrão `quantum-exec` (sem administrador; a senha você digita e só você sabe);
#   2. copia o programa do guardião (só os arquivos que ele usa) e o Python para C:\QuantumExec, FORA do
#      repositório: a conta quantum-exec tem controle total ali; a sua conta só lê (o agente não troca o código,
#      a chave, a auditoria nem as delegações);
#   3. grava o SID da sua conta em C:\QuantumExec\programa\dados_guardiao\cliente_sid.txt (DACL do canal).
# Desfazer: ferramentas\desfazer-conta-guardiao.ps1 (também como administrador).
$ErrorActionPreference = 'Stop'
$conta = 'quantum-exec'
$destino = 'C:\QuantumExec'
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

$programa = Join-Path $destino 'programa'
foreach ($p in @($destino, $programa, (Join-Path $programa 'guardiao'), (Join-Path $programa 'dados_guardiao'), (Join-Path $programa 'dados'), (Join-Path $programa 'notas'))) {
    if (-not (Test-Path -LiteralPath $p)) { New-Item -ItemType Directory -Path $p | Out-Null }
}
foreach ($f in @('iniciar_guardiao.py', 'autorizacao.py', 'caminhos_dados.py', 'notas.py', 'porta_acao.py')) {
    Copy-Item -LiteralPath (Join-Path $raiz $f) -Destination $programa -Force
}
Copy-Item -Path (Join-Path $raiz 'guardiao\*.py') -Destination (Join-Path $programa 'guardiao') -Force
& robocopy $basePython (Join-Path $destino 'python') /MIR /XD __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw 'A cópia do Python falhou.' }
[IO.File]::WriteAllText((Join-Path $programa 'dados_guardiao\cliente_sid.txt'), $sidFlavio)
[IO.File]::WriteAllText((Join-Path $destino 'iniciar.cmd'),
    "@echo off`r`ncd /d C:\QuantumExec\programa`r`nC:\QuantumExec\python\python.exe -E -s iniciar_guardiao.py`r`n")

# Permissões: herança cortada na raiz; quantum-exec total; sua conta só lê; sistema e administradores total.
& icacls $destino /inheritance:r /grant:r "${conta}:(OI)(CI)F" "*${sidFlavio}:(OI)(CI)RX" '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' /C /Q | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'icacls falhou em C:\QuantumExec' }
# Os arquivos de dentro herdam da raiz (sem isso ficam sem permissão nenhuma).
& icacls "$destino\*" /reset /T /C /Q | Out-Null
# Dono = Administradores: o dono de uma pasta pode trocar as permissões dela, e não pode ser a sua conta (22d).
& icacls $destino /setowner '*S-1-5-32-544' /T /C /Q | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'icacls falhou ao definir o dono de C:\QuantumExec' }

Write-Host ''
Write-Host 'Pronto. Abra o guardião isolado com ferramentas\guardiao-isolado.cmd (pede a senha da conta).'
Write-Host 'Depois siga docs\roteiro_p9_windows.md.'
