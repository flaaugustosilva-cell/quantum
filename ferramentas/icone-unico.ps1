# Um ícone só para o QUANTUM no Windows. Este script cria e desfaz atalhos e confere ou mostra a janela do QUANTUM;
# quem abre os programas é ferramentas\abrir-tudo.cmd.
#   powershell -ExecutionPolicy Bypass -File ferramentas\icone-unico.ps1 -Instalar   (cria o ícone e guarda os antigos)
#   ... -Desfazer   (tira o ícone único e devolve os antigos)
#   ... -Estado     (usado pelo abrir-tudo.cmd: código 10 nada aberto, 11 sistema, 12 guardião, 13 os dois,
#                   20 a pergunta da senha do guardião já está na tela)
#   ... -Esperar    (usado pelo abrir-tudo.cmd: até 15 s para o guardião ficar pronto depois da senha)
#   ... -Mostrar    (usado pelo abrir-tudo.cmd: traz para a frente a janela do QUANTUM que já está aberta)
# Não pede administrador. Nada é apagado: os atalhos antigos vão para %LOCALAPPDATA%\QUANTUM\atalhos-antigos.
# O guardião continua na conta e na janela dele, com a senha digitada pelo Flavio. A senha nunca é guardada aqui.
param(
    [switch]$Instalar, [switch]$Desfazer, [switch]$Estado, [switch]$Mostrar, [switch]$Esperar,
    # As pastas só mudam nos testes.
    [string]$Desktop = [Environment]::GetFolderPath('Desktop'),
    [string]$Inicializar = [Environment]::GetFolderPath('Startup'),
    [string]$MenuIniciar = [Environment]::GetFolderPath('Programs'),
    [string]$Guardados = (Join-Path $env:LOCALAPPDATA 'QUANTUM\atalhos-antigos')
)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$abrir = Join-Path $PSScriptRoot 'abrir-tudo.cmd'
$appGuardado = Join-Path $Guardados 'app.lnk'     # o abrir-tudo.cmd procura este nome
$nomeEstudar = 'QUANTUM Estudar.lnk'
$canal = 'quantum-guardiao-isolado'     # o mesmo nome de guardiao/servidor.py
$shell = New-Object -ComObject WScript.Shell
$lugares = @(@{ Nome = 'desktop'; Pasta = $Desktop }, @{ Nome = 'inicializar'; Pasta = $Inicializar })

function Get-Destino([string]$atalho) {
    $a = $shell.CreateShortcut($atalho)
    "$($a.TargetPath) $($a.Arguments)"
}
function Test-AtalhoDoApp([string]$nome, [string]$destino) {
    # O App instalado pelo Edge ou pelo Chrome. Abrir por ele mantém os estudos, que ficam naquele navegador.
    ($destino -match '--app-id=') -and ($nome -match 'quantum|universidade')
}
function Test-AtalhoAntigo([string]$nome, [string]$destino) {
    if ($destino -match 'abrir-tudo\.cmd') { return $false }
    if (Test-AtalhoDoApp $nome $destino) { return $true }
    ($destino -match 'quantum') -and ($destino -match 'janela\.py|main\.py|iniciar_guardiao\.py|guardiao-isolado\.cmd|\\Quantum\.cmd|QuantumExec\\iniciar\.cmd')
}
function Get-Atalhos([string]$pasta, [switch]$Dentro) {
    if (Test-Path -LiteralPath $pasta) { Get-ChildItem -LiteralPath $pasta -Filter '*.lnk' -File -Recurse:$Dentro }
}
function Move-SemTrocar([IO.FileInfo]$arquivo, [string]$pasta) {
    if (-not (Test-Path -LiteralPath $pasta)) { New-Item -ItemType Directory -Path $pasta -Force | Out-Null }
    $novo = Join-Path $pasta $arquivo.Name
    for ($n = 2; Test-Path -LiteralPath $novo; $n++) { $novo = Join-Path $pasta ('{0} ({1}).lnk' -f $arquivo.BaseName, $n) }
    Move-Item -LiteralPath $arquivo.FullName -Destination $novo
}

function Test-SistemaAberto {
    # A trava de uma cópia só (sempre_disponivel.py): 1 byte de um arquivo vazio, aberto só para leitura.
    $f = $null
    try {
        $f = [IO.File]::Open((Join-Path $PSScriptRoot 'trava_instancia.txt'), 'Open', 'Read', 'ReadWrite')
        $f.Lock(0, 1); $f.Unlock(0, 1)
        return $false
    } catch [IO.FileNotFoundException] { return $false } catch [IO.IOException] { return $true } finally { if ($f) { $f.Dispose() } }
}
function Test-GuardiaoAberto {
    # Só lê a lista de canais: conectar gastaria a vaga do QUANTUM.
    try { @(Get-ChildItem -LiteralPath '\\.\pipe\' | ForEach-Object { $_.Name }) -contains $canal } catch { $false }
}

function Show-Janela {
    # Só a janela principal do QUANTUM: classe do Tk e título exato. Nunca a do guardião nem a de autorização.
    Add-Type -Namespace Quantum -Name Janela -MemberDefinition @'
[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindowW(string classe, string titulo);
[DllImport("user32.dll")] public static extern bool IsIconic(IntPtr janela);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr janela, int modo);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr janela);
'@
    $j = [IntPtr]::Zero
    for ($n = 0; $n -lt 20 -and $j -eq [IntPtr]::Zero; $n++) {     # pode ainda estar abrindo
        if ($n) { Start-Sleep -Milliseconds 250 }
        $j = [Quantum.Janela]::FindWindowW('TkTopLevel', 'QUANTUM')
    }
    if ($j -eq [IntPtr]::Zero) {
        [void]$shell.Popup('O QUANTUM já está aberto, mas não achei a janela dele. Veja a barra de tarefas.', 15, 'QUANTUM: aviso', 64)
        return
    }
    if ([Quantum.Janela]::IsIconic($j)) { [void][Quantum.Janela]::ShowWindow($j, 9) }
    if (-not [Quantum.Janela]::SetForegroundWindow($j)) {     # o Windows negou a frente: minimizar e restaurar a traz
        [void][Quantum.Janela]::ShowWindow($j, 6)
        [void][Quantum.Janela]::ShowWindow($j, 9)
    }
}

function Install-Icone {
    foreach ($l in $lugares) {
        foreach ($a in @(Get-Atalhos $l.Pasta)) {
            $destino = Get-Destino $a.FullName
            if (-not (Test-AtalhoAntigo $a.BaseName $destino)) { continue }
            if ($destino -match '/savecred') {
                Write-Host 'Atenção: o atalho antigo do guardião guardava a senha dele no Windows. Para apagá-la:'
                Write-Host '  cmdkey /list    (ache a linha com quantum-exec)    e depois    cmdkey /delete:<o nome que aparecer>'
            }
            Move-SemTrocar $a (Join-Path $Guardados $l.Nome)
            Write-Host "Guardado: $($a.Name) ($($l.Nome))"
        }
        # Um QUANTUM.lnk que ainda exista e não seja o nosso também é guardado, nunca sobrescrito.
        $meu = Join-Path $l.Pasta 'QUANTUM.lnk'
        if ((Test-Path -LiteralPath $meu) -and ((Get-Destino $meu) -notmatch 'abrir-tudo\.cmd')) { Move-SemTrocar (Get-Item -LiteralPath $meu) (Join-Path $Guardados $l.Nome) }
        $novo = $shell.CreateShortcut($meu)
        $novo.TargetPath = $abrir
        if ($l.Nome -eq 'inicializar') { $novo.Arguments = 'inicio' }
        $novo.WorkingDirectory = $raiz
        $novo.IconLocation = (Join-Path $PSScriptRoot 'quantum.ico') + ',0'
        $novo.WindowStyle = 7
        $novo.Description = 'QUANTUM: abre a janela do QUANTUM e, se preciso, o guardião'
        $novo.Save()
    }
    $app = @(@(Get-Atalhos (Join-Path $Guardados 'desktop')) + @(Get-Atalhos $MenuIniciar -Dentro) |
        Where-Object { $_ -and (Test-AtalhoDoApp $_.BaseName (Get-Destino $_.FullName)) })
    if ($app.Count -gt 0) { Copy-Item -LiteralPath $app[0].FullName -Destination $appGuardado -Force }
    # O App não abre mais junto: fica a um clique no menu Iniciar.
    $estudar = $shell.CreateShortcut((Join-Path $MenuIniciar $nomeEstudar))
    $estudar.TargetPath = $abrir
    $estudar.Arguments = 'estudar'
    $estudar.WorkingDirectory = $raiz
    $estudar.IconLocation = (Join-Path $PSScriptRoot 'quantum.ico') + ',0'
    $estudar.WindowStyle = 7
    $estudar.Description = 'QUANTUM: abre o App da Universidade'
    $estudar.Save()
    Write-Host 'Pronto: um ícone QUANTUM na área de trabalho, e o mesmo ao entrar no Windows.'
    Write-Host 'Para estudar no App: menu Iniciar, "QUANTUM Estudar".'
    Write-Host 'Ícones presos na barra de tarefas não mudam sozinhos: solte os antigos com o botão direito.'
}
function Uninstall-Icone {
    foreach ($l in $lugares) {
        $meu = Join-Path $l.Pasta 'QUANTUM.lnk'
        if ((Test-Path -LiteralPath $meu) -and ((Get-Destino $meu) -match 'abrir-tudo\.cmd')) { Remove-Item -LiteralPath $meu }
        foreach ($a in @(Get-Atalhos (Join-Path $Guardados $l.Nome))) { Move-SemTrocar $a $l.Pasta; Write-Host "Devolvido: $($a.Name)" }
    }
    $estudar = Join-Path $MenuIniciar $nomeEstudar
    if ((Test-Path -LiteralPath $estudar) -and ((Get-Destino $estudar) -match 'abrir-tudo\.cmd')) { Remove-Item -LiteralPath $estudar }
    if (Test-Path -LiteralPath $appGuardado) { Remove-Item -LiteralPath $appGuardado }     # é só uma cópia
    Write-Host 'Pronto: os ícones antigos voltaram.'
}
if ($Instalar) { Install-Icone } elseif ($Desfazer) { Uninstall-Icone } elseif ($Estado) {
    # Duas perguntas de senha ao mesmo tempo fariam a segunda receber teclas da primeira.
    $trava = $null     # a mesma trava de ferramentas\abrir-guardiao.ps1
    if ([Threading.Mutex]::TryOpenExisting('Local\quantum-senha-guardiao', [ref]$trava)) { exit 20 }
    exit (10 + [int](Test-SistemaAberto) + 2 * [int](Test-GuardiaoAberto))
} elseif ($Mostrar) { Show-Janela
} elseif ($Esperar) {
    for ($n = 0; $n -lt 60 -and -not (Test-GuardiaoAberto); $n++) { Start-Sleep -Milliseconds 250 }
} else { Write-Host 'Use -Instalar ou -Desfazer.' }
