param(
    [string]$Remote = "mega:OKTIMAS_BACKUP",
    [string]$Live = "D:\OKTIMAS_LIVE",
    [string]$Rclone = "D:\tools\rclone-v1.76.0-windows-amd64\rclone.exe",
    [string]$BackupRoot = "D:\Backups"
)

$ErrorActionPreference = "Continue"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$logDir = Join-Path $BackupRoot "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir "backup_$stamp.log"

function Say($msg) {
    $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $msg"
    $line | Tee-Object -FilePath $log -Append
}

Say "Backup started. Live=$Live Remote=$Remote"

if (-not (Test-Path $Live)) { Say "ERROR: live path missing"; exit 2 }
if (-not (Test-Path $Rclone)) { Say "ERROR: rclone missing at $Rclone"; exit 3 }

$remotes = & $Rclone listremotes 2>$null
$hasMega = ($remotes -match "^mega:")
if (-not $hasMega) {
    Say "WARN: no 'mega' remote configured - local backup only."
    Say "      One-time setup: `"$Rclone`" config  (new remote -> mega -> email/password/2FA)"
}

# 1) Git bundle (full history, small, survives accidental repo corruption)
if (Test-Path (Join-Path $Live ".git")) {
    $gitDir = Join-Path $BackupRoot "git"
    New-Item -ItemType Directory -Force -Path $gitDir | Out-Null
    $bundle = Join-Path $gitDir "oktimas_$stamp.bundle"
    Push-Location $Live
    & git bundle create $bundle --all 2>&1 | Tee-Object -FilePath $log -Append | Out-Null
    Pop-Location
    if (Test-Path $bundle) {
        Say ("git bundle: {0:N1} MB" -f ((Get-Item $bundle).Length / 1MB))
        if ($hasMega) { & $Rclone copy $bundle "$Remote/git" --log-file $log --log-level INFO }
    } else {
        Say "WARN: git bundle failed"
    }
}

# 2) Secrets + runtime state (private Mega account only; never committed to git)
$stateDir = Join-Path $BackupRoot "state"
New-Item -ItemType Directory -Force -Path $stateDir | Out-Null
foreach ($f in @(".env", "memory_store.db", "test_memory.db")) {
    $p = Join-Path $Live $f
    if (Test-Path $p) { Copy-Item $p (Join-Path $stateDir $f) -Force; Say "state copied: $f" }
}
foreach ($d in @("data", "memory-bank", "secrets")) {
    $p = Join-Path $Live $d
    if (Test-Path $p) {
        if ($hasMega) { & $Rclone copy $p "$Remote/state/$d" --exclude "__pycache__/**" --log-file $log --log-level INFO; Say "state synced: $d" }
        else { Copy-Item $p (Join-Path $stateDir $d) -Recurse -Force; Say "state copied locally: $d" }
    }
}

# 3) Source tree (no caches, no browser profile, no model blobs)
$code = 0
if ($hasMega) {
    & $Rclone copy $Live "$Remote/live" `
        --exclude "__pycache__/**" `
        --exclude ".pytest_cache/**" `
        --exclude "browser_profile/**" `
        --exclude "models/**" `
        --exclude ".git/**" `
        --exclude "_archive/**" `
        --exclude "repos/**" `
        --log-file $log --log-level INFO --stats 30s
    $code = $LASTEXITCODE
    Say "rclone copy exit=$code"
} else {
    Say "source tree: skipped (no mega remote)"
}

# 4) Retention: keep newest 14 local git bundles
Get-ChildItem (Join-Path $BackupRoot "git") -Filter "oktimas_*.bundle" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending |
    Select-Object -Skip 14 |
    ForEach-Object { Remove-Item $_.FullName -Force; Say "pruned $($_.Name)" }

Say "Backup finished."
@{
    stamp    = $stamp
    finished = (Get-Date -Format "o")
    exit     = $code
    live     = $Live
    remote   = $Remote
    mega     = $hasMega
} | ConvertTo-Json | Set-Content (Join-Path $BackupRoot "last_backup.json") -Encoding UTF8
exit $code
