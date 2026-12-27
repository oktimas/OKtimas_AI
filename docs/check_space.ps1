Get-CimInstance Win32_LogicalDisk | Where-Object { $_.DriveType -eq 3 } | ForEach-Object {
  $free = [math]::Round($_.FreeSpace / 1GB, 2)
  $size = [math]::Round($_.Size / 1GB, 2)
  "{0} size={1}GB free={2}GB" -f $_.DeviceID, $size, $free
}
"--- top folders on C ---"
Get-ChildItem C:\ -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  [pscustomobject]@{ Path = $_.FullName; GB = [math]::Round($s / 1GB, 2) }
} | Sort-Object GB -Descending | Select-Object -First 12 | Format-Table -AutoSize
