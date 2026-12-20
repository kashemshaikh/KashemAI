$ErrorActionPreference = "Stop"
$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) {
    py -3.11 -m venv .venv
} else {
    python -m venv .venv
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m pip install -e .
Write-Host "Setup complete. Activate with: .\.venv\Scripts\Activate.ps1" -ForegroundColor Green
