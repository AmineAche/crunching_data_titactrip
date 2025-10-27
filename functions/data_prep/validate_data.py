"""Module pour valider l'intégrité référentielle des données."""

import pandas as pd


def validate_ticket_stations(tickets_df: pd.DataFrame, stations_df: pd.DataFrame) -> dict:
    """
    Valide que les IDs de stations dans tickets existent dans stations.
    
    Parameters
    ----------
    tickets_df : pd.DataFrame
        DataFrame des tickets
    stations_df : pd.DataFrame
        DataFrame des stations
        
    Returns
    -------
    dict
        Statistiques sur les validations
    """
    results = {}
    
    # Vérifier o_station
    valid_o_stations = tickets_df['o_station'].isin(stations_df['id'].dropna())
    invalid_o_stations = tickets_df[~valid_o_stations & tickets_df['o_station'].notna()]
    results['invalid_o_stations'] = len(invalid_o_stations)
    
    # Vérifier d_station
    valid_d_stations = tickets_df['d_station'].isin(stations_df['id'].dropna())
    invalid_d_stations = tickets_df[~valid_d_stations & tickets_df['d_station'].notna()]
    results['invalid_d_stations'] = len(invalid_d_stations)
    
    print("\n🔍 VALIDATION DES STATIONS:")
    print(f"  Stations de départ invalides: {results['invalid_o_stations']}")
    print(f"  Stations d'arrivée invalides: {results['invalid_d_stations']}")
    
    return results


def validate_ticket_cities(tickets_df: pd.DataFrame, cities_df: pd.DataFrame) -> dict:
    """
    Valide que les IDs de villes dans tickets existent dans cities.
    
    Parameters
    ----------
    tickets_df : pd.DataFrame
        DataFrame des tickets
    cities_df : pd.DataFrame
        DataFrame des villes
        
    Returns
    -------
    dict
        Statistiques sur les validations
    """
    results = {}
    
    # Vérifier o_city
    valid_o_cities = tickets_df['o_city'].isin(cities_df['id'].dropna())
    invalid_o_cities = tickets_df[~valid_o_cities & tickets_df['o_city'].notna()]
    results['invalid_o_cities'] = len(invalid_o_cities)
    
    # Vérifier d_city
    valid_d_cities = tickets_df['d_city'].isin(cities_df['id'].dropna())
    invalid_d_cities = tickets_df[~valid_d_cities & tickets_df['d_city'].notna()]
    results['invalid_d_cities'] = len(invalid_d_cities)
    
    print("\n🔍 VALIDATION DES VILLES:")
    print(f"  Villes de départ invalides: {results['invalid_o_cities']}")
    print(f"  Villes d'arrivée invalides: {results['invalid_d_cities']}")
    
    return results


def validate_ticket_companies(tickets_df: pd.DataFrame, providers_df: pd.DataFrame) -> dict:
    """
    Valide que les IDs de compagnies dans tickets existent dans providers.
    
    Parameters
    ----------
    tickets_df : pd.DataFrame
        DataFrame des tickets
    providers_df : pd.DataFrame
        DataFrame des providers
        
    Returns
    -------
    dict
        Statistiques sur les validations
    """
    valid_companies = tickets_df['company'].isin(providers_df['id'].dropna())
    invalid_companies = tickets_df[~valid_companies & tickets_df['company'].notna()]
    
    results = {
        'invalid_companies': len(invalid_companies)
    }
    
    print("\n🔍 VALIDATION DES COMPAGNIES:")
    print(f"  Compagnies invalides: {results['invalid_companies']}")
    
    return results


def validate_all_referential_integrity(data: dict) -> dict:
    """
    Valide l'intégrité référentielle de tous les DataFrames.
    
    Parameters
    ----------
    data : dict
        Dictionnaire contenant tous les DataFrames
        
    Returns
    -------
    dict
        Résultats de toutes les validations
    """
    print("\n" + "="*60)
    print("VALIDATION DE L'INTÉGRITÉ RÉFÉRENTIELLE")
    print("="*60)
    
    tickets = data['tickets']
    cities = data['cities']
    stations = data['stations']
    providers = data['providers']
    
    all_results = {}
    
    # Valider les stations
    all_results['stations'] = validate_ticket_stations(tickets, stations)
    
    # Valider les villes
    all_results['cities'] = validate_ticket_cities(tickets, cities)
    
    # Valider les compagnies
    all_results['companies'] = validate_ticket_companies(tickets, providers)
    
    print("\n✓ Validation terminée")
    
    return all_results

