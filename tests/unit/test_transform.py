import pandas as pd
from lakehouse.transform import silver, gold

def sample():
    return pd.DataFrame([{"event_id":"a","event_ts":"2026-01-01T00:00:00Z","equipment_id":"EQ-1","type":"L","air_temperature_k":300,"process_temperature_k":310,"rotational_speed_rpm":1500,"torque_nm":40,"tool_wear_min":100,"machine_failure":0,"failure_type":"NO_FAILURE","is_synthetic":True,"source":"test"}])

def test_silver_removes_duplicate_ids():
    df = pd.concat([sample(), sample()]); assert len(silver(df)) == 1

def test_gold_kpi_is_real():
    kpi, equipment, daily = gold(silver(sample())); assert int(kpi.iloc[0].total_events) == 1; assert len(equipment) == 1

