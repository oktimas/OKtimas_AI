@echo off
C:\Windows\System32\robocopy.exe "C:\OKTIMAS_REPOS_650M" "D:\OKTIMAS_REPOS_650M_FROMC" /E /MOVE /R:1 /W:1 /NP /NDL
echo EXITCODE=%ERRORLEVEL%
