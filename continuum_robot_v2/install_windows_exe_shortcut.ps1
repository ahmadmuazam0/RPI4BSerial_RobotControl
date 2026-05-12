<#
Continuum Robot V2 - Windows EXE Shortcut Installer

Use this after running build_windows_exe.bat.
It creates a desktop shortcut pointing to dist\ContinuumRobotV2\ContinuumRobotV2.exe.
#>

$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ExePath = Join-Path $ProjectDir "dist\ContinuumRobotV2\ContinuumRobotV2.exe"
$IconPath = Join-Path $ProjectDir "assets\continuum_robot_v2.ico"
$DesktopDir = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $DesktopDir "Continuum Robot V2 EXE.lnk"

if (!(Test-Path $ExePath)) {
    throw "EXE not found. Run build_windows_exe.bat first. Expected: $ExePath"
}

$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $ExePath
$Shortcut.WorkingDirectory = Split-Path -Parent $ExePath
$Shortcut.WindowStyle = 1
$Shortcut.Description = "Continuum Robot V2 Operator Console"

if (Test-Path $IconPath) {
    $Shortcut.IconLocation = $IconPath
}

$Shortcut.Save()

Write-Host "Created desktop shortcut:" -ForegroundColor Green
Write-Host "  $ShortcutPath"
