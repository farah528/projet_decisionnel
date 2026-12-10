
"""Génération déterministe d'événements de maintenance prédictive."""
from __future__ import annotations

import argparse
import csv
import math
import random
import time
import uuid

from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Dict, Iterable

FIELDS = [
    "event_id",
    "event_ts",
    "equipment_id",
    "type",
    "air_temperature_k",
    "process_temperature_k",
    "rotational_speed_rpm",
    "torque_nm",
    "tool_wear_min",
    "machine_failure",
    "failure_type",
    "is_synthetic",
    "source"
]

TYPES = ("L", "M", "H")


def event_from_row(index: int, seed: int = 42) -> Dict[str, object]:
    rng = random.Random(seed + index)

    equipment_type = rng.choices(TYPES, weights=(70, 25, 5))[0]
    wear = max(0, int(rng.gauss(110 if equipment_type == "H" else 95, 35)))
    speed = max(1, int(rng.gauss(1530, 180)))
    torque = max(1.0, round(rng.gauss(40, 8), 2))
    air = round(rng.gauss(300, 2), 2)
    process = round(air + rng.gauss(10, 1.5), 2)

    risk = (
        0.002
        + 0.000025 * wear
        + 0.00004 * max(0, torque - 50)
        + (0.015 if equipment_type == "H" else 0)
    )

    failure = int(rng.random() < min(0.35, risk))
    failure_type = (
        rng.choice(["TWF", "HDF", "PWF", "OSF", "RNF"])
        if failure
        else "NO_FAILURE"
    )

    # Horodatage déterministe : une seconde supplémentaire par événement.
    event_ts = (
        datetime(2025, 1, 1, tzinfo=timezone.utc)
        + timedelta(seconds=index)
    ).isoformat()

    return {
        "event_id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"pm:{seed}:{index}")),
        "event_ts": event_ts,
        "equipment_id": f"EQ-{(index % 1000) + 1:04d}",
        "type": equipment_type,
        "air_temperature_k": air,
        "process_temperature_k": process,
        "rotational_speed_rpm": speed,
        "torque_nm": torque,
        "tool_wear_min": wear,
        "machine_failure": failure,
        "failure_type": failure_type,
        "is_synthetic": True,
        "source": "synthetic_generator"
    }


def generate_events(rows: int, seed: int = 42) -> Iterable[Dict[str, object]]:
    for i in range(rows):
        yield event_from_row(i, seed)


def write_csv(rows: int, output: Path, seed: int = 42) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(generate_events(rows, seed))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("data/raw/events.csv"))
    parser.add_argument("--realtime", action="store_true")
    parser.add_argument("--rate", type=float, default=100.0)

    args = parser.parse_args()

    if args.realtime:
        for event in generate_events(args.rows, args.seed):
            print(event, flush=True)
            time.sleep(1 / max(args.rate, 1))
    else:
        write_csv(args.rows, args.output, args.seed)
        print(f"Generated {args.rows} synthetic events in {args.output}")


if __name__ == "__main__":
    main()
