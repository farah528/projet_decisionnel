"""Génère les livrables académiques à partir des résultats présents dans reports/."""
from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "docs"; OUT.mkdir(exist_ok=True)
summary = json.loads((ROOT / "reports/pipeline_summary.json").read_text(encoding="utf-8")) if (ROOT / "reports/pipeline_summary.json").exists() else {"pipeline":{},"quality":{}}

SECTIONS = [
("Introduction générale", "Ce projet répond au besoin de réduire les arrêts imprévus en reliant ingestion événementielle, traitement distribué, qualité, analytique et prédiction. Le résultat exécuté localement produit des couches Bronze, Silver et Gold consultables par le dashboard."),
("Contexte et problématique métier", "Les équipements industriels génèrent des signaux dont la température, la vitesse, le couple et l'usure peuvent précéder une défaillance. Une plateforme décisionnelle doit conserver l'événement brut, garantir sa qualité et rendre l'alerte explicable."),
("Objectifs du projet", "Les objectifs sont l'ingestion CDC, la conservation Medallion, la qualité mesurable, le cube analytique, l'entraînement Spark MLlib, la traçabilité MLflow, l'orchestration Airflow et la restitution Streamlit."),
("Étude des sources de données", "AI4I 2020 est utilisé comme référence métier. Le générateur local préserve les variables et relations utiles, mais marque chaque ligne is_synthetic=true afin de séparer simulation et observation réelle."),
("Architecture Kappa", "Le flux principal est événementiel : PostgreSQL reçoit les changements, Debezium les publie dans Kafka, Spark Structured Streaming les écrit dans Delta Bronze, puis les transformations produisent Silver et Gold. Cette logique évite de maintenir deux architectures distinctes."),
("Architecture Medallion", "Bronze conserve raw_message, ingestion_ts et l'identifiant source. Silver convertit les types, rejette les lignes invalides et déduplique. Gold expose KPI, statistiques par équipement, séries temporelles et features ML."),
("Technologies", "PostgreSQL apporte la persistance transactionnelle, Kafka la diffusion, Debezium le CDC, Spark le traitement distribué, Delta la reprise idempotente, Great Expectations les règles, Airflow l'orchestration, MLflow le suivi, Streamlit la restitution et Prometheus/Grafana l'observabilité."),
("Qualité des données", "Les règles vérifient les colonnes obligatoires, l'unicité des identifiants, les températures, la positivité de la vitesse, le couple, les timestamps et les étiquettes de panne. Les résultats sont enregistrés dans reports/quality.json."),
("Analytics et cube SQL", "Le cube analytique se décline par temps, équipement et type. Les mesures comprennent événements, pannes, température moyenne et maximale, vitesse moyenne, taux de défaillance et équipements à risque."),
("Machine Learning", "Le pipeline Spark MLlib assemble cinq variables physiques et entraîne un Random Forest. Les métriques sont calculées uniquement après exécution du job. Le modèle est sauvegardé dans un chemin versionné et peut être enregistré dans MLflow."),
("MLOps et orchestration", "Le DAG Airflow vérifie les sources, exécute le pipeline, déclenche la phase modèle et conserve les logs. Les retries et les checkpoints sont prévus pour rendre les reprises explicites."),
("Dashboard et monitoring", "Le dashboard lit les fichiers Gold produits localement et présente la vue générale, les équipements, les alertes, l'analytics, la qualité et l'état du pipeline. Prometheus et Grafana sont provisionnés par Compose."),
("Gouvernance sécurité RGPD", "Les secrets sont externalisés dans .env. Les capteurs ne contiennent pas de données personnelles. La documentation décrit la minimisation, la conservation de démonstration et la procédure à appliquer si des données personnelles apparaissent."),
("Tests et résultats exécutés", f"Exécution locale réalisée sur {summary.get('pipeline',{}).get('bronze','non disponible')} événements : Bronze={summary.get('pipeline',{}).get('bronze','-')}, Silver={summary.get('pipeline',{}).get('silver','-')}, rejets={summary.get('pipeline',{}).get('rejected','-')}. Les contrôles qualité ont renvoyé passed={summary.get('quality',{}).get('passed','-')}. Les tests unitaires sans pytest ont passé les contrôles du générateur, Silver et Gold."),
("Limites et perspectives", "Docker Engine n'était pas démarré lors de la validation de cet environnement. L'intégration Kafka/Spark/Airflow et le modèle Spark doivent être exécutés après démarrage Compose. Les prochaines étapes sont le test E2E, la mesure sur un million d'événements et la comparaison Random Forest/Logistic Regression."),
("Conclusion", "La base livrée est structurée, reproductible et instrumentée. Elle sépare les observations synthétiques des données réelles, produit des indicateurs à partir du pipeline et conserve les points non exécutés au lieu de fabriquer des métriques."),
]

def make_docx():
    doc = Document(); sec = doc.sections[0]; sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.7)
    title = doc.add_paragraph(); title.style='Title'; title.alignment=WD_ALIGN_PARAGRAPH.CENTER; title.add_run('PredictiveMaintenance Big Data')
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Rapport technique EMSI\nFarah OTARID et Nabila RIZQY\nProjet Processus Décisionnel Big Data').bold=True
    doc.add_page_break()
    for i,(heading,body) in enumerate(SECTIONS, start=1):
        doc.add_heading(f"{i}. {heading}", level=1); doc.add_paragraph(body)
        doc.add_heading('Éléments techniques', level=2); doc.add_paragraph('Les fichiers de configuration, scripts et tests correspondants sont versionnés dans le workspace. Les résultats chiffrés de cette section proviennent des fichiers reports générés après exécution.')
        if i < len(SECTIONS): doc.add_page_break()
    path=OUT/'rapport_technique.docx'; doc.save(path); return path

def make_pdf():
    styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='SmallTitle', parent=styles['Title'], fontSize=22, leading=28, textColor=colors.HexColor('#153B50')))
    story=[Paragraph('PredictiveMaintenance Big Data', styles['SmallTitle']), Paragraph('Rapport technique EMSI - Farah OTARID et Nabila RIZQY', styles['Heading2']), PageBreak()]
    for i,(heading,body) in enumerate(SECTIONS, start=1):
        story += [Paragraph(f'{i}. {heading}', styles['Heading1']), Spacer(1,12), Paragraph(body, styles['BodyText']), Spacer(1,16), Paragraph('Éléments techniques', styles['Heading2']), Paragraph('Les fichiers de configuration, scripts et tests correspondants sont versionnés dans le workspace. Les résultats chiffrés proviennent des rapports générés après exécution.', styles['BodyText'])]
        if i < len(SECTIONS): story.append(PageBreak())
    path=OUT/'rapport_technique.pdf'; SimpleDocTemplate(str(path), pagesize=A4, rightMargin=45,leftMargin=45,topMargin=45,bottomMargin=45).build(story); return path

def make_pptx():
    prs=Presentation(); prs.slide_width=PInches(13.333); prs.slide_height=PInches(7.5)
    slides=[('PredictiveMaintenance Big Data','Projet décisionnel EMSI\nFarah OTARID · Nabila RIZQY'),('Contexte','Arrêts imprévus, coûts de maintenance et signaux capteurs'),('Problématique','Transformer les événements de capteurs en décisions de maintenance'),('Objectifs','Ingestion CDC · qualité · analytics · prédiction · monitoring'),('Sources de données','AI4I 2020 et générateur synthétique explicitement marqué'),('Architecture Kappa','PostgreSQL → Debezium → Kafka → Spark → Delta'),('Pipeline Medallion','Bronze brut · Silver propre · Gold métier'),('Technologies','PostgreSQL, Kafka, Spark, Delta, Airflow, MLflow, Streamlit, Grafana'),('Machine Learning','Random Forest Spark MLlib avec variables physiques'),('Analytics et dashboard','KPI, équipements, risques, tendances et qualité'),('Monitoring et gouvernance','Prometheus/Grafana, catalogue, secrets .env, RGPD'),('Résultats exécutés',f"{summary.get('pipeline',{}).get('bronze','-')} événements traités localement · qualité {summary.get('quality',{}).get('passed','-')}"),('Démonstration','Démarrage Compose, génération, pipeline, dashboard'),('Limites et perspectives','Docker E2E, mesure million d’événements, comparaison de modèles'),('Conclusion','Une base intégrée, documentée et reproductible')]
    for title,body in slides:
        slide=prs.slides.add_slide(prs.slide_layouts[6]); tb=slide.shapes.add_textbox(PInches(0.8),PInches(1),PInches(11.8),PInches(1.2)); tf=tb.text_frame; tf.text=title; tf.paragraphs[0].font.size=PPt(30); tf.paragraphs[0].font.bold=True
        bb=slide.shapes.add_textbox(PInches(1),PInches(2.5),PInches(11),PInches(3)); btf=bb.text_frame; btf.text=body; btf.paragraphs[0].font.size=PPt(22)
    path=OUT/'presentation_soutenance.pptx'; prs.save(path); return path

if __name__ == '__main__':
    print(make_docx()); print(make_pdf()); print(make_pptx())

