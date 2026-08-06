"""Tests unitaires pour les fonctions de transformation (pas de dépendance réseau)."""

import pandas as pd
import pytest

from wine_etl.transform import transform_wine, transform_wine_quality


@pytest.fixture
def raw_wine_df():
    return pd.DataFrame(
        {
            "class": [1, 1, 2],
            "alcohol": [14.2, 13.1, None],
            "malic_acid": [1.7, 1.8, 2.0],
            "ash": [2.4, 2.1, 2.3],
            "alcalinity_of_ash": [15.6, 16.0, 17.0],
            "magnesium": [127, 100, 110],
            "total_phenols": [2.8, 2.6, 2.0],
            "flavanoids": [3.06, 2.76, 1.5],
            "nonflavanoid_phenols": [0.28, 0.3, 0.4],
            "proanthocyanins": [2.29, 1.9, 1.5],
            "color_intensity": [5.64, 4.5, 3.2],
            "hue": [1.04, 1.05, 0.9],
            "od280_od315_of_diluted_wines": [3.92, 3.4, 2.1],
            "proline": [1065, 1050, 700],
        }
    )


@pytest.fixture
def raw_wine_quality_df():
    return pd.DataFrame(
        {
            "fixed acidity": [7.4, 7.8, 7.8],
            "volatile acidity": [0.7, 0.88, 0.76],
            "citric acid": [0.0, 0.0, 0.04],
            "residual sugar": [1.9, 2.6, 2.3],
            "chlorides": [0.076, 0.098, 0.092],
            "free sulfur dioxide": [11.0, 25.0, 15.0],
            "total sulfur dioxide": [34.0, 67.0, 54.0],
            "density": [0.9978, 0.9968, 0.997],
            "pH": [3.51, 3.2, 3.26],
            "sulphates": [0.56, 0.68, 0.65],
            "alcohol": [9.4, 9.8, 9.8],
            "quality": [5, 5, 5],
        }
    )


def test_transform_wine_columns_and_dtypes(raw_wine_df):
    df = transform_wine(raw_wine_df)
    assert "phenols_flavanoids_ratio" in df.columns
    assert "alcohol_color_ratio" in df.columns
    assert str(df["class"].dtype) == "category"
    assert df["alcohol"].isna().sum() == 0  # imputation effectuée


def test_transform_wine_no_negative_alcohol(raw_wine_df):
    df = transform_wine(raw_wine_df)
    assert (df["alcohol"] >= 0).all()


def test_transform_wine_quality_renaming(raw_wine_quality_df):
    df = transform_wine_quality(raw_wine_quality_df)
    assert "fixed_acidity" in df.columns
    assert "ph" in df.columns
    assert "fixed acidity" not in df.columns


def test_transform_wine_quality_derived_columns(raw_wine_quality_df):
    df = transform_wine_quality(raw_wine_quality_df)
    assert "acid_ratio" in df.columns
    assert "alcohol_density" in df.columns
    assert df["quality"].between(0, 10).all()


def test_transform_wine_quality_drops_duplicates(raw_wine_quality_df):
    dup_df = pd.concat([raw_wine_quality_df, raw_wine_quality_df.iloc[[0]]], ignore_index=True)
    df = transform_wine_quality(dup_df)
    assert df.duplicated().sum() == 0
