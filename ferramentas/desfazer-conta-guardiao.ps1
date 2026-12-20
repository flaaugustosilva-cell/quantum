# Etapa 02.3 (P9): desfaz o preparar-conta-guardiao.ps1. Rode como administrador, na pasta do QUANTUM.
# Não apaga a auditoria nem as notas: só devolve as permissões e remove a conta.
$ErrorActionPreference = 'Stop'
$conta = 'quantum-exec'
$raiz = Split-Path -Parent $PSScriptRoot
$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell com "Executar como administrador". Nada foi alterado.'
}
$python = Join-Path $raiz '.venv\Scripts\python.exe'
$pasta = Join-Path $raiz 'dados_guardiao'
$eu = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if (Test-Path -LiteralPath $pasta) {
    & icacls $pasta /setowner "*$eu" /T /C | Out-Null
    & icacls $pasta /reset /T /C | Out-Null
    Remove-Item -LiteralPath (Join-Path $pasta 'cliente_sid.txt') -ErrorAction SilentlyContinue
}
& icacls $raiz /remove $conta /T /C | Out-Null
if (Test-Path -LiteralPath $python) {
    $basePython = (& $python -c "import sys; print(sys.base_prefix)").Trim()
    & icacls $basePython /remove $conta /T /C | Out-Null
}
if (Get-LocalUser -Name $conta -ErrorAction SilentlyContinue) { Remove-LocalUser -Name $conta }
Write-Host 'Desfeito: conta removida e permissões devolvidas. O guardião volta a rodar como na 02.2.'
