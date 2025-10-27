"""Module pour créer des visualisations des données."""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np


def plot_price_distribution(df: pd.DataFrame, price_col: str = 'price_in_cents'):
    """
    Visualise la distribution des prix.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    price_col : str
        Nom de la colonne des prix
    """
    plt.figure(figsize=(14, 5))
    
    # Histogramme
    plt.subplot(1, 2, 1)
    df[price_col].hist(bins=50, edgecolor='black')
    plt.xlabel('Prix (centimes)')
    plt.ylabel('Fréquence')
    plt.title('Distribution des prix')
    plt.yscale('log')
    plt.grid(True, alpha=0.3)
    
    # Box plot
    plt.subplot(1, 2, 2)
    df[price_col].plot(kind='box')
    plt.ylabel('Prix (centimes)')
    plt.title('Box plot des prix')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def plot_price_vs_distance(df: pd.DataFrame, max_distance: float = None):
    """
    Visualise le prix en fonction de la distance.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    max_distance : float, optional
        Distance maximale à afficher
    """
    valid_data = df[['price_in_cents', 'distance_km']].dropna()
    
    plt.figure(figsize=(14, 5))
    
    if max_distance:
        valid_data = valid_data[valid_data['distance_km'] < max_distance]
    
    plt.subplot(1, 2, 1)
    plt.scatter(valid_data['distance_km'], valid_data['price_in_cents'], alpha=0.1, s=1)
    plt.xlabel('Distance (km)')
    plt.ylabel('Prix (centimes)')
    plt.title('Prix vs Distance (tous trajets)' if not max_distance else f'Prix vs Distance (trajets < {max_distance}km)')
    plt.grid(True, alpha=0.3)
    
    # Version avec log pour mieux voir la corrélation
    plt.subplot(1, 2, 2)
    plt.scatter(valid_data['distance_km'], valid_data['price_in_cents'], alpha=0.1, s=1)
    plt.xlabel('Distance (km)')
    plt.ylabel('Prix (centimes)')
    plt.title('Prix vs Distance (log)')
    plt.yscale('log')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def plot_temporal_distribution(df: pd.DataFrame):
    """
    Visualise la distribution temporelle des départs.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    """
    plt.figure(figsize=(14, 5))
    
    plt.subplot(1, 2, 1)
    df['o_hour'].hist(bins=24, edgecolor='black', color='skyblue')
    plt.xlabel('Heure de départ')
    plt.ylabel('Nombre de trajets')
    plt.title('Distribution horaire des départs')
    plt.grid(True, alpha=0.3)
    
    plt.subplot(1, 2, 2)
    df['o_day_of_week'].value_counts().plot(kind='bar', color='lightgreen')
    plt.xlabel('Jour de la semaine')
    plt.ylabel('Nombre de trajets')
    plt.title('Distribution par jour de la semaine')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def plot_top_cities(df: pd.DataFrame, n: int = 20):
    """
    Visualise les top villes de départ et d'arrivée.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    n : int
        Nombre de villes à afficher
    """
    plt.figure(figsize=(15, 5))
    
    # Top villes de départ
    top_origin = df['o_city'].value_counts().head(n)
    
    plt.subplot(1, 2, 1)
    top_origin.plot(kind='barh', color='coral')
    plt.xlabel('Nombre de départs')
    plt.title(f'Top {n} villes de départ')
    plt.grid(True, alpha=0.3)
    
    # Top villes d'arrivée
    top_dest = df['d_city'].value_counts().head(n)
    
    plt.subplot(1, 2, 2)
    top_dest.plot(kind='barh', color='lightblue')
    plt.xlabel('Nombre d\'arrivées')
    plt.title(f'Top {n} villes d\'arrivée')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def plot_duration_analysis(df: pd.DataFrame):
    """
    Visualise l'analyse de la durée des trajets.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame enrichi
    """
    plt.figure(figsize=(14, 5))
    
    plt.subplot(1, 2, 1)
    df['duration_minutes'].hist(bins=50, edgecolor='black', color='plum')
    plt.xlabel('Durée (minutes)')
    plt.ylabel('Fréquence')
    plt.title('Distribution de la durée des trajets')
    plt.grid(True, alpha=0.3)
    
    plt.subplot(1, 2, 2)
    df.groupby('o_day_of_week')['duration_minutes'].mean().sort_values(ascending=False).plot(kind='bar', color='salmon')
    plt.xlabel('Jour de la semaine')
    plt.ylabel('Durée moyenne (minutes)')
    plt.title('Durée moyenne par jour de la semaine')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def plot_company_comparison(df: pd.DataFrame, providers_df: pd.DataFrame, n: int = 10):
    """
    Compare les compagnies par nombre de trajets et prix moyen.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame des tickets
    providers_df : pd.DataFrame
        DataFrame des providers
    n : int
        Nombre de compagnies à afficher
    """
    # Calculer les statistiques
    stats = df.groupby('company')['price_in_cents'].agg(['mean', 'count']).head(n)
    
    plt.figure(figsize=(14, 5))
    
    plt.subplot(1, 2, 1)
    stats['count'].plot(kind='bar', color='teal')
    plt.xlabel('Compagnie')
    plt.ylabel('Nombre de trajets')
    plt.title(f'Top {n} compagnies par volume')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    plt.subplot(1, 2, 2)
    stats['mean'].plot(kind='bar', color='orange')
    plt.xlabel('Compagnie')
    plt.ylabel('Prix moyen (centimes)')
    plt.title('Prix moyen des top compagnies')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

