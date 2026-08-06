"""
cli.py — Interface en ligne de commande pour le pipeline wine-etl.

Usage :
    wine-etl --output-dir ./data --no-neon
    wine-etl --output-dir ./data --sqlite
    wine-etl --output-dir ./data            # charge dans Neon (par défaut)
"""

from __future__ import annotations

import argparse
import logging
import sys

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wine-etl",
        description="Pipeline ETL pour les datasets UCI Wine / Wine Quality (red), avec Load vers Neon.",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Dossier de sortie pour les CSV transformés (et wine_etl.db si --sqlite). Défaut : dossier courant.",
    )
    parser.add_argument(
        "--no-neon",
        action="store_true",
        help="Ne pas charger les données dans Neon (ex. pour tester Extract/Transform seuls).",
    )
    parser.add_argument(
        "--sqlite",
        action="store_true",
        help="Charge en plus les données dans un fichier SQLite local (wine_etl.db), en bonus.",
    )
    parser.add_argument(
        "--database-url",
        default=None,
        help="Chaîne de connexion Neon explicite. Sinon lue depuis NEON_DATABASE_URL (.env).",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Active les logs détaillés (niveau INFO).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    result = run_pipeline(
        output_dir=args.output_dir,
        load_neon=not args.no_neon,
        load_sqlite_db=args.sqlite,
        database_url=args.database_url,
    )

    print(f"Wine       : {result['wine'].shape[0]} lignes, {result['wine'].shape[1]} colonnes")
    print(f"Wine Qual. : {result['wine_quality_red'].shape[0]} lignes, {result['wine_quality_red'].shape[1]} colonnes")

    if "exploration_queries" in result:
        print("\n--- Moyenne d'alcool par qualité ---")
        for row in result["exploration_queries"]["avg_alcohol_by_quality"]:
            print(row)
        print("\n--- Moyenne d'alcool par classe (cépage) ---")
        for row in result["exploration_queries"]["avg_alcohol_by_class"]:
            print(row)

    return 0


if __name__ == "__main__":
    sys.exit(main())
