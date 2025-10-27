"""Dashboard Streamlit pour l'analyse des données TicTacTrip."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from scipy.stats import linregress
import functions.data_prep as data_prep

# Configuration de la page
st.set_page_config(
    page_title="TicTacTrip Analytics",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
    <style>
    .main-title {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

def translate_country_to_french(country_name):
    """Traduit le nom du pays en français."""
    if pd.isna(country_name) or country_name == '':
        return ''
    
    country_mapping = {
        # Format anglais
        'France': 'France',
        'United Kingdom': 'Royaume-Uni',
        'Germany': 'Allemagne',
        'Spain': 'Espagne',
        'Italy': 'Italie',
        'Netherlands': 'Pays-Bas',
        'Belgium': 'Belgique',
        'België': 'Belgique',
        'Belgien': 'Belgique',
        'Polska': 'Pologne',
        'Czech Republic': 'République tchèque',
        'Austria': 'Autriche',
        'Switzerland': 'Suisse',
        'Portugal': 'Portugal',
        'Greece': 'Grèce',
        'Romania': 'Roumanie',
        'Hungary': 'Hongrie',
        'Sweden': 'Suède',
        'Norway': 'Norvège',
        'Denmark': 'Danemark',
        'Finland': 'Finlande',
        'Ireland': 'Irlande',
        'United States of America': 'États-Unis',
        'USA': 'États-Unis',
        'Slovenia': 'Slovénie',
        'Slovenija': 'Slovénie',
        'Croatia': 'Croatie',
        'Bulgaria': 'Bulgarie',
        'Serbia': 'Serbie',
        'Slovakia': 'Slovaquie',
        'Lithuania': 'Lituanie',
        'Latvia': 'Lettonie',
        'Estonia': 'Estonie',
        'Luxembourg': 'Luxembourg',
        # Allemand
        'Deutschland': 'Allemagne',
        'Schweiz': 'Suisse',
        
        # Espagnol
        'España': 'Espagne',
        
        # Italien
        'Italia': 'Italie',
        
        # Néerlandais
        'Nederland': 'Pays-Bas',
        
        # Roumain
        'România': 'Roumanie',
        
        # Tchèque
        'Česko': 'République tchèque',
        
        # Slovaque
        'Slovensko': 'Slovaquie',
        
        # Serbe
        'Србија': 'Serbie',
    }
    return country_mapping.get(country_name, country_name)

@st.cache_data
def load_processed_data():
    """Charge les données traitées en cache."""
    try:
        data = {}
        data_path = Path("data/processed")
        
        data['tickets'] = pd.read_csv(data_path / 'tickets.csv')
        data['cities'] = pd.read_csv(data_path / 'cities.csv')
        data['stations'] = pd.read_csv(data_path / 'stations.csv')
        data['providers'] = pd.read_csv(data_path / 'providers.csv')
        
        # Convertir les dates
        data['tickets']['departure_ts'] = pd.to_datetime(data['tickets']['departure_ts'])
        data['tickets']['arrival_ts'] = pd.to_datetime(data['tickets']['arrival_ts'])
        
        # Convertir prix en euros
        data['tickets']['prix_euros'] = data['tickets']['price_in_cents'] / 100
        
        # Convertir durée en heures
        data['tickets']['duree_heures'] = data['tickets']['duration_minutes'] / 60
        
        # Joindre les noms de villes et nettoyer pour garder juste ville + pays
        cities_dict = data['cities'].set_index('id')[['local_name']].to_dict()['local_name']
        
        def clean_city_name(city_name):
            """Extrait seulement la ville et le pays (première et dernière partie)."""
            if pd.isna(city_name) or city_name == '':
                return ''
            parts = str(city_name).split(',')
            if len(parts) >= 2:
                ville = parts[0].strip()
                pays = parts[-1].strip()
                
                # Cas spéciaux : si le pays contient "Suisse" ou "Belgique", ne garder que ça
                if 'Suisse' in pays:
                    pays = 'Suisse'
                elif 'Belgique' in pays:
                    pays = 'Belgique'
                
                return f"{ville}, {pays}"
            return str(city_name).strip()
        
        # Appliquer le nettoyage aux noms de villes
        cities_dict_cleaned = {k: clean_city_name(v) for k, v in cities_dict.items()}
        
        data['tickets']['ville_depart'] = data['tickets']['o_city'].map(cities_dict_cleaned)
        data['tickets']['ville_arrivee'] = data['tickets']['d_city'].map(cities_dict_cleaned)
        
        # Joindre les noms de stations
        stations_dict = data['stations'].set_index('id')[['unique_name']].to_dict()['unique_name']
        data['tickets']['station_depart'] = data['tickets']['o_station'].map(stations_dict)
        data['tickets']['station_arrivee'] = data['tickets']['d_station'].map(stations_dict)
        
        # Joindre le type de transport et le nom de la compagnie
        providers_info = data['providers'].set_index('id')[['transport_type', 'name', 'fullname']].to_dict()
        
        data['tickets']['type_transport_en'] = data['tickets']['company'].map(providers_info['transport_type'])
        data['tickets']['compagnie_nom'] = data['tickets']['company'].map(providers_info['name'])
        data['tickets']['compagnie_fullname'] = data['tickets']['company'].map(providers_info['fullname'])
        
        # Remplacer NaN par un nom générique si manquant
        data['tickets']['compagnie_nom'] = data['tickets']['compagnie_nom'].fillna('Inconnue')
        data['tickets']['compagnie_fullname'] = data['tickets']['compagnie_fullname'].fillna('Compagnie inconnue')
        
        # Traduire les types de transport en français
        transport_map = {
            'bus': 'Bus',
            'train': 'Train',
            'car': 'Voiture',
            'carpooling': 'Covoiturage',
            'ferry': 'Bac',
            'flight': 'Avion',
            'coach': 'Car'
        }
        data['tickets']['type_transport'] = data['tickets']['type_transport_en'].map(transport_map).fillna(data['tickets']['type_transport_en'])
        
        # Créer la colonne prix_par_km pour toutes les pages
        data['tickets']['prix_par_km'] = data['tickets']['prix_euros'] / data['tickets']['distance_km']
        
        # Extraire le pays des noms de villes
        def extract_country(city_name):
            """Extrait le pays d'un nom de ville formaté."""
            if pd.isna(city_name) or city_name == '':
                return ''
            parts = str(city_name).split(',')
            if len(parts) >= 2:
                country = parts[-1].strip()
                
                # Normaliser les noms de pays
                country = country.replace('UK', 'United Kingdom')
                
                return country
            return ''
        
        # Extraire les pays de départ et d'arrivée
        cities_country_dict = data['cities'].set_index('id')['local_name'].to_dict()
        data['tickets']['pays_depart'] = data['tickets']['o_city'].map(cities_country_dict).apply(extract_country)
        data['tickets']['pays_arrivee'] = data['tickets']['d_city'].map(cities_country_dict).apply(extract_country)
        
        # Fonction pour nettoyer et traduire un pays
        def clean_and_translate_country(country_name):
            """Nettoie et traduit un nom de pays."""
            if pd.isna(country_name) or country_name == '':
                return ''
            # Extraire seulement le premier mot en cas de format "X - Y - Z"
            country_name = country_name.split('-')[0].strip() if '-' in str(country_name) else str(country_name).strip()
            # Appliquer la traduction
            return translate_country_to_french(country_name)
        
        # Traduire les noms de pays en français
        data['tickets']['pays_depart_fr'] = data['tickets']['pays_depart'].apply(clean_and_translate_country)
        data['tickets']['pays_arrivee_fr'] = data['tickets']['pays_arrivee'].apply(clean_and_translate_country)
        
        return data
    except Exception as e:
        st.error(f"Erreur lors du chargement des données : {e}")
        return None

def main():
    st.markdown('<h1 class="main-title">Dashboard TicTacTrip</h1>', unsafe_allow_html=True)
    
    # Charger les données
    data = load_processed_data()
    
    if data is None:
        st.error("Impossible de charger les données. Vérifiez que les fichiers existent dans data/processed/")
        return
    
    tickets = data['tickets']
    cities = data['cities']
    providers = data['providers']
    
    # Navigation
    st.sidebar.title("Navigation")
    st.sidebar.markdown("---")
    
    
    if st.sidebar.button("🔄 Reset cache"):
        st.cache_data.clear()
        st.sidebar.success("Cache cleared")
    
    pages = [
        ("Vue d'ensemble", "home"),
        ("Analyse des prix", "price"),
        ("Analyse temporelle", "temp"),
        ("Analyse géographique", "geo"),
        ("Analyse par pays", "country"),
        ("Compagnies", "companies"),
        ("Types de transport", "transport"),
        ("Comparaison de routes", "routes"),
        ("Statistiques", "stats")
    ]
    
    st.sidebar.markdown("**Sections**")
    
    # Créer des boutons de navigation
    current_page = st.sidebar.radio(
        "",
        options=[p[1] for p in pages],
        format_func=lambda x: next(p[0] for p in pages if p[1] == x),
        key="nav_radio"
    )
    
    page = current_page
    
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Total de trajets** : {len(tickets):,}")
    st.sidebar.markdown(f"**Prix moyen** : {tickets['prix_euros'].mean():.2f} €")
    
    # Filtres
    st.sidebar.markdown("---")
    st.sidebar.subheader("Filtres")
    
    # Filtre par type de transport
    all_transports = tickets['type_transport'].unique().tolist()
    selected_transports = st.sidebar.multiselect(
        "Type de transport",
        options=all_transports,
        default=all_transports,
        key="filter_transport"
    )
    
    # Filtre par prix
    price_min = float(tickets['prix_euros'].min())
    price_max = float(tickets['prix_euros'].max())
    price_range = st.sidebar.slider(
        "Plage de prix (€)",
        min_value=int(price_min),
        max_value=int(price_max),
        value=(int(price_min), int(price_max)),
        key="filter_price"
    )
    
    # Filtre par pays
    all_countries = sorted(tickets['pays_depart_fr'].dropna().unique().tolist())
    selected_countries = st.sidebar.multiselect(
        "Pays",
        options=all_countries,
        default=[],
        key="filter_country"
    )
    
    # Appliquer les filtres
    filtered_tickets = tickets.copy()
    
    if selected_transports:
        filtered_tickets = filtered_tickets[filtered_tickets['type_transport'].isin(selected_transports)]
    
    filtered_tickets = filtered_tickets[
        (filtered_tickets['prix_euros'] >= price_range[0]) &
        (filtered_tickets['prix_euros'] <= price_range[1])
    ]
    
    if selected_countries:
        filtered_tickets = filtered_tickets[filtered_tickets['pays_depart_fr'].isin(selected_countries)]
    
    st.sidebar.markdown(f"**{len(filtered_tickets):,}** trajets après filtres")
    
    # ==================== PAGE VUE D'ENSEMBLE ====================
    if page == "home":
        st.header("Vue d'ensemble des données")
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total de trajets", f"{len(filtered_tickets):,}")
        
        with col2:
            st.metric("Villes desservies", f"{cities['id'].nunique():,}")
        
        with col3:
            st.metric("Compagnies", f"{providers['id'].nunique():,}")
        
        with col4:
            st.metric("Prix moyen", f"{filtered_tickets['prix_euros'].mean():.2f} €")
        
        # Graphiques principaux
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Distribution des prix")
            fig = px.histogram(
                filtered_tickets, 
                x='prix_euros',
                nbins=50,
                labels={'prix_euros': 'Prix en euros (€)'},
                title="Fréquence de distribution des prix de tous les tickets"
            )
            fig.update_traces(
                hovertemplate='<b>Prix:</b> %{x:.2f} €<br><b>Nombre de trajets:</b> %{y}<extra></extra>'
            )
            fig.update_layout(height=400)
            fig.update_xaxes(title="Prix (€)")
            fig.update_yaxes(title="Nombre de trajets")
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Prix concentrés entre 10€ et 60€ pour la majorité des trajets. Les prix plus élevés correspondent aux longues distances.")
        
        with col2:
            st.subheader("Distribution de la durée")
            fig = px.histogram(
                filtered_tickets,
                x='duree_heures',
                nbins=50,
                labels={'duree_heures': 'Durée en heures (h)'},
                title="Fréquence de distribution de la durée de tous les trajets"
            )
            fig.update_traces(
                hovertemplate='<b>Durée:</b> %{x:.1f} heures<br><b>Nombre de trajets:</b> %{y}<extra></extra>'
            )
            fig.update_layout(height=400)
            fig.update_xaxes(title="Durée (heures)")
            fig.update_yaxes(title="Nombre de trajets")
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Majorité des trajets sous 10h, concentrés entre 2-20h.")
        
        # Répartition par type de transport
        st.subheader("Répartition par type de transport")
        transport_counts = filtered_tickets['type_transport'].value_counts()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                values=transport_counts.values,
                names=transport_counts.index,
                title="Proportion des trajets par mode de transport",
                hover_data=[transport_counts.index],
                labels={'value': 'Nombre de trajets'}
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{label}<br><b>Nombre:</b> %{value} trajets<br><b>Pourcentage:</b> %{percent}<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                x=transport_counts.index,
                y=transport_counts.values,
                labels={'x': 'Type de transport', 'y': 'Nombre de trajets'},
                title="Nombre total de trajets par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Nombre de trajets:</b> %{y}<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("""
            **Analyse** : Le mode de transport dominant est clairement le **Bus**, qui représente 
            la grande majorité des trajets disponibles. Ce mode de transport offre une alternative 
            économique pour les déplacements inter-villes.
            """)
        
        # Top routes
        st.subheader("Routes les plus populaires")
        tickets['route_nom'] = tickets['ville_depart'] + ' → ' + tickets['ville_arrivee']
        route_counts = tickets['route_nom'].value_counts().head(10)
        
        fig = px.bar(
            x=route_counts.values,
            y=route_counts.index,
            orientation='h',
            labels={'x': 'Nombre de trajets', 'y': 'Route'},
            title="Top 10 routes les plus populaires"
        )
        fig.update_traces(
            hovertemplate='<b>Route:</b> %{y}<br><b>Nombre de trajets:</b> %{x}<extra></extra>'
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
        **Analyse** : Ces routes montrent les connexions les plus fréquentées du réseau. 
        Les routes les plus populaires sont généralement entre les grandes villes européennes, 
        témoignant de la demande pour des déplacements réguliers sur ces trajets.
        """)
    
    # ==================== PAGE ANALYSE DES PRIX ====================
    elif page == "price":
        st.header("💰 Analyse des prix")
        
        # Statistiques des prix
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Prix minimum", f"{tickets['prix_euros'].min():.2f} €")
        
        with col2:
            st.metric("Prix maximum", f"{tickets['prix_euros'].max():.2f} €")
        
        with col3:
            st.metric("Prix médian", f"{tickets['prix_euros'].median():.2f} €")
        
        # Prix vs Distance
        st.subheader("Relation entre le prix et la distance parcourue")
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.scatter(
                tickets,
                x='distance_km',
                y='prix_euros',
                color='type_transport',
                labels={'distance_km': 'Distance en kilomètres (km)', 'prix_euros': 'Prix en euros (€)'},
                title="Corrélation prix/distance selon le type de transport",
                opacity=0.3,
                hover_data={'type_transport': True, 'ville_depart': True, 'ville_arrivee': True, 'distance_km': ':.1f', 'prix_euros': ':.2f'}
            )
            fig.update_traces(
                hovertemplate='<b>Départ:</b> %{customdata[1]}<br><b>Arrivée:</b> %{customdata[2]}<br><b>Distance:</b> %{x:.1f} km<br><b>Prix:</b> %{y:.2f} €<br><b>Mode:</b> %{customdata[0]}<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Prix par compagnie (top 10)
            top_companies = tickets['company'].value_counts().head(10).index
            tickets_filtered = tickets[tickets['company'].isin(top_companies)]
            
            price_by_company = tickets_filtered.groupby('company').agg({
                'prix_euros': 'mean',
                'type_transport': 'first',
                'compagnie_fullname': 'first'
            }).reset_index()
            price_by_company = price_by_company.sort_values('prix_euros')
            
            fig = px.bar(
                x=price_by_company['prix_euros'].values,
                y=price_by_company['compagnie_fullname'].values,
                color=price_by_company['type_transport'],
                orientation='h',
                labels={'x': 'Prix moyen en euros (€)', 'y': 'Compagnie', 'color': 'Type de transport'},
                title="Prix moyen par compagnie (top 10) avec distinction du type de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Compagnie:</b> %{y}<br><b>Prix moyen:</b> %{x:.2f} €<br><b>Mode:</b> %{customdata[0]}<extra></extra>',
                customdata=price_by_company[['type_transport']].values
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("""
            **Analyse** : Le nuage de points montre une corrélation positive entre distance et prix. 
            Les trajets les plus longs coûtent généralement plus cher. Les compagnies sont colorées 
            par type de transport, permettant de distinguer l'offre selon le mode.
            """)
        
        # Distribution des prix par transport type
        st.subheader("Analyse comparative des prix selon le mode de transport")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.box(
                tickets,
                x='type_transport',
                y='prix_euros',
                color='type_transport',
                labels={'type_transport': 'Mode de transport', 'prix_euros': 'Prix en euros (€)'},
                title="Distribution et dispersion des prix par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Prix:</b> %{y:.2f} €<extra></extra>'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Statistiques par type de transport
            stats_by_type = tickets.groupby('type_transport')['prix_euros'].agg(['mean', 'median', 'std']).reset_index()
            stats_by_type.columns = ['Type de transport', 'Prix moyen (€)', 'Prix médian (€)', 'Écart-type (€)']
            
            fig = px.bar(
                stats_by_type,
                x='Type de transport',
                y='Prix moyen (€)',
                color='Type de transport',
                labels={'Type de transport': 'Mode de transport', 'Prix moyen (€)': 'Prix moyen en euros (€)'},
                title="Prix moyen par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Prix moyen:</b> %{y:.2f} €<extra></extra>'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(stats_by_type, use_container_width=True)
        st.markdown("""
        **Analyse** : Cette comparaison révèle les différences de prix entre les modes de transport. 
        Les **Trains** et **Bus** proposent généralement des prix plus bas et plus homogènes, tandis que 
        le **Covoiturage** peut offrir des tarifs très variables selon la demande et la destination.
        """)
        
        # Prix par km
        st.subheader("Coût au kilomètre selon le type de transport")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.histogram(
                tickets,
                x='prix_par_km',
                nbins=50,
                color='type_transport',
                labels={'prix_par_km': 'Coût par kilomètre (€/km)'},
                title="Distribution du coût par kilomètre selon le mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Coût/km:</b> %{x:.2f} €/km<br><b>Nombre:</b> %{y} trajets<extra></extra>'
            )
            fig.update_layout(height=400)
            fig.update_xaxes(title="Coût par kilomètre (€/km)")
            fig.update_yaxes(title="Nombre de trajets")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Prix par km par type de transport
            prix_km_by_type = tickets.groupby('type_transport')['prix_par_km'].mean().sort_values()
            
            fig = px.bar(
                x=prix_km_by_type.values,
                y=prix_km_by_type.index,
                orientation='h',
                color=prix_km_by_type.index,
                labels={'x': 'Coût moyen par km (€/km)', 'y': 'Mode de transport'},
                title="Coût moyen par kilomètre selon le mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{y}<br><b>Coût moyen:</b> %{x:.2f} €/km<extra></extra>'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("""
            **Analyse** : Le coût au kilomètre permet de comparer l'efficacité prix des différents modes. 
            Le **Bus** offre généralement le meilleur rapport prix/distance, suivi de près par le **Train**. 
            Le **Covoiturage** peut être compétitif pour les courtes distances.
            """)
    
    # ==================== PAGE ANALYSE TEMPORELLE ====================
    elif page == "temp":
        st.header("Analyse temporelle")
        
        # Distribution par jour de la semaine
        col1, col2 = st.columns(2)
        
        with col1:
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_map_fr = {
                'Monday': 'Lundi', 'Tuesday': 'Mardi', 'Wednesday': 'Mercredi', 
                'Thursday': 'Jeudi', 'Friday': 'Vendredi', 'Saturday': 'Samedi', 'Sunday': 'Dimanche'
            }
            day_counts = tickets['o_day_of_week'].value_counts().reindex(day_order)
            day_counts.index = day_counts.index.map(day_map_fr)
            
            fig = px.bar(
                x=day_counts.index,
                y=day_counts.values,
                labels={'x': 'Jour de la semaine', 'y': 'Nombre de trajets'},
                title="Nombre de trajets par jour de la semaine"
            )
            fig.update_traces(
                hovertemplate='<b>Jour:</b> %{x}<br><b>Nombre:</b> %{y} trajets<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            hour_counts = tickets['o_hour'].value_counts().sort_index()
            
            fig = px.bar(
                x=hour_counts.index,
                y=hour_counts.values,
                labels={'x': 'Heure de départ', 'y': 'Nombre de trajets'},
                title="Nombre de trajets par heure de départ"
            )
            fig.update_traces(
                hovertemplate='<b>Heure:</b> %{x}h<br><b>Nombre:</b> %{y} trajets<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("""
            **Analyse** : La distribution temporelle montre une préférence pour les départs en début de journée 
            et une activité plus faible en soirée. Les week-ends présentent une demande similaire aux jours de semaine.
            """)
        
        # Durée moyenne par jour
        st.subheader("Durée moyenne des trajets par jour de la semaine")
        duration_by_day = tickets.groupby('o_day_of_week')['duree_heures'].mean().reindex(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])
        duration_by_day.index = duration_by_day.index.map(day_map_fr)
        
        fig = px.bar(
            x=duration_by_day.index,
            y=duration_by_day.values,
            labels={'x': 'Jour de la semaine', 'y': 'Durée moyenne (heures)'},
            title="Durée moyenne par jour de la semaine"
        )
        fig.update_traces(
            hovertemplate='<b>Jour:</b> %{x}<br><b>Durée moyenne:</b> %{y:.1f} heures<extra></extra>'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
        **Analyse** : Cette répartition révèle des différences dans la durée moyenne selon les jours. 
        Les week-ends peuvent avoir des temps de trajet légèrement différents en raison d'une moindre 
        circulation ou de différences dans les horaires des services.
        """)
        
        # Saisonnalité
        st.subheader("Distribution par saison")
        season_map = {1: 'Hiver', 2: 'Printemps', 3: 'Été', 4: 'Automne'}
        tickets['season_name'] = tickets['o_season'].map(season_map)
        
        col1, col2 = st.columns(2)
        
        with col1:
            season_counts = tickets['season_name'].value_counts()
            fig = px.pie(
                values=season_counts.values,
                names=season_counts.index,
                title="Répartition par saison"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            season_stats = tickets.groupby('season_name').agg({
                'duree_heures': 'mean',
                'prix_euros': 'mean',
                'distance_km': 'mean'
            })
            season_stats.columns = ['Durée moyenne (h)', 'Prix moyen (€)', 'Distance moyenne (km)']
            
            fig = px.bar(
                season_stats,
                barmode='group',
                labels={'value': 'Valeur moyenne', 'index': 'Saison'},
                title="Statistiques moyennes par saison"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            st.dataframe(season_stats, use_container_width=True)
        st.caption("L'été et le printemps montrent généralement des prix plus élevés en raison de la demande touristique.")
        
        # NOUVELLE SECTION : Tendances temporelles
        st.markdown("---")
        st.subheader("Évolution des prix dans le temps")
        
        # Créer les colonnes temporelles si elles n'existent pas déjà
        filtered_tickets = filtered_tickets.copy()
        filtered_tickets['departure_date'] = pd.to_datetime(filtered_tickets['departure_ts'], errors='coerce').dt.date
        filtered_tickets['departure_month'] = pd.to_datetime(filtered_tickets['departure_ts'], errors='coerce').dt.to_period('M')
        
        # Ajouter season_name si elle n'existe pas
        if 'season_name' not in filtered_tickets.columns:
            season_map = {1: 'Hiver', 2: 'Printemps', 3: 'Été', 4: 'Automne'}
            filtered_tickets['season_name'] = filtered_tickets['o_season'].map(season_map)
        
        # Évolution des prix par mois
        col1, col2 = st.columns(2)
        
        with col1:
            # Prix moyen par mois
            monthly_prices = filtered_tickets.groupby('departure_month')['prix_euros'].mean().reset_index()
            monthly_prices['departure_month'] = monthly_prices['departure_month'].astype(str)
            
            fig = px.line(
                monthly_prices,
                x='departure_month',
                y='prix_euros',
                labels={'departure_month': 'Mois', 'prix_euros': 'Prix moyen (€)'},
                title="Évolution du prix moyen par mois",
                markers=True
            )
            fig.update_traces(
                hovertemplate='<b>Mois:</b> %{x}<br><b>Prix moyen:</b> %{y:.2f} €<extra></extra>'
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Volume de trajets par mois
            monthly_volume = filtered_tickets.groupby('departure_month').size().reset_index(name='count')
            monthly_volume['departure_month'] = monthly_volume['departure_month'].astype(str)
            
            fig = px.bar(
                monthly_volume,
                x='departure_month',
                y='count',
                labels={'departure_month': 'Mois', 'count': 'Nombre de trajets'},
                title="Volume de trajets par mois"
            )
            fig.update_traces(
                hovertemplate='<b>Mois:</b> %{x}<br><b>Nombre:</b> %{y} trajets<extra></extra>'
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        st.caption("Analyse des tendances mensuelles pour identifier les périodes de forte demande et les variations de prix.")
        
        # Saisonnalité des prix
        st.subheader("Saisonnalité des prix")
        
        season_prices = filtered_tickets.groupby('season_name')['prix_euros'].agg(['mean', 'std']).reset_index()
        season_prices.columns = ['Saison', 'Prix moyen (€)', 'Écart-type (€)']
        
        fig = px.bar(
            season_prices,
            x='Saison',
            y='Prix moyen (€)',
            error_y='Écart-type (€)',
            labels={'Saison': 'Saison', 'Prix moyen (€)': 'Prix moyen (€)'},
            title="Prix moyens par saison avec variabilité",
            category_orders={'Saison': ['Hiver', 'Printemps', 'Été', 'Automne']}
        )
        fig.update_traces(
            hovertemplate='<b>Saison:</b> %{x}<br><b>Prix moyen:</b> %{y:.2f} €<br><b>± Écart-type:</b> %{customdata:.2f} €<extra></extra>',
            customdata=season_prices['Écart-type (€)']
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        # Prédiction simple : tendance linéaire
        st.subheader("Tendance des prix")
        
        # Créer un index temporel pour la régression
        monthly_prices_sorted = monthly_prices.sort_values('departure_month').copy()
        monthly_prices_sorted['month_index'] = range(len(monthly_prices_sorted))
        
        # Régression linéaire simple
        slope, intercept, r_value, p_value, std_err = linregress(
            monthly_prices_sorted['month_index'], 
            monthly_prices_sorted['prix_euros']
        )
        
        # Prédictions
        predictions = monthly_prices_sorted['month_index'] * slope + intercept
        
        # Graphique avec tendance
        fig = px.line(
            monthly_prices_sorted,
            x='departure_month',
            y='prix_euros',
            title=f"Tendance des prix (R² = {r_value**2:.3f})",
            labels={'departure_month': 'Mois', 'prix_euros': 'Prix moyen (€)'}
        )
        fig.add_scatter(
            x=monthly_prices_sorted['departure_month'],
            y=predictions,
            mode='lines',
            name='Tendance',
            line=dict(color='red', dash='dash'),
            hovertemplate='Tendance: %{y:.2f} €<extra></extra>'
        )
        fig.update_traces(
            hovertemplate='<b>Mois:</b> %{x}<br><b>Prix:</b> %{y:.2f} €<extra></extra>'
        )
        fig.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
        
        # Afficher la tendance
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Coefficient de corrélation", f"{r_value:.3f}")
        with col2:
            slope_per_month = slope
            st.metric("Évolution mensuelle", f"{slope_per_month:+.2f} €/mois")
        with col3:
            direction = "📈 Hausse" if slope > 0 else "📉 Baisse"
            st.metric("Tendance", direction)
        
        if slope > 0:
            st.info("Tendance à la hausse : les prix augmentent au fil du temps.")
        else:
            st.info("Tendance à la baisse : les prix diminuent au fil du temps.")
    
    # ==================== PAGE ANALYSE GÉOGRAPHIQUE ====================
    elif page == "geo":
        st.header("Analyse géographique")
        
        # Top villes
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Top villes de départ")
            top_origin = tickets['ville_depart'].value_counts().head(15)
            fig = px.bar(
                x=top_origin.values,
                y=[str(i) for i in top_origin.index],
                orientation='h',
                labels={'x': 'Nombre de départs', 'y': 'Ville'},
                title="Top 15 villes de départ"
            )
            fig.update_traces(
                hovertemplate='<b>Ville:</b> %{y}<br><b>Nombre de départs:</b> %{x}<extra></extra>'
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Top villes d'arrivée")
            top_dest = tickets['ville_arrivee'].value_counts().head(15)
            fig = px.bar(
                x=top_dest.values,
                y=[str(i) for i in top_dest.index],
                orientation='h',
                labels={'x': "Nombre d'arrivées", 'y': 'Ville'},
                title="Top 15 villes d'arrivée"
            )
            fig.update_traces(
                hovertemplate='<b>Ville:</b> %{y}<br><b>Nombre d\'arrivées:</b> %{x}<extra></extra>'
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("""
            **Analyse** : Les top villes reflètent les principaux hubs de transport européen. 
            Les grandes métropoles concentrent naturellement le plus de trajets de départ et d'arrivée.
            """)
        
        # Routes populaires
        st.subheader("Routes les plus populaires")
        # Créer route avec noms de villes
        tickets['route_nom'] = tickets['ville_depart'] + ' → ' + tickets['ville_arrivee']
        route_counts = tickets['route_nom'].value_counts().head(20)
        
        fig = px.bar(
            x=route_counts.values,
            y=route_counts.index,
            orientation='h',
            labels={'x': 'Nombre de trajets', 'y': 'Route'},
            title="Top 20 routes les plus populaires"
        )
        fig.update_layout(height=800)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
        **Analyse** : Ces routes représentent les connexions les plus utilisées, majoritairement entre 
        les grandes villes européennes (Paris, Londres, Berlin, Barcelona, etc.). Ces itinéraires 
        bénéficient d'horaires fréquents et de plusieurs options de compagnies.
        """)
    
    # ==================== PAGE ANALYSE PAR PAYS ====================
    elif page == "country":
        st.header("🌍 Analyse des transports par pays")
        
        # Utiliser les noms de pays en français pour cette page
        tickets_country = tickets.copy()
        tickets_country['pays_depart'] = tickets_country['pays_depart_fr']
        tickets_country['pays_arrivee'] = tickets_country['pays_arrivee_fr']
        
        # ⚠️ ANALYSE DE LA REPRÉSENTATIVITÉ EN PREMIER
        st.subheader("Représentativité des données")
        st.warning("""
        **⚠️ Important** : Les données sont fortement biaisées en faveur de certains pays. 
        Les analyses qui suivent utilisent donc des **indicateurs moyens** plutôt que des **totaux** 
        pour éviter d'être influencées par le nombre de trajets disponibles.
        """)
        
        # Calculer le pourcentage de trajets par pays
        total_trips = len(tickets_country)
        country_percentages = (tickets_country['pays_depart'].value_counts() / total_trips * 100).head(10)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                values=country_percentages.values,
                names=country_percentages.index,
                title="Répartition des trajets par pays (top 10)",
                hole=0.4
            )
            fig.update_traces(
                hovertemplate='<b>Pays:</b> %{label}<br><b>Pourcentage:</b> %{percent}<br><b>Nombre:</b> %{value}<extra></extra>'
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### Explication du biais")
            dominant_country = tickets_country['pays_depart'].value_counts().index[0]
            dominant_percent = (tickets_country['pays_depart'].value_counts().iloc[0] / total_trips * 100)
            
            st.info(f"""
            **🔍 Observations** :
            
            • Le pays **{dominant_country}** représente **{dominant_percent:.1f}%** de tous les trajets
            
            • **Pourquoi ce biais ?**
              1. Source de données : système français (TicTacTrip)
              2. Base utilisateurs majoritairement française
              3. Offre de transports plus dense en France
            
            **📊 Conséquence** : Les analyses suivantes utilisent des **moyennes** 
            plutôt que des totaux pour être équitables.
            """)
        
        st.markdown("---")
        
        # Vue d'ensemble équitable par pays (moyennes)
        st.subheader("📈 Comparaison des pays par indicateurs moyens")
        
        col1, col2, col3 = st.columns(3)
        
        # Top pays par prix moyen (ascendant = moins cher)
        with col1:
            top_price_country = tickets_country.groupby('pays_depart')['prix_euros'].mean().sort_values().head(5)
            st.metric("Pays le moins cher", f"{top_price_country.index[0]}", 
                     f"{top_price_country.iloc[0]:.2f} €")
        
        # Top pays par distance (plus long)
        with col2:
            top_distance_country = tickets_country.groupby('pays_depart')['distance_km'].mean().sort_values(ascending=False).head(5)
            st.metric("Plus long trajet moyen", f"{top_distance_country.index[0]}", 
                     f"{top_distance_country.iloc[0]:.1f} km")
        
        # Pays le plus représenté (gardé mais avec contexte)
        with col3:
            total_countries = tickets_country['pays_depart'].nunique()
            st.metric("Pays total desservis", f"{total_countries}")
        
        st.markdown("""
        **💡 Note** : Ces métriques utilisent des moyennes pour éviter le biais du volume de trajets.
        """)
        
        # Analyse comparative : PRIX MOYENS (pas de biais de volume)
        st.subheader("Prix moyens par pays")
        
        st.markdown("""
        **📊 Approche** : Ici, nous analysons les **moyennes** (prix, durée, distance) pour chaque pays, 
        ce qui permet une comparaison équitable indépendamment du nombre de trajets disponibles.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Prix moyens par pays (top 15)
            prix_by_country = tickets_country.groupby('pays_depart')['prix_euros'].mean().sort_values(ascending=False).head(15)
            
            fig = px.bar(
                x=prix_by_country.values,
                y=prix_by_country.index,
                orientation='h',
                labels={'x': 'Prix moyen (€)', 'y': 'Pays'},
                title="Prix moyen des trajets par pays (top 15)",
                text=[f'{x:.2f}' for x in prix_by_country.values]
            )
            fig.update_traces(
                hovertemplate='<b>Pays:</b> %{y}<br><b>Prix moyen:</b> %{x:.2f} €<extra></extra>',
                textfont_size=10,
                textposition='outside'
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Distance moyenne par pays (top 15)
            distance_by_country = tickets_country.groupby('pays_depart')['distance_km'].mean().sort_values(ascending=False).head(15)
            
            fig = px.bar(
                x=distance_by_country.values,
                y=distance_by_country.index,
                orientation='h',
                labels={'x': 'Distance moyenne (km)', 'y': 'Pays'},
                title="Distance moyenne des trajets par pays (top 15)",
                text=[f'{x:.1f}' for x in distance_by_country.values]
            )
            fig.update_traces(
                hovertemplate='<b>Pays:</b> %{y}<br><b>Distance moyenne:</b> %{x:.1f} km<extra></extra>',
                textfont_size=10,
                textposition='outside'
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **💡 Analyse** : Les prix et distances moyennes varient significativement selon les pays. 
        Certains pays offrent principalement des trajets courts et économiques, tandis que d'autres 
        se concentrent sur des voyages longue distance.
        """)
        
        # Durée moyenne et rapport qualité/prix
        st.subheader("Durée et rapport qualité/prix par pays")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Durée moyenne par pays
            duree_by_country = tickets_country.groupby('pays_depart')['duree_heures'].mean().sort_values(ascending=False).head(15)
            
            fig = px.bar(
                x=duree_by_country.values,
                y=duree_by_country.index,
                orientation='h',
                labels={'x': 'Durée moyenne (heures)', 'y': 'Pays'},
                title="Durée moyenne des trajets par pays (top 15)",
                text=[f'{x:.1f}h' for x in duree_by_country.values]
            )
            fig.update_traces(
                hovertemplate='<b>Pays:</b> %{y}<br><b>Durée moyenne:</b> %{x:.1f} heures<extra></extra>',
                textfont_size=10,
                textposition='outside'
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Prix par km (rapport qualité/prix)
            prix_par_km_by_country = tickets_country.groupby('pays_depart')['prix_par_km'].mean().sort_values().head(15)
            
            fig = px.bar(
                x=prix_par_km_by_country.values,
                y=prix_par_km_by_country.index,
                orientation='h',
                labels={'x': 'Prix par km (€/km)', 'y': 'Pays'},
                title="Coût au km par pays (les moins chers en haut)",
                text=[f'{x:.3f}' for x in prix_par_km_by_country.values]
            )
            fig.update_traces(
                hovertemplate='<b>Pays:</b> %{y}<br><b>Prix par km:</b> %{x:.3f} €/km<extra></extra>',
                textfont_size=10,
                textposition='outside'
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **💡 Analyse** : 
        - **Durée** : Les pays avec les durées les plus longues desservent généralement des distances plus importantes
        - **Prix/km** : Permet de comparer le rapport qualité/prix entre pays (plus bas = meilleur rapport)
        """)
        
        # Répartition par type de transport (en %)
        st.subheader("Modes de transport par pays")
        
        st.markdown("""
        **📊 Approche** : Analyse des **pourcentages** de chaque type de transport par pays pour 
        comprendre les préférences nationales, indépendamment du volume total de trajets.
        """)
        
        # Créer un DataFrame avec les pourcentages par type de transport
        top_countries_list = tickets_country['pays_depart'].value_counts().head(10).index
        country_transport_counts = tickets_country[tickets_country['pays_depart'].isin(top_countries_list)].groupby(['pays_depart', 'type_transport']).size().reset_index(name='count')
        country_transport_pct = country_transport_counts.groupby('pays_depart').apply(lambda x: x['count'] / x['count'].sum() * 100).reset_index(level=0, drop=True)
        country_transport_counts['pct'] = country_transport_pct.values
        
        # Créer le graphique empilé en pourcentage
        fig = px.bar(
            country_transport_counts,
            x='pays_depart',
            y='pct',
            color='type_transport',
            labels={'x': 'Pays', 'y': 'Pourcentage (%)', 'type_transport': 'Type de transport'},
            title="Répartition en % des modes de transport par pays",
            barmode='group'
        )
        fig.update_traces(
            hovertemplate='<b>Pays:</b> %{x}<br><b>Type:</b> %{fullData.name}<br><b>%:</b> %{y:.1f}%<extra></extra>'
        )
        fig.update_layout(height=500, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **💡 Analyse** : Chaque pays montre des préférences différentes pour les modes de transport :
        - Certains pays privilégient le **Bus** pour les trajets économiques
        - D'autres ont une offre plus diversifiée avec **Train** et **Covoiturage**
        - Les pays insulaires peuvent avoir une forte proportion de **Bac** (ferry)
        
        Cette diversité reflète les infrastructures et habitudes de voyage locales.
        """)
        
        # Tableau récapitulatif avec indicateurs moyens
        st.subheader("Tableau récapitulatif")
        
        st.markdown("""
        **📊 Note** : Ce tableau privilégie les **indicateurs moyens** (prix, durée, distance) qui permettent 
        une comparaison équitable entre pays, indépendamment du volume de trajets.
        """)
        
        stats_by_country = tickets_country.groupby('pays_depart').agg({
            'id': 'count',
            'prix_euros': 'mean',
            'duree_heures': 'mean',
            'distance_km': 'mean',
            'prix_par_km': 'mean',
            'type_transport': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'N/A'
        }).round(2)
        
        stats_by_country.columns = ['Nombre de trajets', 'Prix moyen (€)', 'Durée moyenne (h)', 
                                     'Distance moyenne (km)', 'Prix par km (€/km)', 'Mode dominant']
        stats_by_country = stats_by_country.sort_values('Prix moyen (€)', ascending=False)
        
        # Réorganiser pour mettre en avant les moyennes
        display_stats = stats_by_country[['Prix moyen (€)', 'Durée moyenne (h)', 'Distance moyenne (km)', 
                                          'Prix par km (€/km)', 'Mode dominant', 'Nombre de trajets']]
        
        st.dataframe(display_stats.head(20), use_container_width=True)
        
        st.markdown("""
        **💡 Interprétation** :
        - **Prix moyen** : Prix moyen d'un trajet dans ce pays
        - **Durée moyenne** : Durée moyenne des trajets
        - **Distance moyenne** : Distance moyenne des trajets
        - **Prix par km** : Rapport qualité/prix (plus bas = meilleur)
        - **Mode dominant** : Type de transport le plus fréquent
        - **Nb trajets** : Volume de données (à titre informatif seulement)
        """)
    
    # ==================== PAGE COMPAGNIES ====================
    elif page == "companies":
        st.header("🚌 Analyse des compagnies")
        
        # Statistiques par compagnie avec noms
        company_stats = tickets.groupby('company').agg({
            'id': 'count',
            'prix_euros': ['mean', 'median'],
            'duree_heures': 'mean',
            'distance_km': 'mean',
            'compagnie_fullname': 'first',
            'type_transport': 'first'
        }).round(2)
        
        company_stats.columns = ['Nombre de trajets', 'Prix moyen (€)', 'Prix médian (€)', 'Durée moyenne (h)', 'Distance moyenne (km)', 'Nom de la compagnie', 'Type de transport']
        company_stats = company_stats.sort_values('Nombre de trajets', ascending=False)
        
        st.subheader("Statistiques par compagnie")
        # Réorganiser pour afficher le nom en premier
        display_stats = company_stats[['Nom de la compagnie', 'Type de transport', 'Nombre de trajets', 'Prix moyen (€)', 'Prix médian (€)', 'Durée moyenne (h)', 'Distance moyenne (km)']].head(20)
        st.dataframe(display_stats, use_container_width=True)
        
        # Visualisations avec noms de compagnies
        col1, col2 = st.columns(2)
        
        with col1:
            # Joindre les noms pour le graphique
            top_stats = company_stats.head(10)
            fig = px.bar(
                x=top_stats['Nombre de trajets'].values,
                y=top_stats['Nom de la compagnie'].values,
                orientation='h',
                labels={'x': 'Nombre de trajets', 'y': 'Compagnie'},
                title="Top 10 compagnies par volume"
            )
            fig.update_traces(
                hovertemplate='<b>Compagnie:</b> %{y}<br><b>Nombre:</b> %{x} trajets<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                x=top_stats['Prix moyen (€)'].values,
                y=top_stats['Nom de la compagnie'].values,
                orientation='h',
                labels={'x': 'Prix moyen (€)', 'y': 'Compagnie'},
                title="Prix moyen par compagnie (top 10)"
            )
            fig.update_traces(
                hovertemplate='<b>Compagnie:</b> %{y}<br><b>Prix moyen:</b> %{x:.2f} €<extra></extra>'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
        **Analyse** : Les compagnies présentent des écarts significatifs de prix. Certaines proposent 
        des tarifs moyens très compétitifs pour de grands volumes de trajets, tandis que d'autres 
        se positionnent sur des niches ou des services premium.
        """)
    
    # ==================== PAGE ANALYSE PAR TYPE DE TRANSPORT ====================
    elif page == "transport":
        st.header("🚂 Analyse comparative par mode de transport")
        
        # Vue d'ensemble
        st.subheader("Vue d'ensemble")
        
        col1, col2, col3, col4 = st.columns(4)
        
        transport_counts = tickets['type_transport'].value_counts()
        
        with col1:
            st.metric("Total de trajets", f"{len(tickets):,}")
        
        with col2:
            st.metric("Modes de transport", f"{tickets['type_transport'].nunique()}")
        
        with col3:
            st.metric("Bus (trajets)", f"{transport_counts.get('bus', 0):,}")
        
        with col4:
            st.metric("Train (trajets)", f"{transport_counts.get('train', 0):,}")
        
        # Distribution par type de transport
        st.subheader("Répartition et distribution par mode de transport")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                values=transport_counts.values,
                names=transport_counts.index,
                title="Proportion du nombre de trajets par mode de transport",
                hole=0.4
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                x=transport_counts.index,
                y=transport_counts.values,
                color=transport_counts.index,
                labels={'x': 'Mode de transport', 'y': 'Nombre total de trajets'},
                title="Volume total de trajets par type de transport"
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Comparaison des prix par mode de transport
        st.subheader("Prix par mode de transport")
        
        # Box plot comparatif des prix
        fig = px.box(
            tickets,
            x='type_transport',
            y='prix_euros',
            color='type_transport',
            labels={'type_transport': 'Mode de transport', 'prix_euros': 'Prix en euros (€)'},
            title="Distribution et dispersion des prix par mode de transport"
        )
        fig.update_traces(
            hovertemplate='<b>Mode:</b> %{x}<br><b>Prix:</b> %{y:.2f} €<extra></extra>'
        )
        fig.update_layout(height=450, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistiques détaillées par type de transport
        st.subheader("📈 Statistiques détaillées par mode de transport")
        
        stats_by_transport = tickets.groupby('type_transport').agg({
            'prix_euros': ['count', 'mean', 'median', 'std', 'min', 'max'],
            'duree_heures': ['mean', 'median'],
            'distance_km': ['mean', 'median'],
            'prix_par_km': ['mean']
        }).round(2)
        
        stats_by_transport.columns = ['Nombre total de trajets', 'Prix moyen (€)', 'Prix médian (€)', 'Écart-type des prix (€)', 'Prix minimum (€)', 'Prix maximum (€)', 
                                       'Durée moyenne (h)', 'Durée médiane (h)', 'Distance moyenne (km)', 'Distance médiane (km)', 'Coût moyen au km (€/km)']
        
        st.dataframe(stats_by_transport, use_container_width=True)
        st.markdown("""
        **Analyse** : Ce tableau montre que le **Bus** domine en volume avec des prix moyens généralement 
        plus bas. Le **Train** offre une alternative rapide mais souvent plus coûteuse. Le **Covoiturage** 
        montre une grande variation de prix selon la distance et la demande.
        """)
        
        # Graphiques comparatifs
        st.subheader("Comparaison des performances par mode de transport")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Prix moyen par type de transport
            prix_moy = tickets.groupby('type_transport')['prix_euros'].mean().sort_values()
            
            fig = px.bar(
                x=prix_moy.index,
                y=prix_moy.values,
                color=prix_moy.index,
                labels={'x': 'Mode de transport', 'y': 'Prix moyen en euros (€)'},
                title="Prix moyen par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Prix moyen:</b> %{y:.2f} €<extra></extra>'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Durée moyenne par type de transport
            duree_moy = tickets.groupby('type_transport')['duree_heures'].mean().sort_values()
            
            fig = px.bar(
                x=duree_moy.index,
                y=duree_moy.values,
                color=duree_moy.index,
                labels={'x': 'Mode de transport', 'y': 'Durée moyenne en heures (h)'},
                title="Durée moyenne par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Durée moyenne:</b> %{y:.1f} heures<extra></extra>'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # NOUVELLE ANALYSE : Comparaison par type de transport selon la distance
        st.subheader("Prix et durées par distance")
        
        # Créer les catégories de distance
        def categorize_distance(distance):
            if distance <= 200:
                return "0-200 km"
            elif distance <= 800:
                return "201-800 km"
            elif distance <= 2000:
                return "801-2000 km"
            else:
                return "2000+ km"
        
        tickets_copy = tickets.copy()
        tickets_copy['distance_cat'] = tickets_copy['distance_km'].apply(categorize_distance)
        
        # Statistikken par distance et type de transport
        st.markdown("""
        **📊 Analyse** : Cette section compare les prix moyens et durées moyennes pour le **Train**, le **Bus** 
        et le **Covoiturage** selon différentes tranches de distance. Cela permet d'identifier quel mode de 
        transport est le plus adapté selon la longueur du trajet.
        """)
        
        stats_by_distance = tickets_copy.groupby(['distance_cat', 'type_transport']).agg({
            'prix_euros': ['mean', 'min', 'max', 'count'],
            'duree_heures': ['mean', 'min', 'max']
        }).round(2)
        
        # Réorganiser les colonnes
        stats_by_distance.columns = ['Prix moyen (€)', 'Prix min (€)', 'Prix max (€)', 'Nombre de trajets',
                                      'Durée moyenne (h)', 'Durée min (h)', 'Durée max (h)']
        
        # Filtrer pour Train, Bus, Covoiturage principalement
        main_modes = ['Train', 'Bus', 'Covoiturage']
        stats_by_distance_filtered = stats_by_distance[
            stats_by_distance.index.get_level_values('type_transport').isin(main_modes)
        ]
        
        st.dataframe(stats_by_distance_filtered, use_container_width=True)
        
        # Graphiques comparatifs
        st.markdown("### Graphiques comparatifs par distance")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Prix moyen par distance et transport
            prix_by_dist_trans = tickets_copy[tickets_copy['type_transport'].isin(main_modes)].groupby(['distance_cat', 'type_transport'])['prix_euros'].mean().reset_index()
            
            fig = px.bar(
                prix_by_dist_trans,
                x='distance_cat',
                y='prix_euros',
                color='type_transport',
                barmode='group',
                labels={'distance_cat': 'Tranche de distance', 'prix_euros': 'Prix moyen (€)', 'type_transport': 'Type de transport'},
                title="Prix moyen par mode de transport selon la distance",
                category_orders={'distance_cat': ['0-200 km', '201-800 km', '801-2000 km', '2000+ km']}
            )
            fig.update_traces(
                hovertemplate='<b>Distance:</b> %{x}<br><b>Type:</b> %{fullData.name}<br><b>Prix moyen:</b> %{y:.2f} €<extra></extra>'
            )
            fig.update_layout(height=450)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Durée moyenne par distance et transport
            duree_by_dist_trans = tickets_copy[tickets_copy['type_transport'].isin(main_modes)].groupby(['distance_cat', 'type_transport'])['duree_heures'].mean().reset_index()
            
            fig = px.bar(
                duree_by_dist_trans,
                x='distance_cat',
                y='duree_heures',
                color='type_transport',
                barmode='group',
                labels={'distance_cat': 'Tranche de distance', 'duree_heures': 'Durée moyenne (h)', 'type_transport': 'Type de transport'},
                title="Durée moyenne par mode de transport selon la distance",
                category_orders={'distance_cat': ['0-200 km', '201-800 km', '801-2000 km', '2000+ km']}
            )
            fig.update_traces(
                hovertemplate='<b>Distance:</b> %{x}<br><b>Type:</b> %{fullData.name}<br><b>Durée moyenne:</b> %{y:.1f} heures<extra></extra>'
            )
            fig.update_layout(height=450)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **💡 Interprétation** :
        - **0-200 km** : Trajets courts, généralement domine le Bus en prix mais Train en vitesse
        - **201-800 km** : Trajets moyens, meilleur compromis entre prix et durée selon le mode
        - **801-2000 km** : Trajets longs, le Train devient plus compétitif en vitesse
        - **2000+ km** : Très longs trajets, souvent dominés par le Train ou l'avion
        """)
        
        # Analyse de la relation prix/distance par mode de transport
        st.subheader("Relation prix-distance selon le mode de transport")
        
        fig = px.scatter(
            tickets,
            x='distance_km',
            y='prix_euros',
            color='type_transport',
            facet_col='type_transport',
            labels={'distance_km': 'Distance en kilomètres (km)', 'prix_euros': 'Prix en euros (€)'},
            title="Corrélation prix-distance pour chaque mode de transport",
            opacity=0.3,
            hover_data=['ville_depart', 'ville_arrivee']
        )
        fig.update_traces(
            hovertemplate='<b>Départ:</b> %{customdata[0]}<br><b>Arrivée:</b> %{customdata[1]}<br><b>Distance:</b> %{x:.1f} km<br><b>Prix:</b> %{y:.2f} €<extra></extra>'
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
        **Analyse** : Les graphiques facetés montrent que chaque mode de transport suit une 
        logique tarifaire propre. Le **Bus** présente la meilleure linéarité prix-distance, 
        le **Train** peut avoir des surcoûts sur certaines distances, et le **Covoiturage** 
        montre une plus grande variabilité selon les trajets.
        """)
        
        # Coût au kilomètre par mode de transport
        st.subheader("Analyse du coût au kilomètre par mode de transport")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.box(
                tickets,
                x='type_transport',
                y='prix_par_km',
                color='type_transport',
                labels={'type_transport': 'Mode de transport', 'prix_par_km': 'Coût par kilomètre (€/km)'},
                title="Distribution du coût au kilomètre par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Coût:</b> %{y:.2f} €/km<extra></extra>'
            )
            fig.update_layout(height=450, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            prix_km_moy = tickets.groupby('type_transport')['prix_par_km'].mean().sort_values()
            
            fig = px.bar(
                x=prix_km_moy.index,
                y=prix_km_moy.values,
                color=prix_km_moy.index,
                labels={'x': 'Mode de transport', 'y': 'Coût moyen par km (€/km)'},
                title="Coût moyen au kilomètre par mode de transport"
            )
            fig.update_traces(
                hovertemplate='<b>Mode:</b> %{x}<br><b>Coût moyen:</b> %{y:.2f} €/km<extra></extra>'
            )
            fig.update_layout(height=450, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    # ==================== PAGE COMPARAISON DE ROUTES ====================
    elif page == "routes":
        st.header("Comparaison de routes")
        
        st.markdown("Comparez différentes options de transport pour une route spécifique.")
        
        # Sélection de la route
        col1, col2 = st.columns(2)
        
        with col1:
            # Liste des villes de départ
            origin_cities = sorted(filtered_tickets['ville_depart'].dropna().unique().tolist())
            
            # Définir Paris comme valeur par défaut
            default_origin = "Paris, France" if "Paris, France" in origin_cities else origin_cities[0] if origin_cities else None
            
            selected_origin = st.selectbox(
                "Ville de départ",
                options=origin_cities,
                index=origin_cities.index(default_origin) if default_origin in origin_cities else 0,
                key="route_origin"
            )
        
        with col2:
            # Liste des villes d'arrivée pour la ville de départ sélectionnée
            dest_cities = sorted(
                filtered_tickets[filtered_tickets['ville_depart'] == selected_origin]['ville_arrivee'].dropna().unique().tolist()
            )
            
            # Définir Marseille comme valeur par défaut si disponible
            default_dest = "Marseille, France" if dest_cities and "Marseille, France" in dest_cities else (dest_cities[0] if dest_cities else None)
            
            selected_dest = st.selectbox(
                "Ville d'arrivée",
                options=dest_cities if dest_cities else ["Aucune route disponible"],
                index=dest_cities.index(default_dest) if dest_cities and default_dest in dest_cities else 0,
                key="route_dest"
            )
        
        # Filtrer les trajets pour la route sélectionnée
        if dest_cities:
            route_tickets = filtered_tickets[
                (filtered_tickets['ville_depart'] == selected_origin) &
                (filtered_tickets['ville_arrivee'] == selected_dest)
            ].copy()
            
            if len(route_tickets) > 0:
                st.success(f"**{len(route_tickets)}** option(s) de transport trouvée(s) pour {selected_origin} → {selected_dest}")
                
                # Métriques de la route
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Distance", f"{route_tickets['distance_km'].iloc[0]:.1f} km")
                
                with col2:
                    st.metric("Prix moyen", f"{route_tickets['prix_euros'].mean():.2f} €")
                
                with col3:
                    st.metric("Prix min", f"{route_tickets['prix_euros'].min():.2f} €")
                
                with col4:
                    st.metric("Durée moyenne", f"{route_tickets['duree_heures'].mean():.1f}h")
                
                # Comparaison par compagnie
                st.subheader("Comparaison par compagnie")
                
                company_comparison = route_tickets.groupby('compagnie_fullname').agg({
                    'prix_euros': ['count', 'mean', 'min', 'max'],
                    'duree_heures': ['mean', 'min', 'max'],
                    'type_transport': 'first'
                }).round(2)
                
                company_comparison.columns = ['Nb trajets', 'Prix moyen (€)', 'Prix min (€)', 'Prix max (€)', 
                                              'Durée moyenne (h)', 'Durée min (h)', 'Durée max (h)', 'Type']
                
                company_comparison = company_comparison.sort_values('Prix moyen (€)')
                st.dataframe(company_comparison, use_container_width=True)
                
                # Graphiques de comparaison
                col1, col2 = st.columns(2)
                
                with col1:
                    # Prix par compagnie
                    fig = px.box(
                        route_tickets,
                        x='compagnie_fullname',
                        y='prix_euros',
                        color='type_transport',
                        labels={'compagnie_fullname': 'Compagnie', 'prix_euros': 'Prix (€)'},
                        title=f"Prix pour {selected_origin} → {selected_dest}"
                    )
                    fig.update_layout(height=500, xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Durée par compagnie
                    fig = px.box(
                        route_tickets,
                        x='compagnie_fullname',
                        y='duree_heures',
                        color='type_transport',
                        labels={'compagnie_fullname': 'Compagnie', 'duree_heures': 'Durée (h)'},
                        title=f"Durée pour {selected_origin} → {selected_dest}"
                    )
                    fig.update_layout(height=500, xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
                
                # Timeline des prix si on a des données temporelles
                if 'departure_ts' in route_tickets.columns and len(route_tickets) > 10:
                    st.subheader("Évolution des prix dans le temps")
                    
                    route_tickets['departure_date'] = pd.to_datetime(route_tickets['departure_ts'], errors='coerce')
                    route_tickets['departure_date'] = route_tickets['departure_date'].dt.date
                    
                    # Prix moyen par jour
                    daily_prices = route_tickets.groupby('departure_date')['prix_euros'].agg(['mean', 'count']).reset_index()
                    daily_prices = daily_prices[daily_prices['count'] >= 1]
                    
                    fig = px.scatter(
                        daily_prices,
                        x='departure_date',
                        y='mean',
                        size='count',
                        labels={'mean': 'Prix moyen (€)', 'departure_date': 'Date', 'count': 'Nombre de trajets'},
                        title=f"Évolution des prix - {selected_origin} → {selected_dest}",
                        hover_data={'count': True}
                    )
                    fig.update_traces(
                        hovertemplate='<b>Date:</b> %{x}<br><b>Prix moyen:</b> %{y:.2f} €<br><b>Nombre:</b> %{customdata} trajets<extra></extra>'
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.caption("Taille des points proportionnelle au nombre de trajets disponibles à cette date.")
                
                # Recommendations
                st.subheader("Recommandations")
                
                cheapest = route_tickets.loc[route_tickets['prix_euros'].idxmin()]
                fastest = route_tickets.loc[route_tickets['duree_heures'].idxmin()]
                best_ratio = route_tickets.loc[(route_tickets['prix_euros'] / route_tickets['duree_heures']).idxmin()]
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"**💰 Moins cher**")
                    st.markdown(f"{cheapest['compagnie_fullname']}")
                    st.markdown(f"Prix: **{cheapest['prix_euros']:.2f} €**")
                    st.markdown(f"Durée: {cheapest['duree_heures']:.1f}h")
                
                with col2:
                    st.markdown(f"**⚡ Plus rapide**")
                    st.markdown(f"{fastest['compagnie_fullname']}")
                    st.markdown(f"Prix: {fastest['prix_euros']:.2f} €")
                    st.markdown(f"Durée: **{fastest['duree_heures']:.1f}h**")
                
                with col3:
                    st.markdown(f"**🎯 Meilleur rapport**")
                    st.markdown(f"{best_ratio['compagnie_fullname']}")
                    st.markdown(f"Prix: {best_ratio['prix_euros']:.2f} €")
                    st.markdown(f"Durée: {best_ratio['duree_heures']:.1f}h")
                    st.markdown(f"Ratio: **{best_ratio['prix_euros']/best_ratio['duree_heures']:.2f} €/h**")
            else:
                st.warning(f"Aucun trajet disponible pour {selected_origin} → {selected_dest}")
        else:
            st.info(f"Sélectionnez une ville de départ pour voir les destinations disponibles.")
    
    # ==================== PAGE STATISTIQUES DÉTAILLÉES ====================
    elif page == "stats":
        st.header("📊 Statistiques détaillées")
        
        # Métriques globales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total de trajets", f"{len(tickets):,}")
        
        with col2:
            st.metric("Durée moyenne", f"{tickets['duree_heures'].mean():.1f} h")
        
        with col3:
            st.metric("Distance moyenne", f"{tickets['distance_km'].mean():.1f} km")
        
        with col4:
            st.metric("Prix moyen", f"{tickets['prix_euros'].mean():.2f} €")
        
        # Corrélations
        st.subheader("Matrice de corrélation")
        corr_cols = ['prix_euros', 'duree_heures', 'distance_km']
        corr_cols_labels = ['Prix (€)', 'Durée (h)', 'Distance (km)']
        corr_matrix = tickets[corr_cols].corr()
        corr_matrix.columns = corr_cols_labels
        corr_matrix.index = corr_cols_labels
        
        fig = px.imshow(
            corr_matrix,
            labels=dict(color="Corrélation"),
            x=corr_cols_labels,
            y=corr_cols_labels,
            color_continuous_scale='RdBu'
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistiques descriptives
        st.subheader("Statistiques descriptives")
        stats = tickets[['prix_euros', 'duree_heures', 'distance_km']].describe()
        
        # Supprimer les lignes des quartiles (25% et 75%)
        stats = stats.drop(['25%', '75%'])
        
        stats.index = ['Nombre total', 'Moyenne', 'Écart-type', 'Valeur minimum', 'Médiane', 'Valeur maximum']
        stats.columns = ['Prix en euros (€)', 'Durée en heures (h)', 'Distance en kilomètres (km)']
        st.dataframe(stats, use_container_width=True)
        
        # Distribution des variables
        st.subheader("Distributions")
        variable_map = {
            'Prix (€)': 'prix_euros',
            'Durée (h)': 'duree_heures',
            'Distance (km)': 'distance_km'
        }
        variable_name = st.selectbox(
            "Choisir une variable",
            list(variable_map.keys())
        )
        variable = variable_map[variable_name]
        
        fig = px.histogram(
            tickets,
            x=variable,
            nbins=50,
            title=f"Distribution de {variable_name}"
        )
        fig.update_xaxes(title=variable_name)
        fig.update_yaxes(title="Nombre de trajets")
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()

