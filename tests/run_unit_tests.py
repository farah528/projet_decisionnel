"""Runner sans dépendance pytest pour l'environnement étudiant minimal."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ingestion.generator.generate import event_from_row, generate_events
from lakehouse.transform import silver, gold
import pandas as pd

def check(name, condition):
    if not condition: raise AssertionError(name)
    print(f"PASS {name}")

def main():
    check("generator_deterministic", event_from_row(0, 7) == event_from_row(0, 7))
    event = next(generate_events(1, 42))
    check("generator_schema", event["is_synthetic"] and event["machine_failure"] in (0,1))
    sample = pd.DataFrame([{"event_id":"a","event_ts":"2026-01-01T00:00:00Z","equipment_id":"EQ-1","type":"L","air_temperature_k":300,"process_temperature_k":310,"rotational_speed_rpm":1500,"torque_nm":40,"tool_wear_min":100,"machine_failure":0,"failure_type":"NO_FAILURE","is_synthetic":True,"source":"test"}])
    check("silver_deduplicates", len(silver(pd.concat([sample, sample]))) == 1)
    kpi, equipment, daily = gold(silver(sample))
    check("gold_kpi", int(kpi.iloc[0].total_events) == 1 and len(equipment) == 1)
    print("ALL UNIT TESTS PASSED")

if __name__ == "__main__": main()
