# wine-etl

## Pipeline ETL (Extract – Transform – Load) avec Python, PostgreSQL (Neon) et SQLite

**Auteur :** Richard Agbedanou

**Formation :** Master 1 Big Data – ISM Dakar

**Année universitaire :** 2025 – 2026

---

# Présentation

Ce projet consiste à développer un pipeline **ETL (Extract – Transform – Load)** sous forme d'un package Python réutilisable.

Le pipeline exploite deux jeux de données publics de l'Université de Californie (UCI) :

* Wine
* Wine Quality (Red)

L'objectif est de récupérer automatiquement les données, les nettoyer, les transformer puis les charger dans une base PostgreSQL hébergée sur **Neon**. Une version locale des données est également créée dans une base **SQLite** (bonus).

Le projet comprend également :

* une interface en ligne de commande (CLI) ;
* des tests unitaires ;
* un notebook de démonstration ;
* une documentation complète.

---

# Objectifs

Le pipeline réalise automatiquement les opérations suivantes :

* Extraction des jeux de données depuis le dépôt UCI.
* Vérification des dimensions, des types de données et des valeurs manquantes.
* Nettoyage des données.
* Suppression des doublons.
* Création de variables dérivées.
* Contrôles qualité (assertions).
* Export des données transformées au format CSV.
* Chargement dans PostgreSQL (Neon).
* Création d'un index SQL.
* Exécution de requêtes SQL d'exploration.
* Création d'une base SQLite locale (bonus).

---

# Technologies utilisées

* Python 3.13
* Pandas
* SQLAlchemy
* Requests
* PostgreSQL (Neon)
* SQLite
* Pytest
* Jupyter Notebook

---

# Architecture du pipeline

```text
                 UCI Machine Learning Repository
                              │
                              ▼
                       EXTRACT (Python)
                              │
                              ▼
                  TRANSFORM (Pandas)
                              │
                Nettoyage - Validation
                Variables dérivées
                Suppression des doublons
                              │
               ┌──────────────┴──────────────┐
               ▼                             ▼
          CSV (Local)                 PostgreSQL (Neon)
               │                             │
               └──────────────┬──────────────┘
                              ▼
                     Requêtes SQL
                              │
                              ▼
                     Analyse des données
```

---

# Installation

```bash
git clone https://github.com/<votre-utilisateur>/wine-etl.git

cd wine-etl

python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -e ".[dev]"
```

---

# Configuration de Neon

Créer un compte sur Neon puis créer un projet.

Copier le fichier :

```
.env.example
```

en

```
.env
```

Puis renseigner :

```env
NEON_DATABASE_URL=postgresql://user:password@ep-xxxx.neon.tech/neondb?sslmode=require
```

Le fichier `.env` est ignoré par Git grâce au fichier `.gitignore`.

---

# Utilisation

## Depuis la ligne de commande

Pipeline complet :

```bash
wine-etl --output-dir ./data -v
```

Sans chargement dans Neon :

```bash
wine-etl --output-dir ./data --no-neon -v
```

Avec création de la base SQLite locale :

```bash
wine-etl --output-dir ./data --sqlite -v
```

---

## Utilisation depuis Python

```python
from wine_etl import run_pipeline

result = run_pipeline(
    output_dir="./data",
    load_neon=True,
    load_sqlite_db=True
)

wine_df = result["wine"]
wine_quality_df = result["wine_quality_red"]
```

Une démonstration complète est disponible dans :

```
notebooks/demo.ipynb
```

---

# Structure du projet

```text
wine-etl/
├── pyproject.toml
├── README.md
├── LICENSE
├── .env.example
├── .gitignore
├── src/
│   └── wine_etl/
│       ├── __init__.py
│       ├── extract.py
│       ├── transform.py
│       ├── load.py
│       ├── pipeline.py
│       └── cli.py
├── tests/
│   ├── test_transform.py
│   └── test_load.py
├── notebooks/
│   └── demo.ipynb
└── data/
```

---

# Tests

Les tests unitaires sont exécutés avec :

```bash
pytest -v
```

Résultat obtenu :

```text
=============================
7 tests exécutés
7 tests réussis
=============================
```

Les tests couvrent :

* les transformations ;
* les contrôles qualité ;
* les exports CSV ;
* le chargement SQLite.

Le chargement vers Neon est validé par l'exécution réelle du pipeline.

---

# Résultats obtenus

Après exécution du pipeline :

## Dataset Wine

* 178 observations
* 16 colonnes après transformation

## Dataset Wine Quality (Red)

* 1359 observations
* 14 colonnes après transformation

Les deux fichiers CSV sont générés automatiquement.

Les deux tables sont créées dans PostgreSQL (Neon).

Un index SQL est créé sur la colonne **quality**.

---

# Résultats des requêtes SQL

## Moyenne du degré d'alcool par qualité

| Qualité | Alcool moyen |
| ------: | -----------: |
|       3 |        9.955 |
|       4 |       10.265 |
|       5 |        9.889 |
|       6 |       10.659 |
|       7 |       11.491 |
|       8 |       12.159 |

---

## Nombre de vins et alcool moyen par classe

| Classe | Nombre de vins | Alcool moyen |
| -----: | -------------: | -----------: |
|      1 |             59 |       13.745 |
|      2 |             71 |       12.279 |
|      3 |             48 |       13.154 |

---

# Notebook

Le notebook **notebooks/demo.ipynb** présente une démonstration complète du pipeline :

* exécution du pipeline ETL ;
* vérification des DataFrames ;
* connexion à PostgreSQL (Neon) ;
* exécution des requêtes SQL ;
* démonstration du bonus SQLite.

---

# Conclusion

Ce projet met en œuvre un pipeline ETL complet sous forme de package Python réutilisable.

Les données sont automatiquement extraites, transformées puis chargées dans une base PostgreSQL hébergée sur Neon ainsi que dans une base SQLite locale.

Le projet est entièrement testé, documenté et peut être exécuté aussi bien depuis un notebook Jupyter que depuis une interface en ligne de commande.

L'ensemble répond aux objectifs du TP ETL du Master 1 Big Data.
