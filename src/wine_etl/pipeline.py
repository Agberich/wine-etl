"""
pipeline.py — Orchestration du pipeline ETL complet (Extract -> Transform -> Load).
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from .extract import extract_wine, extract_wine_quality
from .transform import transform_wine, transform_wine_quality
from .load import export_csv, get_engine, load_to_neon, create_indexes, run_exploration_queries, load_to_sqlite

logger = logging.getLogger(__name__)


def run_pipeline(
    output_dir: str | Path = ".",
    load_neon: bool = True,
    load_sqlite_db: bool = False,
    database_url: str | None = None,
) -> dict[str, Any]:
    """Exécute le pipeline ETL de bout en bout.

    Parameters
    ----------
    output_dir : dossier où écrire les CSV transformés (et wine_etl.db si demandé)
    load_neon : si True, charge les tables dans Neon (nécessite NEON_DATABASE_URL)
    load_sqlite_db : si True, charge aussi les tables dans un SQLite local (bonus)
    database_url : chaîne de connexion Neon explicite (sinon lue depuis .env)

    Returns
    -------
    dict avec les clés : "wine", "wine_quality_red" (DataFrames transformés),
    et "exploration_queries" (résultats SQL) si load_neon=True.
    """
    output_dir = Path(output_dir)

    # EXTRACT
    logger.info("=== EXTRACT ===")
    wine_raw = extract_wine()
    wq_raw = extract_wine_quality()

    # TRANSFORM
    logger.info("=== TRANSFORM ===")
    wine_df = transform_wine(wine_raw)
    wq_df = transform_wine_quality(wq_raw)

    # LOAD - CSV (toujours fait, étape intermédiaire obligatoire)
    logger.info("=== LOAD (CSV) ===")
    export_csv(wine_df, output_dir / "wine_transformed.csv")
    export_csv(wq_df, output_dir / "wine_quality_red_transformed.csv")

    result: dict[str, Any] = {"wine": wine_df, "wine_quality_red": wq_df}

    # LOAD - Neon
    if load_neon:
        logger.info("=== LOAD (Neon) ===")
        engine = get_engine(database_url)
        load_to_neon(wine_df, wq_df, engine)
        create_indexes(engine)
        result["exploration_queries"] = run_exploration_queries(engine)

    # LOAD - SQLite (bonus)
    if load_sqlite_db:
        logger.info("=== LOAD (SQLite, bonus) ===")
        load_to_sqlite(wine_df, wq_df, output_dir / "wine_etl.db")

    return result
