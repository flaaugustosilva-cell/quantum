# 22i (24/12/2026): cadastra no guardião isolado a chave pública do celular que autoriza com a digital.
# Rode DUAS vezes o mesmo comando, logo depois de tocar em "Ligar e cadastrar" no app:
#   powershell -ExecutionPolicy Bypass -File C:\QuantumExec\cadastrar-celular-guardiao.ps1
#   1ª vez: num PowerShell comum, na pasta do QUANTUM. Busca as chaves públicas na ponte, com o Python do QUANTUM.
#   2ª vez: num PowerShell aberto como administrador. Confere e grava.
# Para descadastrar: como administrador, o mesmo comando com -Remover no fim.
#
# A parte de administrador é só este arquivo, que a sua conta não consegue trocar. Não usa rede nem Python; da sua conta, lê só as
# duas chaves públicas, como texto. Pede o código que está no CELULAR e só grava se for o destas chaves. O código certo não é mostrado aqui: assim, uma janela falsa por
# cima não adianta, porque quem traz o código é você.
# Grava só C:\QuantumExec\programa\dados_guardiao\celular.json.
param([switch]$Remover)
$ErrorActionPreference = 'Stop'
$instalado = 'C:\QuantumExec\cadastrar-celular-guardiao.ps1'
$pasta = 'C:\QuantumExec\programa\dados_guardiao'
$arquivo = Join-Path $pasta 'celular.json'
if (-not (Test-Path -LiteralPath $pasta) -or $PSCommandPath -ne $instalado) {
    throw 'Rode C:\QuantumExec\cadastrar-celular-guardiao.ps1, que o preparar-conta-guardiao.ps1 instala. Nada foi alterado.'
}

$recado = Join-Path ([IO.Path]::GetTempPath()) 'quantum-celular-chaves.json'
# O texto inteiro precisa ter esta forma; só os dois campos saem daqui.
$forma = '\A\{"v":"qa/1","assina":"([A-Za-z0-9_-]{87})","cifra":"([A-Za-z0-9_-]{300,800})"\}\z'

$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    if ($Remover) { throw 'Para descadastrar, abra o PowerShell como administrador. Nada foi alterado.' }
    $python = Join-Path (Get-Location).Path '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) { throw 'Rode de dentro da pasta do QUANTUM. Nada foi alterado.' }
    $env:PYTHONIOENCODING = 'utf-8'
    [Console]::OutputEncoding = [Text.Encoding]::UTF8
    $saida = (& $python 'ferramentas\cadastrar_celular.py' | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "Não cadastrei: $saida. Nada foi alterado." }
    if ($saida -cnotmatch $forma) { throw 'As chaves vieram fora do formato. Nada foi alterado.' }
    [IO.File]::WriteAllText($recado, $saida)
    Write-Host 'Chaves recebidas. Agora rode o mesmo comando num PowerShell aberto como administrador.'
    return
}

try {
    if ($Remover) {
        if (Test-Path -LiteralPath $arquivo) { Remove-Item -LiteralPath $arquivo -Force }
        Write-Host 'Pronto: nenhum celular cadastrado. Feche e abra o guardião.'
        return
    }
    if (-not (Test-Path -LiteralPath $recado) -or (Get-Item -LiteralPath $recado -Force).Length -gt 4096) {
        throw 'Antes, rode este comando num PowerShell comum, na pasta do QUANTUM. Nada foi alterado.'
    }
    if ([IO.File]::ReadAllText($recado) -cnotmatch $forma) { throw 'As chaves vieram fora do formato. Nada foi alterado.' }
    $Assina = $Matches[1]
    $Cifra = $Matches[2]
    $texto = "quantum-guardiao/cadastro/1`n" + $Assina + "`n" + $Cifra
    $sha = [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($texto))
    $certo = ([BitConverter]::ToString($sha, 0, 10) -replace '-', '').ToLowerInvariant()
    $digitado = (Read-Host 'Digite o código que está na tela do CELULAR (só desta vez)').ToLowerInvariant() -replace '[^0-9a-z]', ''
    if ($digitado -cne $certo) { throw 'O código não é o das chaves que chegaram ao PC. Confira e tente de novo. Nada foi alterado.' }
    # Remontado dos dois campos conferidos: nada mais entra no arquivo.
    [IO.File]::WriteAllText($arquivo, '{"v":"qa/1","assina":"' + $Assina + '","cifra":"' + $Cifra + '"}')
    & icacls $arquivo /reset /C /Q | Out-Null
    & icacls $arquivo /setowner '*S-1-5-32-544' /C /Q | Out-Null
    if ((Get-Acl -LiteralPath $arquivo).GetOwner([Security.Principal.SecurityIdentifier]).Value -ne 'S-1-5-32-544') {
        Remove-Item -LiteralPath $arquivo -Force
        throw 'O dono do arquivo não ficou sendo Administradores. Não cadastrei.'
    }
    Remove-Item -LiteralPath $recado -Force -ErrorAction SilentlyContinue
    Write-Host 'Celular cadastrado. Feche e abra o guardião para valer.'
} catch {
    Write-Host $_.Exception.Message
} finally {
    Read-Host 'Aperte Enter para fechar' | Out-Null
}
