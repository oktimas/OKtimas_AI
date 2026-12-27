$root='C:\Users\Ibm\AppData\Local\Temp'
Write-Host "File count:" (Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Host "Oldest 5:"
Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -First 5 Name,LastWriteTime,@{N='MB';E={[math]::Round($_.Length/1MB,1)}} | Format-Table -AutoSize
Write-Host "Top 10 by size:"
Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Sort-Object Length -Descending | Select-Object -First 10 Name,LastWriteTime,@{N='MB';E={[math]::Round($_.Length/1MB,1)}} | Format-Table -AutoSize
Write-Host "Top-level subfolders:"
Get-ChildItem $root -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s=(Get-ChildItem $_.FullName -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
  [PSCustomObject]@{Name=$_.Name; MB=[math]::Round($s/1MB,0)}
} | Sort-Object MB -Descending | Select-Object -First 15 | Format-Table -AutoSize
