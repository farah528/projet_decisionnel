#!/usr/bin/env bash
set -euo pipefail
kafka-topics.sh --bootstrap-server kafka:9092 --create --if-not-exists --topic pm.public.sensor_events --partitions 3 --replication-factor 1 --config retention.ms=604800000
kafka-topics.sh --bootstrap-server kafka:9092 --create --if-not-exists --topic pm.dlq --partitions 1 --replication-factor 1 --config retention.ms=259200000

