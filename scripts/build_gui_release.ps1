param(
  [string]$AppName = "SmartFileIntelGUI"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Resolve-Path "$PSScriptRoot\.."
Set-Location $ProjectRoot

Write-Host "[1/4] Creating virtual environment (if needed)..."
if (-not (Test-Path ".venv\Scripts\python.exe")) {
  python -m venv .venv
}

Write-Host "[2/4] Installing dependencies..."
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller

Write-Host "[3/4] Building single-file Windows executable..."
.\.venv\Scripts\python.exe -m PyInstaller --name $AppName --onefile gui.py

Write-Host "[4/4] Creating release zip..."
$zipPath = Join-Path "dist" "$AppName-win64.zip"
if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
Compress-Archive -Path "dist\$AppName.exe" -DestinationPath $zipPath

Write-Host "Build completed: $zipPath"
