# Urban Climate & Heat Vulnerability RAG Engine (Al Khobar)

An interactive bilingual (**Arabic / English**) analytical dashboard and data-grounded RAG query assistant built to assess Urban Heat Island (UHI) intensity and building-level heat vulnerability across **Al Khobar, Saudi Arabia**.

## Key Metrics & Scope
* **Total Assessed Buildings:** 10,703
* **Critical UHI Buildings:** 777
* **Architecture:** Microsoft Fabric Medallion Pipeline (Bronze → Silver → Gold) + Streamlit Interactive Frontend

## Features
* **Bilingual Interface (`AR / EN`):** Full support for Arabic and English with dynamic `RTL` / `LTR` layout directionality and aligned KPI cards.
* **Interactive Analytics:** Visual breakdowns of UHI risk categories, street-level vulnerability aggregations, and top high-risk building rankings.
* **Data-Grounded RAG Assistant:** Supports quick demo prompts and free-text queries (including top vulnerable buildings, street hotspots, and surface temperature summaries) directly backed by the Gold dataset without hallucination.
* **Instant Data Sync:** One-click cache clearing and Gold-layer reload (`khobar_buildings_gold.csv`), ready to scale to automated Microsoft Fabric Pipelines or Real-Time Intelligence (`Eventstream` / `KQL`).

## Repository Structure
* `app.py` — Main Streamlit application (UI, charts, bilingual support, and RAG query engine).
* `khobar_buildings_gold.csv` — Curated Gold-layer dataset generated from the Microsoft Fabric workflow.
* `requirements.txt` — Python dependencies (`streamlit`, `pandas`).

## How to Run Locally
1. Clone the repository and navigate to the project folder:
```bash
git clone <your-repo-url>
cd khobar_app
pip install -r requirements.txt
streamlit run app.py
```