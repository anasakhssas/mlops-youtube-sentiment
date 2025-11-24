# PHASE 6 - COMMANDES RAPIDES

## 🐳 Tests Docker Locaux

### Build l'image Docker
```powershell
docker build -t youtube-sentiment-api .
```

### Lancer le container
```powershell
docker run -d -p 7860:7860 --name youtube-api youtube-sentiment-api
```

### Vérifier les logs
```powershell
docker logs youtube-api
```

### Tester l'API
```powershell
# Health check
curl http://localhost:7860/health

# Prédiction
$body = '{"comments": ["Amazing video!", "This is terrible"]}'; Invoke-RestMethod -Uri http://localhost:7860/predict_batch -Method Post -Body $body -ContentType "application/json"
```

### Arrêter et supprimer
```powershell
docker stop youtube-api
docker rm youtube-api
```

---

## 🚀 Déploiement Hugging Face

### Méthode 1: Script Automatique (Recommandé)
```powershell
.\deploy_to_hf.ps1 YOUR_USERNAME
```

### Méthode 2: Manuel
```powershell
# 1. Créer le Space sur https://huggingface.co/new-space
#    - Name: youtube-sentiment-api
#    - SDK: Docker

# 2. Cloner
git clone https://huggingface.co/spaces/YOUR_USERNAME/youtube-sentiment-api
cd youtube-sentiment-api

# 3. Copier les fichiers
Copy-Item ..\mlops-youtube-sentiment\app_api.py .
Copy-Item ..\mlops-youtube-sentiment\Dockerfile .
Copy-Item ..\mlops-youtube-sentiment\requirements-prod.txt .
Copy-Item ..\mlops-youtube-sentiment\README_HF.md .\README.md
Copy-Item -Recurse ..\mlops-youtube-sentiment\models .
Copy-Item -Recurse ..\mlops-youtube-sentiment\src .

# 4. (Optionnel) Git-LFS pour gros modèles
git lfs install
git lfs track "*.joblib"
git add .gitattributes

# 5. Push
git add .
git commit -m "Deploy YouTube Sentiment API v1.0"
git push
```

---

## 🧪 Tests API

### Test complet automatique
```powershell
# Démarrer l'API localement d'abord
uvicorn app_api:app --host 0.0.0.0 --port 7860

# Puis dans un autre terminal
.\test_api_local.ps1
```

### Tests manuels
```powershell
# Test 1: Health
curl http://localhost:7860/health

# Test 2: Single prediction
$body = '{"comments": ["Great!"]}'; Invoke-RestMethod -Uri http://localhost:7860/predict_batch -Method Post -Body $body -ContentType "application/json"

# Test 3: Batch prediction
$body = '{"comments": ["I love this!", "Terrible", "Okay"]}'; Invoke-RestMethod -Uri http://localhost:7860/predict_batch -Method Post -Body $body -ContentType "application/json" | ConvertTo-Json -Depth 10
```

---

## 🌐 Tests Production (après déploiement)

### Remplacer YOUR_USERNAME par votre nom d'utilisateur HF
```powershell
$API_URL = "https://YOUR_USERNAME-youtube-sentiment-api.hf.space"

# Health check
curl "$API_URL/health"

# Prediction
$body = '{"comments": ["Amazing content!", "Not good", "Its fine"]}'; Invoke-RestMethod -Uri "$API_URL/predict_batch" -Method Post -Body $body -ContentType "application/json"
```

---

## 🔧 Mise à jour Extension Chrome

### Ouvrir popup.js et modifier
```javascript
// Ligne 7 dans chrome-extension/popup.js
const PRODUCTION_API_URL = 'https://YOUR_USERNAME-youtube-sentiment-api.hf.space';
```

### Recharger l'extension
1. Aller sur `chrome://extensions/`
2. Trouver "YouTube Sentiment Analyzer"
3. Cliquer sur l'icône ↻ (reload)

---

## 📊 Monitoring Hugging Face

### Vérifier le statut du Space
```
URL: https://huggingface.co/spaces/YOUR_USERNAME/youtube-sentiment-api
```

- Onglet **"Logs"**: Build et runtime logs
- Onglet **"Settings"**: Config du Space
- Onglet **"Files"**: Code source

### Vérifier les métriques
- Status: Should show "Running" (green)
- Build time: ~3-5 minutes
- Cold start: ~10-30 seconds (first request)

---

## 🐛 Troubleshooting

### Problème: Build Docker local échoue
```powershell
# Vérifier que les modèles existent
Get-ChildItem models\*.joblib

# Vérifier les layers
docker build -t youtube-sentiment-api . --progress=plain
```

### Problème: API retourne 503
```powershell
# Vérifier les logs du container
docker logs youtube-api

# Tester le chargement des modèles
docker exec -it youtube-api python -c "from src.api.model_manager import ModelManager; m = ModelManager(); m.load_models(); print('OK')"
```

### Problème: CORS errors dans extension
```javascript
// Vérifier l'URL exacte dans popup.js
console.log('Calling API:', API_URL);

// Tester directement dans le browser
fetch('YOUR_API_URL/health').then(r => r.json()).then(console.log)
```

### Problème: Hugging Face build échoue
```powershell
# Modèles trop gros? Utiliser Git-LFS
cd youtube-sentiment-api
git lfs install
git lfs track "*.joblib"
git add .gitattributes models/
git commit -m "Track models with LFS"
git push
```

---

## 📦 Structure des Fichiers de Déploiement

```
mlops-youtube-sentiment/
├── app_api.py                  # ⭐ API optimisée pour prod
├── Dockerfile                  # ⭐ Config Docker
├── requirements-prod.txt       # ⭐ Dépendances minimales
├── .dockerignore              # ⭐ Exclusions Docker
├── .gitattributes             # ⭐ Git-LFS config
├── README_HF.md               # ⭐ README pour HF Space
├── DEPLOYMENT.md              # 📖 Guide déploiement
├── PHASE6_RAPPORT.md          # 📖 Rapport complet Phase 6
├── deploy_to_hf.ps1          # 🤖 Script automatique
├── test_api_local.ps1        # 🧪 Tests automatiques
└── models/
    ├── best_model.joblib      # ⭐ Modèle ML
    └── vectorizer.joblib      # ⭐ Vectoriseur TF-IDF
```

**⭐ = Nécessaire pour HF deployment**
**📖 = Documentation**
**🤖 = Automation**

---

## 🎯 Checklist Avant Déploiement

- [ ] ✅ Modèles entraînés (models/best_model.joblib + vectorizer.joblib)
- [ ] ✅ Docker build local réussi
- [ ] ✅ Tests API locaux passent (test_api_local.ps1)
- [ ] ✅ Compte Hugging Face créé
- [ ] ✅ Git et Git-LFS installés
- [ ] ✅ Space créé sur HF avec SDK=Docker
- [ ] ⏳ Push code vers HF Space
- [ ] ⏳ Build HF terminé (status=Running)
- [ ] ⏳ Tests API production
- [ ] ⏳ Extension Chrome mise à jour
- [ ] ⏳ Test end-to-end (YouTube → Extension → API → Résultats)

---

## 🆘 Liens Utiles

- **Hugging Face Spaces**: https://huggingface.co/spaces
- **Docker Hub**: https://hub.docker.com/_/python
- **FastAPI Docs**: https://fastapi.tiangolo.com/deployment/docker/
- **Git-LFS**: https://git-lfs.github.com/

---

## 📝 Notes

- **Port production**: 7860 (standard Hugging Face)
- **Port dev**: 8000 (FastAPI default)
- **Timeout API**: 30s (health check)
- **Max batch size**: 200 comments (validé par Pydantic)
- **Image size**: ~450MB (optimisée)
- **Cold start**: 10-30s (chargement modèles)
- **Inference**: ~40-50ms pour 3 comments

---

**Prochaine étape**: PHASE 7 - Tests et Validation 🧪
