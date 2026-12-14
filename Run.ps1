param([string]$ImagePath="$PSScriptRoot\Silver.png",[int]$Size=1280,[ValidateSet('layers','depth','psd','preview')][string]$From='layers',[string]$Output='')
$ErrorActionPreference='Stop'
. "$PSScriptRoot\paths.ps1"
$src=(Resolve-Path -LiteralPath $ImagePath).Path
if(!$Output){$Output="$lab\runs\$([IO.Path]::GetFileNameWithoutExtension($src))-$Size"}
$Output=[IO.Path]::GetFullPath($Output)
if($From -eq 'layers' -and (Test-Path -LiteralPath $Output)){throw "Output already exists. Choose another -Output folder."}
[IO.Directory]::CreateDirectory($Output) | Out-Null
$py="$lab\env\Scripts\python.exe"
$go=$false
foreach ($stage in 'layers','depth','psd','preview'){
 if($From -eq $stage){$go=$true}
 if(!$go){continue}
 if($stage -eq 'preview'){ & $py -u "$lab\review.py" $Output }
 else{ & $py -u "$lab\run.py" $stage $src $Output $Size }
 if ($LASTEXITCODE -ne 0){throw "Failed in $stage"}
}
