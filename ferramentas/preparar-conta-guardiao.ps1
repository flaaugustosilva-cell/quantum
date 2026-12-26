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
$adminSid = 'S-1-5-32-544'
function Get-DonoSid([string]$caminho) {
    (Get-Acl -LiteralPath $caminho).GetOwner([Security.Principal.SecurityIdentifier]).Value
}
# Antes de copiar, a pasta é fechada: ninguém além da quantum-exec e dos administradores põe arquivo ali (22d).
$donoConfiavel = $true
if (Test-Path -LiteralPath $destino) {
    if ((Get-Item -LiteralPath $destino -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'C:\QuantumExec é um atalho para outra pasta. Nada foi alterado.'
    }
    $donoConfiavel = @($adminSid, 'S-1-5-18') -contains (Get-DonoSid $destino)
} else { New-Item -ItemType Directory -Path $destino | Out-Null }
& icacls $destino /setowner "*$adminSid" /C /Q | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'icacls falhou ao definir o dono de C:\QuantumExec' }
& icacls $destino /inheritance:r /grant:r "${conta}:(OI)(CI)F" "*${sidFlavio}:(OI)(CI)RX" '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' /C /Q | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'icacls falhou em C:\QuantumExec' }
$atalhos = @(Get-ChildItem -LiteralPath $destino -Recurse -Force -Attributes ReparsePoint)
if ($atalhos.Count -gt 0) { throw "Há um atalho dentro de C:\QuantumExec ($($atalhos[0].FullName)). Apague-o e rode de novo." }

# O que não é do guardião sai da pasta do programa (o Python importaria um .py plantado ali). Nada é apagado: vai para `separados`.
$arquivosPrograma = @('iniciar_guardiao.py', 'autorizacao.py', 'caminhos_dados.py', 'notas.py', 'porta_acao.py')
$esperados = $arquivosPrograma + @('guardiao', 'dados_guardiao', 'dados', 'notas')
$arquivosGuardiao = @(Get-ChildItem -Path (Join-Path $raiz 'guardiao\*.py') | ForEach-Object { $_.Name })
$estranhos = @()
if (Test-Path -LiteralPath $programa) {
    $estranhos += @(Get-ChildItem -LiteralPath $programa -Force | Where-Object { $esperados -notcontains $_.Name })
}
if (Test-Path -LiteralPath (Join-Path $programa 'guardiao')) {
    $estranhos += @(Get-ChildItem -LiteralPath (Join-Path $programa 'guardiao') -Force | Where-Object { $arquivosGuardiao -notcontains $_.Name })
}
$recibos = Join-Path $programa 'dados_guardiao\recibos.json'
$celular = Join-Path $programa 'dados_guardiao\celular.json'
$delegacoes = Join-Path $programa 'dados_guardiao\delegacoes.json'
if (-not $donoConfiavel) {
    # A pasta não era dos administradores: outra conta pode ter escrito recibos, delegações ou a chave de um celular. Deixam de valer.
    foreach ($p in @($recibos, $celular, $delegacoes)) {
        if (Test-Path -LiteralPath $p) {
            $estranhos += @(Get-Item -LiteralPath $p -Force)
            Write-Host "Aviso: $(Split-Path -Leaf $p) foi separado e não vale mais (recibos: o desfazer só vale para as notas novas)."
        }
    }
}
if ($estranhos.Count -gt 0) {
    $separados = Join-Path $destino ('separados\' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
    New-Item -ItemType Directory -Path $separados -Force | Out-Null
    $n = 0
    foreach ($e in $estranhos) { $n++; Move-Item -LiteralPath $e.FullName -Destination (Join-Path $separados ("{0}_{1}" -f $n, $e.Name)) -Force }
}
foreach ($p in @($destino, $programa, (Join-Path $programa 'guardiao'), (Join-Path $programa 'dados_guardiao'), (Join-Path $programa 'dados'), (Join-Path $programa 'notas'))) {
    if (-not (Test-Path -LiteralPath $p)) { New-Item -ItemType Directory -Path $p | Out-Null }
}
foreach ($f in $arquivosPrograma) {
    Copy-Item -LiteralPath (Join-Path $raiz $f) -Destination $programa -Force
}
Copy-Item -Path (Join-Path $raiz 'guardiao\*.py') -Destination (Join-Path $programa 'guardiao') -Force
# 22i: o cadastro do celular roda daqui, onde a sua conta não consegue trocar o script.
Copy-Item -LiteralPath (Join-Path $raiz 'ferramentas\cadastrar-celular-guardiao.ps1') -Destination $destino -Force
# A caixa de senha também roda daqui, pelo mesmo motivo.
Copy-Item -LiteralPath (Join-Path $raiz 'ferramentas\abrir-guardiao.ps1') -Destination $destino -Force
& robocopy $basePython (Join-Path $destino 'python') /MIR /XD __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw 'A cópia do Python falhou.' }
if (-not (Test-Path -LiteralPath (Join-Path $destino 'python\pythonw.exe'))) { throw 'Este Python não tem o pythonw.exe, que abre o guardião sem terminal.' }
[IO.File]::WriteAllText((Join-Path $programa 'dados_guardiao\cliente_sid.txt'), $sidFlavio)
# Só para a emergência (guardiao-isolado.cmd digitar), que precisa de um terminal.
[IO.File]::WriteAllText((Join-Path $destino 'iniciar.cmd'),
    "@echo off`r`ncd /d C:\QuantumExec\programa`r`nC:\QuantumExec\python\python.exe -E -s iniciar_guardiao.py %1`r`nif errorlevel 1 pause`r`nexit`r`n")

# Permissões (raiz já fechada acima): quantum-exec total; sua conta só lê; sistema e administradores total.
# Os arquivos de dentro herdam da raiz (sem isso ficam sem permissão nenhuma).
& icacls "$destino\*" /reset /T /C /Q | Out-Null
# Dono = Administradores: o dono de uma pasta pode trocar as permissões dela, e não pode ser a sua conta (22d).
& icacls $destino /setowner '*S-1-5-32-544' /T /C /Q | Out-Null
foreach ($p in @($destino, $programa, (Join-Path $programa 'dados_guardiao'), $recibos, $celular, $delegacoes)) {
    if ((Test-Path -LiteralPath $p) -and (Get-DonoSid $p) -ne $adminSid) { throw "O dono de $p não ficou sendo Administradores. Não use o guardião isolado até resolver." }
}

Write-Host ''
Write-Host 'Pronto. Abra o guardião isolado com ferramentas\guardiao-isolado.cmd (uma caixa pede a senha da conta).'
Write-Host 'Depois siga docs\roteiro_p9_windows.md.'
