"""
load.py — Partie C du TP : LOAD

- Export CSV (étape intermédiaire)
- Connexion sécurisée à Neon (PostgreSQL cloud) via variable d'environnement
- Chargement des tables (to_sql)
- Création d'un index utile
- Requêtes d'exploration SQL
- Bonus : chargement local SQLite
"""

from __future__ import annotations

import logging
import os
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine, text

logger = logging.getLogger(__name__)


def export_csv(df: pd.DataFrame, path: str | Path) -> Path:
    """Exporte un DataFrame transformé en CSV (étape intermédiaire avant le Load en base)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Export CSV : %s (%d lignes)", path, len(df))
    return path


def get_engine(database_url: str | None = None) -> Engine:
    """Construit un engine SQLAlchemy pointant vers Neon.

    La chaîne de connexion est lue :
    1. depuis l'argument `database_url` si fourni ;
    2. sinon depuis la variable d'environnement NEON_DATABASE_URL
       (chargée depuis un fichier .env local, jamais commité).

    Format attendu :
        postgresql://user:password@ep-xxxx.neon.tech/dbname?sslmode=require
    """
    if database_url is None:
        load_dotenv()
        database_url = os.environ.get("NEON_DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "NEON_DATABASE_URL n'est pas défini. "
            "Copiez .env.example en .env et renseignez votre chaîne de connexion Neon."
        )
    return create_engine(database_url)


def load_to_neon(
    wine_df: pd.DataFrame,
    wq_df: pd.DataFrame,
    engine: Engine,
    if_exists: str = "replace",
) -> None:
    """Charge les deux DataFrames transformés dans Neon (tables 'wine' et 'wine_quality_red')."""
    wine_df.to_sql("wine", engine, if_exists=if_exists, index=False)
    logger.info("Table 'wine' chargée dans Neon (%d lignes)", len(wine_df))

    wq_df.to_sql("wine_quality_red", engine, if_exists=if_exists, index=False)
    logger.info("Table 'wine_quality_red' chargée dans Neon (%d lignes)", len(wq_df))


def create_indexes(engine: Engine) -> None:
    """Crée un index utile sur wine_quality_red(quality) côté PostgreSQL."""
    with engine.begin() as conn:
        conn.execute(
            text("CREATE INDEX IF NOT EXISTS idx_quality ON wine_quality_red (quality);")
        )
    logger.info("Index idx_quality créé (ou déjà existant) sur wine_quality_red(quality)")


def run_exploration_queries(engine: Engine) -> dict[str, list[Any]]:
    """Exécute deux requêtes d'exploration sur Neon et retourne les résultats.

    1. Moyenne d'alcool par niveau de qualité (wine_quality_red)
    2. Nombre d'échantillons et moyenne d'alcool par classe/cépage (wine)
    """
    results: dict[str, list[Any]] = {}

    with engine.connect() as conn:
        r1 = conn.execute(
            text(
                "SELECT quality, AVG(alcohol) AS avg_alcohol "
                "FROM wine_quality_red GROUP BY quality ORDER BY quality;"
            )
        )
        results["avg_alcohol_by_quality"] = [dict(row._mapping) for row in r1]

        r2 = conn.execute(
            text(
                "SELECT class, COUNT(*) AS n, AVG(alcohol) AS avg_alcohol "
                "FROM wine GROUP BY class ORDER BY class;"
            )
        )
        results["avg_alcohol_by_class"] = [dict(row._mapping) for row in r2]

    for name, rows in results.items():
        logger.info("Résultat requête '%s' : %s", name, rows)

    return results


def load_to_sqlite(
    wine_df: pd.DataFrame,
    wq_df: pd.DataFrame,
    path: str | Path = "wine_etl.db",
) -> Path:
    """Bonus : charge les deux tables dans une base SQLite locale, avec index."""
    path = Path(path)
    conn = sqlite3.connect(path)
    try:
        wine_df.to_sql("wine", conn, if_exists="replace", index=False)
        wq_df.to_sql("wine_quality_red", conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_quality ON wine_quality_red(quality);")
        conn.commit()
    finally:
        conn.close()
    logger.info("Chargement SQLite terminé : %s", path)
    return path
