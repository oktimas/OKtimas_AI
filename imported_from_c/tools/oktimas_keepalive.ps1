# OKTIMAS KeepAlive — 24/7 supervisor (every 10 min + at logon)
# Restarts always_on.pyw / dashboard if dead or unhealthy. Reversible:
#   Unregister-ScheduledTask -TaskName "OKTIMAS KeepAlive" -Confirm:$false
$ErrorActionPreference = 'SilentlyContinue'
$root = 'D:\OKTIMAS_LIVE'
$pyw  = 'C:\Program Files\Python310\pythonw.exe'
$log  = 'D:\Backups\guard\keepalive.log'
New-Item -ItemType Directory -Force -Path (Split-Path $log) | Out-Null

function Say($m) { "$(Get-Date -Format s) $m" | Tee-Object -FilePath $log -Append }

function ProcOf($pattern) {
    Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
        Where-Object { $_.CommandLine -like "*$pattern*" } | Select-Object -First 1
}

function Start-Pyw($script) {
    Start-Process -FilePath $pyw -ArgumentList "`"$root\$script`"" `
        -WorkingDirectory $root -WindowStyle Hidden
}

# 1) always_on (supervisor itself)
if (-not (ProcOf 'always_on.pyw')) {
    Say 'always_on DEAD -> restart'
    Start-Pyw 'always_on.pyw'
    Start-Sleep -Seconds 6
}

# 2) dashboard process
if (-not (ProcOf 'dashboard_run.pyw')) {
    Say 'dashboard process DEAD -> restart'
    Start-Pyw 'dashboard_run.pyw'
    Start-Sleep -Seconds 8
}

# 3) health endpoint
$ok = $false
try {
    $r = Invoke-WebRequest 'http://127.0.0.1:8766/health' -UseBasicParsing -TimeoutSec 6
    $ok = ($r.StatusCode -eq 200)
} catch { $ok = $false }

if (-not $ok) {
    Say 'health FAIL -> restart dashboard'
    Start-Pyw 'dashboard_run.pyw'
    Start-Sleep -Seconds 10
    try {
        $r = Invoke-WebRequest 'http://127.0.0.1:8766/health' -UseBasicParsing -TimeoutSec 6
        Say ("health after restart: " + $r.StatusCode)
    } catch { Say 'health STILL FAIL' }
}

exit 0
