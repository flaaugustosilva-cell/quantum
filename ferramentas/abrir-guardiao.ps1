# Abre o guardião sem terminal nenhum: mostra a caixa de senha do Windows e inicia o programa na conta quantum-exec.
# Roda de C:\QuantumExec, que a sua conta lê e não altera (o preparar-conta-guardiao.ps1 copia para lá).
# A senha vai da caixa para o Windows. Não é guardada, mostrada nem passada ao QUANTUM.
$ErrorActionPreference = 'Stop'
$pasta = 'C:\QuantumExec'
$aviso = New-Object -ComObject WScript.Shell
function Show-Aviso([string]$texto) { $aviso.Popup($texto, 0, 'QUANTUM', 0x1040) | Out-Null }     # por cima das outras janelas

# Uma caixa por vez: com duas, a segunda receberia teclas da primeira. O icone-unico.ps1 -Estado olha esta mesma trava.
$nova = $false
$trava = New-Object Threading.Mutex($true, 'Local\quantum-senha-guardiao', [ref]$nova)
if (-not $nova) { exit 1 }


# O Windows PowerShell prende a caixa da senha à janela principal deste programa. Como ele nasce sem nenhuma, a procura sobe
# até a do Explorer, que fica encoberta, e a caixa nascia encoberta junto: visível só no Alt+Tab. Uma janela nossa, visível,
# passa a ser a dona da caixa. Ela não pede nem recebe nada. Se falhar, a caixa abre como antes.
function New-JanelaDona {
    try {
        Add-Type -AssemblyName System.Windows.Forms, System.Drawing
        $janela = New-Object Windows.Forms.Form
        $janela.Text = 'QUANTUM - senha do guardião'
        $janela.StartPosition = 'CenterScreen'
        $janela.ClientSize = New-Object Drawing.Size(420, 80)
        $janela.FormBorderStyle = 'FixedSingle'
        $janela.ControlBox = $false
        $janela.TopMost = $true
        $texto = New-Object Windows.Forms.Label
        $texto.Text = 'Digite a senha na caixa do Windows.'
        $texto.Dock = 'Fill'
        $texto.TextAlign = 'MiddleCenter'
        $janela.Controls.Add($texto)
        $janela.Show()
        $janela.Activate()
        [Windows.Forms.Application]::DoEvents()
        return $janela
    } catch { return $null }
}

$pedido = 'Senha do guardião do QUANTUM. Antes de digitar, confira se o cursor está nesta caixa. Ela não fica guardada.'
for ($vez = 1; $vez -le 3; $vez++) {
    $c = $null
    $janela = New-JanelaDona
    try { $c = Get-Credential -UserName 'quantum-exec' -Message $pedido } catch { $c = $null }
    if ($janela) { try { $janela.Close() } catch { } }
    if ($null -eq $c) {
        Show-Aviso 'O guardião não foi aberto. Sem ele, nada pode ser autorizado. Para tentar de novo, clique no ícone do QUANTUM.'
        exit 1
    }
    $inicio = New-Object Diagnostics.ProcessStartInfo
    $inicio.FileName = "$pasta\python\pythonw.exe"
    $inicio.Arguments = '-E -s iniciar_guardiao.py'
    $inicio.WorkingDirectory = "$pasta\programa"
    $inicio.UseShellExecute = $false
    $inicio.LoadUserProfile = $true
    $inicio.UserName = 'quantum-exec'          # sempre esta conta, mesmo que o nome tenha sido mudado na caixa
    $inicio.Domain = $env:COMPUTERNAME
    $inicio.Password = $c.Password
    try { $guardiao = [Diagnostics.Process]::Start($inicio) } catch {
        $erro = $_.Exception
        while ($erro.InnerException) { $erro = $erro.InnerException }
        if (($erro -is [ComponentModel.Win32Exception]) -and ($erro.NativeErrorCode -eq 1326)) {
            $pedido = 'A senha não confere. Digite de novo.'
            continue
        }
        Show-Aviso "O guardião não abriu. Mostre esta mensagem ao Claude.`n`n$($erro.Message)"
        exit 1
    }
    # Espera o canal do guardião aparecer. Se ele fechar antes, a janela dele pode nem ter surgido: sem este aviso, a falha
    # ficaria escondida. Código 2: o erro já foi mostrado na janela dele.
    for ($n = 0; $n -lt 40; $n++) {
        if ($guardiao.WaitForExit(250)) {
            if ($guardiao.ExitCode -eq 2) { exit 1 }
            Show-Aviso 'O guardião abriu e fechou com erro. Nada foi autorizado. Mostre esta mensagem ao Claude. Emergência: ferramentas\guardiao-isolado.cmd digitar'
            exit 1
        }
        try { if (@(Get-ChildItem -LiteralPath '\\.\pipe\' | ForEach-Object { $_.Name }) -contains 'quantum-guardiao-isolado') { break } } catch { }
    }
    exit 0
}
Show-Aviso 'A senha não conferiu três vezes. Para tentar de novo, clique no ícone do QUANTUM.'
exit 1
