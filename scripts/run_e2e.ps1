# Run only on a disposable test account/runner, without a real model or user data.
param([Parameter(Mandatory)][string]$Exe,[Parameter(Mandatory)][string]$Driver,[Parameter(Mandatory)][string]$NativeDriver,[switch]$IsolatedLab,[string]$Model,[string]$ModelB,[string]$RestartFrom,[ValidateSet("cpu","gpu")][string]$Profile="cpu",[ValidateRange(0,128)][int]$Layers=0,[switch]$QuantKv,[string]$Evidence)
$ErrorActionPreference='Stop'
if(-not $IsolatedLab){throw 'Use an isolated LAB account or runner, not your active data directory'}
if($RestartFrom -and ($Model -or $ModelB)){throw 'Restart verifies persistence without model loading'}
if($ModelB -and -not $Model){throw 'Model B requires model A'}
if($QuantKv -and ($Profile -ne 'gpu' -or -not $Model)){throw 'Quantized KV requires explicit GPU model LAB'}
$root=Split-Path -Parent $PSScriptRoot
$appPath=(Resolve-Path -LiteralPath $Exe).Path
if([System.IO.Path]::GetFileName($appPath) -ne 'mini-chat-full.exe'){throw 'Unexpected application name'}
# Separate an application startup failure from a driver session failure. The caller
# must use a disposable account or an exact marked functional LAB; no user history is erased.
$profilePath=Join-Path ([System.IO.Path]::GetTempPath()) ('mcf-e2e-profile-'+[guid]::NewGuid().ToString('N'))
if ($env:MCF_TEST_SESSION) {
    if ($env:MCF_TEST_SESSION -notmatch '^[0-9a-f]{32}$' -or $env:MCF_TEST_SESSION -eq '00000000000000000000000000000000') { throw 'Invalid explicit LAB session' }
    $candidateDirectory = Split-Path -Parent $appPath
    if (-not (Test-Path -LiteralPath (Join-Path $candidateDirectory 'LAB_ONLY.txt') -PathType Leaf)) { throw 'Marked functional candidate required' }
    $profilePath=Join-Path $candidateDirectory ("LAB_DATA/"+$env:MCF_TEST_SESSION+"/webview")
}
$oldProfile=$env:WEBVIEW2_USER_DATA_FOLDER
$process=$null
try {
    $env:WEBVIEW2_USER_DATA_FOLDER=$profilePath
    $process=Start-Process -FilePath $appPath -WorkingDirectory (Split-Path -Parent $appPath) -PassThru
    $timer=[System.Diagnostics.Stopwatch]::StartNew()
    while($timer.Elapsed.TotalSeconds -lt 30){
        $process.Refresh()
        if($process.HasExited){throw "Direct launch failed; exit=$($process.ExitCode)"}
        if($process.MainWindowHandle -ne [IntPtr]::Zero){break}
        Start-Sleep -Milliseconds 250
    }
    if($process.MainWindowHandle -eq [IntPtr]::Zero){throw 'Direct launch failed; no native application window within 30s'}
    Write-Host "Direct launch window confirmed: pid=$($process.Id), elapsed_ms=$($timer.ElapsedMilliseconds)"
} finally {
    $env:WEBVIEW2_USER_DATA_FOLDER=$oldProfile
    if($null -ne $process){
        try {
            if(-not $process.HasExited){
                $null=$process.CloseMainWindow()
                if(-not $process.WaitForExit(10000)){$process.Kill();$null=$process.WaitForExit(10000)}
            }
            if(-not $process.HasExited){throw 'Owned test application did not exit'}
        } finally {$process.Dispose()}
    }
}
# EdgeDriver chooses a fresh temporary WebView2 profile for the actual W3C session.
# The direct-launch profile belongs only to this disposable LAB; no directory deletion.
$argsList=@((Join-Path $root 'tests/e2e/desktop_smoke.py'),'--exe',$appPath,'--driver',$Driver,'--native-driver',$NativeDriver,'--isolated-lab')
if($Model){$argsList+=@('--model',$Model)}
if($ModelB){$argsList+=@('--model-b',$ModelB)}
if($RestartFrom){$argsList+=@('--restart-from',(Resolve-Path -LiteralPath $RestartFrom).Path)}
$argsList+=@('--profile',$Profile,'--layers',([string]$Layers))
if($QuantKv){$argsList+='--quant-kv'}
if($Evidence){$argsList+=@('--evidence',$Evidence)}
python @argsList
if($LASTEXITCODE -ne 0){throw 'Desktop smoke failed'}
