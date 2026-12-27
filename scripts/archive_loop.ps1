# Supervisor for the repo-archive mirror.
#
# Registered as the "OKTIMAS Archive Mirror" Scheduled Task (every 5 minutes).
# Guarantees at most one archiver and never gets stuck on a stale lock:
#   - lock file holds the PID of the running archiver
#   - if that PID is gone, the lock is considered stale and removed
#   - otherwise it exits immediately
#
# Run it by hand with: powershell -NoProfile -File scripts\archive_loop.ps1

$ErrorActionPreference = 'Continue'

$Repo      = 'C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI'
$Lock      = 'D:\oktimas_scratch\archive.lock'
$Log       = 'D:\oktimas_scratch\archive_task.log'
$OutLog    = 'D:\oktimas_scratch\archive_out.txt'
$ErrLog    = 'D:\oktimas_scratch\archive_err.txt'
$Snapshot  = Join-Path $Repo 'docs\canon_snapshot_2026-12-10.json'

function Write-Log($msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    try { Add-Content -LiteralPath $Log -Value $line -Encoding UTF8 -ErrorAction Stop } catch { }
}

# Candidate roots: every drive letter D..Z, handed to the Python archiver as a
# comma-separated list. The archiver tries each with os.makedirs and keeps only
# the ones it can actually write, then picks by free space. Deliberately NO
# drive probing here: Test-Path/Get-PSDrive on a slow or dead volume took 17-20
# seconds each on this machine and made the task look hung.
$Roots = @()
foreach ($letter in @('D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z')) {
    $Roots += ("{0}:\AGENT_ARCHIVES" -f $letter)
}
$Out = ($Roots -join ',')

if (Test-Path -LiteralPath $Lock) {
    $raw = (Get-Content -LiteralPath $Lock -Raw -ErrorAction SilentlyContinue)
    $pidNum = 0
    if ($raw -and [int]::TryParse($raw.Trim(), [ref]$pidNum)) {
        $proc = Get-Process -Id $pidNum -ErrorAction SilentlyContinue
        if ($proc) {
            Write-Log ("archiver {0} already running" -f $pidNum)
            exit 0
        }
        Write-Log ("stale lock for PID {0} - clearing" -f $pidNum)
    } else {
        Write-Log 'unreadable lock - clearing'
    }
    Remove-Item -LiteralPath $Lock -Force -ErrorAction SilentlyContinue
}

$py = 'C:\Python315\python.exe'
if (-not (Test-Path -LiteralPath $py)) { $py = 'python' }

# Reserve the lock with our own PID before starting, so two triggers racing
# cannot both launch an archiver.
$PID | Set-Content -LiteralPath $Lock -Encoding ASCII

try {
    $argList = @(
        '-u', 'scripts\mirror_archive.py',
        '--specs', $Snapshot,
        '--dest', $Out,
        '--min-free-gb', '1.2',
        '--timeout', '150'
    )
    $child = Start-Process -FilePath $py -ArgumentList $argList -WorkingDirectory $Repo `
        -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput $OutLog `
        -RedirectStandardError  $ErrLog
    $child.Id | Set-Content -LiteralPath $Lock -Encoding ASCII
    Write-Log ("started archiver PID {0}  roots={1}" -f $child.Id, $Out)
    $child.WaitForExit()
    Write-Log ("archiver exited code {0}" -f $child.ExitCode)
} catch {
    Write-Log ("supervisor error: {0}" -f $_.Exception.Message)
} finally {
    Remove-Item -LiteralPath $Lock -Force -ErrorAction SilentlyContinue
}
