# Explicit acquisition of the pinned official CPU candidate. No model download.
param([Parameter(Mandatory)][string]$OutputDirectory)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$lock=Get-Content -LiteralPath (Join-Path $root 'config/runtime.lock.json') -Raw | ConvertFrom-Json
if($lock.repository -ne 'ggml-org/llama.cpp' -or $lock.profile -ne 'cpu' -or $lock.tag -notmatch '^b[0-9]+$'){throw 'Invalid runtime lock'}
if(Test-Path -LiteralPath $OutputDirectory){throw 'Output directory exists; preserve it'}
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
$dir=(Resolve-Path -LiteralPath $OutputDirectory).Path
gh release download $lock.tag -R ggml-org/llama.cpp --pattern $lock.asset.name --dir $dir
if($LASTEXITCODE -ne 0){throw 'Official download failed'}
$zip=Join-Path $dir $lock.asset.name
if((Get-Item -LiteralPath $zip).Length -ne $lock.asset.size -or (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant() -ne $lock.asset.sha256){throw 'Asset size/digest mismatch'}
# Provenance is pinned to the publishing workflow's source digest, not confused with the engine tag commit.
$proof=gh attestation verify $zip -R ggml-org/llama.cpp --signer-workflow $lock.attestation_workflow --source-digest $lock.attestation_source --deny-self-hosted-runners --format json
if($LASTEXITCODE -ne 0){throw 'Publisher attestation failed; no extraction'}
$proof | Set-Content -LiteralPath (Join-Path $dir 'attestation.json') -Encoding utf8
python (Join-Path $root 'tools/receive_runtime.py') $zip (Join-Path $dir 'runtime/cpu')
if($LASTEXITCODE -ne 0){throw 'Runtime receipt failed'}
