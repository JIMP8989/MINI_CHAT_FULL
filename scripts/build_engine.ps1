param([Parameter(Mandatory)][ValidatePattern('^[a-fA-F0-9]{40}$')][string]$Revision,[ValidateSet('cpu','gpu')][string]$Profile='cpu')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$lock=Get-Content -LiteralPath (Join-Path $root 'config/runtime.lock.json') -Raw | ConvertFrom-Json
if($lock.repository -ne 'ggml-org/llama.cpp' -or $lock.target_commit -ne $Revision){throw 'Revision does not match the reviewed runtime lock'}
$src=Join-Path $root 'core\upstream'
if(!(Test-Path -LiteralPath $src)){throw 'Clone official ggml-org/llama.cpp manually into core/upstream and verify its revision first.'}
$actual=git -C $src rev-parse HEAD
if($LASTEXITCODE -ne 0 -or $actual -ne $Revision){throw 'Revision mismatch'}
$dirty=git -C $src status --porcelain
if($LASTEXITCODE -ne 0){throw 'git status failed'}
if($dirty){throw 'Upstream checkout is dirty'}
$b=Join-Path $root ("core\build-"+$Profile+"-"+$Revision.Substring(0,12))
$args=@('-S',$src,'-B',$b,'-DLLAMA_CURL=OFF','-DLLAMA_BUILD_SERVER=ON','-DLLAMA_BUILD_TESTS=OFF','-DLLAMA_BUILD_EXAMPLES=OFF','-DGGML_NATIVE=OFF','-DBUILD_SHARED_LIBS=ON','-DCMAKE_BUILD_TYPE=Release')
if($Profile -eq 'gpu'){
    $nvcc=Get-Command nvcc -CommandType Application -ErrorAction Stop
    $version=& $nvcc.Source --version | Out-String
    if($LASTEXITCODE -ne 0 -or $version -notmatch 'release 12\.[0-9]+'){throw 'Pascal requires CUDA Toolkit 12.x for this build profile'}
    $arch=& $nvcc.Source --list-gpu-code | Out-String
    if($LASTEXITCODE -ne 0 -or $arch -notmatch '(?m)^[ \t]*sm_61[ \t]*\r?$'){throw 'NVCC does not advertise native sm_61 code generation'}
    $args+=@('-DGGML_CUDA=ON','-DCMAKE_CUDA_ARCHITECTURES=61-real',('-DCMAKE_CUDA_COMPILER='+$nvcc.Source))
}else{$args+='-DGGML_CUDA=OFF'}
cmake @args
if($LASTEXITCODE -ne 0){throw 'configure failed'}
if($Profile -eq 'gpu'){
    $cache=Get-Content -LiteralPath (Join-Path $b 'CMakeCache.txt') -Raw
    if($cache -notmatch '(?m)^CMAKE_CUDA_ARCHITECTURES:[^=\r\n]+=61-real[ \t]*\r?$'){throw 'Configured CMake cache did not retain native SM61 target'}
}
cmake --build $b --config Release --target llama-server -j 2
if($LASTEXITCODE -ne 0){throw 'build failed'}
Write-Host 'Inspect output and stage executable plus required DLLs into runtime/cpu or runtime/gpu; no implicit install.'
