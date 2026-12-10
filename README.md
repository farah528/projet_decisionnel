# PredictiveMaintenance Big Data

Projet décisionnel Big Data EMSI réalisé par **Farah OTARID** et **Nabila RIZQY**.

La plateforme collecte des événements de capteurs inspirés du jeu AI4I 2020, les persiste dans PostgreSQL, les expose par CDC Debezium/Kafka, les traite avec Spark dans une architecture Kappa et Medallion, puis produit des agrégats, des contrôles de qualité, un modèle Spark MLlib, un suivi MLflow et un dashboard Streamlit.

## Démarrage rapide

1. Copier `.env.example` vers `.env` et modifier les secrets.
2. Lancer `docker compose up -d`.
3. Vérifier l’état avec `scripts\status.ps1`.
4. Initialiser Debezium avec `scripts\init_debezium.ps1`.
5. Générer un jeu local : `python -m ingestion.generator.generate --rows 10000 --output data/raw/events.csv`.
6. Exécuter le pipeline local : `python scripts/run_local_pipeline.py`.
7. Ouvrir Streamlit sur http://localhost:8501, Airflow sur http://localhost:8081, MLflow sur http://localhost:5000 et Grafana sur http://localhost:3000.

## Modes d’alimentation

- **Historique** : téléchargement manuel du fichier AI4I dans `data/raw/ai4i2020.csv`, ou génération d’un fichier normalisé avec le générateur.
- **Téléchargement** : `scripts\download_ai4i.ps1` utilise l’archive publique UCI du dataset AI4I 2020.
- **Temps réel** : `python -m ingestion.generator.generate --rows 1000000 --realtime --rate 1000`, qui écrit dans PostgreSQL lorsqu’une base est disponible.
- Les lignes générées portent `is_synthetic=true` et ne doivent pas être présentées comme des observations industrielles réelles.

## Pipeline local reproductible

Le script `scripts/run_local_pipeline.py` exécute les transformations Bronze, Silver, Gold, la validation qualité, l’entraînement MLlib si PySpark est disponible, et produit les fichiers consommés par le dashboard. Il est utile pour vérifier la logique métier sans mobiliser toute la stack Docker.

## Services

| Service | URL / port |
|---|---|
| PostgreSQL | localhost:5432 |
| Kafka | localhost:9092 |
| Kafka Connect | http://localhost:8083 |
| Spark master | localhost:8080 |
| Airflow | http://localhost:8081 |
| MLflow | http://localhost:5000 |
| Streamlit | http://localhost:8501 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Tests

`python -m pytest -q tests/unit`

Les tests d’intégration et E2E sont marqués `integration` et nécessitent Docker Desktop. Aucun résultat n’est déclaré PASS sans exécution réelle.

## Structure

`ingestion/` contient le générateur et la persistance PostgreSQL. `lakehouse/` contient les jobs Bronze/Silver/Gold. `quality/` contient les contrôles Great Expectations. `analytics/` contient le cube Spark SQL. `ml/` contient l’entraînement et la prédiction. `airflow/`, `dashboard/`, `monitoring/`, `governance/`, `docs/` et `tests/` couvrent l’orchestration, la restitution, l’observabilité, la gouvernance, les livrables et la validation.

## Troubleshooting

- **Kafka démarre lentement** : attendre le healthcheck, puis relancer `scripts\init_debezium.ps1`.
- **Docker manque de mémoire** : réduire `DATA_SCALE` et allouer au moins 6 Go à Docker Desktop.
- **Dataset absent** : placer le CSV original dans `data/raw/ai4i2020.csv`; le générateur reste disponible pour les tests.
- **Delta ou Spark indisponible en local** : exécuter le pipeline dans le conteneur Spark ou installer les dépendances de `requirements/spark.txt`.

## Livrables

Les documents finaux sont sous `docs/`: rapport technique DOCX/PDF, présentation PPTX, diagrammes Mermaid/PNG, fiches de contribution, gouvernance et guide utilisateur. Les rapports de tests sont écrits dans `reports/` après exécution.

