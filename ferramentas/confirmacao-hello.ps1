# Windows PowerShell 5.1. Somente funções. Não há chamada no carregamento.
# Sem gravação, transporte, ativação ou impressão. Nunca use credenciais em argumentos da linha de comando.
function Wait-QuantumOperacaoHello {
    param([Parameter(Mandatory)] $Operacao, [Parameter(Mandatory)] [type] $Resultado)
    Add-Type -AssemblyName System.Runtime.WindowsRuntime -ErrorAction Stop
    $metodo = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetGenericArguments().Length -eq 1 -and
        $_.GetParameters().Length -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
    }
    $tarefa = $metodo.MakeGenericMethod($Resultado).Invoke($null, @($Operacao))
    if (-not $tarefa.Wait(120000)) { throw 'Windows Hello expirou.' }
    return $tarefa.GetAwaiter().GetResult()
}

function Get-QuantumCodigoHello {
    param([Parameter(Mandatory)] [byte[]] $Conteudo)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($Conteudo)).Replace('-', '') }
    finally { $sha.Dispose() }
}

function New-QuantumCredencialHello {
    # Somente na conta do titular, após autorização específica. Nunca substitui uma credencial.
    [CmdletBinding(SupportsShouldProcess, ConfirmImpact='High')]
    param()
    if (-not $PSCmdlet.ShouldProcess('QUANTUM.Guardiao.v1', 'Criar credencial Windows Hello (digital ou PIN)')) { return }
    $gerente = [Windows.Security.Credentials.KeyCredentialManager, Windows.Security.Credentials, ContentType=WindowsRuntime]
    $opcao = [Windows.Security.Credentials.KeyCredentialCreationOption, Windows.Security.Credentials, ContentType=WindowsRuntime]::FailIfExists
    $tipo = [Windows.Security.Credentials.KeyCredentialRetrievalResult, Windows.Security.Credentials, ContentType=WindowsRuntime]
    $resultado = Wait-QuantumOperacaoHello ($gerente::RequestCreateAsync('QUANTUM.Guardiao.v1', $opcao)) $tipo
    if ($resultado.Status.ToString() -ne 'Success') { throw 'Cadastro não concluído.' }
    $formato = [Windows.Security.Cryptography.Core.CryptographicPublicKeyBlobType, Windows.Security.Cryptography.Core, ContentType=WindowsRuntime]::X509SubjectPublicKeyInfo
    $buffer = $resultado.Credential.RetrievePublicKey($formato)
    [byte[]] $der = @()
    [Windows.Security.Cryptography.CryptographicBuffer, Windows.Security.Cryptography, ContentType=WindowsRuntime]::CopyToByteArray($buffer, [ref]$der)
    return [pscustomobject]@{ Publica = $der; Impressao = Get-QuantumCodigoHello $der }
}

function Register-QuantumCredencialHello {
    # Apenas em memória. A impressão integral precisa ser conferida por via independente.
    param([Parameter(Mandatory)] [byte[]] $Publica, [Parameter(Mandatory)] [string] $ImpressaoConferida)
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $pessoa = [Security.Principal.WindowsPrincipal]::new($id)
        if (-not $pessoa.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Requer administrador.' }
    } finally { $id.Dispose() }
    $der = $Publica.Clone()
    if ((Get-QuantumCodigoHello $der) -cne $ImpressaoConferida) { throw 'Cadastro divergente.' }
    # guardiao/hello.py valida tipo e tamanho antes de construir a via.
    return [pscustomobject]@{ Publica = $der; Ativa = $false }
}

function Request-QuantumAssinaturaHello {
    param([Parameter(Mandatory)] [byte[]] $Mensagem)
    $desafio = $Mensagem.Clone()
    if ($desafio.Length -gt 49152) { return }
    $gerente = [Windows.Security.Credentials.KeyCredentialManager, Windows.Security.Credentials, ContentType=WindowsRuntime]
    if (-not (Wait-QuantumOperacaoHello ($gerente::IsSupportedAsync()) ([bool]))) { return }
    $tipo = [Windows.Security.Credentials.KeyCredentialRetrievalResult, Windows.Security.Credentials, ContentType=WindowsRuntime]
    $aberta = Wait-QuantumOperacaoHello ($gerente::OpenAsync('QUANTUM.Guardiao.v1')) $tipo
    if ($aberta.Status.ToString() -ne 'Success') { return }
    $codigo = (Get-QuantumCodigoHello $desafio).Substring(0, 8)
    if ((Read-Host 'Digite o código exibido na janela do Guardião. Enter cancela') -cne $codigo) { return }
    $buffer = [Windows.Security.Cryptography.CryptographicBuffer, Windows.Security.Cryptography, ContentType=WindowsRuntime]::CreateFromByteArray($desafio)
    $tipo = [Windows.Security.Credentials.KeyCredentialOperationResult, Windows.Security.Credentials, ContentType=WindowsRuntime]
    $assinada = Wait-QuantumOperacaoHello ($aberta.Credential.RequestSignAsync($buffer)) $tipo
    if ($assinada.Status.ToString() -ne 'Success') { return }
    [byte[]] $assinatura = @()
    [Windows.Security.Cryptography.CryptographicBuffer, Windows.Security.Cryptography, ContentType=WindowsRuntime]::CopyToByteArray($assinada.Result, [ref]$assinatura)
    return ,$assinatura
}
