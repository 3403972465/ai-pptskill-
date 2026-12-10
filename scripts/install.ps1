<#
.SYNOPSIS
  Install Oil Slide for Antigravity (agy-oil-slide) into ~/.gemini/config/plugins/agy-oil-slide.
.PARAMETER InstallDeps
  Also install required Python packages (python-pptx, pillow, playwright, pypdfium2) and Playwright Chromium.
.PARAMETER RemoveLegacySkill
  Remove legacy standalone ~/.gemini/config/skills/oil-slide if present to prevent duplicate skill triggers.
#>
param(
  [switch]$InstallDeps,
  [switch]$RemoveLegacySkill
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PluginDest = Join-Path $env:USERPROFILE ".gemini\config\plugins\agy-oil-slide"

Write-Host "Installing agy-oil-slide -> $PluginDest" -ForegroundColor Cyan
New-Item -ItemType Directory -Force (Split-Path $PluginDest) | Out-Null
if (Test-Path $PluginDest) {
  Remove-Item -Recurse -Force $PluginDest
}
New-Item -ItemType Directory -Force $PluginDest | Out-Null

# Copy only plugin runtime assets (skip .git, tests, .github)
foreach ($item in @("plugin.json", "README.md", "LICENSE", "assets", "rules", "agents", "skills")) {
  $src = Join-Path $RepoRoot $item
  if (Test-Path $src) {
    Copy-Item -Recurse -Force $src (Join-Path $PluginDest $item)
  }
}

if ($RemoveLegacySkill) {
  $legacy = Join-Path $env:USERPROFILE ".gemini\config\skills\oil-slide"
  if (Test-Path $legacy) {
    Remove-Item -Recurse -Force $legacy
    Write-Host "Removed legacy standalone skill: $legacy" -ForegroundColor Yellow
  }
}

if ($InstallDeps) {
  Write-Host "Installing Python dependencies (python-pptx, pillow, playwright, pypdfium2)..." -ForegroundColor Cyan
  python -m pip install --upgrade python-pptx pillow playwright pypdfium2
  python -m playwright install chromium
}

$Doctor = Join-Path $PluginDest "skills\agy-oil-slide\scripts\doctor.py"
if (Get-Command python -ErrorAction SilentlyContinue) {
  Write-Host ""
  python $Doctor
} else {
  Write-Warning "Python 3.10+ not found in PATH. Install Python and run: python `"$Doctor`""
}

Write-Host ""
Write-Host "Done! Open Antigravity Customizations to manage 'agy-oil-slide'." -ForegroundColor Green
