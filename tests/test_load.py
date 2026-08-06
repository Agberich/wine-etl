"""
Tests unitaires pour le module load.

Conformément aux consignes du TP : pour le Load, on vérifie la forme des
données avant écriture plutôt que de dépendre d'une vraie connexion réseau
à Neon. Le CSV et le SQLite en revanche sont testés réellement (I/O locale).
"""

from pathlib import Path

import pandas as pd

from wine_etl.load import export_csv, load_to_sqlite


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame({"quality": [5, 6, 7], "alcohol": [9.4, 10.1, 11.2]})


def test_export_csv_creates_file_with_expected_shape(tmp_path: Path):
    df = _sample_df()
    out_path = tmp_path / "sample.csv"
    result_path = export_csv(df, out_path)

    assert result_path.exists()
    reloaded = pd.read_csv(result_path)
    assert reloaded.shape == df.shape
    assert list(reloaded.columns) == list(df.columns)


def test_load_to_sqlite_creates_tables_and_index(tmp_path: Path):
    wine_df = _sample_df().rename(columns={"quality": "class"})
    wq_df = _sample_df()

    db_path = tmp_path / "wine_etl.db"
    result_path = load_to_sqlite(wine_df, wq_df, db_path)

    assert result_path.exists()

    import sqlite3

    conn = sqlite3.connect(result_path)
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table';"
            )
        }
        assert {"wine", "wine_quality_red"}.issubset(tables)

        wine_quality_rows = conn.execute("SELECT COUNT(*) FROM wine_quality_red").fetchone()[0]
        assert wine_quality_rows == len(wq_df)

        indexes = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='index';"
            )
        }
        assert "idx_quality" in indexes
    finally:
        conn.close()
