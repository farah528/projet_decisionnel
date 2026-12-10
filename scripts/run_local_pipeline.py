from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ingestion.generator.generate import write_csv
from lakehouse.transform import run_local
from quality.validate import validate
import json, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
raw = ROOT / "data/raw/events.csv"
if not raw.exists(): write_csv(10000, raw)
result = run_local(raw, ROOT / "data")
quality = validate(pd.read_csv(ROOT / "data/silver.csv"))
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports/pipeline_summary.json").write_text(json.dumps({"pipeline": result, "quality": quality}, indent=2), encoding="utf-8")
print(json.dumps({"pipeline": result, "quality": quality}, indent=2))

