param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
. .\paths.ps1
function Invoke-Checked([string]$Exe,[string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) {throw "Failed: $Exe ($LASTEXITCODE)"}
}
if (!$CheckOnly) {
    if (!(Test-Path env/Scripts/python.exe)) {Invoke-Checked 'py' @('-3.12','-m','venv','env')}
    Invoke-Checked '.\env\Scripts\python.exe' @('-m','pip','install','--disable-pip-version-check','uv==0.13.15')
    $uv='.\env\Scripts\uv.exe'
    Invoke-Checked $uv @('pip','install','--python','env','--no-deps','torch==2.8.0+cu128','torchvision==0.23.0+cu128','--index-url','https://download.pytorch.org/whl/cu128')
    Invoke-Checked $uv @('pip','install','--python','env','--no-deps','-r','requirements-win.txt')
    Invoke-Checked $uv @('pip','check','--python','env')
}
foreach($name in 'model','depth'){
    $info=Get-Content "$name-info.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach($entry in $info.siblings){
        if($entry.rfilename.StartsWith('.')){continue}
        $path=Join-Path $name $entry.rfilename
        if(!(Test-Path -LiteralPath $path) -or (Get-Item -LiteralPath $path).Length -ne $entry.size){throw "Missing or incomplete: $path. Copy model and depth folders or run get.py."}
        if($entry.lfs.sha256 -and (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $entry.lfs.sha256){throw "Hash mismatch: $path"}
    }
}
Invoke-Checked '.\env\Scripts\python.exe' @('-u','run.py','check')
Write-Host 'See-through environment and weights OK.'
