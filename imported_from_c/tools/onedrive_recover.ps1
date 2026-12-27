param(
    [string]$List = "D:\Backups\onedrive_missing_list.txt",
    [string]$Archive = "C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI",
    [string]$LogDir = "D:\Backups\logs"
)

$ErrorActionPreference = "Continue"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$log = Join-Path $LogDir "onedrive_recover_$stamp.log"
function Say($m) { "$(Get-Date -Format 'HH:mm:ss')  $m" | Tee-Object -FilePath $log -Append }

$skip = @('repos\', 'browser_profile\', '__pycache__\', 'github_research\')
$targets = Get-Content $List | Where-Object {
    $x = $_
    -not ($skip | Where-Object { $x.StartsWith($_) })
}

Say ("targets: " + $targets.Count)
$ok = 0; $fail = 0
foreach ($rel in $targets) {
    $f = Join-Path $Archive $rel
    if (-not (Test-Path $f)) { Say "missing: $rel"; $fail++; continue }
    & attrib +P "$f" 2>$null
    $hydrated = $false
    for ($i = 0; $i -lt 6; $i++) {
        try {
            $fs = [IO.File]::Open($f, 'Open', 'Read', 'ReadWrite')
            $buf = New-Object byte[] 16
            $n = $fs.Read($buf, 0, 16)
            $fs.Close()
            $hydrated = $true
            break
        } catch {
            Start-Sleep -Seconds 5
        }
    }
    if ($hydrated) { $ok++ } else { $fail++; Say "hydrate FAILED: $rel" }
}

Say "hydrated=$ok failed=$fail"
if ($fail -eq 0) { Say "ALL GOOD" } else { Say "OneDrive account still not signed in or provider error" }
exit $fail
