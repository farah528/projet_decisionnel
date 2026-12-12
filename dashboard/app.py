
from pathlib import Path
import json

import pandas as pd
import streamlit as st
import plotly.express as px



# ==================================================
# 1. CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data"
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="MaintiX AI | Industrial Intelligence",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BG = "#0B1120"
CARD = "#111C2E"
BLUE = "#2563EB"
TURQUOISE = "#20D6C7"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
BORDER = "#263449"


# ==================================================
# 2. STYLE CSS
# ==================================================

st.markdown("""
<style>
    .stApp {
        background-color: #0B1120;
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] {
        background-color: #111C2E;
        border-right: 1px solid #263449;
    }

    [data-testid="stHeader"] {
        background-color: transparent;
    }

    h1, h2, h3 {
        color: #F1F5F9 !important;
    }

    p, label {
        color: #CBD5E1;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    div[data-testid="stMetric"] {
        background: #111C2E;
        border: 1px solid #263449;
        padding: 20px;
        border-radius: 14px;
    }

    div[data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    div[data-testid="stMetricValue"] {
        color: #20D6C7;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #263449;
        border-radius: 10px;
    }

    div.stButton > button {
        background-color: #2563EB;
        color: white;
        border: none;
        border-radius: 8px;
    }

    div.stButton > button:hover {
        background-color: #1D4ED8;
        color: white;
    }

    .main-header {
        background: linear-gradient(120deg, #111C2E, #142B48);
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #263449;
        margin-bottom: 25px;
    }

    .main-header p {
        color: #94A3B8;
        margin-bottom: 0;
    }

    .main-brand span {
        font-size: 30px;
        font-weight: 800;
        color: #20D9D2;
    }

    .main-brand p {
        color: #94A3B8;
        font-size: 13px;
        margin-top: 3px;
    }

    .status-box {
        background: #111C2E;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #263449;
    }

    .section-label {
        color: #20D6C7;
        font-size: 11px;
        font-weight: bold;
        letter-spacing: 1.5px;
        margin-top: 15px;
    }

    .status-badge {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }

    .status-green {
        color: #4ADE80;
        background: #123526;
    }

    .status-orange {
        color: #FDBA74;
        background: #422510;
    }

    .status-red {
        color: #FCA5A5;
        background: #451A1A;
    }
</style>
""", unsafe_allow_html=True)



# ==================================================
# 3. FONCTIONS DE CHARGEMENT ET GENERATION DES RAPPORTS
# ==================================================

from datetime import datetime, timezone

# Création du dossier des rapports
REPORTS.mkdir(parents=True, exist_ok=True)

QUALITY_REPORT_PATH = REPORTS / "maintix_quality_report.json"
PIPELINE_REPORT_PATH = REPORTS / "maintix_pipeline_report.json"


# --------------------------------------------------
# 3.1 LECTURE DES FICHIERS
# --------------------------------------------------

def read_csv(path):
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception as error:
            st.warning(f"Erreur de lecture de {path.name}: {error}")
    return pd.DataFrame()


def read_json(path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:
            st.warning(f"Erreur de lecture de {path.name}: {error}")
    return default


# --------------------------------------------------
# 3.2 FONCTIONS UTILITAIRES
# --------------------------------------------------

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def find_column(df, candidates):
    """Recherche une colonne parmi plusieurs noms possibles."""
    for candidate in candidates:
        if candidate in df.columns:
            return candidate
    return None


def status_badge(status):
    """Affiche un badge de statut."""
    value = str(status).lower()

    if any(word in value for word in [
        "success", "passed", "normal", "healthy", "ok"
    ]):
        css = "status-green"
        label = "NORMAL"

    elif any(word in value for word in [
        "warning", "partial", "attention"
    ]):
        css = "status-orange"
        label = "WARNING"

    elif any(word in value for word in [
        "error", "failed", "critical", "failure"
    ]):
        css = "status-red"
        label = "CRITICAL"

    else:
        css = "status-orange"
        label = "UNKNOWN"

    st.markdown(
        f'<span class="status-badge {css}">{label}</span>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# 3.3 SAUVEGARDE DES RAPPORTS
# --------------------------------------------------

def save_report(path, report):
    """Sauvegarde un rapport au format JSON."""
    REPORTS.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )


# --------------------------------------------------
# 3.4 GENERATION DU RAPPORT DATA QUALITY
# --------------------------------------------------

def generate_quality_report():
    """Génère un rapport détaillé sur la qualité des données."""

    checks = (
        quality.get("checks", {})
        if isinstance(quality, dict) else {}
    )

    passed_checks = sum(
        1 for result in checks.values()
        if result is True
    )

    failed_checks = sum(
        1 for result in checks.values()
        if result is False
    )

    total_checks = len(checks)

    report = {
        "report_name": "MaintiX AI - Data Quality Report",
        "project": "Predictive Maintenance",
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "summary": {
            "validation_status": quality.get("passed"),
            "records_validated": quality.get("rows", 0),
            "total_checks": total_checks,
            "passed_checks": passed_checks,
            "failed_checks": failed_checks,
            "success_rate_percent": (
                round((passed_checks / total_checks) * 100, 2)
                if total_checks > 0 else None
            )
        },

        "validation_checks": checks,
        "source_data": quality
    }

    return report



# --------------------------------------------------
# 3.5 GENERATION DU RAPPORT PIPELINE & INFRASTRUCTURE
# --------------------------------------------------

from datetime import datetime, timezone

# Chemin du rapport sauvegardé
REPORTS.mkdir(parents=True, exist_ok=True)

PIPELINE_REPORT_PATH = REPORTS / "maintix_pipeline_report.json"


def generate_pipeline_report():
    """
    Génère un rapport détaillé sur le pipeline
    et l'infrastructure MaintiX AI.
    """

    # Vérification des données du pipeline
    pipeline_data = (
        pipeline.get("pipeline", {})
        if isinstance(pipeline, dict) else {}
    )

    # Récupération des données qualité
    quality_data = (
        pipeline.get("quality", {})
        if isinstance(pipeline, dict) else {}
    )

    # Construction du rapport
    report = {
        "report_name": "MaintiX AI - Pipeline and Infrastructure Report",
        "project": "Predictive Maintenance",
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "summary": {
            "pipeline_status": pipeline.get(
                "status", "Not specified"
            ) if isinstance(pipeline, dict) else "Not specified",

            "bronze_records": pipeline_data.get("bronze"),
            "silver_records": pipeline_data.get("silver"),
            "gold_records": pipeline_data.get("gold"),
            "rejected_records": pipeline_data.get("rejected"),
            "quality_status": quality_data.get("passed")
        },

        "pipeline_details": pipeline_data,
        "quality_details": quality_data,

        # Conservation des données sources
        "source_data": pipeline
    }

    return report


def save_pipeline_report():
    """
    Génère et sauvegarde le rapport au format JSON.
    """

    report = generate_pipeline_report()

    REPORTS.mkdir(parents=True, exist_ok=True)

    with open(
        PIPELINE_REPORT_PATH,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )

    return report



# ==================================================
# 4. CHARGEMENT DES DONNEES
# ==================================================

kpi_df = read_csv(GOLD / "gold_kpi.csv")
equipment_df = read_csv(GOLD / "gold_equipment.csv")
daily_df = read_csv(GOLD / "gold_daily.csv")

pipeline = read_json(
    REPORTS / "pipeline_summary.json",
    {"status": "Pipeline non exécuté"}
)

quality = read_json(
    REPORTS / "quality.json",
    {}
)

# Récupération de la qualité depuis le rapport du pipeline
if not quality and isinstance(pipeline.get("quality"), dict):
    quality = pipeline["quality"]

default_kpi = {
    "total_events": 0,
    "total_equipment": 0,
    "failures": 0,
    "failure_rate": 0,
    "at_risk_equipment": 0
}

if not kpi_df.empty:
    kpi = {**default_kpi, **kpi_df.iloc[0].to_dict()}
else:
    kpi = default_kpi


# ==================================================
# 5. DETECTION DES COLONNES
# ==================================================

equipment_col = find_column(
    equipment_df,
    ["equipment_id", "machine_id", "asset_id"]
)

date_col = find_column(
    equipment_df,
    ["timestamp", "date", "day", "event_timestamp", "created_at"]
)

failure_col = find_column(
    equipment_df,
    ["failure_type", "failure_mode", "failure_category", "type_panne"]
)

risk_col = find_column(
    equipment_df,
    ["risk_score"]
)

daily_date_col = find_column(
    daily_df,
    ["day", "date", "timestamp"]
)

daily_failure_col = find_column(
    daily_df,
    ["failures", "failure_count", "total_failures"]
)



# ==================================================
# 6. SIDEBAR - PROFESSIONAL NAVIGATION
# ==================================================

st.markdown("""
<style>
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101B2D 0%, #0B1120 100%);
    border-right: 1px solid #263449;
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px 10px 25px 10px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    margin-bottom: 25px;
}

.brand-icon {
    background: linear-gradient(135deg, #087CF0, #20D9D2);
    width: 43px;
    height: 43px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 23px;
}

.sidebar-brand h2 {
    color: #FFFFFF;
    font-size: 23px;
    font-weight: 800;
    margin: 0;
}

.sidebar-brand h2 span {
    color: #20D9D2;
}

.sidebar-brand p {
    color: #8495A8;
    font-size: 9px;
    letter-spacing: 2px;
    margin: 4px 0 0 0;
}

.nav-section {
    color: #64748B;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin: 22px 0 8px 8px;
}

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 5px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #172A40;
    border-color: #263449;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:has(
    input:checked
) {
    background: #173B56;
    border: 1px solid #2563EB;
}

[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #CBD5E1 !important;
    font-size: 13px;
    font-weight: 600;
}


/* PREMIUM DASHBOARD */

.block-container {
    max-width: 1600px;
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
}

.main-header {
    background: linear-gradient(120deg, #111C2E 0%, #173B56 100%);
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #263449;
    margin-bottom: 25px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.18);
}

.main-brand span {
    font-size: 34px;
    font-weight: 850;
    letter-spacing: -1px;
    color: #20D9D2;
}

.main-brand p {
    color: #A8B8CA;
    font-size: 13px;
    margin-top: 5px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #111C2E, #14243A);
    border: 1px solid #263449;
    padding: 20px;
    border-radius: 15px;
    transition: all 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    border-color: #20D6C7;
    transform: translateY(-3px);
}

div[data-testid="stMetricValue"] {
    color: #20D6C7;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background: #111C2E;
    border: 1px solid #263449;
    border-radius: 14px;
    padding: 8px;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px 10px 25px 10px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    margin-bottom: 20px;
}

.brand-icon {
    background: linear-gradient(135deg, #087CF0, #20D9D2);
    width: 43px;
    height: 43px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 23px;
}

.sidebar-brand h2 {
    color: white;
    font-size: 23px;
    font-weight: 800;
    margin: 0;
}

.sidebar-brand h2 span {
    color: #20D9D2;
}

.sidebar-brand p {
    color: #8495A8;
    font-size: 9px;
    letter-spacing: 2px;
    margin: 4px 0 0;
}

.nav-section {
    color: #20D6C7;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin: 20px 0 8px;
}

.maintix-footer {
    margin-top: 50px;
    padding: 25px 30px;
    background: linear-gradient(135deg, #111C2E, #0B1120);
    border: 1px solid #263449;
    border-radius: 14px;
}

.footer-brand {
    display: flex;
    align-items: center;
    gap: 9px;
    flex-wrap: wrap;
    margin-bottom: 10px;
}

.footer-logo { font-size: 22px; }

.footer-name {
    color: #F1F5F9;
    font-size: 19px;
    font-weight: 800;
}

.footer-tagline {
    color: #20D6C7;
    font-size: 13px;
}

.footer-description {
    color: #94A3B8;
    font-size: 12px;
    line-height: 1.8;
}

.footer-divider {
    height: 1px;
    background: #263449;
    margin: 20px 0 15px;
}

.footer-bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    color: #64748B;
    font-size: 11px;
}

.footer-status {
    color: #20D6C7;
    font-weight: 600;
}

.status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #20D6C7;
    margin-right: 6px;
}


</style>
""", unsafe_allow_html=True)


with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="brand-icon">⚙️</div>
        <div>
            <h2>MaintiX <span>AI</span></h2>
            <p>INDUSTRIAL INTELLIGENCE</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="nav-section">WORKSPACE</div>',
                unsafe_allow_html=True)

    nav_options = {
        "Dashboard": "Dashboard",
        "Asset Management": "Asset Management",
        "AI Predictions": "AI Predictions",
        "Data Analytics": "Data Analytics",
        "Data Quality": "Data Quality",
        "Pipeline & Infrastructure": "Pipeline & Infrastructure"
    }

    selected = st.radio(
        "Navigation",
        list(nav_options.keys()),
        label_visibility="collapsed",
        key="main_navigation"
    )

    page = nav_options[selected]

    st.divider()


    if st.button("↻ Refresh Dashboard", use_container_width=True):
        st.rerun()




# ==================================================
# 7. HEADER
# ==================================================

st.markdown("""
<div class="main-header">
    <div class="main-brand">
        <span>MaintiX AI</span>
        <p>Intelligent Predictive Maintenance Platform</p>
    </div>
</div>
""", unsafe_allow_html=True)


# ==================================================
# 8. FILTRES GLOBAUX
# ==================================================

st.subheader("Filtres et recherche")

f1, f2, f3 = st.columns(3)

filtered_equipment = equipment_df.copy()
filtered_daily = daily_df.copy()

selected_equipment = "Tous"
selected_failure = "Tous"

# Filtre équipement
with f1:

    if equipment_col:
        equipment_options = sorted(
            equipment_df[equipment_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_equipment = st.selectbox(
            "Équipement",
            ["Tous"] + equipment_options
        )
    else:
        st.selectbox(
            "Équipement",
            ["Non disponible"],
            disabled=True
        )

# Filtre type de panne
with f2:

    if failure_col:
        failure_options = sorted(
            equipment_df[failure_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_failure = st.selectbox(
            "Type de panne",
            ["Tous"] + failure_options
        )
    else:
        st.selectbox(
            "Type de panne",
            ["Non disponible"],
            disabled=True
        )

# Filtre période
with f3:

    if date_col:
        date_values = pd.to_datetime(
            equipment_df[date_col],
            errors="coerce"
        ).dropna()

    elif daily_date_col:
        date_values = pd.to_datetime(
            daily_df[daily_date_col],
            errors="coerce"
        ).dropna()

    else:
        date_values = pd.Series(dtype="datetime64[ns]")

    if not date_values.empty:

        min_date = date_values.min().date()
        max_date = date_values.max().date()

        selected_dates = st.date_input(
            "Période",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

    else:
        selected_dates = None
        st.caption("Période non disponible dans les données.")

# Application des filtres équipement et panne
if equipment_col and selected_equipment != "Tous":
    filtered_equipment = filtered_equipment[
        filtered_equipment[equipment_col].astype(str)
        == selected_equipment
    ]

if failure_col and selected_failure != "Tous":
    filtered_equipment = filtered_equipment[
        filtered_equipment[failure_col].astype(str)
        == selected_failure
    ]

# Application du filtre de date
if date_col and selected_dates and len(selected_dates) == 2:

    filtered_equipment["_filter_date"] = pd.to_datetime(
        filtered_equipment[date_col],
        errors="coerce"
    )

    start_date, end_date = selected_dates

    filtered_equipment = filtered_equipment[
        filtered_equipment["_filter_date"].dt.date.between(
            start_date, end_date
        )
    ]

    filtered_equipment = filtered_equipment.drop(
        columns=["_filter_date"]
    )

if daily_date_col and selected_dates and len(selected_dates) == 2:

    filtered_daily["_filter_date"] = pd.to_datetime(
        filtered_daily[daily_date_col],
        errors="coerce"
    )

    start_date, end_date = selected_dates

    filtered_daily = filtered_daily[
        filtered_daily["_filter_date"].dt.date.between(
            start_date, end_date
        )
    ]

    filtered_daily = filtered_daily.drop(
        columns=["_filter_date"]
    )

st.caption(
    f"{len(filtered_equipment):,} ligne(s) équipement après filtrage. "
    "Les KPI globaux restent issus de gold_kpi.csv."
)

st.divider()



# ==================================================
# 9. DASHBOARD - INDUSTRIAL OVERVIEW
# ==================================================

if page == "Dashboard":

    st.subheader("Industrial Overview")
    st.caption(
        "Monitor equipment performance and industrial operations."
    )

    # KPI CARDS
    c1, c2, c3, c4, c5 = st.columns(5)

    metrics = [
        ("Total Events", "total_events", False),
        ("Total Machines", "total_equipment", False),
        ("Failure Events", "failures", False),
        ("Failure Rate", "failure_rate", True),
        ("Machines at Risk", "at_risk_equipment", False)
    ]

    for col, (label, key, percentage) in zip(
        [c1, c2, c3, c4, c5], metrics
    ):
        value = number(kpi.get(key))

        formatted = (
            f"{value:.2%}" if percentage
            else f"{value:,.0f}"
        )

        col.metric(label, formatted)

    st.divider()

    # DAILY FAILURE TREND
    st.subheader("Failure Trend")

    if not filtered_daily.empty and daily_date_col:

        chart_data = filtered_daily.copy()

        chart_data[daily_date_col] = pd.to_datetime(
            chart_data[daily_date_col],
            errors="coerce"
        )

        chart_data = chart_data.dropna(
            subset=[daily_date_col]
        )

        if daily_failure_col:

            chart_data[daily_failure_col] = pd.to_numeric(
                chart_data[daily_failure_col],
                errors="coerce"
            )

            fig = px.area(
                chart_data,
                x=daily_date_col,
                y=daily_failure_col,
                markers=True,
                template="plotly_dark",
                title="Daily Failure Evolution"
            )

            fig.update_traces(
                line_color="#20D6C7",
                fillcolor="rgba(32,214,199,0.12)"
            )

            fig.update_layout(
                paper_bgcolor=CARD,
                plot_bgcolor=CARD,
                font_color=TEXT
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info(
                "Aucune colonne de nombre de pannes "
                "détectée dans gold_daily.csv."
            )

    else:
        st.info("Daily data is not available.")

    st.divider()

    left, right = st.columns(2)

    # RISK DISTRIBUTION
    with left:

        st.subheader("Equipment Risk Distribution")

        if risk_col and not filtered_equipment.empty:

            risk_data = filtered_equipment.copy()

            risk_data[risk_col] = pd.to_numeric(
                risk_data[risk_col],
                errors="coerce"
            )

            risk_data = risk_data.dropna(
                subset=[risk_col]
            )

            if not risk_data.empty:

                scale = (
                    100 if risk_data[risk_col].max() > 1 else 1
                )

                warning_limit = 0.40 * scale
                critical_limit = 0.75 * scale

                risk_data["Risk Category"] = risk_data[
                    risk_col
                ].apply(
                    lambda x: (
                        "Critical" if x >= critical_limit
                        else "Warning" if x >= warning_limit
                        else "Normal"
                    )
                )

                risk_counts = (
                    risk_data["Risk Category"]
                    .value_counts()
                    .rename_axis("Category")
                    .reset_index(name="Machines")
                )

                fig = px.pie(
                    risk_counts,
                    names="Category",
                    values="Machines",
                    hole=0.65,
                    color="Category",
                    color_discrete_map={
                        "Normal": "#22C55E",
                        "Warning": "#F59E0B",
                        "Critical": "#EF4444"
                    },
                    template="plotly_dark"
                )

                fig.update_layout(
                    paper_bgcolor=CARD,
                    font_color=TEXT
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No usable risk scores.")

        else:
            st.info("Risk scores are unavailable.")

    # FAILURE TYPE DISTRIBUTION
    with right:

        st.subheader("Failure Type Distribution")

        if failure_col and not filtered_equipment.empty:

            failure_counts = (
                filtered_equipment[failure_col]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
                .reset_index()
            )

            failure_counts.columns = [
                "Failure Type", "Count"
            ]

            fig = px.bar(
                failure_counts,
                x="Failure Type",
                y="Count",
                color="Count",
                template="plotly_dark",
                title="Failures by Category"
            )

            fig.update_layout(
                paper_bgcolor=CARD,
                plot_bgcolor=CARD,
                font_color=TEXT,
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Failure categories are unavailable.")

    st.divider()

    # TOP EQUIPMENT
    st.subheader("Equipment Monitoring")

    if not filtered_equipment.empty:

        display_df = filtered_equipment.copy()

        if risk_col:

            display_df[risk_col] = pd.to_numeric(
                display_df[risk_col],
                errors="coerce"
            )

            display_df = display_df.sort_values(
                risk_col,
                ascending=False,
                na_position="last"
            )

        st.dataframe(
            display_df.head(10),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No equipment data available.")



# ==================================================
# 10. ASSET MANAGEMENT
# ==================================================

elif page == "Asset Management":

    st.subheader("Asset Management")
    st.caption("Gestion et surveillance des équipements industriels.")

    if not filtered_equipment.empty:

        search = st.text_input(
            "🔎 Rechercher un équipement par identifiant"
        )

        table_df = filtered_equipment.copy()

        if search and equipment_col:

            table_df = table_df[
                table_df[equipment_col].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if risk_col:
            table_df[risk_col] = pd.to_numeric(
                table_df[risk_col],
                errors="coerce"
            )

            sort_options = table_df.columns.tolist()

            sort_column = st.selectbox(
                "Trier les données par",
                sort_options
            )

            ascending = st.checkbox(
                "Ordre croissant",
                value=True
            )

            table_df = table_df.sort_values(
                sort_column,
                ascending=ascending,
                na_position="last"
            )

        st.dataframe(
            table_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"{len(table_df)} équipement(s) affiché(s)."
        )

        csv = table_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Exporter en CSV",
            data=csv,
            file_name="equipment_data.csv",
            mime="text/csv"
        )

        if equipment_col:

            machine_options = (
                table_df[equipment_col]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            if machine_options:

                selected_machine = st.selectbox(
                    "Select a machine",
                    machine_options,
                    key="machine_details"
                )

                machine_data = table_df[
                    table_df[equipment_col].astype(str)
                    == selected_machine
                ]

                st.markdown(
                    f"### Equipment: {selected_machine}"
                )

                st.dataframe(
                    machine_data,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download Machine Data",
                    data=machine_data.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name=f"{selected_machine}_details.csv",
                    mime="text/csv"
                )

    else:
        st.info("Aucune donnée d'équipement disponible.")


# ==================================================
# 11. AI PREDICTIONS
# ==================================================

elif page == "AI Predictions":

    st.subheader("AI Predictions")
    st.caption("Analyse des scores de risque des équipements.")

    if not filtered_equipment.empty and risk_col:

        risk_df = filtered_equipment.copy()
        risk_df[risk_col] = pd.to_numeric(risk_df[risk_col], errors="coerce")
        risk_df = risk_df.dropna(subset=[risk_col])

        if not risk_df.empty:

            scale = 100 if risk_df[risk_col].max() > 1 else 1
            warning_limit = 0.40 * scale
            critical_limit = 0.75 * scale

            def risk_status(score):
                if score >= critical_limit:
                    return "CRITICAL"
                if score >= warning_limit:
                    return "WARNING"
                return "NORMAL"

            risk_df["Status"] = risk_df[risk_col].apply(risk_status)
            risk_df = risk_df.sort_values(risk_col, ascending=False)

            critical = (risk_df["Status"] == "CRITICAL").sum()
            warning = (risk_df["Status"] == "WARNING").sum()
            normal = (risk_df["Status"] == "NORMAL").sum()

            a, b, c = st.columns(3)
            a.metric("Critical", int(critical))
            b.metric("Warning", int(warning))
            c.metric("Normal", int(normal))

            st.divider()
            st.subheader("Top 20 des équipements à risque")

            chart_df = risk_df.head(20)
            if equipment_col:
                x_column = equipment_col
            else:
                chart_df = chart_df.reset_index()
                x_column = "index"

            fig = px.bar(
                chart_df,
                x=x_column,
                y=risk_col,
                color="Status",
                color_discrete_map={
                    "NORMAL": "#22C55E",
                    "WARNING": "#F59E0B",
                    "CRITICAL": "#EF4444"
                },
                template="plotly_dark",
                title="Classement des équipements"
            )
            fig.update_layout(paper_bgcolor=CARD, plot_bgcolor=CARD, font_color=TEXT)
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Tableau des risques")
            st.dataframe(risk_df, use_container_width=True, hide_index=True)

            st.divider()
            st.subheader("AI Explainability")
            st.caption("Explore the numerical variables associated with equipment risk scores.")

            numeric_features = [
                column
                for column in risk_df.select_dtypes(include="number").columns
                if column != risk_col
            ]

            if numeric_features:
                selected_feature = st.selectbox(
                    "Select an indicator",
                    numeric_features,
                    key="explainability_feature"
                )

                fig = px.scatter(
                    risk_df,
                    x=selected_feature,
                    y=risk_col,
                    template="plotly_dark",
                    title=f"{selected_feature} vs Risk Score"
                )
                fig.update_layout(paper_bgcolor=CARD, plot_bgcolor=CARD, font_color=TEXT)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No numerical explanatory variables available.")

            st.warning(
                "Les seuils de statut sont illustratifs et doivent être "
                "validés selon la définition de risk_score."
            )

        else:
            st.info("Aucun score de risque exploitable.")

    else:
        st.info("La colonne risk_score n'est pas disponible dans les données Gold.")


# ==================================================
# 12. DATA ANALYTICS
# ==================================================

elif page == "Data Analytics":

    st.subheader("Data Analytics")
    st.caption("Exploration statistique des données industrielles.")

    if not filtered_equipment.empty:

        numeric_columns = filtered_equipment.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:

            selected_variable = st.selectbox(
                "Sélectionner une variable",
                numeric_columns
            )

            left, right = st.columns(2)

            with left:

                fig = px.histogram(
                    filtered_equipment,
                    x=selected_variable,
                    nbins=30,
                    template="plotly_dark",
                    title=f"Distribution de {selected_variable}"
                )

                fig.update_layout(
                    paper_bgcolor=CARD,
                    plot_bgcolor=CARD,
                    font_color=TEXT
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with right:

                fig = px.box(
                    filtered_equipment,
                    y=selected_variable,
                    template="plotly_dark",
                    title=f"Analyse de {selected_variable}"
                )

                fig.update_layout(
                    paper_bgcolor=CARD,
                    plot_bgcolor=CARD,
                    font_color=TEXT
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            st.divider()

            st.subheader("Matrice de corrélation")

            if len(numeric_columns) >= 2:

                correlation = (
                    filtered_equipment[numeric_columns]
                    .corr()
                )

                fig = px.imshow(
                    correlation,
                    text_auto=".2f",
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    template="plotly_dark",
                    title="Corrélation entre variables"
                )

                fig.update_layout(
                    paper_bgcolor=CARD,
                    font_color=TEXT
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            st.subheader("Statistiques descriptives")

            st.dataframe(
                filtered_equipment[numeric_columns].describe(),
                use_container_width=True
            )

        else:
            st.info("Aucune variable numérique disponible.")

    else:
        st.info("Aucune donnée disponible pour l'analyse.")



# ==================================================
# 12. DATA QUALITY
# ==================================================


# ==================================================
# DATA QUALITY
# ==================================================

elif page == "Data Quality":

    st.subheader("Data Quality")
    st.caption(
        "Contrôle de la qualité, de la cohérence "
        "et de la fiabilité des données du pipeline."
    )

    # Récupération des informations
    checks = quality.get("checks", {})
    rows = quality.get("rows", 0)
    passed = quality.get("passed")

    # --------------------------------------------------
    # 1. QUALITY STATUS
    # --------------------------------------------------

    st.markdown("### Quality Status")

    if passed is True:
        st.success("Data Quality Validation Passed")

    elif passed is False:
        st.error("Data Quality Validation Failed")

    else:
        st.warning("Data Quality: Non exécuté ou rapport indisponible")

    # --------------------------------------------------
    # 2. QUALITY KPI
    # --------------------------------------------------

    total_checks = len(checks)

    passed_checks = sum(
        1 for result in checks.values()
        if result is True
    )

    failed_checks = sum(
        1 for result in checks.values()
        if result is False
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Records Validated",
        f"{rows:,}"
    )

    col2.metric(
        "Passed Checks",
        passed_checks
    )

    col3.metric(
        "Failed Checks",
        failed_checks
    )

    st.divider()

    # --------------------------------------------------
    # 3. VALIDATION DETAILS
    # --------------------------------------------------

    st.markdown("### Validation Details")

    if checks:

        quality_rows = []

        for check_name, result in checks.items():

            quality_rows.append({
                "Quality Check": check_name.replace("_", " ").title(),
                "Status": (
                    "PASSED" if result is True
                    else "FAILED" if result is False
                    else "NOT CONFIRMED"
                )
            })

        quality_df = pd.DataFrame(quality_rows)

        st.dataframe(
            quality_df,
            use_container_width=True,
            hide_index=True
        )

        if total_checks > 0:
            success_rate = (passed_checks / total_checks) * 100

            st.markdown("### Quality Score")

            st.progress(success_rate / 100)

            st.metric(
                "Validation Success Rate",
                f"{success_rate:.1f}%"
            )

    else:

        st.info(
            "Aucun contrôle de qualité disponible. "
            "Exécutez le pipeline pour générer les résultats."
        )

    st.divider()

    # --------------------------------------------------
    # 4. DETAILED QUALITY REPORT
    # --------------------------------------------------

    st.markdown("### Quality Report")

    if quality:

        with st.expander("View detailed quality report"):
            st.json(quality)

        st.download_button(
            label="Download Quality Report",
            data=json.dumps(
                quality,
                indent=4,
                ensure_ascii=False
            ),
            file_name="maintix_quality_report.json",
            mime="application/json"
        )

    else:

        st.warning("No quality report available.")

    st.caption(
        "The displayed indicators are based on the quality "
        "checks recorded during the latest available execution."
    )


# ==================================================
# 13. PIPELINE & INFRASTRUCTURE
# ==================================================

elif page == "Pipeline & Infrastructure":

    st.subheader("Pipeline & Infrastructure")
    st.caption(
        "Monitoring des couches de données et suivi "
        "de l'exécution du pipeline Big Data."
    )

    # --------------------------------------------------
    # 1. VERIFICATION DU RAPPORT
    # --------------------------------------------------

    pipeline_report_path = REPORTS / "pipeline_summary.json"

    st.markdown("### Pipeline Execution Status")

    if not pipeline_report_path.exists():

        st.error("Aucun rapport d'exécution local trouvé.")

        st.info(
            "Pour générer un rapport, exécutez : "
            "`python scripts/run_local_pipeline.py`"
        )

    elif not pipeline:

        st.error("Le rapport existe, mais il est vide ou illisible.")

    else:

        pipeline_data = pipeline.get("pipeline", {})
        quality_data = pipeline.get("quality", {})

        if not pipeline_data:

            st.warning(
                "Le rapport est disponible, mais sa structure "
                "ne contient pas les informations attendues."
            )

        else:

            st.success("Dernière exécution locale enregistrée")

            # --------------------------------------------------
            # 2. RESUME DES COUCHES
            # --------------------------------------------------

            st.divider()
            st.markdown("### Data Processing Overview")

            bronze = pipeline_data.get("bronze", 0)
            silver = pipeline_data.get("silver", 0)
            gold = pipeline_data.get("gold", 0)
            rejected = pipeline_data.get("rejected", 0)

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Bronze Records", f"{bronze:,}")
            col2.metric("Silver Records", f"{silver:,}")
            col3.metric("Gold Records", f"{gold:,}")
            col4.metric("Rejected Records", f"{rejected:,}")

            # --------------------------------------------------
            # 3. MEDALLION ARCHITECTURE
            # --------------------------------------------------

            st.divider()
            st.markdown("### Medallion Architecture")

            stages = [
                {
                    "name": "Bronze Layer",
                    "description": "Raw data ingestion",
                    "count": bronze,
                    "color": "#CD7F32"
                },
                {
                    "name": "Silver Layer",
                    "description": "Cleaned and validated data",
                    "count": silver,
                    "color": "#94A3B8"
                },
                {
                    "name": "Gold Layer",
                    "description": "Business-ready aggregated data",
                    "count": gold,
                    "color": "#EAB308"
                }
            ]

            for stage in stages:

                st.markdown(f"**{stage['name']}**")
                st.caption(stage["description"])

                st.metric(
                    label="Processed records",
                    value=f"{stage['count']:,}"
                )

                st.divider()

            # --------------------------------------------------
            # 4. DATA QUALITY
            # --------------------------------------------------

            st.markdown("### Data Quality Validation")

            quality_passed = quality_data.get("passed")

            if quality_passed is True:
                st.success("All reported quality checks passed.")

            elif quality_passed is False:
                st.error("One or more quality checks failed.")

            else:
                st.info("Quality validation status is not specified.")

            checks = quality_data.get("checks", {})

            if checks:

                quality_rows = []

                for check_name, result in checks.items():

                    quality_rows.append({
                        "Validation Check": check_name.replace("_", " ").title(),
                        "Result": "PASSED" if result else "FAILED"
                    })

                quality_df = pd.DataFrame(quality_rows)

                st.dataframe(
                    quality_df,
                    use_container_width=True,
                    hide_index=True
                )

            # --------------------------------------------------
            # 5. REJECTED RECORDS
            # --------------------------------------------------

            st.markdown("### Rejected Records")

            if rejected == 0:
                st.success("No rejected records reported.")
            else:
                st.warning(
                    f"{rejected:,} rejected records reported."
                )

            # --------------------------------------------------
            # 6. RAPPORT DETAILLE
            # --------------------------------------------------

            st.divider()
            st.markdown("### Detailed Execution Report")

            with st.expander("View JSON execution report"):

                st.json(pipeline)

            st.download_button(
                label="Download Pipeline Report",
                data=json.dumps(
                    pipeline,
                    indent=4,
                    ensure_ascii=False
                ),
                file_name="maintix_pipeline_report.json",
                mime="application/json"
            )

    # --------------------------------------------------
    # 7. INFRASTRUCTURE INFORMATION
    # --------------------------------------------------

    st.divider()
    st.markdown("### Big Data Infrastructure")

    infrastructure = [
        ("PostgreSQL", "Operational role: Data storage"),
        ("Debezium", "Operational role: Change Data Capture"),
        ("Apache Kafka", "Operational role: Real-time event streaming"),
        ("Apache Spark", "Operational role: Distributed data processing"),
        ("Delta Lake", "Operational role: Medallion data storage"),
        ("Apache Airflow", "Operational role: Workflow orchestration"),
        ("MLflow", "Operational role: ML experiment tracking"),
        ("Prometheus & Grafana", "Operational role: Monitoring and metrics")
    ]

    for service, description in infrastructure:

        col1, col2 = st.columns([1, 3])

        col1.write(f"**{service}**")
        col2.caption(description)

    st.warning(
        "The information above describes the architecture. "
        "The local execution report does not independently confirm "
        "that Kafka, Spark, Debezium, Airflow, MLflow, Prometheus "
        "or Grafana are currently running."
    )


# ==================================================
# 14. FOOTER
# ==================================================
st.markdown(
    """
<div class="maintix-footer">
    <div class="footer-brand">
        <span class="footer-logo">⚙️</span>
        <span class="footer-name">MaintiX AI</span>
        <span class="footer-tagline">| Industrial Intelligence</span>
    </div>
    <div class="footer-description">
        Intelligent Predictive Maintenance Platform
    </div>
    <div class="footer-divider"></div>
    <div class="footer-bottom">
        <span>© 2026 MaintiX AI. All rights reserved.</span>
        <span class="footer-status">
            <span class="status-dot"></span>
            Predict. Prevent. Optimize.
        </span>
    </div>
</div>
""",
    unsafe_allow_html=True
)
