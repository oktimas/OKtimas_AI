$cutoff = (Get-Date).AddDays(-7)
$root = 'C:\Users\Ibm\AppData\Local\Temp'
$before = (Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
$deleted = 0; $freed = 0
Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -lt $cutoff } | ForEach-Object {
  try { $sz=$_.Length; Remove-Item $_.FullName -Force -ErrorAction Stop; $deleted++; $freed += $sz } catch {}
}
$after = (Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
Write-Host "Before: $([math]::Round($before/1GB,2)) GB"
Write-Host "Deleted files: $deleted"
Write-Host "Freed: $([math]::Round($freed/1MB,0)) MB"
Write-Host "After: $([math]::Round($after/1GB,2)) GB"
