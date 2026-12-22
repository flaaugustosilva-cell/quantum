# Mede o protótipo aberto: memória (a mesma conta do Gerenciador de Tarefas) e portas. Só lê; grava resultado.txt aqui.
$ErrorActionPreference = 'Stop'
$todos = Get-CimInstance Win32_Process
$ids = @($todos | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match 'janela_teste\.py' } | ForEach-Object { $_.ProcessId })
if ($ids.Count -eq 0) { Write-Host 'Abra primeiro a janela com ABRIR.cmd.'; exit 1 }
do {
    $antes = $ids.Count
    $ids = @($ids + @($todos | Where-Object { $ids -contains $_.ParentProcessId } | ForEach-Object { $_.ProcessId }) | Select-Object -Unique)
} while ($ids.Count -gt $antes)
$perf = @(Get-CimInstance Win32_PerfRawData_PerfProc_Process | Where-Object { $ids -contains $_.IDProcess })
$mb = [math]::Round((($perf | Measure-Object WorkingSetPrivate -Sum).Sum) / 1MB)
$tcp = @(Get-NetTCPConnection -State Listen | Where-Object { $ids -contains $_.OwningProcess } | ForEach-Object { "$($_.LocalAddress):$($_.LocalPort)" })
$udp = @(Get-NetUDPEndpoint | Where-Object { $ids -contains $_.OwningProcess } | ForEach-Object { "$($_.LocalAddress):$($_.LocalPort)" })
$linhas = @("Memoria: $mb MB em $($ids.Count) processos", "Portas TCP abertas: $($tcp.Count) $($tcp -join ' ')", "Portas UDP: $($udp.Count) $($udp -join ' ')")
$linhas | Set-Content -Encoding UTF8 (Join-Path $PSScriptRoot 'resultado.txt')
$linhas
