$ErrorActionPreference = 'Stop'
$python = Join-Path $env:USERPROFILE 'AppData\Local\Programs\Python\Python313\pythonw.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Python with Tkinter is required. Run receiver_viewer.py using your Python installation.'
}
Start-Process -FilePath $python -ArgumentList ('"' + (Join-Path $PSScriptRoot 'receiver_viewer.py') + '"') -WorkingDirectory $PSScriptRoot -WindowStyle Hidden
