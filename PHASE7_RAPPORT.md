# PHASE 7 - RAPPORT DE TESTS ET VALIDATION

## 🎯 Objectif
Assurer la qualité et la fiabilité du système complet (Modèle ML + API + Extension Chrome)

---

## 📊 Vue d'Ensemble des Tests

### Tests Automatisés

| Catégorie | Fichier | Nombre de Tests | Description |
|-----------|---------|-----------------|-------------|
| **Tests du Modèle** | `test_model.py` | ~15 tests | Performance, cas limites, temps d'inférence |
| **Tests de l'API** | `test_api.py` | ~20 tests | Endpoints, gestion d'erreurs, temps de réponse |
| **Tests d'Intégration** | `test_integration.py` | ~10 tests | Flux complet, cohérence, récupération d'erreurs |
| **Tests Manuels** | `test_extension_manual.md` | ~50 tests | Extension Chrome (installation, extraction, UI) |

**Total**: ~95 tests (45 automatisés + 50 manuels)

---

## 🧪 Tests du Modèle ML

### 1.1 Tests de Performance

#### Test 1: Accuracy sur Test Set
```python
# test_model.py::TestModelPerformance::test_accuracy_on_test_set
```
**Critère**: Accuracy ≥ 80%

**Méthode**:
- Charger le test set depuis `data/processed/test.csv`
- Prédire avec le modèle entraîné
- Calculer accuracy avec sklearn.metrics.accuracy_score

**Résultat attendu**: ✅ Accuracy > 0.80

---

#### Test 2: F1-Score par Classe
```python
# test_model.py::TestModelPerformance::test_f1_score_per_class
```
**Critère**: F1-score > 0.75 pour chaque classe (negative, neutral, positive)

**Méthode**:
- Calculer F1-score avec average=None pour avoir le score par classe
- Vérifier que chaque classe dépasse le seuil

**Résultat attendu**: ✅ F1 > 0.75 pour -1, 0, 1

---

#### Test 3: Matrice de Confusion
```python
# test_model.py::TestModelPerformance::test_confusion_matrix
```
**Objectif**: Visualiser les erreurs de classification

**Résultat attendu**: 
```
         Predicted
         Neg  Neu  Pos
Actual Neg [xxx] [xx] [xx]
       Neu [xx] [xxx] [xx]
       Pos [xx] [xx] [xxx]
```
Diagonale dominante (bonnes prédictions majoritaires)

---

### 1.2 Tests de Cas Limites

#### Test 4: Texte Très Court
```python
# test_model.py::TestModelEdgeCases::test_very_short_text
```
**Entrées**: "Good", "Bad!", "OK", "Love it", "Hate this", "Meh"

**Résultat attendu**: 
- Toutes les prédictions valides (-1, 0, ou 1)
- Pas d'erreur de vectorisation
- Confidences raisonnables (> 0.3)

---

#### Test 5: Texte Très Long
```python
# test_model.py::TestModelEdgeCases::test_very_long_text
```
**Entrée**: Texte de >500 mots (répétition 50x d'une phrase)

**Résultat attendu**:
- TF-IDF gère bien (max_features limite)
- Temps d'inférence acceptable
- Prédiction cohérente

---

#### Test 6: Emojis
```python
# test_model.py::TestModelEdgeCases::test_emojis_only
```
**Entrées**: "😊😍🥰", "😡😠🤬", "😐😑", "Great! 👍 😊"

**Résultat attendu**:
- Emojis ne causent pas d'erreur
- Prédictions basées sur texte disponible
- Si emojis only, prédiction neutre acceptable

---

#### Test 7: Langues Mélangées
```python
# test_model.py::TestModelEdgeCases::test_mixed_languages
```
**Entrées**: "This is great! C'est magnifique!", "Bad video muy malo"

**Résultat attendu**:
- Modèle extrait features des mots anglais (dataset)
- Mots non-anglais ignorés ou contribuent peu
- Prédiction basée sur mots reconnus

---

### 1.3 Tests de Temps d'Inférence

#### Test 8: 50 Commentaires
```python
# test_model.py::TestModelInference::test_inference_time_50_comments
```
**Critère**: < 100ms pour 50 commentaires

**Méthode**:
- Créer batch de 50 commentaires
- Mesurer temps avec time.time()
- Vérifier < 100ms

**Résultat attendu**: ✅ < 100ms

---

#### Test 9: 1 Commentaire
```python
# test_model.py::TestModelInference::test_inference_time_1_comment
```
**Critère**: < 50ms pour 1 commentaire

**Résultat attendu**: ✅ < 50ms

---

#### Test 10: 200 Commentaires (Max Batch)
```python
# test_model.py::TestModelInference::test_inference_time_200_comments
```
**Critère**: < 400ms pour 200 commentaires

**Résultat attendu**: ✅ < 400ms (scaling linéaire)

---

#### Test 11: Scalabilité
```python
# test_model.py::TestModelInference::test_inference_scalability
```
**Objectif**: Vérifier que le temps scale linéairement

**Méthode**:
- Tester avec 1, 10, 50, 100, 200 commentaires
- Calculer temps par commentaire pour chaque batch
- Vérifier que max_time < avg_time * 3

**Résultat attendu**: ✅ Scaling quasi-linéaire

---

## 🌐 Tests de l'API

### 2.1 Tests du Endpoint /health

#### Test 12: Disponibilité
```python
# test_api.py::TestAPIHealth::test_health_endpoint_exists
```
**Méthode**: GET /health

**Résultat attendu**: Status 200

---

#### Test 13: Structure de Réponse
```python
# test_api.py::TestAPIHealth::test_health_endpoint_response_structure
```
**Résultat attendu**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "vectorizer_loaded": true
}
```

---

#### Test 14: Temps de Réponse
```python
# test_api.py::TestAPIHealth::test_health_response_time
```
**Critère**: < 50ms

**Résultat attendu**: ✅ < 50ms

---

### 2.2 Tests du Endpoint /predict_batch

#### Test 15: Prédiction Simple
```python
# test_api.py::TestAPIPrediction::test_predict_batch_single_comment
```
**Entrée**:
```json
{"comments": ["This is an amazing video!"]}
```

**Résultat attendu**:
```json
{
  "predictions": [{
    "text": "This is an amazing video!",
    "sentiment": 1,
    "sentiment_label": "positive",
    "confidence": 0.95
  }],
  "total_comments": 1
}
```

---

#### Test 16: Batch Multiple
```python
# test_api.py::TestAPIPrediction::test_predict_batch_multiple_comments
```
**Entrée**: 3 commentaires (positive, negative, neutral)

**Résultat attendu**: 
- 3 prédictions
- Statistiques correctes
- Pourcentages somment à 100%

---

#### Test 17: Structure des Statistiques
```python
# test_api.py::TestAPIPrediction::test_predict_batch_statistics
```
**Vérifie**:
- positive_count, neutral_count, negative_count
- positive_percentage, neutral_percentage, negative_percentage
- inference_time_ms
- average_confidence
- Total percentages = 100%

---

#### Test 18-20: Performance par Taille de Batch
```python
# test_api.py::TestAPIPrediction::test_predict_batch_small_size (5 comments)
# test_api.py::TestAPIPrediction::test_predict_batch_medium_size (50 comments)
# test_api.py::TestAPIPrediction::test_predict_batch_large_size (200 comments)
```

**Critères**:
- 5 comments: < 200ms
- 50 comments: < 500ms
- 200 comments: < 1000ms

---

### 2.3 Tests de Gestion d'Erreurs

#### Test 21: Batch Vide
```python
# test_api.py::TestAPIErrorHandling::test_empty_batch
```
**Entrée**: `{"comments": []}`

**Résultat attendu**: Status 400 ou 422 (Validation error)

---

#### Test 22: JSON Invalide
```python
# test_api.py::TestAPIErrorHandling::test_invalid_json
```
**Entrée**: "invalid json"

**Résultat attendu**: Status 400 ou 422

---

#### Test 23: Champ Manquant
```python
# test_api.py::TestAPIErrorHandling::test_missing_comments_field
```
**Entrée**: `{"wrong_field": ["test"]}`

**Résultat attendu**: Status 400 ou 422

---

#### Test 24: Batch Trop Grand
```python
# test_api.py::TestAPIErrorHandling::test_too_large_batch
```
**Entrée**: 201 commentaires (max = 200)

**Résultat attendu**: Status 400 ou 422

---

#### Test 25: Commentaires Non-String
```python
# test_api.py::TestAPIErrorHandling::test_non_string_comments
```
**Entrée**: `{"comments": [123, null, {"text": "test"}]}`

**Résultat attendu**: Status 400 ou 422

---

#### Test 26: CORS Headers
```python
# test_api.py::TestAPIErrorHandling::test_cors_headers
```
**Méthode**: OPTIONS /predict_batch

**Résultat attendu**: Header "Access-Control-Allow-Origin" présent

---

### 2.4 Tests de Documentation

#### Test 27: Swagger UI
```python
# test_api.py::TestAPIDocumentation::test_swagger_ui_accessible
```
**Méthode**: GET /

**Résultat attendu**: Status 200, HTML contient "swagger" ou "openapi"

---

#### Test 28: OpenAPI JSON
```python
# test_api.py::TestAPIDocumentation::test_openapi_json_accessible
```
**Méthode**: GET /openapi.json

**Résultat attendu**: JSON valide avec "openapi" et "paths"

---

## 🔄 Tests d'Intégration

### 3.1 Flux Complet Local

#### Test 29: Extension → API Locale → Résultats
```python
# test_integration.py::TestLocalIntegration::test_full_flow_local
```

**Étapes**:
1. Health check API locale (http://localhost:7860/health)
2. Simuler extraction de 10 commentaires (mock)
3. POST /predict_batch
4. Vérifier résultats (predictions, statistics)
5. Vérifier cohérence des prédictions

**Résultat attendu**: ✅ Flux complet sans erreur

---

#### Test 30: Performance Locale
```python
# test_integration.py::TestLocalIntegration::test_performance_local
```

**Méthode**: Tester avec batches de 1, 10, 50, 100 commentaires

**Résultat attendu**: Temps acceptables, scaling linéaire

---

### 3.2 Tests Production (Optionnels)

#### Test 31: API Production Disponible
```python
# test_integration.py::TestProductionIntegration::test_production_api_available
```

**URL**: https://YOUR_USERNAME-youtube-sentiment-api.hf.space/health

**Résultat**: ✅ Si déployé, ⏭️ Skip sinon

---

#### Test 32: Cohérence Local vs Production
```python
# test_integration.py::TestProductionIntegration::test_production_vs_local_consistency
```

**Méthode**:
- Envoyer mêmes commentaires à API locale et production
- Comparer prédictions

**Résultat attendu**: Prédictions identiques (même modèle)

---

### 3.3 Tests de Cas Limites

#### Test 33: Tailles de Batch Extrêmes
```python
# test_integration.py::TestEdgeCaseIntegration::test_extreme_batch_sizes
```

**Tests**:
- 1 commentaire: ✅ OK
- 200 commentaires: ✅ OK
- 201 commentaires: ❌ Rejeté

---

#### Test 34: Contenu Spécial
```python
# test_integration.py::TestEdgeCaseIntegration::test_special_content_integration
```

**Entrées**: Emojis, mentions, hashtags, URLs, whitespace

**Résultat attendu**: Gestion gracieuse, pas de crash

---

#### Test 35: Requêtes Rapides
```python
# test_integration.py::TestEdgeCaseIntegration::test_rapid_fire_requests
```

**Méthode**: 5 requêtes consécutives sans pause

**Résultat attendu**: Toutes réussissent, pas de bottleneck

---

### 3.4 Tests de Récupération d'Erreurs

#### Test 36: Récupération après Erreur
```python
# test_integration.py::TestErrorRecovery::test_invalid_request_recovery
```

**Étapes**:
1. Envoyer requête invalide → Erreur
2. Envoyer requête valide → Succès

**Résultat attendu**: API se remet de l'erreur

---

#### Test 37: Erreurs Multiples
```python
# test_integration.py::TestErrorRecovery::test_multiple_error_handling
```

**Méthode**: 3 requêtes invalides consécutives, puis 1 valide

**Résultat attendu**: API reste stable

---

## 📱 Tests Manuels Extension Chrome

### Voir: `tests/test_extension_manual.md`

**Catégories**:
1. Installation et chargement (2 tests)
2. Extraction des commentaires (4 tests)
3. Analyse et affichage (3 tests)
4. Filtres (5 tests)
5. Dark mode (3 tests)
6. Export (2 tests)
7. Settings (4 tests)
8. Gestion d'erreurs (4 tests)
9. Performance et UX (4 tests)
10. Tests sur vidéos réelles (4 tests)

**Total**: ~35 tests manuels détaillés avec checklist

---

## 🚀 Exécution des Tests

### Tests Automatisés

#### Option 1: Tout exécuter
```powershell
.\run_all_tests.ps1
```

#### Option 2: Par catégorie
```powershell
# Tests du modèle seulement
python -m pytest tests/test_model.py -v

# Tests de l'API seulement (API doit tourner sur port 7860)
python -m pytest tests/test_api.py -v

# Tests d'intégration
python -m pytest tests/test_integration.py -v
```

#### Option 3: Test spécifique
```powershell
python -m pytest tests/test_model.py::TestModelPerformance::test_accuracy_on_test_set -v -s
```

---

### Générer Rapport HTML

```powershell
python generate_test_report.py
```

Ouvre `test_report.html` dans le navigateur pour voir:
- Statistiques visuelles
- Taux de réussite
- Détails de chaque test
- Messages d'erreur (si échecs)

---

## 📋 Checklist de Validation

### Avant de Valider le Projet

- [ ] ✅ Tous les tests du modèle passent (accuracy ≥ 80%, F1 > 0.75)
- [ ] ✅ Temps d'inférence < 100ms pour 50 commentaires
- [ ] ✅ Tous les tests de l'API passent
- [ ] ✅ Gestion d'erreurs robuste (batch vide, JSON invalide, etc.)
- [ ] ✅ Tests d'intégration passent
- [ ] ✅ Extension Chrome installée et testée manuellement
- [ ] ✅ Extraction de commentaires fonctionne sur YouTube
- [ ] ✅ Toutes les fonctionnalités UI testées (filtres, dark mode, export)
- [ ] ✅ API déployée sur Hugging Face Spaces (optionnel mais recommandé)
- [ ] ✅ Tests end-to-end avec API production
- [ ] ✅ Rapport de tests généré
- [ ] ✅ Documentation à jour

---

## 📊 Critères de Réussite

### Seuils Minimums

| Critère | Seuil | Status |
|---------|-------|--------|
| Accuracy modèle | ≥ 80% | ⏳ |
| F1-score par classe | > 0.75 | ⏳ |
| Temps inférence (50 comments) | < 100ms | ⏳ |
| Tests automatisés passés | ≥ 90% | ⏳ |
| API response time | < 500ms | ⏳ |
| Extension fonctionnelle | Toutes features OK | ⏳ |

---

## 🐛 Troubleshooting

### Tests du Modèle Échouent

**Problème**: Accuracy < 80%
- Vérifier que le modèle est bien entraîné
- Relancer `train_model.py`
- Vérifier les données de test

**Problème**: Import errors
- Installer pytest: `pip install pytest`
- Vérifier que le venv est activé

---

### Tests de l'API Échouent

**Problème**: Connection refused
- Vérifier que l'API tourne: `uvicorn app_api:app --host 0.0.0.0 --port 7860`
- Vérifier le port (7860 par défaut)

**Problème**: Models not loaded
- Vérifier que `models/best_model.joblib` existe
- Vérifier que `models/vectorizer.joblib` existe

---

### Tests d'Intégration Échouent

**Problème**: Timeout
- Augmenter timeout dans les tests
- Vérifier connexion réseau

**Problème**: Inconsistent predictions
- Vérifier que les 2 APIs utilisent le même modèle
- Vérifier les versions de scikit-learn

---

## 📚 Ressources

- **Pytest Documentation**: https://docs.pytest.org/
- **FastAPI Testing**: https://fastapi.tiangolo.com/tutorial/testing/
- **Scikit-learn Metrics**: https://scikit-learn.org/stable/modules/model_evaluation.html

---

**Prochaine étape**: Après validation des tests, passer à la documentation finale et vidéo de démonstration! 🎉
