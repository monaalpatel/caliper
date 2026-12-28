# Install or update Caliper as a global Antigravity plugin (Windows PowerShell).
# Usage: irm https://raw.githubusercontent.com/monaalpatel/caliper/main/scripts/install.ps1 | iex
$ErrorActionPreference = "Stop"

$RepoUrl    = if ($env:CALIPER_REPO_URL) { $env:CALIPER_REPO_URL } else { "https://github.com/monaalpatel/caliper.git" }
$InstallDir = if ($env:CALIPER_DIR)      { $env:CALIPER_DIR }      else { Join-Path $HOME "tools\caliper" }
$PluginDir  = if ($env:ANTIGRAVITY_PLUGINS_DIR) { $env:ANTIGRAVITY_PLUGINS_DIR } else { Join-Path $HOME ".gemini\config\plugins" }
$Target     = Join-Path $PluginDir "caliper"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "git is required to install Caliper."
}

New-Item -ItemType Directory -Force (Split-Path -Parent $InstallDir) | Out-Null
New-Item -ItemType Directory -Force $PluginDir | Out-Null

if (Test-Path (Join-Path $InstallDir ".git")) {
    Write-Host "Updating Caliper in $InstallDir..."
    git -C $InstallDir pull --ff-only
} elseif (Test-Path $InstallDir) {
    throw "$InstallDir already exists and is not a git repo. Set `$env:CALIPER_DIR to choose another path."
} else {
    Write-Host "Cloning Caliper to $InstallDir..."
    git clone --depth 1 $RepoUrl $InstallDir
}

if (Test-Path $Target) {
    Remove-Item -Recurse -Force $Target
}
Copy-Item -Recurse -Force $InstallDir $Target

Write-Host "Done. Installed Caliper to $Target"
Write-Host "Open Antigravity -> Customizations -> Plugins and enable Caliper."
