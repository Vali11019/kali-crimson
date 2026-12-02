#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param()

$ErrorActionPreference = 'Stop'
$localAppData = [Environment]::GetFolderPath('LocalApplicationData')
$path = Join-Path $localAppData 'Microsoft/Windows Terminal/Fragments/kali-crimson/crimson.json'
if (!(Test-Path -LiteralPath $path -PathType Leaf)) { return }

$fragment = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json -AsHashtable
$profile = Get-Content -Raw "$PSScriptRoot/../windows/profile.json" | ConvertFrom-Json -AsHashtable
$scheme = Get-Content -Raw "$PSScriptRoot/../windows/color-scheme.json" | ConvertFrom-Json -AsHashtable
if ($fragment.Count -ne 2 -or $fragment.profiles.Count -ne 1 -or $fragment.schemes.Count -ne 1 -or
    $fragment.profiles[0].guid -ne $profile.guid -or $fragment.schemes[0].name -ne $scheme.name) {
    throw 'The fragment contains unexpected settings. Inspect it before removing it manually.'
}
if ($PSCmdlet.ShouldProcess($path, 'Remove Crimson fragment')) {
    Remove-Item -LiteralPath $path
}
