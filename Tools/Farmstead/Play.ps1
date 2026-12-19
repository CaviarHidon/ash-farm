$ErrorActionPreference = 'Stop'
$root = (Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.FullName
$project = Join-Path $root 'AshFarm.uproject'
$version = (Get-Content -LiteralPath $project -Raw -Encoding UTF8 | ConvertFrom-Json).EngineAssociation
$manifest = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
$engine = Join-Path $env:ProgramFiles "Epic Games\UE_$version"
if (Test-Path -LiteralPath $manifest) {
    $installed = (Get-Content -LiteralPath $manifest -Raw -Encoding UTF8 | ConvertFrom-Json).InstallationList
    $entry = $installed | Where-Object AppName -eq "UE_$version" | Select-Object -First 1
    if ($entry) { $engine = $entry.InstallLocation }
}
$exe = Join-Path $engine 'Engine\Binaries\Win64\UnrealEditor.exe'
if (!(Test-Path -LiteralPath $exe)) { throw "Unreal Engine $version not found" }
$arguments = '"{0}" /Game/0_/Maps/Main -game -windowed -ResX=1440 -ResY=810 -NoLiveCoding -NoSplash -noraytracing -ini:Engine:[/Script/Engine.RendererSettings]:r.Shadow.Virtual.Enable=0' -f $project
Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $root -WindowStyle Normal
