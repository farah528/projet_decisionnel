from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

def validate(df: pd.DataFrame) -> dict:
    checks = {
        "required_not_null": bool(df[["event_id","event_ts","equipment_id","type"]].notna().all().all()),
        "event_id_unique": bool(df.event_id.is_unique),
        "temperature_valid": bool(df.air_temperature_k.between(250, 350).all() and df.process_temperature_k.between(250, 380).all()),
        "speed_positive": bool((df.rotational_speed_rpm > 0).all()),
        "torque_non_negative": bool((df.torque_nm >= 0).all()),
        "timestamp_valid": bool(pd.to_datetime(df.event_ts, errors="coerce", utc=True).notna().all()),
        "failure_label_valid": bool(df.machine_failure.isin([0,1]).all()),
    }
    return {"passed": all(checks.values()), "checks": checks, "rows": len(df)}

def main() -> None:
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("csv", type=Path); p.add_argument("--report", type=Path, default=Path("reports/quality.json")); a = p.parse_args()
    result = validate(pd.read_csv(a.csv)); a.report.parent.mkdir(parents=True, exist_ok=True); a.report.write_text(json.dumps(result, indent=2), encoding="utf-8"); print(json.dumps(result, indent=2))

if __name__ == "__main__": main()

