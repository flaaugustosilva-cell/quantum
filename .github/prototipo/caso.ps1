param([string]$Nome, [string]$Extra, [string]$Novo)
cd 'C:\proto teste'
$dados = "$env:LOCALAPPDATA\QUANTUM\prototipo-janela"
if ($Novo -and (Test-Path $dados)) { Remove-Item $dados -Recurse -Force -ErrorAction SilentlyContinue }
$env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = "--log-net-log=C:\netlog-$Nome.json $Extra"
$p = Start-Process .venv\Scripts\python.exe -ArgumentList 'janela_teste.py --teste' -PassThru -NoNewWindow
$vistos = @{}; $r = [Diagnostics.Stopwatch]::StartNew()
while (-not $p.HasExited -and $r.Elapsed.TotalSeconds -lt 75) {
  $wv = @{}; Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | ForEach-Object { $wv[[int]$_.ProcessId] = $_.CommandLine }
  foreach ($u in Get-NetUDPEndpoint) { if ($wv.ContainsKey([int]$u.OwningProcess)) {
    $k = "$($u.LocalAddress):$($u.LocalPort)"; if (-not $vistos[$k]) {
      $sub = if ($wv[[int]$u.OwningProcess] -match '--utility-sub-type=(\S+)') { $Matches[1] } else { 'principal' }
      $vistos[$k] = "em $([int]$r.Elapsed.TotalSeconds)s por $sub" } } }
}
"=== $Nome [$Extra] novo=$Novo"
"UDP vistas: $($vistos.Count)"; $vistos.GetEnumerator() | ForEach-Object { "  $($_.Key) $($_.Value)" }
Start-Sleep 2; Get-Process msedgewebview2 -ErrorAction SilentlyContinue | Stop-Process -Force
(Get-Content -Raw -Encoding UTF8 teste.json | ConvertFrom-Json).pagina | Select-Object eco, vezes | Format-List | Out-String
.venv\Scripts\python.exe netlog.py "C:\netlog-$Nome.json"
