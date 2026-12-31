# Install or update Caliper as a global Antigravity plugin (Windows PowerShell).
# Defaults to the latest vX.Y.Z release tag (set $env:CALIPER_REF="main" for bleeding edge).
# Usage: irm https://raw.githubusercontent.com/monaalpatel/caliper/main/scripts/install.ps1 | iex
$ErrorActionPreference = "Stop"

$RepoUrl      = if ($env:CALIPER_REPO_URL) { $env:CALIPER_REPO_URL } else { "https://github.com/monaalpatel/caliper.git" }
$InstallDir   = if ($env:CALIPER_DIR)      { $env:CALIPER_DIR }      else { Join-Path $HOME "tools\caliper" }
$PluginDir    = if ($env:ANTIGRAVITY_PLUGINS_DIR) { $env:ANTIGRAVITY_PLUGINS_DIR } else { Join-Path $HOME ".gemini\config\plugins" }
$Target       = Join-Path $PluginDir "caliper"
$RequestedRef = $env:CALIPER_REF

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "git is required to install Caliper."
}

function Resolve-LatestTag {
    $lines = git ls-remote --tags --refs $RepoUrl "refs/tags/v[0-9]*.[0-9]*.[0-9]*" 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $lines) {
        return $null
    }
    $tags = foreach ($line in $lines) {
        if ($line -match 'refs/tags/(v\d+\.\d+\.\d+)$') {
            [version]$Matches[1].TrimStart('v')
        }
    }
    $latest = $tags | Sort-Object | Select-Object -Last 1
    if ($latest) { return "v$latest" }
    return $null
}

if ($RequestedRef) {
    $Ref = $RequestedRef
} else {
    $Ref = Resolve-LatestTag
    if (-not $Ref) {
        throw "Could not resolve latest release tag from $RepoUrl. Set `$env:CALIPER_REF explicitly (e.g. v2.7.0 or main)."
    }
}

New-Item -ItemType Directory -Force (Split-Path -Parent $InstallDir) | Out-Null
New-Item -ItemType Directory -Force $PluginDir | Out-Null

if (Test-Path (Join-Path $InstallDir ".git")) {
    $status = git -C $InstallDir status --porcelain
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to inspect git status in $InstallDir."
    }
    if ($status) {
        throw "$InstallDir has local changes; refusing to overwrite."
    }
    Write-Host "Updating Caliper in $InstallDir to $Ref..."
    $Spec = if ($Ref -eq "main") { "refs/heads/main" } else { "refs/tags/$Ref" }
    git -C $InstallDir fetch --depth 1 origin $Spec
    if ($LASTEXITCODE -ne 0) {
        throw "git fetch failed for $Spec (exit $LASTEXITCODE); leaving $Target unchanged."
    }
    git -C $InstallDir checkout --detach FETCH_HEAD
    if ($LASTEXITCODE -ne 0) {
        throw "git checkout failed for $Ref (exit $LASTEXITCODE); leaving $Target unchanged."
    }
} elseif (Test-Path $InstallDir) {
    throw "$InstallDir already exists and is not a git repo. Set `$env:CALIPER_DIR to choose another path."
} else {
    Write-Host "Installing Caliper ($Ref) to $InstallDir..."
    git clone --depth 1 --branch $Ref $RepoUrl $InstallDir
    if ($LASTEXITCODE -ne 0) {
        throw "git clone failed for $Ref (exit $LASTEXITCODE)."
    }
}

if (Test-Path $Target) {
    Remove-Item -Recurse -Force $Target
}
Copy-Item -Recurse -Force $InstallDir $Target

Write-Host "Done. Installed Caliper ($Ref) to $Target"
Write-Host "Open Antigravity -> Customizations -> Plugins and enable Caliper."
