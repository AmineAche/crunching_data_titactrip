"""Module d'analyse des données de TicTacTrip."""

from .price_analysis import (
    analyze_price_distribution,
    analyze_prices_by_company,
    find_cheapest_companies,
    analyze_price_per_km
)

from .temporal_analysis import (
    analyze_temporal_distribution,
    analyze_duration_by_time,
    find_peak_hours,
    analyze_by_season
)

from .visualizations import (
    plot_price_distribution,
    plot_price_vs_distance,
    plot_temporal_distribution,
    plot_top_cities,
    plot_duration_analysis,
    plot_company_comparison
)

from .statistical_analysis import (
    get_summary_statistics,
    analyze_route_popularity,
    analyze_correlation,
    find_most_competitive_routes
)

__all__ = [
    # Price analysis
    'analyze_price_distribution',
    'analyze_prices_by_company',
    'find_cheapest_companies',
    'analyze_price_per_km',
    
    # Temporal analysis
    'analyze_temporal_distribution',
    'analyze_duration_by_time',
    'find_peak_hours',
    'analyze_by_season',
    
    # Visualizations
    'plot_price_distribution',
    'plot_price_vs_distance',
    'plot_temporal_distribution',
    'plot_top_cities',
    'plot_duration_analysis',
    'plot_company_comparison',
    
    # Statistical analysis
    'get_summary_statistics',
    'analyze_route_popularity',
    'analyze_correlation',
    'find_most_competitive_routes'
]

