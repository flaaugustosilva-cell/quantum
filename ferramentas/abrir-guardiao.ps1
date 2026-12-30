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


# Este script nasce sem janela (atalho minimizado), e o Windows não deixa um programa assim passar à frente: a caixa da senha
# ficava atrás das outras, visível só no Alt+Tab. Um ajudante a põe por cima. Ele só acha a caixa que ACABOU de abrir e muda
# o lugar dela na pilha: não lê, não digita e não clica. Se falhar, a caixa abre como antes.
# Duas formas de caixa: a nova do Windows ('Credential Dialog Xaml Host') e a clássica ('#32770', só a deste programa).
function Start-CaixaNaFrente {
    try {
        if (-not ('Quantum.Frente' -as [type])) {
            Add-Type -Namespace Quantum -Name Frente -MemberDefinition @'
[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindowExW(IntPtr pai, IntPtr depois, string classe, string titulo);
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr janela, out uint programa);
[DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr janela);
[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr janela, IntPtr depois, int x, int y, int cx, int cy, uint como);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr janela);
'@
        }
        $pronto = New-Object Threading.ManualResetEventSlim
        $ajudante = [powershell]::Create()
        [void]$ajudante.AddScript({
            param([int]$eu, $pronto)
            function Find-Caixa {
                foreach ($classe in 'Credential Dialog Xaml Host', '#32770') {
                    $j = [IntPtr]::Zero
                    while (($j = [Quantum.Frente]::FindWindowExW([IntPtr]::Zero, $j, $classe, [NullString]::Value)) -ne [IntPtr]::Zero) {
                        $dono = [uint32]0
                        [void][Quantum.Frente]::GetWindowThreadProcessId($j, [ref]$dono)
                        if ([Quantum.Frente]::IsWindowVisible($j) -and ($classe -ne '#32770' -or $dono -eq $eu)) { $j }
                    }
                }
            }
            $antes = @(Find-Caixa)        # caixas que já estavam abertas não são a nossa
            $pronto.Set()
            for ($n = 0; $n -lt 100; $n++) {
                $caixa = @(Find-Caixa | Where-Object { $antes -notcontains $_ }) | Select-Object -First 1
                if ($caixa) {
                    # por cima de tudo, sem mover, sem mostrar o que está escondido e sem esperar a outra janela
                    [void][Quantum.Frente]::SetWindowPos($caixa, [IntPtr](-1), 0, 0, 0, 0, 0x4003)
                    [void][Quantum.Frente]::SetForegroundWindow($caixa)
                    break
                }
                Start-Sleep -Milliseconds 100
            }
        }).AddArgument($PID).AddArgument($pronto)
        [void]$ajudante.BeginInvoke()
        [void]$pronto.Wait(3000)            # só abre a caixa depois de o ajudante anotar as que já existiam
        return $ajudante
    } catch { return $null }
}

$pedido = 'Senha do guardião do QUANTUM. Antes de digitar, confira se o cursor está nesta caixa. Ela não fica guardada.'
for ($vez = 1; $vez -le 3; $vez++) {
    $c = $null
    $ajudante = Start-CaixaNaFrente
    try { $c = Get-Credential -UserName 'quantum-exec' -Message $pedido } catch { $c = $null }
    if ($ajudante) { try { $ajudante.Dispose() } catch { } }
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
