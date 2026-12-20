<#
.SYNOPSIS
    Launcher script for Smart Parking System on Windows.
.EXAMPLE
    .\run_windows.ps1
    .\run_windows.ps1 --cam-tracking 0 --cam-gate 0
    .\run_windows.ps1 --headless --web-port 5000
#>

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir

# Prefer workspace .venv_amd, then local .venv, then system python
$Candidates = @(
    (Join-Path $RootDir ".venv_amd\Scripts\python.exe"),
    (Join-Path $ScriptDir ".venv\Scripts\python.exe"),
    "python"
)

$PythonExe = $null
foreach ($c in $Candidates) {
    if ($c -eq "python" -or (Test-Path $c)) {
        $PythonExe = $c
        break
    }
}

$env:PYTHONUTF8 = "1"
$env:MIOPEN_LOG_LEVEL = "3"

Write-Host "[Windows Launcher] Using Python: $PythonExe" -ForegroundColor Cyan
Set-Location $ScriptDir
& $PythonExe "main_parking_system.py" @args
