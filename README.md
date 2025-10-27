# 🚌 TicTacTrip Data Crunching

Ce projet analyse les données de tickets de transport de TicTacTrip.

## 📁 Structure du projet

```
crunching_tictactrip/
├── data/
│   ├── raw/           # Données brutes
│   └── processed/      # Données nettoyées et enrichies
├── functions/
│   ├── data_prep/      # Fonctions de préparation des données
│   └── analysis/       # Fonctions d'analyse
├── notebook.ipynb     # Notebook d'analyse
└── dashboard.py       # Dashboard Streamlit
```

## 🚀 Installation

1. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## 📊 Utilisation

### Notebook Jupyter

Pour analyser les données interactivement :
```bash
jupyter notebook notebook.ipynb
```

Le notebook contient :
- Chargement et exploration des données
- Analyse de qualité
- Nettoyage et validation
- Enrichissement (durée, distance, caractéristiques temporelles)
- Analyses statistiques
- Visualisations

### Dashboard Streamlit

Pour lancer le dashboard interactif :
```bash
streamlit run dashboard.py
```

Le dashboard comprend :
- 🏠 **Vue d'ensemble** : Métriques globales et graphiques principaux
- 💰 **Analyse des prix** : Distribution, prix vs distance, prix par compagnie
- 📅 **Analyse temporelle** : Distribution par jour/heure, saisonnalité
- 🗺️ **Analyse géographique** : Top villes, routes populaires
- 🚌 **Compagnies** : Statistiques par compagnie
- 📊 **Statistiques détaillées** : Corrélations et distributions

## 📝 Fonctions disponibles

### Data Preparation (`functions/data_prep/`)

- `load_data.py` : Chargement des CSV
- `data_quality.py` : Analyse de qualité des données
- `validate_data.py` : Validation d'intégrité référentielle
- `clean_data.py` : Nettoyage des données
- `enrich_data.py` : Enrichissement (durée, distance, temps)
- `utils.py` : Fonctions utilitaires

### Analysis (`functions/analysis/`)

- `price_analysis.py` : Analyse des prix
- `temporal_analysis.py` : Analyse temporelle
- `visualizations.py` : Fonctions de visualisation
- `statistical_analysis.py` : Analyses statistiques

## 📊 Exemples d'utilisation

### Dans le notebook

```python
from functions.data_prep import load_csv_files, clean_all_data, enrich_all_data
from functions.analysis import analyze_price_distribution, plot_price_vs_distance

# Charger et nettoyer
data = load_csv_files()
data_clean = clean_all_data(data)
data_enriched = enrich_all_data(data_clean)

# Analyser
analyze_price_distribution(data_enriched['tickets'])
plot_price_vs_distance(data_enriched['tickets'])
```

## 📈 Résultats

Les données nettoyées et enrichies sont sauvegardées dans `data/processed/` :
- `tickets.csv` : Tickets avec durée, distance, caractéristiques temporelles
- `cities.csv` : Informations sur les villes
- `stations.csv` : Informations sur les stations
- `providers.csv` : Informations sur les compagnies

