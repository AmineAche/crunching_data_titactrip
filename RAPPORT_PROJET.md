# Projet TicTacTrip Analytics - Rapport de synthèse

## Objectif du projet

Analyser les données de tickets de transport de TicTacTrip pour comprendre les tendances du marché, les choix des utilisateurs et les opportunités d'optimisation dans le domaine du transport interurbain.

## Données sources

- **74 170 trajets** (tickets de transport)
- **8 042 villes** européennes et internationales
- **11 037 stations** de transport
- **229 compagnies** de transport

Types de données : prix, durées, distances, dates, villes, compagnies, modes de transport.

## Démarche et étapes réalisées

### 1. Exploration initiale (Exploration)
- Chargement des données brutes (CSV)
- Analyse de la structure et des types de données
- Identification des colonnes clés et de leur utilité
- Détection des problèmes potentiels (valeurs manquantes, incohérences)

### 2. Nettoyage des données (Cleaning)
Fonctions créées dans `functions/data_prep/clean_data.py` :
- **Dates** : Conversion et validation des timestamps
- **Prix** : Suppression des valeurs négatives ou aberrantes
- **Arrays PostgreSQL** : Conversion en listes Python
- **Doublons** : Suppression des trajets dupliqués
- **Noms de villes** : Simplification des formats multi-langues (ex: "Gaillard - Suisse, Genève, Schweiz" → "Gaillard - Suisse, Genève")

### 3. Validation de l'intégrité (Validation)
Vérifications créées dans `functions/data_prep/validate_data.py` :
- **Référentielles** : Vérification que tous les IDs (villes, stations, compagnies) existent
- **Cohérences** : Dates d'arrivée ≥ dates de départ
- **Plages de prix** : Les prix sont dans des intervalles raisonnables

### 4. Enrichissement des données (Enrichment)
Fonctions dans `functions/data_prep/enrich_data.py` :
- **Durée de trajet** : Calcul à partir des dates
- **Distance** : Calcul Haversine entre villes
- **Caractéristiques temporelles** : Jour de la semaine, heure, saison
- **Prix au km** : Ratio qualité/prix
- **Noms de villes et pays** : Remplacement des IDs par des noms lisibles
- **Traduction des types de transport** : Vers le français

### 5. Analyses réalisées (Analysis)
Modules créés dans `functions/analysis/` :

**Analyse des prix** (`price_analysis.py`) :
- Distribution des prix
- Prix moyens par compagnie
- Coût au kilomètre
- Identification des compagnies les plus économiques

**Analyse temporelle** (`temporal_analysis.py`) :
- Répartition par jour de la semaine
- Distribution par heure de départ
- Analyse saisonnière
- Tendances des prix dans le temps avec prédictions linéaires

**Analyse géographique** :
- Routes les plus populaires
- Top villes de départ et d'arrivée
- Analyses par pays (avec normalisation des noms)

**Analyse par mode de transport** :
- Comparaison Bus / Train / Covoiturage
- Prix et durées par type de transport
- Analyses par tranches de distance (0-200km, 201-800km, 801-2000km, 2000+km)

### 6. Visualisation interactive (Visualization)
Dashboard Streamlit (`dashboard.py`) avec **9 pages** :

1. **Vue d'ensemble** : Métriques globales et distributions principales
2. **Analyse des prix** : Distribution, prix vs distance, prix par compagnie
3. **Analyse temporelle** : Évolution dans le temps, saisonnalité, prédictions
4. **Analyse géographique** : Top villes, routes populaires
5. **Analyse par pays** : Comparaisons internationales (avec traduction des noms)
6. **Compagnies** : Statistiques détaillées par compagnie
7. **Types de transport** : Comparaisons approfondies par mode
8. **Comparaison de routes** : Interface pour comparer des trajets spécifiques (ex: Paris → Marseille)
9. **Statistiques** : Tableaux détaillés et corrélations

### 7. Filtres interactifs
Système de filtres disponibles sur toutes les pages :
- **Type de transport** : Sélection multiple
- **Plage de prix** : Slider min/max
- **Pays** : Sélection multiple des pays de départ

## 🛠️ Technologies utilisées

- **Python** (pandas, numpy) : Manipulation et analyse de données
- **Matplotlib / Seaborn** : Visualisations statiques dans le notebook
- **Plotly Express** : Graphiques interactifs dans le dashboard
- **Streamlit** : Interface web interactive
- **Jupyter Notebook** : Prototypage et exploration

## 🎓 Approches méthodologiques

### Gestion des biais de données
- **Problème détecté** : Surcharge de données françaises (≈70% des trajets)
- **Solution** : Analyses par moyennes plutôt que par totaux pour éviter les biais
- **Application** : Page "Analyse par pays" avec explication du biais

### Normalisation multilingue
- **Problème** : Noms de villes/pays dans plusieurs langues
- **Solution** : Système de traduction automatique (ex: Deutschland → Allemagne, Nederland → Pays-Bas)
- **Bénéfice** : Analyses cohérentes et lisibles

### Performance
- **Cache Streamlit** : `@st.cache_data` pour éviter les rechargements
- **Pré-calculs** : Agrégations calculées une fois
- **Lazy loading** : Données chargées uniquement si nécessaire

## 💡 Principaux insights

1. **Bus** : Mode dominant en volume avec prix moyens les plus bas
2. **Train** : Plus rapide mais généralement plus cher
3. **Covoiturage** : Grande variabilité selon la demande et la distance
4. **Tendances** : Prix stables dans le temps avec légères variations saisonnières
5. **Géographie** : Concentrations importantes sur les routes inter-capitaines européennes

## 🚀 Utilisation du dashboard

```bash
# Installation des dépendances
pip install -r requirements.txt

# Lancement du dashboard
streamlit run dashboard.py


```

## 📝 Points d'attention futurs

- Gestion des données manquantes (certaines colonnes incomplètes)
- Amélioration des prédictions (machine learning)
- Ajout de données météo pour analyser l'impact sur les durées
- Enrichissement avec données de trafic routier

## 🎯 Résultat final

Dashboard interactif permettant de :
- Explorer les données de transport en temps réel
- Comparer différentes options de trajets
- Identifier les tendances et opportunités
- Prendre des décisions basées sur des données

---

**Durée du projet** : Session intensive de data crunching  
**Volume de données** : ~74k trajets × ~8k villes × ~11k stations  
**Modules Python créés** : 9 fichiers de fonctions  
**Interface interactive** : 9 pages d'analyse

