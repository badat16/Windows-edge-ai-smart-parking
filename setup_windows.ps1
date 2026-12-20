<#
.SYNOPSIS
    One-click setup script for Smart Parking System (Windows Edition).
.EXAMPLE
    .\setup_windows.ps1
#>

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   Smart Parking System - Windows Automated Setup" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Prefer Python 3.12 or 3.11 via py launcher, else fallback to python
$PythonCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($ver in @("-3.12", "-3.11")) {
        $null = & py $ver --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            $PythonCmd = @("py", $ver)
            break
        }
    }
}
if (-not $PythonCmd) {
    $PythonCmd = @("python")
}

$VenvDir = Join-Path $ScriptDir ".venv"
if (-not (Test-Path $VenvDir)) {
    Write-Host "`n[1/4] Creating Python virtual environment (.venv)..." -ForegroundColor Yellow
    if ($PythonCmd.Count -eq 2) {
        & $PythonCmd[0] $PythonCmd[1] -m venv $VenvDir
    } else {
        & $PythonCmd[0] -m venv $VenvDir
    }
} else {
    Write-Host "`n[1/4] Virtual environment (.venv) already exists." -ForegroundColor Green
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip = Join-Path $VenvDir "Scripts\pip.exe"

Write-Host "`n[2/4] Upgrading pip & installing requirements..." -ForegroundColor Yellow
& $VenvPython -m pip install --upgrade pip setuptools wheel
& $VenvPip install -r (Join-Path $ScriptDir "requirements.txt")

Write-Host "`n[3/4] Ensuring GUI OpenCV (removing headless conflict from fast-plate-ocr)..." -ForegroundColor Yellow
& $VenvPip uninstall -y opencv-python-headless 2>$null | Out-Null
& $VenvPip install --force-reinstall --no-deps opencv-python

Write-Host "`n[4/4] Verifying AI models..." -ForegroundColor Yellow
& $VenvPython (Join-Path $ScriptDir "models\download_models.py")

Write-Host "`n==========================================================" -ForegroundColor Green
Write-Host "  Setup complete! Run the app with:" -ForegroundColor Green
Write-Host "    .\run_windows.ps1" -ForegroundColor White
Write-Host "    .\run_windows.ps1 --cam-tracking 0 --cam-gate 0" -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Green
