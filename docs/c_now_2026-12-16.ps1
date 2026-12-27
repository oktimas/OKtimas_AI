"START " + (Get-Date -Format s)
"--- C:\ top level ---"
Get-ChildItem C:\ -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  "{0,8:N1} MB  {1}" -f ($s / 1MB), $_.FullName
}
"--- C:\Users\Ibm direct ---"
Get-ChildItem C:\Users\Ibm -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  if ($s -gt 200MB) { "{0,8:N1} MB  {1}" -f ($s / 1MB), $_.FullName }
}
"--- AppData\Local direct ---"
Get-ChildItem C:\Users\Ibm\AppData\Local -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  if ($s -gt 300MB) { "{0,8:N1} MB  {1}" -f ($s / 1MB), $_.FullName }
}
"--- AppData\Roaming direct ---"
Get-ChildItem C:\Users\Ibm\AppData\Roaming -Force -Directory -ErrorAction SilentlyContinue | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  if ($s -gt 300MB) { "{0,8:N1} MB  {1}" -f ($s / 1MB), $_.FullName }
}
"END " + (Get-Date -Format s)
