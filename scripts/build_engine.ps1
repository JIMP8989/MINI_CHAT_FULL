param([Parameter(Mandatory)][ValidatePattern('^[a-fA-F0-9]{40}$')][string]$Revision,[ValidateSet('cpu','gpu')][string]$Profile='cpu')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$src=Join-Path $root 'core\upstream'
if(!(Test-Path -LiteralPath $src)){throw 'Clone official ggml-org/llama.cpp manually into core/upstream and verify its revision first.'}
$actual=git -C $src rev-parse HEAD
if($LASTEXITCODE -ne 0 -or $actual -ne $Revision){throw 'Revision mismatch'}
$dirty=git -C $src status --porcelain
if($LASTEXITCODE -ne 0){throw 'git status failed'}
if($dirty){throw 'Upstream checkout is dirty'}
$b=Join-Path $root ("core\build-"+$Profile+"-"+$Revision.Substring(0,12))
$args=@('-S',$src,'-B',$b,'-DLLAMA_CURL=OFF','-DLLAMA_BUILD_SERVER=ON','-DGGML_NATIVE=OFF','-DBUILD_SHARED_LIBS=ON')
if($Profile -eq 'gpu'){
    $nvcc=Get-Command nvcc -ErrorAction Stop
    $version=& $nvcc.Source --version | Out-String
    if($LASTEXITCODE -ne 0 -or $version -notmatch 'release 12\.[0-9]+'){throw 'Pascal requires CUDA Toolkit 12.x for this build profile'}
    $arch=& $nvcc.Source --list-gpu-code | Out-String
    if($LASTEXITCODE -ne 0 -or $arch -notmatch '(?m)^\s*sm_61\s*
}else{$args+='-DGGML_CUDA=OFF'}
cmake @args
if($LASTEXITCODE -ne 0){throw 'configure failed'}
cmake --build $b --config Release --target llama-server -j 2
if($LASTEXITCODE -ne 0){throw 'build failed'}
Write-Host 'Inspect output and stage executable plus required DLLs into runtime/cpu or runtime/gpu; no implicit install.'
){throw 'NVCC does not advertise native sm_61 code generation'}
    $args+=@('-DGGML_CUDA=ON','-DCMAKE_CUDA_ARCHITECTURES=61-real')
}else{$args+='-DGGML_CUDA=OFF'}
cmake @args
if($LASTEXITCODE -ne 0){throw 'configure failed'}
cmake --build $b --config Release --target llama-server -j 2
if($LASTEXITCODE -ne 0){throw 'build failed'}
Write-Host 'Inspect output and stage executable plus required DLLs into runtime/cpu or runtime/gpu; no implicit install.'
