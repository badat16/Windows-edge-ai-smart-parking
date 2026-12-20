<#
.SYNOPSIS
    One-click setup script for Smart Parking System (Windows Edition).
.PARAMETER Gpu
    Optional GPU acceleration backend for ONNX Runtime:
      - none (default): Standard CPU ONNX Runtime
      - directml:       Windows DirectML GPU (AMD Radeon, Intel Arc/iGPU, NVIDIA)
      - cuda:           NVIDIA CUDA GPU (requires NVIDIA driver + CUDA 12)
.EXAMPLE
    .\setup_windows.ps1
    .\setup_windows.ps1 -Gpu directml
    .\setup_windows.ps1 -Gpu cuda
#>

param(
    [ValidateSet("none", "directml", "cuda")]
    [string]$Gpu = "none"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   Smart Parking System - Windows Automated Setup" -ForegroundColor Cyan
Write-Host "   Inference Mode: $Gpu" -ForegroundColor Cyan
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
    Write-Host "`n[1/5] Creating Python virtual environment (.venv)..." -ForegroundColor Yellow
    if ($PythonCmd.Count -eq 2) {
        & $PythonCmd[0] $PythonCmd[1] -m venv $VenvDir
    } else {
        & $PythonCmd[0] -m venv $VenvDir
    }
} else {
    Write-Host "`n[1/5] Virtual environment (.venv) already exists." -ForegroundColor Green
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip = Join-Path $VenvDir "Scripts\pip.exe"

Write-Host "`n[2/5] Upgrading pip & installing base requirements..." -ForegroundColor Yellow
& $VenvPython -m pip install --upgrade pip setuptools wheel
& $VenvPip install -r (Join-Path $ScriptDir "requirements.txt")

if ($Gpu -eq "directml") {
    Write-Host "`n[3/5] Installing ONNX Runtime DirectML (AMD / Intel / NVIDIA Windows GPU)..." -ForegroundColor Yellow
    & $VenvPip uninstall -y onnxruntime onnxruntime-gpu 2>$null | Out-Null
    & $VenvPip install onnxruntime-directml
} elseif ($Gpu -eq "cuda") {
    Write-Host "`n[3/5] Installing ONNX Runtime GPU (NVIDIA CUDA)..." -ForegroundColor Yellow
    & $VenvPip uninstall -y onnxruntime onnxruntime-directml 2>$null | Out-Null
    & $VenvPip install onnxruntime-gpu
} else {
    Write-Host "`n[3/5] Keeping CPU ONNX Runtime (use -Gpu directml or -Gpu cuda to enable GPU)." -ForegroundColor Green
}

Write-Host "`n[4/5] Ensuring GUI OpenCV (removing headless conflict from fast-plate-ocr)..." -ForegroundColor Yellow
& $VenvPip uninstall -y opencv-python-headless 2>$null | Out-Null
& $VenvPip install --force-reinstall --no-deps opencv-python

Write-Host "`n[5/5] Verifying AI models..." -ForegroundColor Yellow
& $VenvPython (Join-Path $ScriptDir "models\download_models.py")

Write-Host "`n==========================================================" -ForegroundColor Green
Write-Host "  Setup complete! Run the app with:" -ForegroundColor Green
Write-Host "    .\run_windows.ps1" -ForegroundColor White
Write-Host "    .\run_windows.ps1 --device auto --cam-tracking 0 --cam-gate 0" -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Green
