$paths = @('C:\Users\Ibm\Downloads','C:\Users\Ibm\AppData\Local','C:\Users\Ibm\AppData\Roaming','C:\Users\Ibm\Desktop')
foreach ($p in $paths) {
  $s = (Get-ChildItem $p -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
  Write-Host ($p + '  ' + [math]::Round($s/1GB,2) + ' GB')
}
