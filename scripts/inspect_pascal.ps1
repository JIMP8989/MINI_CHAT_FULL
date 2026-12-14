# Inspect the exact shared CUDA backend of the reviewed local build.
# Static evidence only: no execution, GPU certification, installs or system changes.
param([Parameter(Mandatory)][string]$Directory)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $Directory).Path
$nvcc=Get-Command nvcc -CommandType Application -ErrorAction Stop
$version=& $nvcc.Source --version | Out-String
if($LASTEXITCODE -ne 0 -or $version -notmatch 'release 12\.[0-9]+'){throw 'Use CUDA Toolkit 12.x for Pascal inspection'}
$tool=Join-Path (Split-Path -Parent $nvcc.Source) 'cuobjdump.exe'
if(-not (Test-Path -LiteralPath $tool -PathType Leaf)){throw 'Matching CUDA Toolkit cuobjdump not found'}
$toolVersion=& $tool --version | Out-String
if($LASTEXITCODE -ne 0 -or $toolVersion -notmatch 'release 12\.[0-9]+'){throw 'Use matching CUDA 12.x cuobjdump'}
$backend=Join-Path $root 'ggml-cuda.dll'
$server=Join-Path $root 'llama-server.exe'
foreach($path in @($backend,$server)){
    if(-not (Test-Path -LiteralPath $path -PathType Leaf)){throw "Missing required runtime file: $([IO.Path]::GetFileName($path))"}
    $file=Get-Item -LiteralPath $path
    if($file.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Runtime file must not be a reparse point'}
}
$out=& $tool --list-elf $backend 2>$null | Out-String
$found=$LASTEXITCODE -eq 0 -and $out -match 'sm_61([^0-9]|$)'
[ordered]@{
    schema=1
    backend='ggml-cuda.dll'
    backend_sha256=(Get-FileHash -LiteralPath $backend -Algorithm SHA256).Hash.ToLowerInvariant()
    server_sha256=(Get-FileHash -LiteralPath $server -Algorithm SHA256).Hash.ToLowerInvariant()
    cuda_toolkit=($version.Trim() -replace '[\r\n]+','; ')
    status=if($found){'SM61_OBJECT_PRESENT'}else{'NOT_CONFIRMED'}
    scope='Exact GGML CUDA backend static evidence only; no physical inference or compatibility certification'
}|ConvertTo-Json -Depth 4
if(-not $found){exit 2}
