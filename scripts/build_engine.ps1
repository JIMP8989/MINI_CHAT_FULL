param([Parameter(Mandatory)][ValidatePattern('^[a-fA-F0-9]{40}$')][string]$Revision,[ValidateSet('cpu','gpu')][string]$Profile='cpu')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$src=Join-Path $root 'core\upstream'
if(!(Test-Path -LiteralPath $src)){throw 'Clone official ggml-org/llama.cpp manually into core/upstream and verify its revision first.'}
$actual=git -C $src rev-parse HEAD
if($LASTEXITCODE -ne 0 -or $actual -ne $Revision){throw 'Revision mismatch'}
if(git -C $src status --porcelain){throw 'Upstream checkout is dirty'}
$b=Join-Path $root "core\build-$Profile"
$args=@('-S',$src,'-B',$b,'-DLLAMA_CURL=OFF','-DLLAMA_BUILD_SERVER=ON')
if($Profile -eq 'gpu'){$args+=@('-DGGML_CUDA=ON','-DCMAKE_CUDA_ARCHITECTURES=61')}else{$args+='-DGGML_CUDA=OFF'}
cmake @args
if($LASTEXITCODE -ne 0){throw 'configure failed'}
cmake --build $b --config Release --target llama-server -j 2
if($LASTEXITCODE -ne 0){throw 'build failed'}
Write-Host 'Inspect output and stage executable plus required DLLs into runtime/cpu or runtime/gpu; no implicit install.'
