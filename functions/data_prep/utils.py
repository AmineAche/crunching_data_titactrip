"""Module utilitaire avec des fonctions d'aide."""

import pandas as pd
import numpy as np
from typing import Optional


def save_cleaned_data(data: dict, output_path: str = "data/processed") -> None:
    """
    Sauvegarde les données nettoyées/enrichies en CSV.
    
    Parameters
    ----------
    data : dict
        Dictionnaire contenant tous les DataFrames
    output_path : str
        Chemin du dossier de sortie
    """
    from pathlib import Path
    
    Path(output_path).mkdir(parents=True, exist_ok=True)
    
    print(f"\n💾 Sauvegarde des données nettoyées dans {output_path}...")
    
    for name, df in data.items():
        filepath = f"{output_path}/{name}.csv"
        df.to_csv(filepath, index=False)
        print(f"  ✓ {name}: {len(df)} lignes → {filepath}")
    
    print("✓ Sauvegarde terminée")


def get_summary_stats(df: pd.DataFrame, numeric_cols: list) -> pd.DataFrame:
    """
    Génère des statistiques descriptives pour les colonnes numériques.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à analyser
    numeric_cols : list
        Liste des colonnes numériques
        
    Returns
    -------
    pd.DataFrame
        Statistiques descriptives
    """
    return df[numeric_cols].describe()


def filter_by_condition(df: pd.DataFrame, condition: str, 
                        description: str = "") -> pd.DataFrame:
    """
    Filtre un DataFrame selon une condition.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à filtrer
    condition : str
        Condition à appliquer (ex: "price > 1000")
    description : str
        Description du filtre appliqué
        
    Returns
    -------
    pd.DataFrame
        DataFrame filtré
    """
    df_filtered = df.query(condition)
    
    print(f"Filtre appliqué ({description}): {len(df)} → {len(df_filtered)} lignes")
    
    return df_filtered


def sample_data(df: pd.DataFrame, n: int = 1000, 
                random_state: int = 42) -> pd.DataFrame:
    """
    Échantillonne un DataFrame.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à échantillonner
    n : int
        Nombre d'échantillons
    random_state : int
        Graine aléatoire
        
    Returns
    -------
    pd.DataFrame
        DataFrame échantillonné
    """
    return df.sample(n=min(n, len(df)), random_state=random_state)

