$paths = @(
  'C:\Users\Ibm\AppData\Local',
  'C:\Users\Ibm\AppData\Roaming',
  'C:\Users\Ibm',
  'C:\Windows',
  'C:\Program Files',
  'C:\Program Files (x86)',
  'C:\OKTIMAS_REPOS',
  'C:\OKTIMAS'
)
"START " + (Get-Date -Format s)
foreach ($p in $paths) {
  if (Test-Path $p) {
    $s = (Get-ChildItem $p -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
    "{0} = {1} GB" -f $p, [math]::Round($s / 1GB, 2)
  }
}
"--- subfolders 0.3 GB+ ---"
foreach ($p in $paths[0..1] + @('C:\Users\Ibm')) {
  if (-not (Test-Path $p)) { continue }
  Get-ChildItem $p -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
    $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
    if ($s -gt 300MB) { "{0} = {1} GB" -f $_.FullName, [math]::Round($s / 1GB, 2) }
  }
}
"--- shadow storage ---"
vssadmin list shadowstorage 2>&1
"--- recycle ---"
$rb = (Get-ChildItem 'C:\$Recycle.Bin' -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
"recycle = {0} GB" -f [math]::Round($rb / 1GB, 2)
"END " + (Get-Date -Format s)
