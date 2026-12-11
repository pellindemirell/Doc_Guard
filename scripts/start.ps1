param(
    [ValidateSet('demo', 'local')]
    [string]$Mode = 'demo',
    [ValidateRange(1024, 65535)]
    [int]$Port = 8501
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$taskPython = Join-Path (Get-Location) '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $taskPython)) {
    throw 'Önce README kurulum adımlarıyla .venv oluşturun.'
}
$env:DOCGUARD_MODE = $Mode
$env:PYTHONUTF8 = '1'
$taskPortableOcr = Join-Path (Get-Location) '.tools\tesseract\tesseract.exe'
if (Test-Path -LiteralPath $taskPortableOcr) {
    $env:DOCGUARD_TESSERACT_CMD = $taskPortableOcr
    $env:TESSDATA_PREFIX = '.tools/tesseract/tessdata'
}
& $taskPython -m streamlit run app.py --server.address 127.0.0.1 --server.port $Port
exit $LASTEXITCODE
