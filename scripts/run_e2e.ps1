# Run only on a disposable test account/runner, without a real model or user data.
param([Parameter(Mandatory)][string]$Exe,[Parameter(Mandatory)][string]$Driver,[Parameter(Mandatory)][string]$NativeDriver,[switch]$IsolatedLab,[string]$Model,[ValidateSet("cpu","gpu")][string]$Profile="cpu",[ValidateRange(0,128)][int]$Layers=0)
$ErrorActionPreference='Stop'
if(-not $IsolatedLab){throw 'Use an isolated LAB account or runner, not your active data directory'}
$root=Split-Path -Parent $PSScriptRoot
$argsList=@((Join-Path $root 'tests/e2e/desktop_smoke.py'),'--exe',$Exe,'--driver',$Driver,'--native-driver',$NativeDriver,'--isolated-lab')
if($Model){$argsList+=@('--model',$Model)}
$argsList+=@('--profile',$Profile,'--layers',([string]$Layers))
python @argsList
if($LASTEXITCODE -ne 0){throw 'Desktop smoke failed'}
