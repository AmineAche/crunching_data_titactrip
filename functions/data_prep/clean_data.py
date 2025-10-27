"""Module pour nettoyer les données."""

import pandas as pd
import numpy as np


def clean_dates(df: pd.DataFrame, date_cols: list) -> pd.DataFrame:
    """
    Nettoie et convertit les colonnes de dates en datetime.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à nettoyer
    date_cols : list
        Liste des noms de colonnes de dates
        
    Returns
    -------
    pd.DataFrame
        DataFrame avec les dates converties
    """
    df_clean = df.copy()
    
    for col in date_cols:
        df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
    
    return df_clean


def remove_invalid_dates(df: pd.DataFrame, date_cols: list) -> pd.DataFrame:
    """
    Supprime les lignes avec des dates invalides ou incohérentes.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à nettoyer
    date_cols : list
        Liste avec [start_col, end_col]
        
    Returns
    -------
    pd.DataFrame
        DataFrame nettoyé
    """
    df_clean = df.copy()
    
    start_col, end_col = date_cols
    
    # Supprimer les lignes où les dates sont nulles
    df_clean = df_clean.dropna(subset=[start_col, end_col])
    
    # Supprimer les lignes où arrivée < départ
    df_clean = df_clean[df_clean[start_col] <= df_clean[end_col]]
    
    print(f"✓ Nettoyage des dates terminé. {len(df)} → {len(df_clean)} lignes")
    
    return df_clean


def clean_prices(df: pd.DataFrame, price_col: str, min_price: float = 0, 
                 max_price: float = None) -> pd.DataFrame:
    """
    Nettoie les prix en supprimant les valeurs aberrantes.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à nettoyer
    price_col : str
        Nom de la colonne des prix
    min_price : float
        Prix minimum valide (par défaut 0)
    max_price : float
        Prix maximum valide (None pour pas de limite)
        
    Returns
    -------
    pd.DataFrame
        DataFrame nettoyé
    """
    df_clean = df.copy()
    
    # Supprimer les valeurs nulles
    initial_count = len(df_clean)
    df_clean = df_clean[df_clean[price_col].notna()]
    
    # Filtrer par prix minimum
    df_clean = df_clean[df_clean[price_col] >= min_price]
    
    # Filtrer par prix maximum si spécifié
    if max_price is not None:
        df_clean = df_clean[df_clean[price_col] <= max_price]
    
    removed = initial_count - len(df_clean)
    print(f"✓ Nettoyage des prix terminé. {removed} lignes supprimées")
    
    return df_clean


def clean_arrays(df: pd.DataFrame, array_cols: list) -> pd.DataFrame:
    """
    Nettoie les colonnes de type array PostgreSQL.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à nettoyer
    array_cols : list
        Liste des noms de colonnes contenant des arrays
        
    Returns
    -------
    pd.DataFrame
        DataFrame avec les arrays nettoyés
    """
    df_clean = df.copy()
    
    for col in array_cols:
        # Convertir les arrays en listes Python
        df_clean[col] = df_clean[col].apply(lambda x: 
            eval(x) if pd.notna(x) and isinstance(x, str) and x.startswith('{') else []
        )
    
    return df_clean


def remove_duplicates(df: pd.DataFrame, subset: list = None, 
                      keep: str = 'first') -> pd.DataFrame:
    """
    Supprime les doublons du DataFrame.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à nettoyer
    subset : list, optional
        Colonnes à considérer pour détecter les doublons
    keep : str
        Conserver 'first', 'last' ou 'none' des doublons
        
    Returns
    -------
    pd.DataFrame
        DataFrame sans doublons
    """
    df_clean = df.drop_duplicates(subset=subset, keep=keep)
    
    removed = len(df) - len(df_clean)
    print(f"✓ {removed} doublons supprimés")
    
    return df_clean


def clean_city_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nettoie les noms de villes pour garder seulement ville, région (optionnelle) et pays simplifié.
    
    Exemple: "Gaillard - Suisse, Genève, Schweiz, Suisse, Svizzera, Svizra" 
              → "Gaillard - Suisse, Genève, Suisse"
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame contenant une colonne 'local_name'
        
    Returns
    -------
    pd.DataFrame
        DataFrame avec les noms nettoyés
    """
    df_clean = df.copy()
    
    def clean_local_name(local_name):
        """Nettoie un nom local de ville."""
        if pd.isna(local_name) or local_name == '':
            return local_name
        
        # Séparer par virgules
        parts = str(local_name).split(',')
        
        if len(parts) == 0:
            return local_name
        
        # Cas spécial : format "Ville - Pays, Région, Pays_multilingue"
        if len(parts) > 2:
            # Prendre la première partie (ville)
            ville = parts[0].strip()
            
            # Garder la région (2ème partie)
            region = parts[1].strip()
            
            # Chercher dans toutes les parties un nom de pays en français
            pays = parts[-1].strip()
            for i, part in enumerate(parts[2:], start=2):  # Chercher à partir de la 3ème partie
                part_clean = part.strip()
                if 'Suisse' in part_clean:
                    pays = 'Suisse'
                    break
                elif 'Belgique' in part_clean:
                    pays = 'Belgique'
                    break
                # Si c'est la dernière partie et qu'on n'a rien trouvé
                if i == len(parts) - 1 and pays:
                    # Garder le dernier pays trouvé
                    break
            
            return f"{ville}, {region}, {pays}"
        
        else:
            # Cas normal : 2 parties seulement
            return local_name
    
    # Appliquer le nettoyage si la colonne 'local_name' existe
    if 'local_name' in df_clean.columns:
        df_clean['local_name'] = df_clean['local_name'].apply(clean_local_name)
    
    return df_clean


def clean_all_data(data: dict) -> dict:
    """
    Nettoie tous les DataFrames.
    
    Parameters
    ----------
    data : dict
        Dictionnaire contenant tous les DataFrames
        
    Returns
    -------
    dict
        Dictionnaire avec les DataFrames nettoyés
    """
    print("\n" + "="*60)
    print("NETTOYAGE DES DONNÉES")
    print("="*60)
    
    data_clean = {}
    
    # Nettoyer tickets
    print("\n📋 Nettoyage des tickets...")
    tickets = data['tickets'].copy()
    
    # Convertir les dates
    tickets = clean_dates(tickets, ['departure_ts', 'arrival_ts', 'search_ts'])
    
    # Supprimer les dates incohérentes
    tickets = remove_invalid_dates(tickets, ['departure_ts', 'arrival_ts'])
    
    # Nettoyer les prix (supprimer les prix négatifs)
    tickets = clean_prices(tickets, 'price_in_cents', min_price=0)
    
    # Nettoyer les arrays
    tickets = clean_arrays(tickets, ['middle_stations', 'other_companies'])
    
    data_clean['tickets'] = tickets
    print(f"✓ Tickets nettoyés: {len(tickets)} lignes")
    
    # Nettoyer cities (supprimer les doublons et nettoyer les noms)
    print("\n📋 Nettoyage des cities...")
    cities = data['cities'].copy()
    cities = remove_duplicates(cities, subset=['id'])
    cities = clean_city_names(cities)  # Nettoyer les noms de villes
    data_clean['cities'] = cities
    print(f"✓ Cities nettoyés: {len(cities)} lignes")
    
    # Nettoyer stations (supprimer les doublons)
    print("\n📋 Nettoyage des stations...")
    stations = data['stations'].copy()
    stations = remove_duplicates(stations, subset=['id'])
    data_clean['stations'] = stations
    print(f"✓ Stations nettoyés: {len(stations)} lignes")
    
    # Nettoyer providers (supprimer les doublons)
    print("\n📋 Nettoyage des providers...")
    providers = data['providers'].copy()
    providers = remove_duplicates(providers, subset=['id'])
    data_clean['providers'] = providers
    print(f"✓ Providers nettoyés: {len(providers)} lignes")
    
    print("\n✓ Nettoyage terminé")
    
    return data_clean

