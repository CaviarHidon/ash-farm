$ErrorActionPreference = 'Stop'
$projectDir = (Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.Parent.FullName
$project = Join-Path $projectDir 'AshFarm.uproject'
$previewScript = Join-Path $PSScriptRoot 'preview_station.py'
if ($env:ASHFARM_NYC_VIEW) { $previewScript = Join-Path $PSScriptRoot 'open_nyc.py' }
if ($env:ASHFARM_ROOM_TOUR) { $previewScript = Join-Path $PSScriptRoot 'preview_rooms.py' }
if ($env:ASHFARM_ROOM_TOUR -in @('maple','villa')) { $previewScript = Join-Path $projectDir 'Tools\Maple\preview.py' }

function Find-Editor([string]$association) {
    $buildsKey = Get-Item -LiteralPath 'HKCU:\Software\Epic Games\Unreal Engine\Builds' -ErrorAction SilentlyContinue
    if ($buildsKey) {
        $registeredRoot = $buildsKey.GetValue($association)
        if ($registeredRoot) {
            $registeredEditor = Join-Path $registeredRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
            if (Test-Path -LiteralPath $registeredEditor -PathType Leaf) { return $registeredEditor }
        }
    }
    $launcherFile = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    if (Test-Path -LiteralPath $launcherFile) {
        $installs = (Get-Content -LiteralPath $launcherFile -Raw -Encoding UTF8 | ConvertFrom-Json).InstallationList
        foreach ($install in $installs) {
            if ($install.AppName -eq "UE_$association") {
                $launcherEditor = Join-Path $install.InstallLocation 'Engine\Binaries\Win64\UnrealEditor.exe'
                if (Test-Path -LiteralPath $launcherEditor -PathType Leaf) { return $launcherEditor }
            }
        }
    }
    $standard = Join-Path $env:ProgramFiles "Epic Games\UE_$association\Engine\Binaries\Win64\UnrealEditor.exe"
    if (Test-Path -LiteralPath $standard -PathType Leaf) { return $standard }
    throw "找不到工程使用的 Unreal Engine $association。请在 Epic Games Launcher 中确认这个版本已安装。"
}

try {
    # Serialize clicks until Windows has created the editor process.
    $gate = [System.Threading.Mutex]::new($false, 'Local\AshFarmGreylinePreviewStart')
    try {
        try { $acquired = $gate.WaitOne(10000) }
        catch [System.Threading.AbandonedMutexException] { $acquired = $true }
        if (-not $acquired) { return }
        try {
            $projectPattern = '(?:^|[\s"])' + [regex]::Escape($project) + '(?=["\s]|$)'
            $session = (Get-Process -Id $PID).SessionId
            $editorProcesses = Get-CimInstance -ClassName Win32_Process -Filter "Name='UnrealEditor.exe' AND SessionId=$session"
            foreach ($running in $editorProcesses) {
                if ($running.CommandLine -and ($running.CommandLine.Replace('/', '\') -match $projectPattern)) {
                    $window = (Get-Process -Id $running.ProcessId -ErrorAction SilentlyContinue).MainWindowHandle
                    if ($null -eq $window) { continue }
                    if ($window -ne [IntPtr]::Zero) {
                        Add-Type -Name Window -Namespace Greyline -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("user32.dll")]
public static extern bool IsIconic(System.IntPtr window);
[System.Runtime.InteropServices.DllImport("user32.dll")]
public static extern bool ShowWindowAsync(System.IntPtr window, int command);
'@
                        if ([Greyline.Window]::IsIconic($window)) { [void][Greyline.Window]::ShowWindowAsync($window, 9) }
                    }
                    $shell = New-Object -ComObject WScript.Shell
                    [void]$shell.AppActivate([int]$running.ProcessId)
                    return
                }
            }

            $association = (Get-Content -LiteralPath $project -Raw -Encoding UTF8 | ConvertFrom-Json).EngineAssociation
            $editor = Find-Editor $association
            (Get-Item -LiteralPath $previewScript) | Out-Null
            $editorArgs = '"{0}" /Game/0_/Maps/Main -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities -ExecutePythonScript="{1}"' -f $project, $previewScript
            if ($env:ASHFARM_NYC_VIEW -or $env:ASHFARM_ROOM_TOUR) {
                # Leave the editor running after positioning the camera.
                $editorArgs = '"{0}" /Game/0_/Maps/Main -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities -ExecCmds="py {1}"' -f $project, $previewScript.Replace('\','/')
            }
            if ($env:ASHFARM_ROOM_TOUR -in @('maple','villa')) { $editorArgs += ' -ddc=InstalledNoZenLocalFallback -NoAutoReimport' }
            Start-Process -FilePath $editor -ArgumentList $editorArgs -WorkingDirectory $projectDir -WindowStyle Normal
        } finally {
            $gate.ReleaseMutex()
        }
    } finally {
        $gate.Dispose()
    }
} catch {
    $message = $_.Exception.Message
    [void](New-Object -ComObject WScript.Shell).Popup($message, 0, '查看灰线仓库', 16)
    exit 1
}
