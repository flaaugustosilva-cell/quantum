# Etapa 02.3 (P9): desfaz o preparar-conta-guardiao.ps1. Rode como administrador.
# Guarda a auditoria e as notas do guardião isolado em C:\QuantumExec-guardado antes de remover a conta.
$ErrorActionPreference = 'Stop'
$conta = 'quantum-exec'
$destino = 'C:\QuantumExec'
$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell com "Executar como administrador". Nada foi alterado.'
}
$eu = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if (Test-Path -LiteralPath $destino) {
    & icacls $destino /setowner "*$eu" /T /C /Q | Out-Null
    & icacls $destino /reset /T /C /Q | Out-Null
    Rename-Item -LiteralPath $destino -NewName 'QuantumExec-guardado'
}
if (Get-LocalUser -Name $conta -ErrorAction SilentlyContinue) { Remove-LocalUser -Name $conta }
Write-Host 'Desfeito: conta removida; a pasta virou C:\QuantumExec-guardado (apague depois de conferir).'
Write-Host 'O guardião volta a rodar como na 02.2 (python iniciar_guardiao.py na pasta do QUANTUM).'
