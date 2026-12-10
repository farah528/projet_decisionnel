
"""Charge rapidement les événements CSV dans PostgreSQL avec COPY."""
from __future__ import annotations

import argparse
import os
import io
from pathlib import Path

import psycopg2


def load_env(path: Path) -> None:
    if not path.exists():
        return

    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("data/raw/events.csv")
    )
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    load_env(Path(".env"))

    conn = psycopg2.connect(
        host="localhost",
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "predictive_maintenance"),
        user=os.getenv("POSTGRES_USER", "pm_user"),
        password=os.getenv("POSTGRES_PASSWORD")
    )

    columns = (
        "event_id,event_ts,equipment_id,type,"
        "air_temperature_k,process_temperature_k,"
        "rotational_speed_rpm,torque_nm,tool_wear_min,"
        "machine_failure,failure_type,is_synthetic,source"
    )

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TEMP TABLE sensor_events_temp
                    (LIKE sensor_events INCLUDING DEFAULTS)
                    ON COMMIT DROP
                """)

                # Importation directe du CSV dans une table temporaire.
                if args.limit:
                    import csv

                    buffer = io.StringIO()
                    count = 0

                    with args.csv.open(
                        "r", newline="", encoding="utf-8"
                    ) as handle:
                        reader = csv.DictReader(handle)
                        writer = csv.DictWriter(
                            buffer,
                            fieldnames=columns.split(","),
                            lineterminator="\n"
                        )
                        writer.writeheader()

                        for row in reader:
                            writer.writerow(row)
                            count += 1
                            if count >= args.limit:
                                break

                    buffer.seek(0)
                    cur.copy_expert(
                        f"COPY sensor_events_temp ({columns}) "
                        "FROM STDIN WITH (FORMAT CSV, HEADER TRUE)",
                        buffer
                    )
                else:
                    with args.csv.open(
                        "r", newline="", encoding="utf-8"
                    ) as handle:
                        # Conversion de la valeur booléenne Python attendue
                        # par PostgreSQL si le CSV utilise True/False.
                        cur.copy_expert(
                            f"COPY sensor_events_temp ({columns}) "
                            "FROM STDIN WITH (FORMAT CSV, HEADER TRUE)",
                            handle
                        )

                cur.execute(f"""
                    INSERT INTO sensor_events ({columns})
                    SELECT {columns}
                    FROM sensor_events_temp
                    ON CONFLICT (event_id) DO NOTHING
                """)

                loaded = cur.rowcount

        print(f"{loaded} nouveaux événements chargés dans PostgreSQL.")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
