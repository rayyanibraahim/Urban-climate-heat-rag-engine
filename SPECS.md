# Project Specifications (Specs): Urban Climate & Heat Vulnerability RAG Engine

## 1. Project Overview & Category
* **Project Name:** Urban Climate & Heat Vulnerability RAG Engine
* **Hackathon Category:** Frankenstein
* **Objective:** Build an intelligent system that integrates OpenStreetMap (OSM) spatial data with climate analytics to identify high-risk urban heat zones and enable urban planners to query microclimate vulnerabilities through natural language and interactive maps.

## 2. Architecture & Technology Stack
* **Central Data Platform (Microsoft Fabric):** 
  * Utilizing Fabric workspaces and Lakehouse/Medallion architecture for ingestion, cleaning, and storing spatial and climate datasets.
  * Running Python notebooks inside Fabric for data preprocessing and spatial joins.
* **Core Processing & AI (Python):**
  * Libraries: `OSMnx`, `Geopandas`, `Pandas`, and vector search/RAG components.
* **Frontend & Deployment (Streamlit):**
  * Building an interactive web interface for natural language queries and dynamic map visualization.
* **Framework Management (Kiro):**
  * Utilizing Kiro specifications and configuration standards within the `.kiro` root directory.

## 3. Core Features
1. **Spatial Data Ingestion:** Pulling infrastructure and green space data from OpenStreetMap.
2. **Microclimate RAG Pipeline:** Indexing urban vulnerability data and enabling natural language querying for planners.
3. **Interactive Visualization:** Displaying heat risk hotspots and analytics via Streamlit dashboards.
