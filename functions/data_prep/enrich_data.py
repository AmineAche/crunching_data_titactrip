"""Module pour enrichir les données avec des informations additionnelles."""

import pandas as pd
import numpy as np
from typing import Union


def add_travel_duration(df: pd.DataFrame, start_col: str = 'departure_ts',
                        end_col: str = 'arrival_ts', output_col: str = 'duration_minutes') -> pd.DataFrame:
    """
    Ajoute une colonne avec la durée du trajet en minutes.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à enrichir
    start_col : str
        Colonne de date de départ
    end_col : str
        Colonne de date d'arrivée
    output_col : str
        Nom de la nouvelle colonne de durée
        
    Returns
    -------
    pd.DataFrame
        DataFrame enrichi avec la colonne de durée
    """
    df_enriched = df.copy()
    
    df_enriched[output_col] = (
        (df_enriched[end_col] - df_enriched[start_col]).dt.total_seconds() / 60
    )
    
    print(f"✓ Durée des trajets calculée")
    
    return df_enriched


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcule la distance en kilomètres entre deux points GPS.
    
    Parameters
    ----------
    lat1, lon1 : float
        Latitude et longitude du point 1
    lat2, lon2 : float
        Latitude et longitude du point 2
        
    Returns
    -------
    float
        Distance en kilomètres
    """
    from math import radians, sin, cos, sqrt, atan2
    
    # Rayon de la Terre en km
    R = 6371.0
    
    # Convertir les degrés en radians
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)
    
    # Différences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Formule de Haversine
    a = sin(dlat/2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    distance = R * c
    
    return distance


def add_distance_column(df: pd.DataFrame, cities_df: pd.DataFrame,
                        distance_col: str = 'distance_km') -> pd.DataFrame:
    """
    Ajoute une colonne avec la distance entre les villes en km.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    cities_df : pd.DataFrame
        DataFrame des villes
    distance_col : str
        Nom de la nouvelle colonne de distance
        
    Returns
    -------
    pd.DataFrame
        DataFrame enrichi avec la colonne de distance
    """
    df_enriched = df.copy()
    
    # Créer un dictionnaire pour accès rapide aux coordonnées
    cities_dict = cities_df.set_index('id').to_dict('index')
    
    distances = []
    for _, row in df_enriched.iterrows():
        o_city_id = row['o_city']
        d_city_id = row['d_city']
        
        try:
            o_lat = cities_dict[o_city_id]['latitude']
            o_lon = cities_dict[o_city_id]['longitude']
            d_lat = cities_dict[d_city_id]['latitude']
            d_lon = cities_dict[d_city_id]['longitude']
            
            if pd.notna(o_lat) and pd.notna(o_lon) and pd.notna(d_lat) and pd.notna(d_lon):
                distance = haversine_distance(o_lat, o_lon, d_lat, d_lon)
            else:
                distance = np.nan
                
        except (KeyError, TypeError):
            distance = np.nan
        
        distances.append(distance)
    
    df_enriched[distance_col] = distances
    
    print(f"✓ Distance calculée pour {df_enriched[distance_col].notna().sum()} trajets")
    
    return df_enriched


def add_time_features(df: pd.DataFrame, date_col: str, prefix: str = '') -> pd.DataFrame:
    """
    Ajoute des caractéristiques temporelles (jour, heure, semaine, etc.).
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à enrichir
    date_col : str
        Nom de la colonne de date
    prefix : str
        Préfixe pour les nouvelles colonnes
        
    Returns
    -------
    pd.DataFrame
        DataFrame enrichi avec les caractéristiques temporelles
    """
    df_enriched = df.copy()
    
    df_enriched[f'{prefix}hour'] = df_enriched[date_col].dt.hour
    df_enriched[f'{prefix}day_of_week'] = df_enriched[date_col].dt.day_name()
    df_enriched[f'{prefix}day_of_month'] = df_enriched[date_col].dt.day
    df_enriched[f'{prefix}week'] = df_enriched[date_col].dt.isocalendar().week
    df_enriched[f'{prefix}month'] = df_enriched[date_col].dt.month
    df_enriched[f'{prefix}quarter'] = df_enriched[date_col].dt.quarter
    df_enriched[f'{prefix}season'] = df_enriched[date_col].dt.month % 12 // 3 + 1
    
    return df_enriched


def join_city_info(df: pd.DataFrame, cities_df: pd.DataFrame, 
                   city_col: str, prefix: str = '') -> pd.DataFrame:
    """
    Joint les informations des villes au DataFrame des tickets.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    cities_df : pd.DataFrame
        DataFrame des villes
    city_col : str
        Colonne contenant l'ID de la ville dans df
    prefix : str
        Préfixe pour les colonnes jointes (ex: 'o_' pour origine)
        
    Returns
    -------
    pd.DataFrame
        DataFrame enrichi avec les informations de villes
    """
    df_enriched = df.copy()
    
    # Préparer les colonnes à joindre
    city_cols = cities_df[['id', 'local_name', 'latitude', 'longitude', 'population']].copy()
    city_cols.columns = [city_col] + [f'{prefix}{col}' for col in city_cols.columns[1:]]
    
    # Renommer la colonne id
    city_cols.rename(columns={city_col: city_col}, inplace=True)
    
    # Joindre
    df_enriched = df_enriched.merge(city_cols, left_on=city_col, right_on=city_col, how='left')
    
    return df_enriched


def enrich_all_data(data: dict) -> dict:
    """
    Enrichit tous les DataFrames avec des informations additionnelles.
    
    Parameters
    ----------
    data : dict
        Dictionnaire contenant tous les DataFrames
        
    Returns
    -------
    dict
        Dictionnaire avec les DataFrames enrichis
    """
    print("\n" + "="*60)
    print("ENRICHISSEMENT DES DONNÉES")
    print("="*60)
    
    data_enriched = {}
    
    # Enrichir tickets
    print("\n📋 Enrichissement des tickets...")
    tickets = data['tickets'].copy()
    
    # Ajouter la durée du trajet
    tickets = add_travel_duration(tickets)
    
    # Ajouter la distance
    tickets = add_distance_column(tickets, data['cities'])
    
    # Ajouter les caractéristiques temporelles pour départ
    tickets = add_time_features(tickets, 'departure_ts', prefix='o_')
    
    # Ajouter les caractéristiques temporelles pour arrivée
    tickets = add_time_features(tickets, 'arrival_ts', prefix='d_')
    
    # Joindre les informations des villes
    tickets = join_city_info(tickets, data['cities'], 'o_city', prefix='o_city_')
    tickets = join_city_info(tickets, data['cities'], 'd_city', prefix='d_city_')
    
    data_enriched['tickets'] = tickets
    print(f"✓ Tickets enrichis: {len(tickets)} lignes")
    
    # Conserver les autres DataFrames tels quels
    data_enriched['cities'] = data['cities']
    data_enriched['stations'] = data['stations']
    data_enriched['providers'] = data['providers']
    
    print("\n✓ Enrichissement terminé")
    
    return data_enriched

