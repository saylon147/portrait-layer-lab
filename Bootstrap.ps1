[CmdletBinding()]
param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    . .\paths.ps1
    py -3.12 -c "import sys; print(sys.version); assert sys.maxsize > 2**32 and sys.platform=='win32'"
    if ($LASTEXITCODE -ne 0) { throw 'Requires 64-bit Python 3.12 for Windows.' }
    nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free --format=csv
    if ($LASTEXITCODE -ne 0) { throw 'Check the NVIDIA GPU and driver.' }
    Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory | Out-Host
    Get-PSDrive -PSProvider FileSystem | Select-Object Name,Free | Out-Host
    foreach ($name in 'assets','runs') {
        $dir = [IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot $name))
        $probe = Join-Path $dir.FullName ([IO.Path]::GetRandomFileName())
        [IO.File]::Open($probe, 'CreateNew').Dispose()
        Remove-Item -LiteralPath $probe
    }
    if (!$CheckOnly) {
        Get-Command curl.exe -ErrorAction Stop | Out-Null
        py -3.12 .\get.py
        if ($LASTEXITCODE -ne 0) { throw 'Weight download failed. Resolve the error and rerun Bootstrap.ps1.' }
    }
    .\Setup.ps1 -CheckOnly:$CheckOnly
} finally {
    Pop-Location
}
