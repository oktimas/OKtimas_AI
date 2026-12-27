<#
.SYNOPSIS
    OKTIMAS one-click installer (safe mode).

.DESCRIPTION
    Creates a local virtual environment, installs dependencies, and optionally
    creates a desktop shortcut. Dry-run mode is available. No destructive
    actions are performed.

.PARAMETER NoShortcut
    Skip desktop shortcut creation.

.PARAMETER DryRun
    Show what would be done without making changes.

.PARAMETER PyExe
    Python executable to use (default: python).
#>
param(
    [switch]$NoShortcut,
    [switch]$DryRun,
    [string]$PyExe = "python"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VenvDir = Join-Path $ProjectRoot ".venv"
$ReqFile = Join-Path $ProjectRoot "requirements.txt"

function Write-Step($msg) { Write-Host "[OKTIMAS-INSTALL] $msg" -ForegroundColor Cyan }
function Write-Warn($msg) { Write-Host "[OKTIMAS-INSTALL][WARN] $msg" -ForegroundColor Yellow }
function Write-Ok($msg)   { Write-Host "[OKTIMAS-INSTALL][OK] $msg" -ForegroundColor Green }

Write-Step "Project root: $ProjectRoot"
if ($DryRun) { Write-Warn "DRY RUN - no changes will be made" }

# 1) Python check
try {
    $pyVersion = & $PyExe --version 2>&1
    Write-Ok "Python found: $pyVersion"
} catch {
    Write-Error "Python executable '$PyExe' not found. Install Python 3.10+ first."
    exit 1
}

# 2) Virtual environment
if (Test-Path $VenvDir) {
    Write-Ok "Virtual env already exists: $VenvDir"
} else {
    if ($DryRun) {
        Write-Step "Would create venv at $VenvDir"
    } else {
        Write-Step "Creating virtual environment..."
        & $PyExe -m venv $VenvDir
        Write-Ok "Virtual environment created"
    }
}

$VenvPy = Join-Path $VenvDir "Scripts\python.exe"

# 3) Dependencies
if (Test-Path $ReqFile) {
    if ($DryRun) {
        Write-Step "Would install dependencies from $ReqFile"
    } else {
        Write-Step "Installing dependencies (this may take a while)..."
        & $VenvPy -m pip install --upgrade pip
        & $VenvPy -m pip install -r $ReqFile
        Write-Ok "Dependencies installed"
    }
} else {
    Write-Warn "requirements.txt not found - skipping dependency install"
}

# 4) Desktop shortcut
if (-not $NoShortcut) {
    $Desktop = [Environment]::GetFolderPath("Desktop")
    $ShortcutPath = Join-Path $Desktop "OKTIMAS.lnk"
    if ($DryRun) {
        Write-Step "Would create shortcut: $ShortcutPath"
    } else {
        Write-Step "Creating desktop shortcut..."
        $Ws = New-Object -ComObject WScript.Shell
        $Sc = $Ws.CreateShortcut($ShortcutPath)
        $Sc.TargetPath = $VenvPy
        $Sc.Arguments = '"' + (Join-Path $ProjectRoot "main.py") + '"'
        $Sc.WorkingDirectory = $ProjectRoot
        $Sc.Description = "OKTIMAS AI Agent"
        $Sc.Save()
        Write-Ok "Shortcut created: $ShortcutPath"
    }
} else {
    Write-Step "Desktop shortcut skipped (-NoShortcut)"
}

Write-Ok "Install complete."
Write-Step "To start: `"$VenvPy`" `"$ProjectRoot\main.py`""
