"""Transformations Medallion utilisables en local et dans Spark."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

REQUIRED = ["event_id","event_ts","equipment_id","type","air_temperature_k","process_temperature_k","rotational_speed_rpm","torque_nm","tool_wear_min","machine_failure","failure_type","is_synthetic","source"]

def bronze(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy(); out["ingestion_ts"] = pd.Timestamp.utcnow(); out["layer"] = "bronze"; return out

def silver(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in ["air_temperature_k","process_temperature_k","rotational_speed_rpm","torque_nm","tool_wear_min","machine_failure"]: out[col] = pd.to_numeric(out[col], errors="coerce")
    out["event_ts"] = pd.to_datetime(out["event_ts"], errors="coerce", utc=True)
    out = out.dropna(subset=["event_id","event_ts","equipment_id","type","machine_failure"])
    out = out[(out.rotational_speed_rpm > 0) & (out.torque_nm >= 0) & (out.machine_failure.isin([0,1])) & (out.type.isin(["L","M","H"]))]
    return out.drop_duplicates("event_id").assign(layer="silver")

def gold(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    work = df.copy(); work["risk_score"] = (0.25 * work.tool_wear_min / 250 + 0.35 * (work.torque_nm / 80).clip(0, 1) + 0.4 * work.machine_failure).clip(0, 1)
    work["risk_level"] = pd.cut(work.risk_score, [-1, .25, .6, 2], labels=["LOW","MEDIUM","HIGH"])
    kpi = pd.DataFrame([{"total_events": len(work), "total_equipment": work.equipment_id.nunique(), "failures": int(work.machine_failure.sum()), "failure_rate": float(work.machine_failure.mean()), "at_risk_equipment": int(work.loc[work.risk_level == "HIGH", "equipment_id"].nunique())}])
    equipment = work.groupby(["equipment_id","type"], as_index=False).agg(events=("event_id","count"), failures=("machine_failure","sum"), avg_temperature=("process_temperature_k","mean"), max_temperature=("process_temperature_k","max"), avg_speed=("rotational_speed_rpm","mean"), avg_torque=("torque_nm","mean"), avg_wear=("tool_wear_min","mean"), risk_score=("risk_score","max"), risk_level=("risk_level","last"))
    daily = work.assign(day=work.event_ts.dt.date).groupby("day", as_index=False).agg(events=("event_id","count"), failures=("machine_failure","sum"), avg_temperature=("process_temperature_k","mean"))
    return kpi, equipment, daily

def run_local(input_csv: Path, output_root: Path) -> dict:
    raw = pd.read_csv(input_csv)
    b = bronze(raw); s = silver(b); kpi, equipment, daily = gold(s)
    for name, frame in [("bronze", b), ("silver", s), ("gold_kpi", kpi), ("gold_equipment", equipment), ("gold_daily", daily)]:
        target = output_root / name; target.parent.mkdir(parents=True, exist_ok=True); frame.to_csv(target.with_suffix(".csv"), index=False)
    return {"bronze": len(b), "silver": len(s), "rejected": len(b)-len(s), "gold": len(equipment)}

