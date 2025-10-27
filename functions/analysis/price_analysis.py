"""Module pour analyser les prix des tickets."""

import pandas as pd
import numpy as np


def analyze_price_distribution(df: pd.DataFrame, price_col: str = 'price_in_cents') -> pd.Series:
    """
    Analyse la distribution des prix.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    price_col : str
        Nom de la colonne des prix
        
    Returns
    -------
    pd.Series
        Statistiques descriptives
    """
    stats = df[price_col].describe()
    
    print("\n💰 ANALYSE DE LA DISTRIBUTION DES PRIX:")
    print(f"  Min: {stats['min']:.0f} centimes")
    print(f"  Max: {stats['max']:.0f} centimes")
    print(f"  Moyenne: {stats['mean']:.2f} centimes")
    print(f"  Médiane: {stats['50%']:.2f} centimes")
    print(f"  Écart-type: {stats['std']:.2f} centimes")
    
    return stats


def analyze_prices_by_company(df: pd.DataFrame, providers_df: pd.DataFrame, 
                              top_n: int = 10, price_col: str = 'price_in_cents') -> pd.DataFrame:
    """
    Analyse les prix moyens par compagnie.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    providers_df : pd.DataFrame
        DataFrame des providers
    top_n : int
        Nombre de compagnies à afficher
    price_col : str
        Nom de la colonne des prix
        
    Returns
    -------
    pd.DataFrame
        Prix moyens par compagnie avec informations
    """
    # Calculer le prix moyen et le nombre de trajets par compagnie
    price_by_company = df.groupby('company')[price_col].agg(['mean', 'count']).sort_values('count', ascending=False).head(top_n)
    
    # Joindre avec les infos des providers
    company_info = providers_df[['id', 'name', 'fullname', 'transport_type']].copy()
    price_with_info = price_by_company.merge(company_info, left_index=True, right_on='id')
    
    print(f"\n💰 TOP {top_n} COMPAGNIES PAR VOLUME:")
    print(f"  Compagnies analysées: {len(price_with_info)}")
    
    return price_with_info


def find_cheapest_companies(df: pd.DataFrame, providers_df: pd.DataFrame, 
                            min_trips: int = 50) -> pd.DataFrame:
    """
    Trouve les compagnies les moins chères avec un minimum de trajets.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    providers_df : pd.DataFrame
        DataFrame des providers
    min_trips : int
        Nombre minimum de trajets requis
        
    Returns
    -------
    pd.DataFrame
        Compagnies triées par prix croissant
    """
    # Calculer les statistiques par compagnie
    company_stats = df.groupby('company')[['price_in_cents']].agg(['mean', 'count']).reset_index()
    company_stats.columns = ['company', 'mean_price', 'count']
    
    # Filtrer par nombre minimum de trajets
    company_stats = company_stats[company_stats['count'] >= min_trips]
    
    # Trier par prix croissant
    company_stats = company_stats.sort_values('mean_price', ascending=True)
    
    # Joindre avec les infos des providers
    company_info = providers_df[['id', 'name', 'fullname', 'transport_type']].copy()
    result = company_stats.merge(company_info, left_on='company', right_on='id')
    
    print(f"\n💵 COMPAGNIES LES MOINS CHÈRES (min {min_trips} trajets):")
    print(f"  Compagnies trouvées: {len(result)}")
    
    return result


def analyze_price_per_km(df: pd.DataFrame) -> pd.Series:
    """
    Calcule le prix par kilomètre pour chaque trajet.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi avec distance_km
        
    Returns
    -------
    pd.Series
        Statistiques sur le prix par km
    """
    # Calculer le prix par km
    df['price_per_km'] = df['price_in_cents'] / df['distance_km']
    
    # Statistiques
    stats = df['price_per_km'].describe()
    
    print("\n💵 PRIX PAR KILOMÈTRE:")
    print(f"  Min: {stats['min']:.2f} centimes/km")
    print(f"  Max: {stats['max']:.2f} centimes/km")
    print(f"  Moyenne: {stats['mean']:.2f} centimes/km")
    print(f"  Médiane: {stats['50%']:.2f} centimes/km")
    
    return stats

