# Start the 1 TB (T:) source-archive fetch supervisor + per-module test runner
# as DETACHED processes (they survive the terminal/session closing).
#
# Usage (from the repo root):
#   pwsh -File scripts/start_source_fetch_detached.ps1 -Drive T
#   pwsh -File scripts/start_source_fetch_detached.ps1 -Drive T -NoTests
param(
    [string]$Drive = "T",
    [int]$Workers = 2,
    [int]$CapMb = 100,
    [double]$FloorGb = 0.5,
    [switch]$NoTests
)

$root = Split-Path -Parent $PSScriptRoot
$py = "C:\Python315\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
if (-not (Test-Path "${Drive}:\")) {
    Write-Output "drive ${Drive}: not mounted - aborting"
    exit 1
}
$dest = "${Drive}:\OKTIMAS_REPOS"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

# 1) supervisor: keeps the four archive waves alive across cloud-drive flaps
$p = Start-Process -FilePath $py `
    -ArgumentList @("-u", "scripts/supervise_fetch.py", "--drive", $Drive,
                    "--workers", "$Workers", "--cap-mb", "$CapMb",
                    "--floor-gb", "$FloorGb") `
    -WorkingDirectory $root -WindowStyle Hidden `
    -RedirectStandardOutput "$root\repo_sync\supervisor_fetch.out" `
    -RedirectStandardError "$root\repo_sync\supervisor_fetch.err" -PassThru
Write-Output "started supervisor pid=$($p.Id)"

# 2) per-module resumable test runner
if (-not $NoTests) {
    $p2 = Start-Process -FilePath $py `
        -ArgumentList @("-u", "scripts/run_tests_modules.py", "--workers", "2") `
        -WorkingDirectory $root -WindowStyle Hidden `
        -RedirectStandardOutput "$root\repo_sync\test_modules.out" `
        -RedirectStandardError "$root\repo_sync\test_modules.err" -PassThru
    Write-Output "started per-module test runner pid=$($p2.Id)"
}
Write-Output "dest: $dest"
Write-Output "check: python scripts/source_fetch_status.py"
