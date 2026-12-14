$lab=$PSScriptRoot
foreach ($key in 'TEMP','TMP','TMPDIR','PIP_CACHE_DIR','UV_CACHE_DIR','HF_HOME','TORCH_HOME','MPLCONFIGDIR','XDG_CACHE_HOME','CUDA_CACHE_PATH','NUMBA_CACHE_DIR','TRITON_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR','HF_HUB_CACHE','HF_XET_CACHE','PYTHONPYCACHEPREFIX') {
 $folder=if($key -in 'TEMP','TMP','TMPDIR'){'temp'}elseif($key -eq 'UV_CACHE_DIR'){'uv-cache'}else{"cache\$key"}
 $dest=Join-Path $lab $folder
 [System.IO.Directory]::CreateDirectory($dest) | Out-Null
 [Environment]::SetEnvironmentVariable($key,$dest,'Process')
}
$env:PYTHONPATH="$lab\repo\common;$lab\repo"
$env:PYTHONNOUSERSITE='1'
$env:PYTHONUTF8='1'
$env:UV_HTTP_TIMEOUT='300'
$env:HF_HUB_OFFLINE='1'
$env:HF_HUB_DISABLE_TELEMETRY='1'
