param(
    [switch]$RunBackup,
    [int]$MaxBackupAgeHours = 30,
    [double]$CMinGB = 1.5,
    [double]$DMinGB = 5,
    [string]$BackupRoot = "D:\Backups",
    [string]$BackupScript = "D:\tools\backup_oktimas.ps1"
)

$ErrorActionPreference = "Continue"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$guardDir = Join-Path $BackupRoot "guard"
New-Item -ItemType Directory -Force -Path $guardDir | Out-Null
$log = Join-Path $guardDir "guard_$stamp.log"

function Say($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $m" | Tee-Object -FilePath $log -Append }
$alerts = New-Object System.Collections.Generic.List[string]

Say "Self-Guard start (RunBackup=$RunBackup)"

# Backup (skip if a fresh lock exists or last backup is recent)
$lastJson = Join-Path $BackupRoot "last_backup.json"
function Get-BackupAgeHours {
    if (-not (Test-Path $lastJson)) { return [double]::MaxValue }
    try {
        $j = Get-Content $lastJson -Raw | ConvertFrom-Json
        return ((Get-Date) - [datetime]$j.finished).TotalHours
    } catch { return [double]::MaxValue }
}

$ageBefore = Get-BackupAgeHours
Say ("backup age before: {0:N1}h" -f $ageBefore)

if ($RunBackup) {
    $lock = Join-Path $guardDir "backup.lock"
    $locked = (Test-Path $lock) -and (((Get-Date) - (Get-Item $lock).LastWriteTime).TotalHours -lt 3)
    if ($locked) {
        Say "backup skipped: lock is fresh"
    } elseif ($ageBefore -lt 20) {
        Say "backup skipped: last backup is recent"
    } else {
        New-Item -ItemType File -Force -Path $lock | Out-Null
        try {
            Say "backup started"
            & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $BackupScript 2>&1 |
                Out-File (Join-Path $guardDir "backup_$stamp.out.txt") -Encoding utf8
            Say ("backup exit code: " + $LASTEXITCODE)
        } finally {
            Remove-Item $lock -Force -ErrorAction SilentlyContinue
        }
    }
}

$ageAfter = Get-BackupAgeHours
if ($ageAfter -gt $MaxBackupAgeHours) {
    $alerts.Add(("backup stale: {0:N1}h old (max {1}h)" -f $ageAfter, $MaxBackupAgeHours))
}

# Disks
foreach ($d in @("C", "D")) {
    try {
        $free = (Get-PSDrive $d -ErrorAction Stop).Free / 1GB
        $min = if ($d -eq "C") { $CMinGB } else { $DMinGB }
        Say ("disk {0}: {1:N2} GB free" -f $d, $free)
        if ($free -lt $min) { $alerts.Add(("disk {0} low: {1:N2} GB (min {2})" -f $d, $free, $min)) }
    } catch {
        $alerts.Add("disk $d check failed")
    }
}

# Dashboard
$dashboardOk = $false
try {
    $resp = Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 -Uri "http://127.0.0.1:8766/health" -ErrorAction Stop
    $dashboardOk = ($resp.StatusCode -eq 200)
    Say ("dashboard: HTTP " + $resp.StatusCode)
} catch {
    Say ("dashboard: FAIL - " + $_.Exception.Message)
}
if (-not $dashboardOk) { $alerts.Add("dashboard 8766 not healthy") }

# OneDrive must stay disabled while its account is abandoned
if (Get-Process OneDrive -ErrorAction SilentlyContinue) {
    Say "OneDrive process is running (expected disabled)"
    $alerts.Add("OneDrive restarted (account abandoned)")
}

$status = @{
    ts           = (Get-Date -Format "o")
    ok           = ($alerts.Count -eq 0)
    alerts       = @($alerts)
    backup_age_h = [math]::Round($ageAfter, 1)
    dashboard_ok = $dashboardOk
    disks        = @{}
}
foreach ($d in @("C", "D")) {
    try { $status.disks[$d] = [math]::Round((Get-PSDrive $d).Free / 1GB, 2) } catch { }
}
$status | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $guardDir "status.json") -Encoding UTF8
$status | ConvertTo-Json -Compress -Depth 4 | Add-Content (Join-Path $guardDir "history.jsonl") -Encoding UTF8

if ($alerts.Count -gt 0) {
    Say ("ALERTS: " + ($alerts -join " | "))
    try {
        Add-Type -AssemblyName System.Windows.Forms
        Add-Type -AssemblyName System.Drawing
        $ni = New-Object System.Windows.Forms.NotifyIcon
        $ni.Icon = [System.Drawing.SystemIcons]::Warning
        $ni.Visible = $true
        $ni.ShowBalloonTip(10000, "OKTIMAS Self-Guard", ($alerts -join "`n"), [System.Windows.Forms.ToolTipIcon]::Warning)
        Start-Sleep -Seconds 6
        $ni.Dispose()
    } catch { Say "notification failed: $($_.Exception.Message)" }
    Say "Self-Guard finished with alerts"
    exit 1
}

Say "Self-Guard OK"
exit 0
