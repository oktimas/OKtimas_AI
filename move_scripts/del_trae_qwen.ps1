$paths = @('C:\Users\Ibm\AppData\Local\Programs\Trae','C:\Users\Ibm\AppData\Local\Programs\Qwen')
foreach ($p in $paths) {
  if (Test-Path $p) { Remove-Item $p -Recurse -Force -ErrorAction SilentlyContinue; Write-Host ('Removed: ' + $p) } else { Write-Host ('Not found: ' + $p) }
}
