"""
extract.py — Partie A du TP : EXTRACT

Téléchargement des deux jeux de données UCI :
- Wine (178 échantillons, 13 attributs + classe/cépage)
- Wine Quality red (1599 échantillons, 11 caractéristiques + qualité)
"""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)

WINE_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/wine/wine.data"
WINE_QUALITY_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "wine-quality/winequality-red.csv"
)

# Noms de colonnes explicites pour le dataset Wine (pas d'en-tête dans le fichier source)
WINE_COLUMNS = [
    "class",
    "alcohol",
    "malic_acid",
    "ash",
    "alcalinity_of_ash",
    "magnesium",
    "total_phenols",
    "flavanoids",
    "nonflavanoid_phenols",
    "proanthocyanins",
    "color_intensity",
    "hue",
    "od280_od315_of_diluted_wines",
    "proline",
]


def extract_wine(url: str = WINE_URL) -> pd.DataFrame:
    """Télécharge et charge le dataset Wine (UCI) dans un DataFrame Pandas.

    Le fichier source n'a pas d'en-tête : on assigne WINE_COLUMNS explicitement.
    """
    logger.info("Extraction du dataset Wine depuis %s", url)
    df = pd.read_csv(url, header=None, names=WINE_COLUMNS)
    _log_basic_checks(df, "wine")
    return df


def extract_wine_quality(url: str = WINE_QUALITY_URL) -> pd.DataFrame:
    """Télécharge et charge le dataset Wine Quality (red) (UCI) dans un DataFrame Pandas.

    Le fichier source est séparé par des points-virgules et possède déjà un en-tête.
    """
    logger.info("Extraction du dataset Wine Quality (red) depuis %s", url)
    df = pd.read_csv(url, sep=";")
    _log_basic_checks(df, "wine_quality_red")
    return df


def _log_basic_checks(df: pd.DataFrame, name: str) -> None:
    """Vérifications de base : shape, dtypes, valeurs manquantes (log uniquement)."""
    logger.info("[%s] shape=%s", name, df.shape)
    logger.info("[%s] dtypes=\n%s", name, df.dtypes)
    n_missing = df.isna().sum().sum()
    logger.info("[%s] valeurs manquantes totales = %d", name, n_missing)
