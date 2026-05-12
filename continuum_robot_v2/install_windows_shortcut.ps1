<#
Continuum Robot V2 - Windows Desktop Shortcut Installer

Run from PowerShell inside the project folder:
    powershell -ExecutionPolicy Bypass -File .\install_windows_shortcut.ps1

This creates a desktop shortcut that runs launch_gui_windows.bat.
#>

$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Launcher = Join-Path $ProjectDir "launch_gui_windows.bat"
$IconPath = Join-Path $ProjectDir "assets\continuum_robot_v2.ico"
$DesktopDir = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $DesktopDir "Continuum Robot V2.lnk"

if (!(Test-Path $Launcher)) {
    throw "Launcher not found: $Launcher"
}

$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $Launcher
$Shortcut.WorkingDirectory = $ProjectDir
$Shortcut.WindowStyle = 1
$Shortcut.Description = "Continuum Robot V2 Operator Console"

if (Test-Path $IconPath) {
    $Shortcut.IconLocation = $IconPath
}

$Shortcut.Save()

Write-Host "Created desktop shortcut:" -ForegroundColor Green
Write-Host "  $ShortcutPath"
Write-Host ""
Write-Host "Double-click 'Continuum Robot V2' on your Desktop to start the GUI."
