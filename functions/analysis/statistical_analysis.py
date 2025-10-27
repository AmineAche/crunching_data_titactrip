"""Module pour les analyses statistiques des données."""

import pandas as pd
import numpy as np


def get_summary_statistics(df: pd.DataFrame) -> dict:
    """
    Génère des statistiques sommaires sur le DataFrame.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi des tickets
        
    Returns
    -------
    dict
        Dictionnaire avec toutes les statistiques
    """
    results = {}
    
    results['total_trips'] = len(df)
    results['avg_duration'] = df['duration_minutes'].mean()
    results['avg_price'] = df['price_in_cents'].mean()
    results['avg_distance'] = df['distance_km'].mean()
    results['unique_cities'] = pd.concat([df['o_city'], df['d_city']]).nunique()
    results['unique_companies'] = df['company'].nunique()
    
    print("\n📊 STATISTIQUES SOMMAIRES:")
    print(f"  Total de trajets: {results['total_trips']:,}")
    print(f"  Durée moyenne: {results['avg_duration']:.1f} minutes")
    print(f"  Prix moyen: {results['avg_price']:.2f} centimes")
    print(f"  Distance moyenne: {results['avg_distance']:.2f} km")
    print(f"  Villes uniques: {results['unique_cities']}")
    print(f"  Compagnies uniques: {results['unique_companies']}")
    
    return results


def analyze_route_popularity(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Analyse les routes les plus populaires.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    n : int
        Nombre de routes à afficher
        
    Returns
    -------
    pd.DataFrame
        Top routes par nombre de trajets
    """
    # Créer une colonne route
    df['route'] = df['o_city'].astype(str) + ' → ' + df['d_city'].astype(str)
    
    route_stats = df.groupby('route').agg({
        'id': 'count',
        'price_in_cents': 'mean',
        'duration_minutes': 'mean',
        'distance_km': 'mean'
    }).rename(columns={'id': 'count'})
    
    route_stats = route_stats.sort_values('count', ascending=False).head(n)
    
    print(f"\n🚌 TOP {n} ROUTES LES PLUS POPULAIRES:")
    
    return route_stats


def analyze_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyse la corrélation entre les variables numériques.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
        
    Returns
    -------
    pd.DataFrame
        Matrice de corrélation
    """
    numeric_cols = ['duration_minutes', 'distance_km', 'price_in_cents']
    
    corr_matrix = df[numeric_cols].corr()
    
    print("\n🔗 MATRICE DE CORRÉLATION:")
    print(corr_matrix)
    
    return corr_matrix


def find_most_competitive_routes(df: pd.DataFrame, providers_df: pd.DataFrame) -> pd.DataFrame:
    """
    Trouve les routes avec le plus de choix de compagnies.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    providers_df : pd.DataFrame
        DataFrame des providers
        
    Returns
    -------
    pd.DataFrame
        Routes avec nombre de compagnies disponibles
    """
    df['route'] = df['o_city'].astype(str) + ' → ' + df['d_city'].astype(str)
    
    route_competition = df.groupby('route')['company'].nunique().reset_index()
    route_competition.columns = ['route', 'n_companies']
    route_competition = route_competition.sort_values('n_companies', ascending=False)
    
    print("\n🏆 ROUTES LES PLUS COMPÉTITIVES (plus de choix):")
    print(route_competition.head(10))
    
    return route_competition

