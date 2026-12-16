[CmdletBinding()]
param([string]$EngineRoot, [switch]$PrepareOnly)
$ErrorActionPreference = 'Stop'
if (-not $EngineRoot) {
    $candidates = @("$env:USERPROFILE\Epic Games\UE_5.9", "$env:ProgramFiles\Epic Games\UE_5.9")
    $key = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
    if ($key.InstalledDirectory) { $candidates += $key.InstalledDirectory }
    $EngineRoot = $candidates | Where-Object { Test-Path -LiteralPath (Join-Path $_ 'Engine\Binaries\Win64\UnrealEditor.exe') } | Select-Object -First 1
}
if (-not $EngineRoot) { throw 'UE 5.9 not found. Supply -EngineRoot with your UE_5.9 installation directory.' }
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path -LiteralPath $editor)) { throw "Missing $editor" }
$project = Join-Path $PSScriptRoot 'JYBridge.uproject'
$base = Join-Path $EngineRoot 'Templates\TemplateResources\High'
$assets = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'TemplateAssets.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$added = 0
foreach ($a in $assets) {
    if ($a.group -notin @('Characters','Input') -or $a.file -notmatch '^[a-zA-Z0-9_/.-]+$' -or $a.file.Contains('..') -or $a.file.StartsWith('/')) { throw 'Invalid asset path' }
    $dest = Join-Path $PSScriptRoot "Content/$($a.group)/$($a.file)"
    if (Test-Path -LiteralPath $dest) { continue }
    $src = Join-Path $base "$($a.group)/Content/$($a.file)"
    if (-not (Test-Path -LiteralPath $src -PathType Leaf)) { throw "Missing $src. Install Templates and Feature Packs for Unreal Engine 5.9." }
    if ((Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash -ne $a.sha256) { throw "Template version mismatch for $src. Check UE 5.9 build." }
    [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($dest))
    [System.IO.File]::Copy($src, $dest, $false)
    $added++
}
Write-Host "Template files present: $($assets.Count). Added: $added."
if (-not $PrepareOnly) {
    Start-Process -FilePath $editor -ArgumentList @(('"' + $project + '"'), '-dx11', '-NoSplash', '-NoLiveCoding') -WorkingDirectory $PSScriptRoot
}
