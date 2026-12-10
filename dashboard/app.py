from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="PredictiveMaintenance EMSI", layout="wide")
st.title("PredictiveMaintenance EMSI")
st.caption("Données issues du pipeline local ou des couches Gold. Les événements synthétiques sont explicitement signalés.")
gold = ROOT / "data"
kpi = pd.read_csv(gold / "gold_kpi.csv") if (gold / "gold_kpi.csv").exists() else pd.DataFrame([{"total_events":0,"total_equipment":0,"failures":0,"failure_rate":0,"at_risk_equipment":0}])
eq = pd.read_csv(gold / "gold_equipment.csv") if (gold / "gold_equipment.csv").exists() else pd.DataFrame()
tabs = st.tabs(["Vue générale","Équipements","Maintenance prédictive","Analytics","Data Quality","Pipeline Monitoring"])
with tabs[0]:
    cols = st.columns(5)
    row = kpi.iloc[0]
    for col, label, key in zip(cols,["Événements","Équipements","Pannes","Taux de panne","À risque"],["total_events","total_equipment","failures","failure_rate","at_risk_equipment"]): col.metric(label, f"{row[key]:.2%}" if key == "failure_rate" else f"{row[key]:,.0f}")
with tabs[1]: st.dataframe(eq, use_container_width=True)
with tabs[2]: st.dataframe(eq.sort_values("risk_score", ascending=False).head(20) if not eq.empty else eq, use_container_width=True)
with tabs[3]:
    daily_path = gold / "gold_daily.csv"; st.line_chart(pd.read_csv(daily_path).set_index("day") if daily_path.exists() else pd.DataFrame())
with tabs[4]:
    q = ROOT / "reports/quality.json"; st.json(__import__("json").loads(q.read_text()) if q.exists() else {"status":"non exécuté"})
with tabs[5]:
    p = ROOT / "reports/pipeline_summary.json"; st.json(__import__("json").loads(p.read_text()) if p.exists() else {"status":"pipeline non exécuté"})

