[CmdletBinding()]
param(
    [string]$InstallPath = $env:KASHEMAI_HOME,
    [switch]$SkipTests
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Write-Info([string]$Message) { Write-Host "[KashemAI] $Message" -ForegroundColor Cyan }
function Write-Warn([string]$Message) { Write-Host "[KashemAI][WARN] $Message" -ForegroundColor Yellow }
function Stop-Setup([string]$Message) { throw "[KashemAI][ERROR] $Message" }

$RepoOwner = 'kashemshaikh'
$RepoName = 'KashemAI'
$RepoApi = "https://api.github.com/repos/$RepoOwner/$RepoName"
$RepoRoot = $null

# This file can be run from a local checkout OR fetched remotely and piped to Invoke-Expression.
# In remote mode, download the current default branch archive first, then run this same script locally.
$ScriptRoot = $PSScriptRoot
$IsLocalScript = -not [string]::IsNullOrWhiteSpace($ScriptRoot) -and
                 (Test-Path -LiteralPath (Join-Path $ScriptRoot '..\pyproject.toml'))

if (-not $IsLocalScript) {
    if ([string]::IsNullOrWhiteSpace($InstallPath)) {
        $InstallPath = Join-Path $HOME 'KashemAI'
    }
    $InstallPath = [System.IO.Path]::GetFullPath($InstallPath)

    Write-Info 'Resolving the repository default branch from GitHub…'
    try {
        $headers = @{ 'User-Agent' = 'KashemAI-Setup'; 'Accept' = 'application/vnd.github+json' }
        $repoInfo = Invoke-RestMethod -Uri $RepoApi -Headers $headers -TimeoutSec 30
        $defaultBranch = [string]$repoInfo.default_branch
        if ([string]::IsNullOrWhiteSpace($defaultBranch)) { Stop-Setup 'GitHub did not report a default branch.' }
    }
    catch {
        Stop-Setup "Could not read the public GitHub repository metadata. Check Internet access and repository visibility. Details: $($_.Exception.Message)"
    }

    # Reuse an existing KashemAI checkout without deleting user data. Pull only when it is a Git checkout.
    if (Test-Path -LiteralPath $InstallPath) {
        $existingProject = Test-Path -LiteralPath (Join-Path $InstallPath 'pyproject.toml')
        $existingGit = Test-Path -LiteralPath (Join-Path $InstallPath '.git')
        if ($existingProject -and $existingGit -and (Get-Command git -ErrorAction SilentlyContinue)) {
            Write-Info "Updating existing Git checkout at $InstallPath (fast-forward only)…"
            & git -C $InstallPath pull --ff-only
            if ($LASTEXITCODE -ne 0) { Stop-Setup 'git pull failed. Resolve local changes or run setup in a new folder.' }
            $localSetup = Join-Path $InstallPath 'setup\setup.ps1'
            if (-not (Test-Path -LiteralPath $localSetup)) { Stop-Setup 'setup/setup.ps1 is missing from the updated checkout.' }
            & $localSetup -SkipTests:$SkipTests
            if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
            return
        }
        if ($existingProject) {
            $localSetup = Join-Path $InstallPath 'setup\setup.ps1'
            if (Test-Path -LiteralPath $localSetup) {
                Write-Warn 'Using the existing extracted project folder. It will not be overwritten.'
                & $localSetup -SkipTests:$SkipTests
                if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
                return
            }
            Stop-Setup "A non-Git folder already exists at $InstallPath. Choose a fresh KASHEMAI_HOME path; the installer will not overwrite it."
        }
        $children = @(Get-ChildItem -LiteralPath $InstallPath -Force -ErrorAction SilentlyContinue)
        if ($children.Count -gt 0) {
            Stop-Setup "Install folder is not empty: $InstallPath. Set KASHEMAI_HOME to a new folder."
        }
    }
    else {
        New-Item -ItemType Directory -Path $InstallPath -Force | Out-Null
    }

    $tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("KashemAI-setup-" + [guid]::NewGuid().ToString('N'))
    $archive = Join-Path $tempRoot 'repository.zip'
    $extractPath = Join-Path $tempRoot 'source'
    try {
        New-Item -ItemType Directory -Path $extractPath -Force | Out-Null
        $encodedBranch = [uri]::EscapeDataString($defaultBranch)
        $archiveUrl = "https://api.github.com/repos/$RepoOwner/$RepoName/zipball/$encodedBranch"
        Write-Info "Downloading GitHub branch '$defaultBranch'…"
        Invoke-WebRequest -Uri $archiveUrl -OutFile $archive -Headers $headers -TimeoutSec 180
        Expand-Archive -LiteralPath $archive -DestinationPath $extractPath -Force
        $sourceFolder = Get-ChildItem -LiteralPath $extractPath -Directory | Select-Object -First 1
        if (-not $sourceFolder) { Stop-Setup 'The GitHub archive did not contain a source directory.' }
        if (-not (Test-Path -LiteralPath (Join-Path $sourceFolder.FullName 'pyproject.toml'))) {
            Stop-Setup 'Downloaded source archive is missing pyproject.toml.'
        }
        Get-ChildItem -LiteralPath $sourceFolder.FullName -Force | Copy-Item -Destination $InstallPath -Recurse -Force
        $localSetup = Join-Path $InstallPath 'setup\setup.ps1'
        if (-not (Test-Path -LiteralPath $localSetup)) { Stop-Setup 'Downloaded project does not contain setup/setup.ps1.' }
        Write-Info "Source installed at $InstallPath"
        & $localSetup -SkipTests:$SkipTests
        if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    finally {
        if (Test-Path -LiteralPath $tempRoot) {
            Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
    return
}

# Local installation path: the script lives in <repo>\setup\setup.ps1.
$RepoRoot = [System.IO.Path]::GetFullPath((Join-Path $ScriptRoot '..'))
Set-Location -LiteralPath $RepoRoot
if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot 'pyproject.toml'))) {
    Stop-Setup "pyproject.toml was not found under $RepoRoot"
}

# Locate Python. Python 3.11 is preferred, but this repository declares Python >=3.10.
$PythonCommand = $null
$PythonArgs = @()
$pyLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($pyLauncher) {
    foreach ($candidate in @('-3.11', '-3.12', '-3.10', '-3')) {
        & $pyLauncher.Source $candidate -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)' 2>$null
        if ($LASTEXITCODE -eq 0) {
            $PythonCommand = $pyLauncher.Source
            $PythonArgs = @($candidate)
            break
        }
    }
}
if (-not $PythonCommand) {
    $pythonExe = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonExe) {
        & $pythonExe.Source -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)' 2>$null
        if ($LASTEXITCODE -eq 0) { $PythonCommand = $pythonExe.Source }
    }
}
if (-not $PythonCommand) {
    Stop-Setup 'Python 3.10 or newer was not found. Install Python from https://www.python.org/downloads/ and ensure the Python Launcher or python.exe is on PATH.'
}

$VenvPath = Join-Path $RepoRoot '.venv'
$VenvPython = Join-Path $VenvPath 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $VenvPython)) {
    Write-Info 'Creating .venv…'
    & $PythonCommand @PythonArgs -m venv $VenvPath
    if ($LASTEXITCODE -ne 0) { Stop-Setup 'Python could not create the virtual environment.' }
}
if (-not (Test-Path -LiteralPath $VenvPython)) { Stop-Setup 'Virtual environment python.exe was not created.' }

Write-Info 'Upgrading pip, setuptools and wheel…'
& $VenvPython -m pip install --upgrade pip setuptools wheel
if ($LASTEXITCODE -ne 0) { Stop-Setup 'Failed to upgrade pip build tools.' }

Write-Info 'Installing KashemAI, PyTorch, PDF/document support and development test tools…'
& $VenvPython -m pip install -e '.[documents,dev]'
if ($LASTEXITCODE -ne 0) { Stop-Setup 'Dependency installation failed. See the pip error above.' }

Write-Info 'Checking package imports and PyTorch…'
& $VenvPython -c 'import sys, torch, kashem; print("Python:", sys.version.split()[0]); print("PyTorch:", torch.__version__); print("CUDA available:", torch.cuda.is_available()); print("KashemAI:", kashem.__file__)'
if ($LASTEXITCODE -ne 0) { Stop-Setup 'Import or PyTorch verification failed.' }

if (-not $SkipTests) {
    Write-Info 'Compiling Python modules…'
    & $VenvPython -m compileall -q kashem
    if ($LASTEXITCODE -ne 0) { Stop-Setup 'Python compilation failed.' }
    Write-Info 'Running automated tests…'
    & $VenvPython -m pytest -q
    if ($LASTEXITCODE -ne 0) { Stop-Setup 'Automated tests failed.' }
}
else {
    Write-Warn 'Automated tests skipped by -SkipTests.'
}

Write-Host ''
Write-Host 'KashemAI setup completed successfully.' -ForegroundColor Green
Write-Host "Project: $RepoRoot"
Write-Host "Python:  $VenvPython"
Write-Host ''
Write-Host 'Next: prepare your own licensed corpus, train a tokenizer, run pretraining and SFT.'
Write-Host 'Chat/server needs both artifacts/tokenizer/kashem_bpe.json and artifacts/checkpoints/sft/latest.pt.'
Write-Host 'No Qwen model, pretrained weights, hosted AI API, or model checkpoint is downloaded by this installer.'
Write-Host 'Cloudflare Tunnel is optional and must be configured separately; see setup\CLOUDFLARE_BN.md.'
