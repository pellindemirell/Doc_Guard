$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$taskPython = Join-Path (Get-Location) '.venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
$taskPortableOcr = Join-Path (Get-Location) '.tools\tesseract\tesseract.exe'
if (Test-Path -LiteralPath $taskPortableOcr) {
    $env:DOCGUARD_TESSERACT_CMD = $taskPortableOcr
    $env:TESSDATA_PREFIX = '.tools/tesseract/tessdata'
}
& $taskPython -m pytest @args
exit $LASTEXITCODE
