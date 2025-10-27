"""Module pour analyser les caractéristiques temporelles des trajets."""

import pandas as pd
import numpy as np


def analyze_temporal_distribution(df: pd.DataFrame) -> dict:
    """
    Analyse la distribution temporelle des trajets.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi avec les colonnes temporelles
        
    Returns
    -------
    dict
        Résultats de l'analyse
    """
    results = {}
    
    # Analyse par heure
    results['hour_distribution'] = df['o_hour'].value_counts().sort_index()
    
    # Analyse par jour de la semaine
    results['day_distribution'] = df['o_day_of_week'].value_counts()
    
    # Analyse par mois
    results['month_distribution'] = df['o_month'].value_counts().sort_index()
    
    # Analyse par saison
    results['season_distribution'] = df['o_season'].value_counts().sort_index()
    
    print("\n📅 DISTRIBUTION TEMPORELLE DES TRAJETS:")
    print(f"\n  Par heure de départ:")
    print(results['hour_distribution'].head(10))
    print(f"\n  Par jour de la semaine:")
    print(results['day_distribution'])
    
    return results


def analyze_duration_by_time(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyse la durée moyenne des trajets par caractéristique temporelle.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
        
    Returns
    -------
    pd.DataFrame
        Durée moyenne par caractéristique
    """
    results = {}
    
    # Durée par jour de la semaine
    results['duration_by_weekday'] = df.groupby('o_day_of_week')['duration_minutes'].mean().sort_values(ascending=False)
    
    # Durée par heure de départ
    results['duration_by_hour'] = df.groupby('o_hour')['duration_minutes'].mean()
    
    print("\n⏱️ DURÉE MOYENNE PAR JOUR:")
    print(results['duration_by_weekday'])
    
    return results


def find_peak_hours(df: pd.DataFrame, n: int = 10) -> pd.Series:
    """
    Trouve les heures de pointe.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    n : int
        Nombre d'heures à afficher
        
    Returns
    -------
    pd.Series
        Top heures par nombre de trajets
    """
    peak_hours = df['o_hour'].value_counts().head(n).sort_index()
    
    print(f"\n⏰ TOP {n} HEURES DE POINTE:")
    for hour, count in peak_hours.items():
        print(f"  {hour}h: {count} trajets")
    
    return peak_hours


def analyze_by_season(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyse des trajets par saison.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
        
    Returns
    -------
    pd.DataFrame
        Statistiques par saison
    """
    season_names = {1: 'Hiver', 2: 'Printemps', 3: 'Été', 4: 'Automne'}
    
    stats = df.groupby('o_season').agg({
        'duration_minutes': 'mean',
        'price_in_cents': 'mean',
        'distance_km': 'mean'
    })
    
    stats.index = [season_names.get(i, i) for i in stats.index]
    
    print("\n🍂 ANALYSE PAR SAISON:")
    print(stats)
    
    return stats

