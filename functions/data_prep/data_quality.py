"""Module pour analyser la qualité des données."""

import pandas as pd
import numpy as np


def get_data_quality_report(df: pd.DataFrame, df_name: str = "Dataset") -> pd.DataFrame:
    """
    Génère un rapport de qualité des données.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à analyser
    df_name : str
        Nom du dataset pour le rapport
        
    Returns
    -------
    pd.DataFrame
        Rapport de qualité avec colonnes:
        - column: nom de la colonne
        - dtype: type de données
        - total_rows: nombre total de lignes
        - null_count: nombre de valeurs nulles
        - null_percent: pourcentage de valeurs nulles
        - unique_values: nombre de valeurs uniques
    """
    report = []
    
    for col in df.columns:
        null_count = df[col].isna().sum()
        total_rows = len(df)
        
        report.append({
            'column': col,
            'dtype': str(df[col].dtype),
            'total_rows': total_rows,
            'null_count': null_count,
            'null_percent': round((null_count / total_rows) * 100, 2),
            'unique_values': df[col].nunique()
        })
    
    report_df = pd.DataFrame(report)
    print(f"\n{'='*60}")
    print(f"RAPPORT DE QUALITÉ : {df_name}")
    print(f"{'='*60}")
    print(report_df.to_string(index=False))
    
    return report_df


def check_missing_values(df: pd.DataFrame, threshold: float = 0.0) -> dict:
    """
    Identifie les colonnes avec des valeurs manquantes.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à analyser
    threshold : float
        Seuil minimum de valeurs manquantes pour signaler
        
    Returns
    -------
    dict
        Dictionnaire avec colonnes ayant des valeurs manquantes
    """
    missing = {}
    
    for col in df.columns:
        null_count = df[col].isna().sum()
        null_percent = (null_count / len(df)) * 100
        
        if null_percent > threshold:
            missing[col] = {
                'count': null_count,
                'percent': round(null_percent, 2)
            }
    
    if missing:
        print("\n⚠️  VALEURS MANQUANTES:")
        for col, info in missing.items():
            print(f"  {col}: {info['count']} ({info['percent']}%)")
    else:
        print("\n✓ Aucune valeur manquante")
    
    return missing


def check_duplicates(df: pd.DataFrame, subset: list = None) -> int:
    """
    Compte le nombre de doublons dans le DataFrame.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame à analyser
    subset : list, optional
        Colonnes à considérer pour détecter les doublons
        
    Returns
    -------
    int
        Nombre de doublons
    """
    if subset is None:
        duplicates = df[df.duplicated()]
    else:
        duplicates = df[df.duplicated(subset=subset)]
    
    count = len(duplicates)
    
    if count > 0:
        print(f"\n⚠️  Doublons détectés: {count}")
    else:
        print("\n✓ Aucun doublon")
    
    return count


def check_date_coherence(df: pd.DataFrame, date_cols: list) -> pd.DataFrame:
    """
    Vérifie la cohérence des dates (départ < arrivée).
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame contenant les colonnes de dates
    date_cols : list
        Liste des colonnes de dates à vérifier [start_col, end_col]
        
    Returns
    -------
    pd.DataFrame
        DataFrame avec une nouvelle colonne 'date_check' indiquant
        si les dates sont cohérentes
    """
    start_col, end_col = date_cols
    df[date_cols[0]] = pd.to_datetime(df[start_col])
    df[date_cols[1]] = pd.to_datetime(df[end_col])
    
    # Créer une colonne pour la cohérence
    df['date_check'] = df[start_col] <= df[end_col]
    
    issues = df[~df['date_check']]
    
    if len(issues) > 0:
        print(f"\n⚠️  Incohérences de dates détectées: {len(issues)}")
    else:
        print("\n✓ Toutes les dates sont cohérentes")
    
    return df


def check_price_distribution(df: pd.DataFrame, price_col: str) -> dict:
    """
    Analyse la distribution des prix.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame contenant les prix
    price_col : str
        Nom de la colonne des prix
        
    Returns
    -------
    dict
        Statistiques sur les prix
    """
    stats = {
        'count': df[price_col].count(),
        'mean': df[price_col].mean(),
        'median': df[price_col].median(),
        'min': df[price_col].min(),
        'max': df[price_col].max(),
        'std': df[price_col].std()
    }
    
    print(f"\n📊 DISTRIBUTION DES PRIX ({price_col}):")
    print(f"  Min: {stats['min']}")
    print(f"  Max: {stats['max']}")
    print(f"  Moyenne: {stats['mean']:.2f}")
    print(f"  Médiane: {stats['median']:.2f}")
    print(f"  Écart-type: {stats['std']:.2f}")
    
    return stats

