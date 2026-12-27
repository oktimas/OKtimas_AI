$root = 'C:\Users\Ibm\OneDrive\Desktop\OKTIMAS_AI'
"START " + (Get-Date -Format s)
Get-ChildItem $root -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  if ($s -gt 20MB) { "{0,8:N1} MB  {1}" -f ($s / 1MB), $_.Name }
}
$files = Get-ChildItem $root -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum
"{0,8:N1} MB  (root files)" -f ($files.Sum / 1MB)
foreach ($p in @('C:\OKTIMAS_REPOS', 'C:\OKTIMAS')) {
  if (Test-Path $p) {
    $s = (Get-ChildItem $p -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
    "{0,8:N1} MB  {1}" -f ($s / 1MB), $p
    Get-ChildItem $p -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
      $s2 = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
      "{0,8:N1} MB    {1}" -f ($s2 / 1MB), $_.FullName
    }
  }
}
"END " + (Get-Date -Format s)
