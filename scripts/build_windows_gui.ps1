<# 
Build a Windows zip for GitHub Releases (Tkinter GUI).

Usage:
  powershell -ExecutionPolicy Bypass -File .\scripts\build_windows_gui.ps1

Output:
  release/SmartFileIntelGUI-win.zip
#>

$ErrorActionPreference = "Stop"

Set-Location (Split-Path $PSScriptRoot -Parent)

if (!(Test-Path ".\.venv")) {
  python -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip | Out-Null
& .\.venv\Scripts\pip.exe install -r requirements.txt | Out-Null

# Clean old build artifacts
if (Test-Path ".\build") { Remove-Item ".\build" -Recurse -Force }
if (Test-Path ".\dist") { Remove-Item ".\dist" -Recurse -Force }
if (Test-Path ".\release") { Remove-Item ".\release" -Recurse -Force }
New-Item -ItemType Directory -Path ".\release" | Out-Null

# Build one-file exe
& .\.venv\Scripts\pyinstaller.exe --name "SmartFileIntelGUI" --onefile gui.py | Out-Null

# Create zip for release
Compress-Archive -Path ".\dist\SmartFileIntelGUI.exe" -DestinationPath ".\release\SmartFileIntelGUI-win.zip" -Force

Write-Host "Done."
Write-Host "Created: release\SmartFileIntelGUI-win.zip"

