# PHASE 7 - Tests Manuels de l'Extension Chrome

## 🎯 Objectif
Tester toutes les fonctionnalités de l'extension Chrome de manière manuelle.

---

## 📋 Checklist des Tests

### 1. Installation et Chargement

#### Test 1.1: Charger l'extension
- [ ] Ouvrir Chrome et aller sur `chrome://extensions/`
- [ ] Activer "Mode développeur" (coin supérieur droit)
- [ ] Cliquer "Load unpacked"
- [ ] Sélectionner le dossier `chrome-extension/`
- [ ] **Résultat attendu**: Extension apparaît dans la liste avec icône (si disponible)

#### Test 1.2: Vérifier la popup
- [ ] Cliquer sur l'icône de l'extension dans la barre d'outils
- [ ] **Résultat attendu**: Popup s'ouvre avec interface complète
- [ ] Vérifier que tous les éléments sont visibles:
  - Header avec titre et toggle dark mode
  - Bouton Settings
  - Bouton "Analyze Comments"
  - Stats panel (caché initialement)
  - Comments list (vide initialement)

---

### 2. Extraction des Commentaires

#### Test 2.1: Extraction sur vidéo populaire
- [ ] Aller sur une vidéo YouTube populaire (ex: https://www.youtube.com/watch?v=dQw4w9WgXcQ)
- [ ] Scroller pour charger ~20-50 commentaires
- [ ] Ouvrir l'extension et cliquer "Analyze Comments"
- [ ] **Résultat attendu**:
  - Loading spinner apparaît
  - Commentaires extraits et envoyés à l'API
  - Stats panel s'affiche avec les résultats
  - Comments list montre tous les commentaires avec leur sentiment

**Notes**:
- Nombre de commentaires extraits: _____
- Temps d'extraction: _____ secondes
- Temps d'analyse: _____ secondes
- ✅ Succès | ❌ Échec

#### Test 2.2: Extraction sur vidéo avec peu de commentaires
- [ ] Aller sur une vidéo récente avec peu de commentaires (< 10)
- [ ] Cliquer "Analyze Comments"
- [ ] **Résultat attendu**: Fonctionne même avec peu de commentaires

**Notes**:
- Nombre de commentaires: _____
- ✅ Succès | ❌ Échec

#### Test 2.3: Extraction sur vidéo sans commentaires
- [ ] Aller sur une vidéo avec commentaires désactivés
- [ ] Cliquer "Analyze Comments"
- [ ] **Résultat attendu**: Message d'erreur "No comments found on this page"

**Notes**:
- ✅ Message d'erreur affiché | ❌ Autre comportement

#### Test 2.4: Extraction avec threads de réponses
- [ ] Aller sur une vidéo avec des threads de commentaires (commentaires avec réponses)
- [ ] Cliquer "Analyze Comments"
- [ ] **Résultat attendu**: Commentaires principaux ET réponses sont extraits

**Notes**:
- Threads extraits correctement: ✅ | ❌
- Réponses incluses: ✅ | ❌

---

### 3. Analyse et Affichage

#### Test 3.1: Vérification des statistiques
- [ ] Après analyse, vérifier le stats panel:
  - [ ] Positive count et percentage
  - [ ] Neutral count et percentage
  - [ ] Negative count et percentage
- [ ] **Résultat attendu**: 
  - Chiffres cohérents
  - Pourcentages somment à 100%
  - Cards colorées (vert/gris/rouge)

**Statistiques notées**:
- Positive: _____ (_____%)
- Neutral: _____ (_____%)
- Negative: _____ (_____%)

#### Test 3.2: Affichage des commentaires
- [ ] Vérifier la liste des commentaires:
  - [ ] Tous les commentaires affichés
  - [ ] Borde colorée selon sentiment (vert/gris/rouge)
  - [ ] Badges de sentiment visibles
  - [ ] Scores de confiance affichés
- [ ] **Résultat attendu**: Affichage clair et lisible

**Notes**:
- ✅ Affichage correct | ❌ Problèmes: _____________________

#### Test 3.3: Vérification de la cohérence
- [ ] Comparer visuellement quelques prédictions avec les textes
- [ ] Vérifier que les sentiments sont logiques
- [ ] **Résultat attendu**: Prédictions cohérentes avec le contenu

**Exemples notés**:
1. "_____" → _____ (cohérent: ✅ | ❌)
2. "_____" → _____ (cohérent: ✅ | ❌)
3. "_____" → _____ (cohérent: ✅ | ❌)

---

### 4. Fonctionnalités de Filtrage

#### Test 4.1: Filtre "All"
- [ ] Après analyse, cliquer sur "All"
- [ ] **Résultat attendu**: Tous les commentaires visibles

**Notes**:
- Nombre affiché: _____
- ✅ Fonctionne | ❌ Échec

#### Test 4.2: Filtre "Positive"
- [ ] Cliquer sur le bouton "Positive"
- [ ] **Résultat attendu**: Seulement les commentaires positifs visibles
- [ ] Vérifier que le compteur est correct

**Notes**:
- Nombre affiché: _____ (devrait correspondre au positive_count)
- ✅ Fonctionne | ❌ Échec

#### Test 4.3: Filtre "Neutral"
- [ ] Cliquer sur "Neutral"
- [ ] **Résultat attendu**: Seulement les commentaires neutres visibles

**Notes**:
- ✅ Fonctionne | ❌ Échec

#### Test 4.4: Filtre "Negative"
- [ ] Cliquer sur "Negative"
- [ ] **Résultat attendu**: Seulement les commentaires négatifs visibles

**Notes**:
- ✅ Fonctionne | ❌ Échec

#### Test 4.5: Switch entre filtres
- [ ] Alterner entre All → Positive → Neutral → Negative → All
- [ ] **Résultat attendu**: Filtres fonctionnent sans recharger les données

**Notes**:
- ✅ Smooth transitions | ❌ Problèmes: _____________________

---

### 5. Dark Mode

#### Test 5.1: Activation du dark mode
- [ ] Cliquer sur l'icône dark mode (☀️/🌙) dans le header
- [ ] **Résultat attendu**: 
  - Interface passe en mode sombre
  - Couleurs inversées (fond sombre, texte clair)
  - Icône change de ☀️ à 🌙

**Notes**:
- ✅ Dark mode appliqué | ❌ Problèmes: _____________________

#### Test 5.2: Désactivation du dark mode
- [ ] Re-cliquer sur l'icône
- [ ] **Résultat attendu**: Retour au mode clair

**Notes**:
- ✅ Mode clair restauré | ❌ Échec

#### Test 5.3: Persistance du dark mode
- [ ] Activer dark mode
- [ ] Fermer la popup
- [ ] Rouvrir la popup
- [ ] **Résultat attendu**: Dark mode toujours actif (sauvegardé)

**Notes**:
- ✅ Préférence sauvegardée | ❌ Reset au mode clair

---

### 6. Export des Résultats

#### Test 6.1: Export en texte
- [ ] Après analyse, cliquer sur "Export Results"
- [ ] **Résultat attendu**: 
  - Notification "Results copied to clipboard!"
  - Données copiées dans le presse-papier

**Notes**:
- ✅ Export réussi | ❌ Échec

#### Test 6.2: Vérification du contenu exporté
- [ ] Ouvrir un éditeur de texte
- [ ] Coller (Ctrl+V) le contenu
- [ ] **Résultat attendu**: Format texte structuré avec:
  - Titre "YouTube Comment Sentiment Analysis"
  - Statistiques
  - Liste des commentaires avec sentiments

**Contenu vérifié**:
- ✅ Format correct | ❌ Problèmes: _____________________
- ✅ Statistiques présentes | ❌ Manquantes
- ✅ Commentaires listés | ❌ Incomplets

---

### 7. Settings

#### Test 7.1: Ouverture du panneau settings
- [ ] Cliquer sur le bouton "Settings" (⚙️)
- [ ] **Résultat attendu**: Panneau settings s'affiche

**Notes**:
- ✅ Panneau ouvert | ❌ Échec

#### Test 7.2: Modification de l'API URL
- [ ] Dans settings, changer l'API URL (ex: http://localhost:8000)
- [ ] Cliquer "Save"
- [ ] **Résultat attendu**: Notification "Settings saved!"

**Notes**:
- ✅ Sauvegarde réussie | ❌ Échec

#### Test 7.3: Test avec nouvelle URL
- [ ] Retourner sur une vidéo YouTube
- [ ] Cliquer "Analyze Comments"
- [ ] **Résultat attendu**: API appelée à la nouvelle URL

**Notes**:
- ✅ Nouvelle URL utilisée | ❌ Toujours ancienne URL

#### Test 7.4: Persistance des settings
- [ ] Fermer et rouvrir l'extension
- [ ] Ouvrir settings
- [ ] **Résultat attendu**: URL personnalisée toujours présente

**Notes**:
- ✅ Settings persistés | ❌ Reset

---

### 8. Gestion des Erreurs

#### Test 8.1: Erreur réseau (API éteinte)
- [ ] Arrêter l'API locale (si elle tourne)
- [ ] Dans l'extension, cliquer "Analyze Comments"
- [ ] **Résultat attendu**: 
  - Message d'erreur affiché
  - "Failed to connect to API" ou similaire
  - Bouton "Retry" visible

**Notes**:
- ✅ Erreur gérée correctement | ❌ Crash/Comportement inattendu

#### Test 8.2: Bouton Retry
- [ ] Redémarrer l'API
- [ ] Cliquer sur "Retry"
- [ ] **Résultat attendu**: Réessai de l'analyse, succès cette fois

**Notes**:
- ✅ Retry fonctionne | ❌ Échec

#### Test 8.3: Page sans commentaires
- [ ] Aller sur une page qui n'est pas YouTube
- [ ] Cliquer "Analyze Comments"
- [ ] **Résultat attendu**: Message "No comments found"

**Notes**:
- ✅ Message approprié | ❌ Autre comportement

#### Test 8.4: Timeout API
- [ ] Tester avec une API très lente (si possible)
- [ ] **Résultat attendu**: Timeout après ~30 secondes, message d'erreur

**Notes**:
- ✅ Timeout géré | ❌ Attend indéfiniment

---

### 9. Performance et UX

#### Test 9.1: Temps de réponse
- [ ] Analyser ~50 commentaires
- [ ] Noter le temps total de l'opération
- [ ] **Résultat attendu**: < 5 secondes total

**Temps mesuré**: _____ secondes
- ✅ Acceptable (<5s) | ❌ Trop lent (>5s)

#### Test 9.2: Loading states
- [ ] Vérifier que le spinner apparaît pendant l'analyse
- [ ] Vérifier que les boutons sont désactivés pendant le chargement
- [ ] **Résultat attendu**: Feedback visuel clair

**Notes**:
- ✅ Loading states clairs | ❌ Pas de feedback

#### Test 9.3: Responsive design
- [ ] Redimensionner la popup (si possible)
- [ ] Vérifier que le scrolling fonctionne pour longs commentaires
- [ ] **Résultat attendu**: UI adaptable, scrolling fluide

**Notes**:
- ✅ Design responsive | ❌ Problèmes: _____________________

#### Test 9.4: Multiple analyses
- [ ] Faire plusieurs analyses successives (3-5)
- [ ] Vérifier qu'il n'y a pas de fuite mémoire ou ralentissement
- [ ] **Résultat attendu**: Performance constante

**Notes**:
- ✅ Performance stable | ❌ Ralentissement observé

---

### 10. Tests sur Différentes Vidéos

#### Test 10.1: Vidéo en anglais (langue du dataset)
- [ ] URL: _____________________________________
- [ ] Nombre de commentaires: _____
- [ ] Résultats: Positive ___%, Neutral ___%, Negative ___%
- [ ] **Qualité des prédictions**: ✅ Bonnes | ⚠️ Moyennes | ❌ Mauvaises

#### Test 10.2: Vidéo controversée (beaucoup de négatifs attendus)
- [ ] URL: _____________________________________
- [ ] Nombre de commentaires: _____
- [ ] Résultats: Positive ___%, Neutral ___%, Negative ___%
- [ ] **Cohérence**: ✅ | ❌

#### Test 10.3: Vidéo positive (tutoriel, musique populaire)
- [ ] URL: _____________________________________
- [ ] Nombre de commentaires: _____
- [ ] Résultats: Positive ___%, Neutral ___%, Negative ___%
- [ ] **Cohérence**: ✅ | ❌

#### Test 10.4: Vidéo avec emojis et slang
- [ ] URL: _____________________________________
- [ ] Nombre de commentaires: _____
- [ ] **Gestion des emojis**: ✅ Bonne | ⚠️ Moyenne | ❌ Mauvaise

---

## 📊 Résumé des Résultats

### Taux de Réussite par Catégorie

| Catégorie | Tests Passés | Tests Totaux | Taux |
|-----------|--------------|--------------|------|
| Installation | ____ / ____ | | ___% |
| Extraction | ____ / ____ | | ___% |
| Analyse | ____ / ____ | | ___% |
| Filtres | ____ / ____ | | ___% |
| Dark Mode | ____ / ____ | | ___% |
| Export | ____ / ____ | | ___% |
| Settings | ____ / ____ | | ___% |
| Erreurs | ____ / ____ | | ___% |
| Performance | ____ / ____ | | ___% |
| Vidéos | ____ / ____ | | ___% |
| **TOTAL** | **____ / ____** | | **___%** |

---

## 🐛 Bugs Identifiés

### Bug 1
- **Titre**: _____________________________________
- **Description**: _____________________________________
- **Étapes pour reproduire**: _____________________________________
- **Sévérité**: ⚠️ Mineure | 🔴 Majeure | 🔥 Critique
- **Status**: 🆕 Nouveau | 🔧 En cours | ✅ Résolu

### Bug 2
- **Titre**: _____________________________________
- **Description**: _____________________________________

*(Ajouter autant de bugs que nécessaire)*

---

## 💡 Améliorations Suggérées

1. _____________________________________
2. _____________________________________
3. _____________________________________

---

## ✅ Validation Finale

- [ ] Toutes les fonctionnalités principales testées
- [ ] Aucun bug critique identifié
- [ ] Performance acceptable
- [ ] Prédictions cohérentes avec le contenu
- [ ] Gestion d'erreurs robuste
- [ ] UX/UI satisfaisante

**Date du test**: _____________________
**Testeur**: _____________________
**Version de Chrome**: _____________________
**Verdict**: ✅ Extension prête pour production | ⚠️ Améliorations mineures nécessaires | ❌ Corrections majeures requises

---

**Notes supplémentaires**:
_____________________________________
_____________________________________
_____________________________________
