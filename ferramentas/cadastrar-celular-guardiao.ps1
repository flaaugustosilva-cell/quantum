# 22i (24/12/2026): cadastra no guardião isolado a chave pública do celular que autoriza com a digital.
# Rode como administrador, na pasta do QUANTUM, logo depois de tocar em "Autorizar pelo celular" no app:
#   powershell -ExecutionPolicy Bypass -File ferramentas\cadastrar-celular-guardiao.ps1
# Para descadastrar: o mesmo comando com -Remover no fim.
# Grava só C:\QuantumExec\programa\dados_guardiao\celular.json, que a sua conta lê e não consegue trocar.
param([switch]$Remover)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$pasta = 'C:\QuantumExec\programa\dados_guardiao'
$arquivo = Join-Path $pasta 'celular.json'
$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell com "Executar como administrador" e rode de novo. Nada foi alterado.'
}
if (-not (Test-Path -LiteralPath $pasta)) { throw 'O guardião isolado não está instalado (preparar-conta-guardiao.ps1). Nada foi alterado.' }
if ($Remover) {
    if (Test-Path -LiteralPath $arquivo) { Remove-Item -LiteralPath $arquivo -Force }
    Write-Host 'Pronto: nenhum celular cadastrado. Feche e abra o guardião.'
    return
}
$python = Join-Path $raiz '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Não achei .venv\Scripts\python.exe.' }
Set-Location -LiteralPath $raiz
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'
$saida = (& $python 'ferramentas\cadastrar_celular.py' | Out-String).Trim()
if ($LASTEXITCODE -ne 0) { throw "Não cadastrei: $saida. Nada foi alterado." }
$chaves = $saida | ConvertFrom-Json
# O código é calculado aqui, das chaves que vão ser gravadas, e não aceito pronto de ninguém.
$texto = "quantum-guardiao/cadastro/1`n" + $chaves.assina + "`n" + $chaves.cifra
$sha = [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($texto))
$hex = ([BitConverter]::ToString($sha, 0, 10) -replace '-', '').ToLowerInvariant()
$codigo = ($hex -replace '(.{4})(?=.)', '$1 ')
Add-Type -AssemblyName System.Windows.Forms
$pergunta = "Código do celular:`n`n$codigo`n`nO celular mostra exatamente este código?`n`nSe algum número ou letra for diferente, clique em Não."
$r = [System.Windows.Forms.MessageBox]::Show($pergunta, 'QUANTUM: cadastrar celular', 'YesNo', 'Question', 'Button2')
if ($r -ne 'Yes') { Write-Host 'Não cadastrei. Nada foi alterado.'; return }
[IO.File]::WriteAllText($arquivo, $saida)
& icacls $arquivo /reset /C /Q | Out-Null
& icacls $arquivo /setowner '*S-1-5-32-544' /C /Q | Out-Null
if ((Get-Acl -LiteralPath $arquivo).GetOwner([Security.Principal.SecurityIdentifier]).Value -ne 'S-1-5-32-544') {
    Remove-Item -LiteralPath $arquivo -Force
    throw 'O dono do arquivo não ficou sendo Administradores. Não cadastrei.'
}
Write-Host 'Celular cadastrado. Feche e abra o guardião para valer.'
