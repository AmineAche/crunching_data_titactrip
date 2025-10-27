"""Module pour charger les données brutes depuis les fichiers CSV."""

import pandas as pd
from pathlib import Path


def load_csv_files(base_path: str = "data/raw") -> dict:
    """
    Charge tous les fichiers CSV depuis le dossier data/raw.
    
    Parameters
    ----------
    base_path : str
        Chemin de base vers le dossier contenant les CSV
        
    Returns
    -------
    dict
        Dictionnaire contenant les DataFrames avec les clés:
        - 'tickets': données de tickets
        - 'cities': données de villes
        - 'stations': données de stations
        - 'providers': données de providers
    """
    path = Path(base_path)
    
    data = {}
    
    # Charger ticket_data.csv
    print("Chargement de ticket_data.csv...")
    data['tickets'] = pd.read_csv(path / 'ticket_data.csv', low_memory=False)
    print(f"✓ Ticket data chargé : {len(data['tickets'])} lignes")
    
    # Charger cities.csv
    print("Chargement de cities.csv...")
    data['cities'] = pd.read_csv(path / 'cities.csv')
    print(f"✓ Cities chargé : {len(data['cities'])} lignes")
    
    # Charger stations.csv
    print("Chargement de stations.csv...")
    data['stations'] = pd.read_csv(path / 'stations.csv')
    print(f"✓ Stations chargé : {len(data['stations'])} lignes")
    
    # Charger providers.csv
    print("Chargement de providers.csv...")
    data['providers'] = pd.read_csv(path / 'providers.csv')
    print(f"✓ Providers chargé : {len(data['providers'])} lignes")
    
    return data


def load_tickets(filepath: str = "data/raw/ticket_data.csv") -> pd.DataFrame:
    """Charge uniquement les données de tickets."""
    return pd.read_csv(filepath, low_memory=False)


def load_cities(filepath: str = "data/raw/cities.csv") -> pd.DataFrame:
    """Charge uniquement les données de villes."""
    return pd.read_csv(filepath)


def load_stations(filepath: str = "data/raw/stations.csv") -> pd.DataFrame:
    """Charge uniquement les données de stations."""
    return pd.read_csv(filepath)


def load_providers(filepath: str = "data/raw/providers.csv") -> pd.DataFrame:
    """Charge uniquement les données de providers."""
    return pd.read_csv(filepath)

