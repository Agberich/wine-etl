"""
transform.py — Partie B du TP : TRANSFORM

- Détection / traitement des valeurs manquantes
- Suppression des doublons, typage
- Renommage en snake_case (déjà fait à l'extraction pour "wine";
  ici on documente/normalise le mapping pour "wine_quality_red")
- Création de variables dérivées
- Contrôles qualité (assertions)
"""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)

# Mapping snake_case documenté pour les colonnes brutes de winequality-red.csv
WQ_RENAME_MAP = {
    "fixed acidity": "fixed_acidity",
    "volatile acidity": "volatile_acidity",
    "citric acid": "citric_acid",
    "residual sugar": "residual_sugar",
    "chlorides": "chlorides",
    "free sulfur dioxide": "free_sulfur_dioxide",
    "total sulfur dioxide": "total_sulfur_dioxide",
    "density": "density",
    "pH": "ph",
    "sulphates": "sulphates",
    "alcohol": "alcohol",
    "quality": "quality",
}


def transform_wine(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie et enrichit le dataset Wine.

    Étapes :
    1. Suppression des doublons
    2. Imputation des valeurs manquantes (médiane) sur les colonnes numériques
    3. Typage : 'class' en category, le reste en float
    4. Variables dérivées : phenols_flavanoids_ratio, alcohol_color_ratio
    5. Assertions de qualité
    """
    df = df.drop_duplicates().copy()

    numeric_cols = [c for c in df.columns if c != "class"]

    # Imputation par la médiane si valeurs manquantes détectées
    missing = df[numeric_cols].isna().sum()
    cols_with_na = missing[missing > 0].index.tolist()
    if cols_with_na:
        logger.info("Colonnes avec valeurs manquantes imputées (médiane) : %s", cols_with_na)
        for c in cols_with_na:
            df[c] = df[c].fillna(df[c].median())

    # Typage
    df["class"] = df["class"].astype("category")
    for c in numeric_cols:
        df[c] = df[c].astype("float64")

    # Variables dérivées
    # 1. Ratio phénols totaux / flavonoïdes : indicateur de la part de flavonoïdes
    df["phenols_flavanoids_ratio"] = df["total_phenols"] / (df["flavanoids"] + 1e-6)
    # 2. Ratio alcool / intensité de couleur
    df["alcohol_color_ratio"] = df["alcohol"] / (df["color_intensity"] + 1e-6)

    # Contrôles qualité
    assert (df["alcohol"] >= 0).all(), "Valeurs d'alcool négatives détectées (wine)"
    assert df["class"].notna().all(), "Valeurs de classe manquantes (wine)"
    assert df.duplicated().sum() == 0, "Doublons résiduels détectés (wine)"

    return df


def transform_wine_quality(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie et enrichit le dataset Wine Quality (red).

    Étapes :
    1. Renommage snake_case (WQ_RENAME_MAP)
    2. Suppression des doublons
    3. Imputation des valeurs manquantes (médiane)
    4. Typage : 'quality' en int, le reste en float
    5. Variables dérivées : acid_ratio, alcohol_density
    6. Assertions de qualité
    """
    df = df.rename(columns=WQ_RENAME_MAP).copy()
    df = df.drop_duplicates().copy()

    numeric_cols = [c for c in df.columns if c != "quality"]

    missing = df.isna().sum()
    cols_with_na = missing[missing > 0].index.tolist()
    if cols_with_na:
        logger.info("Colonnes avec valeurs manquantes imputées (médiane) : %s", cols_with_na)
        for c in cols_with_na:
            df[c] = df[c].fillna(df[c].median())

    for c in numeric_cols:
        df[c] = df[c].astype("float64")
    df["quality"] = df["quality"].astype("int64")

    # Variables dérivées
    # 1. Ratio acidité fixe / acidité volatile
    df["acid_ratio"] = df["fixed_acidity"] / (df["volatile_acidity"] + 1e-6)
    # 2. Ratio alcool / densité
    df["alcohol_density"] = df["alcohol"] / df["density"]

    # Contrôles qualité
    assert (df["alcohol"] >= 0).all(), "Valeurs d'alcool négatives détectées (wine_quality_red)"
    assert df["quality"].between(0, 10).all(), "Valeurs de qualité hors intervalle [0,10]"
    assert df.duplicated().sum() == 0, "Doublons résiduels détectés (wine_quality_red)"

    return df
