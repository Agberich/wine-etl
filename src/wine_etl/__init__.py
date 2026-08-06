"""
wine_etl
========

Pipeline ETL pour les datasets UCI Wine et Wine Quality (red),
avec chargement final dans une base PostgreSQL cloud (Neon).

Utilisation rapide :

    from wine_etl import run_pipeline

    result = run_pipeline(load_neon=True, load_sqlite=False)
    wine_df = result["wine"]
    wq_df = result["wine_quality_red"]
"""

from .extract import extract_wine, extract_wine_quality
from .transform import transform_wine, transform_wine_quality
from .load import (
    export_csv,
    get_engine,
    load_to_neon,
    create_indexes,
    run_exploration_queries,
    load_to_sqlite,
)
from .pipeline import run_pipeline

__version__ = "0.1.0"

__all__ = [
    "extract_wine",
    "extract_wine_quality",
    "transform_wine",
    "transform_wine_quality",
    "export_csv",
    "get_engine",
    "load_to_neon",
    "create_indexes",
    "run_exploration_queries",
    "load_to_sqlite",
    "run_pipeline",
]
