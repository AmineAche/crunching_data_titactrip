"""Module de préparation et nettoyage de données pour TicTacTrip."""

from .load_data import (
    load_csv_files,
    load_tickets,
    load_cities,
    load_stations,
    load_providers
)

from .data_quality import (
    get_data_quality_report,
    check_missing_values,
    check_duplicates,
    check_date_coherence,
    check_price_distribution
)

from .validate_data import (
    validate_ticket_stations,
    validate_ticket_cities,
    validate_ticket_companies,
    validate_all_referential_integrity
)

from .clean_data import (
    clean_dates,
    remove_invalid_dates,
    clean_prices,
    clean_arrays,
    remove_duplicates,
    clean_all_data
)

from .enrich_data import (
    add_travel_duration,
    add_distance_column,
    add_time_features,
    join_city_info,
    enrich_all_data
)

from .utils import (
    save_cleaned_data,
    get_summary_stats,
    filter_by_condition,
    sample_data
)

__all__ = [
    # Load data
    'load_csv_files',
    'load_tickets',
    'load_cities',
    'load_stations',
    'load_providers',
    
    # Data quality
    'get_data_quality_report',
    'check_missing_values',
    'check_duplicates',
    'check_date_coherence',
    'check_price_distribution',
    
    # Validate data
    'validate_ticket_stations',
    'validate_ticket_cities',
    'validate_ticket_companies',
    'validate_all_referential_integrity',
    
    # Clean data
    'clean_dates',
    'remove_invalid_dates',
    'clean_prices',
    'clean_arrays',
    'remove_duplicates',
    'clean_all_data',
    
    # Enrich data
    'add_travel_duration',
    'add_distance_column',
    'add_time_features',
    'join_city_info',
    'enrich_all_data',
    
    # Utils
    'save_cleaned_data',
    'get_summary_stats',
    'filter_by_condition',
    'sample_data'
]

