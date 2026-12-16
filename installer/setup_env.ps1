# Script post-installation IA_Elite (v20.0) — Mode non-administrateur (100 % autonome, Bilingue FR/EN)
param(
    [Parameter(Mandatory=$true)][string]$AppDir,
    [string]$Lang = "fr"
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Wait-IfInteractive {
    if ([Environment]::UserInteractive -and -not [Console]::IsInputRedirected) {
        try { Read-Host "Appuyez sur Entrée pour fermer" | Out-Null } catch {}
    }
}

Write-Host "=================================================================" -ForegroundColor DarkYellow
Write-Host "   IA_Elite v20.0 — Préparation de l'environnement Python" -ForegroundColor Yellow
Write-Host "=================================================================" -ForegroundColor DarkYellow
Write-Host ""

function Find-Python310Plus {
    $candidates = @()
    foreach ($cmd in @("py", "python", "python3")) {
        $c = Get-Command $cmd -ErrorAction SilentlyContinue
        if ($c) { $candidates += $c.Source }
    }
    $localPy = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue
    foreach ($f in $localPy) { $candidates += $f.FullName }

    foreach ($exe in ($candidates | Select-Object -Unique)) {
        try {
            $argsVer = if ($exe -like "*py.exe") { @("-3", "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')") } else { @("-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')") }
            $ver = (& $exe @argsVer 2>$null).Trim()
            if ($ver -match "^3\.(\d+)$" -and [int]$Matches[1] -ge 10) {
                if ($exe -like "*py.exe") {
                    $real = (& $exe -3 -c "import sys; print(sys.executable)" 2>$null).Trim()
                    if ($real -and (Test-Path $real)) { return $real }
                }
                return $exe
            }
        } catch {}
    }
    return $null
}

# 1. Vérification / Installation Python 3.11 (mode utilisateur sans droits admin)
$pythonExe = Find-Python310Plus
if (-not $pythonExe) {
    Write-Host "[1/5] Python 3.10+ introuvable. Téléchargement de Python 3.11.9 (mode utilisateur)..." -ForegroundColor Cyan
    $pyInstaller = Join-Path $env:TEMP "python-3.11.9-amd64.exe"
    Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe" -OutFile $pyInstaller -UseBasicParsing
    # Vérification de la signature numérique Authenticode officielle Python Software Foundation (Audit M1)
    $sig = Get-AuthenticodeSignature -FilePath $pyInstaller
    if ($sig.Status -ne "Valid" -or ($sig.SignerCertificate.Subject -notlike "*Python Software Foundation*")) {
        Remove-Item $pyInstaller -Force -ErrorAction SilentlyContinue
        Write-Host "[ERREUR] Signature numérique de l'installeur Python invalide ou non officielle ($($sig.Status)). Installation annulée." -ForegroundColor Red
        Wait-IfInteractive
        exit 1
    }
    Write-Host "      Signature Authenticode Python Software Foundation validée." -ForegroundColor Green
    Write-Host "      Installation silencieuse de Python 3.11.9 (sans droits admin)..." -ForegroundColor Cyan
    $proc = Start-Process -FilePath $pyInstaller -ArgumentList "/quiet InstallAllUsers=0 PrependPath=1 Include_test=0 Include_tcltk=1 SimpleInstall=1" -Wait -PassThru
    Remove-Item $pyInstaller -Force -ErrorAction SilentlyContinue
    if ($proc.ExitCode -ne 0) {
        Write-Host "[ERREUR] L'installation de Python a échoué (code $($proc.ExitCode))." -ForegroundColor Red
        Wait-IfInteractive
        exit 1
    }
    $pythonExe = Find-Python310Plus
    if (-not $pythonExe) {
        Write-Host "[ERREUR] Python installé mais introuvable dans le PATH." -ForegroundColor Red
        Wait-IfInteractive
        exit 1
    }
}
Write-Host "[1/5] Python détecté : $pythonExe" -ForegroundColor Green

# 2. Création de l'environnement virtuel isolé (.venv)
$venvDir = Join-Path $AppDir ".venv"
$venvPy = Join-Path $venvDir "Scripts\python.exe"
if (-not (Test-Path $venvPy)) {
    Write-Host "[2/5] Création de l'environnement virtuel isolé (.venv)..." -ForegroundColor Cyan
    & $pythonExe -m venv $venvDir
} else {
    Write-Host "[2/5] Environnement virtuel (.venv) déjà présent." -ForegroundColor Green
}

# 3. Détection GPU NVIDIA & installation en 2 passes (évite la compilation C de 'av' sur Python 3.13-3.15)
$hasNvidia = $false
try {
    $gpuOut = & nvidia-smi --query-gpu=name --format=csv,noheader 2>$null
    if ($LASTEXITCODE -eq 0 -and $gpuOut) { $hasNvidia = $true }
} catch {}

$reqFile = Join-Path $AppDir "requirements.txt"
$reqPass1 = Join-Path $env:TEMP "ia_elite_req_pass1.txt"
$lignes = Get-Content $reqFile | Where-Object { $_ -and ($_ -notmatch "^faster-whisper") }
if (-not $hasNvidia) {
    Write-Host "[3/5] Aucun GPU NVIDIA détecté -> installation optimisée mode CPU (sans libs CUDA)..." -ForegroundColor Yellow
    $lignes = $lignes | Where-Object { $_ -notmatch "^nvidia-" }
} else {
    Write-Host "[3/5] GPU NVIDIA détecté -> installation avec accélération CUDA..." -ForegroundColor Cyan
}
# Ajoute les dépendances binaires réelles de faster-whisper (sans 'av' ni 'pyyaml')
$lignes += @("ctranslate2>=4.0,<5", "huggingface-hub>=0.21", "tokenizers>=0.13", "tqdm")
$lignes | Set-Content $reqPass1 -Encoding UTF8

& $venvPy -m pip install --upgrade pip --quiet
& $venvPy -m pip install --prefer-binary -r $reqPass1
$code1 = $LASTEXITCODE
Remove-Item $reqPass1 -Force -ErrorAction SilentlyContinue
if ($code1 -ne 0) {
    Write-Host "[ERREUR] Échec de l'installation des dépendances principales (code $code1)." -ForegroundColor Red
    Wait-IfInteractive
    exit $code1
}

Write-Host "[4/5] Installation de faster-whisper (mode compatible Python 3.10-3.15)..." -ForegroundColor Cyan
& $venvPy -m pip install --no-deps "faster-whisper>=1.0.0"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERREUR] Échec de l'installation de faster-whisper." -ForegroundColor Red
    Wait-IfInteractive
    exit 1
}

# Dépendance optionnelle onnxruntime (non bloquante si pas de wheel pour Python 3.15)
& $venvPy -m pip install --only-binary=:all: onnxruntime --quiet 2>$null | Out-Null

# Vérification finale des imports critiques (incluant Pillow pour les fiches mémo PNG et Vision)
& $venvPy -c "import requests, PIL, openai, edge_tts, sounddevice, keyboard, win32clipboard; print('[OK] Imports critiques validés.')"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERREUR] Certains modules Python critiques sont manquants après installation." -ForegroundColor Red
    Wait-IfInteractive
    exit 1
}

# 5. Initialisation non destructive des données utilisateur (%LOCALAPPDATA%\IA_Elite\data)
$dataDir = Join-Path $env:LOCALAPPDATA "IA_Elite\data"
New-Item -ItemType Directory -Force -Path $dataDir | Out-Null

$copiesInitiales = @(
    @((Join-Path $AppDir "defaults\config_oscar.json"), (Join-Path $dataDir "config_oscar.json")),
    @((Join-Path $AppDir "data\actions_ed.json"), (Join-Path $dataDir "actions_ed.json")),
    @((Join-Path $AppDir "data\personnalites.json"), (Join-Path $dataDir "personnalites.json")),
    @((Join-Path $AppDir "data\codex_ed.json"), (Join-Path $dataDir "codex_ed.json"))
)
foreach ($pair in $copiesInitiales) {
    if ((Test-Path $pair[0]) -and (-not (Test-Path $pair[1]))) {
        Copy-Item $pair[0] $pair[1] -Force
    }
}

$langCode = if ($Lang -match "^en") { "en" } else { "fr" }
Push-Location $AppDir
try {
    & $venvPy -m modules.i18n --init-lang $langCode --data-dir "$dataDir"
} finally {
    Pop-Location
}

Write-Host "[5/5] Environnement IA_Elite v20.0 prêt ($langCode) !" -ForegroundColor Green
exit 0
