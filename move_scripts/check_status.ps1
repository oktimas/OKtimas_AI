$lock = Get-Content D:\_move_logs\auto_move.lock -ErrorAction SilentlyContinue
$proc = if ($lock) { Get-Process -Id $lock -ErrorAction SilentlyContinue } else { $null }
Write-Host "worker pid: $lock  alive: $($proc -ne $null)"
$cnt = (Get-ChildItem D:\OKTIMAS_REPOS_1000 -Directory -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Host "1000 repos left: $cnt"
$sz = (Get-Item 'D:\_move_logs\okt_tar\pipe_batch_20261227_1941_009.tar' -ErrorAction SilentlyContinue).Length
Write-Host "1941 tar bytes: $sz"
$dr = python -c "import json; d=json.load(open('D:/_move_logs/tar_state_OKTIMAS_REPOS_1000.json')); print(len(d['done_repos']), len(d['pending']))" 2>$null
Write-Host "done_repos pending: $dr"
