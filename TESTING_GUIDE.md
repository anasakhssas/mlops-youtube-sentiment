# PHASE 7 - GUIDE RAPIDE D'EXÉCUTION DES TESTS

## 🚀 Démarrage Rapide

### 1. Installer les dépendances de test
```powershell
pip install pytest pytest-json-report
```

### 2. Lancer l'API (requis pour tests API et intégration)
```powershell
# Terminal 1: API sur port 7860
uvicorn app_api:app --host 0.0.0.0 --port 7860
```

### 3. Exécuter TOUS les tests
```powershell
# Terminal 2: Tests
.\run_all_tests.ps1
```

---

## 📋 Options d'Exécution

### Tests par Catégorie

#### Tests du Modèle Seulement (pas besoin d'API)
```powershell
python -m pytest tests/test_model.py -v -s
```

**Ce qui est testé**:
- ✅ Accuracy ≥ 80% sur test set
- ✅ F1-score > 0.75 par classe
- ✅ Cas limites (texte court/long, emojis, langues)
- ✅ Temps d'inférence < 100ms pour 50 comments

**Durée**: ~30-60 secondes

---

#### Tests de l'API Seulement (API doit tourner)
```powershell
# Assurer que l'API tourne sur http://localhost:7860
python -m pytest tests/test_api.py -v -s
```

**Ce qui est testé**:
- ✅ Health endpoint
- ✅ Predict_batch avec différentes tailles
- ✅ Gestion d'erreurs (batch vide, JSON invalide)
- ✅ Temps de réponse
- ✅ CORS headers

**Durée**: ~20-30 secondes

---

#### Tests d'Intégration (API doit tourner)
```powershell
python -m pytest tests/test_integration.py -v -s
```

**Ce qui est testé**:
- ✅ Flux complet Extension → API → Résultats
- ✅ Performance avec différents batch sizes
- ✅ Cohérence local vs production (si déployé)
- ✅ Récupération d'erreurs

**Durée**: ~15-20 secondes

---

### Test Spécifique

```powershell
# Format: pytest <file>::<class>::<test_method>
python -m pytest tests/test_model.py::TestModelPerformance::test_accuracy_on_test_set -v -s
```

**Exemples**:
```powershell
# Test accuracy seulement
python -m pytest tests/test_model.py::TestModelPerformance::test_accuracy_on_test_set -v -s

# Test health endpoint
python -m pytest tests/test_api.py::TestAPIHealth::test_health_endpoint_exists -v -s

# Test flux complet
python -m pytest tests/test_integration.py::TestLocalIntegration::test_full_flow_local -v -s
```

---

### Avec Options

#### Mode Verbose (afficher les prints)
```powershell
python -m pytest tests/ -v -s
```

#### Arrêter au premier échec
```powershell
python -m pytest tests/ -v -x
```

#### Voir les temps d'exécution
```powershell
python -m pytest tests/ -v --durations=10
```

#### Filtrer par nom
```powershell
# Tous les tests contenant "accuracy"
python -m pytest tests/ -v -k "accuracy"

# Tous les tests d'inférence
python -m pytest tests/ -v -k "inference"
```

---

## 📊 Générer Rapport HTML

### Méthode 1: Script Python (Recommandé)
```powershell
python generate_test_report.py
```

**Output**: `test_report.html` - Rapport visuel avec graphiques

### Méthode 2: Pytest HTML Plugin
```powershell
# Installer plugin
pip install pytest-html

# Générer rapport
python -m pytest tests/ -v --html=report.html --self-contained-html
```

---

## 🔍 Diagnostic des Échecs

### Échec: "API not running"
```powershell
# Solution: Lancer l'API
uvicorn app_api:app --host 0.0.0.0 --port 7860
```

### Échec: "Models not found"
```powershell
# Solution: Vérifier que les modèles existent
Get-ChildItem models\*.joblib

# Si manquants, entraîner le modèle
python src\models\train_model.py
```

### Échec: "Test data not found"
```powershell
# Solution: Préparer les données
python src\data\download_reddit_dataset.py
python src\data\prepare_dataset.py
```

### Échec: "Import errors"
```powershell
# Solution: Installer dépendances
pip install -r requirements.txt
```

---

## 📈 Interprétation des Résultats

### Output Pytest

```
tests/test_model.py::TestModelPerformance::test_accuracy_on_test_set PASSED [10%]
tests/test_model.py::TestModelPerformance::test_f1_score_per_class PASSED [20%]
...
============================== 45 passed in 62.45s ==============================
```

**Signification**:
- `PASSED` ✅ = Test réussi
- `FAILED` ❌ = Test échoué (voir détails)
- `SKIPPED` ⏭️ = Test ignoré (ex: API production pas déployée)
- `ERROR` 🔥 = Erreur pendant setup/teardown

---

### Taux de Réussite Acceptable

| Catégorie | Minimum Acceptable |
|-----------|-------------------|
| Tests du Modèle | 100% (13/13) |
| Tests de l'API | ≥ 95% (19/20) |
| Tests d'Intégration | ≥ 90% (9/10) |
| **TOTAL** | **≥ 95%** |

---

## 🎯 Checklist Avant Soumission

### Tests Automatisés
- [ ] ✅ Tests du modèle: 100% passés
- [ ] ✅ Tests de l'API: ≥ 95% passés
- [ ] ✅ Tests d'intégration: ≥ 90% passés
- [ ] ✅ Rapport HTML généré

### Tests Manuels Extension Chrome
- [ ] ✅ Checklist `test_extension_manual.md` complétée
- [ ] ✅ Screenshots/vidéo capturés
- [ ] ✅ Bugs identifiés documentés

### Performance
- [ ] ✅ Accuracy ≥ 80%
- [ ] ✅ F1-score > 0.75 par classe
- [ ] ✅ Inférence < 100ms pour 50 comments
- [ ] ✅ API response < 500ms

---

## 🐛 Bugs Connus

### Bug 1: Tests API échouent si port 8000 au lieu de 7860
**Solution**: Changer `API_BASE_URL` dans `test_api.py` ligne 8
```python
API_BASE_URL = "http://localhost:8000"  # Pour dev API
```

### Bug 2: Tests production skip si pas déployé
**Comportement attendu**: Tests production sont optionnels
```python
pytest.skip("Production API not available")
```

---

## 💡 Tips

### Accélérer les Tests
```powershell
# Paralléliser avec pytest-xdist
pip install pytest-xdist
python -m pytest tests/ -n auto
```

### Voir Seulement les Échecs
```powershell
python -m pytest tests/ --tb=short --no-header -q
```

### Mode Watch (réexécuter si code change)
```powershell
pip install pytest-watch
ptw tests/
```

---

## 📞 Support

**Problème non résolu?**
1. Vérifier `PHASE7_RAPPORT.md` - Troubleshooting section
2. Regarder les logs détaillés avec `-v -s`
3. Tester composant par composant (modèle → API → intégration)

---

**Bonne chance! 🚀**
