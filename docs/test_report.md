# Rapport de tests

## Exécuté dans cet environnement

- Génération déterministe : PASS, 1 000 événements produits.
- Pipeline local Bronze/Silver/Gold : PASS, Bronze 1 000, Silver 1 000, rejets 0, Gold 1 000 équipements agrégés.
- Contrôles qualité : PASS, 7 règles sur les nulls, unicité, températures, vitesse, couple, timestamp et étiquette.
- Runner unitaire sans pytest : PASS, générateur, déduplication Silver et KPI Gold.
- Validation syntaxique Docker Compose : PASS avec `docker compose config --quiet`.

## Non exécuté

Docker Engine n'était pas démarré au moment de la validation. Les tests Kafka, Debezium, Spark Structured Streaming, Delta, Airflow, MLflow, Streamlit, Prometheus et Grafana restent à exécuter après démarrage de Docker Desktop. Aucun de ces tests n'est déclaré réussi par anticipation.

