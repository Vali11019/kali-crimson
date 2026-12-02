#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('\A[A-Za-z0-9_][A-Za-z0-9_.-]*\z')]
    [string]$SshUser,

    [Parameter(Mandatory)]
    [ValidatePattern('\A[A-Za-z0-9][A-Za-z0-9.-]*\z')]
    [string]$SshHost,

    [string]$AssetPath
)

$ErrorActionPreference = 'Stop'
$profile = Get-Content -Raw "$PSScriptRoot/../windows/profile.json" | ConvertFrom-Json -AsHashtable
$scheme = Get-Content -Raw "$PSScriptRoot/../windows/color-scheme.json" | ConvertFrom-Json -AsHashtable
$profile.commandline = "ssh.exe $SshUser@$SshHost"
if ($AssetPath) {
    $asset = Get-Item -LiteralPath $AssetPath
    if ($asset -isnot [System.IO.FileInfo] -or $asset.Extension -ine '.png') {
        throw 'AssetPath must point to a local PNG file.'
    }
    $profile.icon = $asset.FullName
    $profile.backgroundImage = $asset.FullName
} else {
    $profile.Remove('icon')
    $profile.Remove('backgroundImage')
}

$localAppData = [Environment]::GetFolderPath('LocalApplicationData')
$terminalRoot = Join-Path $localAppData 'Microsoft/Windows Terminal'
$settingsPaths = @(
    (Join-Path $terminalRoot 'settings.json')
    (Join-Path $localAppData 'Packages/Microsoft.WindowsTerminal_8wekyb3d8bbwe/LocalState/settings.json')
    (Join-Path $localAppData 'Packages/Microsoft.WindowsTerminalPreview_8wekyb3d8bbwe/LocalState/settings.json')
)
$directory = Join-Path $terminalRoot 'Fragments/kali-crimson'
$destination = Join-Path $directory 'crimson.json'
$fragment = [ordered]@{ profiles = @($profile); schemes = @($scheme) } | ConvertTo-Json -Depth 20
if (Test-Path -LiteralPath $destination) {
    if ((Get-Content -LiteralPath $destination -Raw).TrimEnd() -ceq $fragment.TrimEnd()) {
        Write-Output 'Crimson is already installed.'
        return
    }
    throw 'A Crimson fragment already exists. Inspect or uninstall it before reinstalling.'
}
foreach ($path in $settingsPaths) {
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { continue }
    $settings = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json -AsHashtable
    if (($settings.profiles.list | Where-Object { $_.guid -eq $profile.guid -or $_.name -eq $profile.name }) -or
        ($settings.schemes | Where-Object name -eq $scheme.name)) {
        throw 'A Crimson profile or color scheme already exists in Windows Terminal settings. Keep the existing setup or resolve the duplicate before installing.'
    }
}
if ($PSCmdlet.ShouldProcess($destination, 'Install Crimson fragment')) {
    $null = [IO.Directory]::CreateDirectory($directory)
    $temp = Join-Path $directory ([guid]::NewGuid().ToString() + '.tmp')
    try {
        [IO.File]::WriteAllText($temp, $fragment)
        [IO.File]::Move($temp, $destination)
    } finally {
        [IO.File]::Delete($temp)
    }
}
