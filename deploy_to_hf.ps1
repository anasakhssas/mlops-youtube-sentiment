# Script de déploiement vers Hugging Face Spaces
# Usage: .\deploy_to_hf.ps1 YOUR_USERNAME

param(
    [Parameter(Mandatory=$true)]
    [string]$HFUsername
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  YouTube Sentiment API Deployment" -ForegroundColor Cyan
Write-Host "  Target: Hugging Face Spaces" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Variables
$SpaceName = "youtube-sentiment-api"
$SpaceURL = "https://huggingface.co/spaces/$HFUsername/$SpaceName"
$CloneURL = "https://huggingface.co/spaces/$HFUsername/$SpaceName"
$TempDir = ".\hf-deployment-temp"

# Vérifications préalables
Write-Host "[1/7] Vérification des fichiers nécessaires..." -ForegroundColor Yellow

$RequiredFiles = @(
    "app_api.py",
    "Dockerfile",
    "requirements-prod.txt",
    "README_HF.md",
    "models\best_model.joblib",
    "models\vectorizer.joblib",
    "src\api\schemas.py",
    "src\api\model_manager.py"
)

foreach ($file in $RequiredFiles) {
    if (-not (Test-Path $file)) {
        Write-Host "❌ Fichier manquant: $file" -ForegroundColor Red
        exit 1
    }
}
Write-Host "✓ Tous les fichiers nécessaires sont présents" -ForegroundColor Green

# Vérifier git
Write-Host ""
Write-Host "[2/7] Vérification de git..." -ForegroundColor Yellow
try {
    git --version | Out-Null
    Write-Host "✓ Git est installé" -ForegroundColor Green
} catch {
    Write-Host "❌ Git n'est pas installé. Téléchargez-le depuis https://git-scm.com/" -ForegroundColor Red
    exit 1
}

# Vérifier git-lfs
Write-Host ""
Write-Host "[3/7] Vérification de git-lfs..." -ForegroundColor Yellow
try {
    git lfs version | Out-Null
    Write-Host "✓ Git-LFS est installé" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Git-LFS n'est pas installé (recommandé pour les gros modèles)" -ForegroundColor Yellow
    Write-Host "   Téléchargez-le depuis https://git-lfs.github.com/" -ForegroundColor Yellow
    $continue = Read-Host "Continuer sans Git-LFS? (o/n)"
    if ($continue -ne "o") {
        exit 1
    }
}

# Instructions pour créer le Space
Write-Host ""
Write-Host "[4/7] Création du Space sur Hugging Face" -ForegroundColor Yellow
Write-Host "➤ Ouvrez ce lien dans votre navigateur:" -ForegroundColor Cyan
Write-Host "  https://huggingface.co/new-space" -ForegroundColor White
Write-Host ""
Write-Host "➤ Configurez le Space:" -ForegroundColor Cyan
Write-Host "  - Name: $SpaceName" -ForegroundColor White
Write-Host "  - License: MIT" -ForegroundColor White
Write-Host "  - SDK: Docker" -ForegroundColor White
Write-Host "  - Visibility: Public (ou Private)" -ForegroundColor White
Write-Host ""
$created = Read-Host "Avez-vous créé le Space? (o/n)"
if ($created -ne "o") {
    Write-Host "❌ Créez d'abord le Space puis relancez ce script" -ForegroundColor Red
    exit 1
}

# Cloner le repository
Write-Host ""
Write-Host "[5/7] Clonage du Space repository..." -ForegroundColor Yellow

if (Test-Path $TempDir) {
    Write-Host "Suppression du répertoire temporaire existant..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force $TempDir
}

try {
    git clone $CloneURL $TempDir
    Write-Host "✓ Repository cloné" -ForegroundColor Green
} catch {
    Write-Host "❌ Échec du clonage. Vérifiez:" -ForegroundColor Red
    Write-Host "  1. Le Space existe: $SpaceURL" -ForegroundColor White
    Write-Host "  2. Vous êtes authentifié (git credential helper)" -ForegroundColor White
    Write-Host "  3. L'URL est correcte" -ForegroundColor White
    exit 1
}

# Copier les fichiers
Write-Host ""
Write-Host "[6/7] Copie des fichiers vers le repository..." -ForegroundColor Yellow

# Copier fichiers principaux
Copy-Item "app_api.py" "$TempDir\" -Force
Copy-Item "Dockerfile" "$TempDir\" -Force
Copy-Item "requirements-prod.txt" "$TempDir\" -Force
Copy-Item "README_HF.md" "$TempDir\README.md" -Force

# Copier modèles
New-Item -ItemType Directory -Force -Path "$TempDir\models" | Out-Null
Copy-Item "models\*.joblib" "$TempDir\models\" -Force

# Copier code source
New-Item -ItemType Directory -Force -Path "$TempDir\src\api" | Out-Null
Copy-Item "src\__init__.py" "$TempDir\src\" -Force
Copy-Item "src\api\*.py" "$TempDir\src\api\" -Force

Write-Host "✓ Fichiers copiés" -ForegroundColor Green

# Vérifier la taille des modèles
$modelSize = (Get-Item "models\best_model.joblib").Length / 1MB
$vectorizerSize = (Get-Item "models\vectorizer.joblib").Length / 1MB
$totalSize = $modelSize + $vectorizerSize

Write-Host ""
Write-Host "Taille des modèles:" -ForegroundColor Cyan
Write-Host "  - best_model.joblib: $([math]::Round($modelSize, 2)) MB" -ForegroundColor White
Write-Host "  - vectorizer.joblib: $([math]::Round($vectorizerSize, 2)) MB" -ForegroundColor White
Write-Host "  - Total: $([math]::Round($totalSize, 2)) MB" -ForegroundColor White

if ($totalSize -gt 100) {
    Write-Host "⚠️  Modèles > 100MB: Git-LFS recommandé" -ForegroundColor Yellow
    
    if ((git lfs version 2>&1) -match "git-lfs") {
        Write-Host "Configuration de Git-LFS..." -ForegroundColor Yellow
        Push-Location $TempDir
        git lfs install
        git lfs track "*.joblib"
        git add .gitattributes
        Pop-Location
        Write-Host "✓ Git-LFS configuré" -ForegroundColor Green
    }
}

# Git commit et push
Write-Host ""
Write-Host "[7/7] Push vers Hugging Face..." -ForegroundColor Yellow

Push-Location $TempDir

try {
    git add .
    git commit -m "Initial deployment: YouTube Sentiment API v1.0"
    
    Write-Host "Push en cours (cela peut prendre quelques minutes)..." -ForegroundColor Yellow
    git push
    
    Write-Host "✓ Code pushé avec succès!" -ForegroundColor Green
} catch {
    Write-Host "❌ Échec du push. Vérifiez votre authentification git" -ForegroundColor Red
    Pop-Location
    exit 1
}

Pop-Location

# Succès!
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  ✓ DÉPLOIEMENT RÉUSSI!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Prochaines étapes:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Surveillez le build:" -ForegroundColor Yellow
Write-Host "   $SpaceURL" -ForegroundColor White
Write-Host ""
Write-Host "2. Une fois 'Running', testez l'API:" -ForegroundColor Yellow
Write-Host "   curl https://$HFUsername-$SpaceName.hf.space/health" -ForegroundColor White
Write-Host ""
Write-Host "3. Mettez à jour l'extension Chrome:" -ForegroundColor Yellow
Write-Host "   chrome-extension\popup.js" -ForegroundColor White
Write-Host "   Changez PRODUCTION_API_URL vers:" -ForegroundColor White
Write-Host "   https://$HFUsername-$SpaceName.hf.space" -ForegroundColor White
Write-Host ""
Write-Host "4. Testez l'extension sur YouTube!" -ForegroundColor Yellow
Write-Host ""

# Nettoyer
$cleanup = Read-Host "Supprimer le répertoire temporaire? (o/n)"
if ($cleanup -eq "o") {
    Remove-Item -Recurse -Force $TempDir
    Write-Host "✓ Nettoyage effectué" -ForegroundColor Green
}

Write-Host ""
Write-Host "Déploiement terminé! 🎉" -ForegroundColor Green
