# Run only on a disposable test account/runner, without a real model or user data.
param([Parameter(Mandatory)][string]$Exe,[Parameter(Mandatory)][string]$Driver,[Parameter(Mandatory)][string]$NativeDriver,[switch]$IsolatedLab)
$ErrorActionPreference='Stop'
if(-not $IsolatedLab){throw 'Use an isolated LAB account or runner, not your active data directory'}
$root=Split-Path -Parent $PSScriptRoot
python (Join-Path $root 'tests/e2e/desktop_smoke.py') --exe $Exe --driver $Driver --native-driver $NativeDriver --isolated-lab
if($LASTEXITCODE -ne 0){throw 'Desktop smoke failed'}
