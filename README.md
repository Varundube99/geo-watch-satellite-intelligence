# ️ GEO-WATCH: Autonomous Satellite Change Detection & GenAI Decision Intelligence System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-orange.svg)](https://pytorch.org/)
[![Modern Web App](https://img.shields.io/badge/UI-Modern%20SaaS%20Web%20Studio-emerald.svg)](http://127.0.0.1:8000)
[![FastAPI Backend](https://img.shields.io/badge/API-FastAPI%20REST-009688.svg)](http://127.0.0.1:8000/docs)
[![Deep Learning Architecture](https://img.shields.io/badge/Model-HR--SemiCDNet-purple.svg)]()
[![GenAI Layer](https://img.shields.io/badge/GenAI-Dual--Engine%20Intelligence-informational.svg)]()

---

##  Executive Summary

**GEO-WATCH** is an end-to-end geospatial perception and executive decision-support platform. It pairs a **High-Resolution Siamese Convolutional Neural Network (HR-SemiCDNet)** with deterministic physical spatial telemetry and a **Dual-Engine Generative AI reasoning layer**. Rather than treating change detection as mere binary pixel masks, GEO-WATCH converts raw satellite imagery into actionable, real-world metrics (hectares, building counts, infrastructure blockage, flood extent, burn severity, and crop health) and synthesizes authoritative tactical briefings for government leaders, first responders, and urban planners.

---

##  System Architecture

```mermaid
flowchart TD
    subgraph Inputs ["1. Bitemporal Optical Satellite Data"]
        T1["T1: Pre-Event Acquisition (512x512 RGB)"]
        T2["T2: Post-Event Acquisition (512x512 RGB)"]
    end

    subgraph DeepLearning ["2. Siamese Perception Backbone"]
        CDNet["HR-SemiCDNet Siamese Backbone\n(Multi-Scale Differential Feature Fusion)"]
        ProbMap["Probability Distribution Tensor [0.0, 1.0]"]
        Threshold["Adaptive Sub-Pixel Thresholding (> 0.50)"]
    end

    subgraph PhysicalEngine ["3. Deterministic Spatial Telemetry"]
        GSD["Ground Sampling Distance Calibration\n(0.5m/px -> 0.25 m²/px)"]
        CCA["Connected Component Analysis\n(Centroids, Bounding Boxes, Typology)"]
        Radiometry["Radiometric Index Telemetry\n(ΔGLI Chlorophyll, Edge Entropy, NDWI/Water Index)"]
    end

    subgraph DomainSuites ["4. Specialized Domain Modules"]
        M1["Module 1: Urban Development & Infrastructure"]
        M2["Module 2: Multi-Hazard Disaster Response Suite\n(Seismic, Flood Inundation, Cyclone Wind Shear, Wildfire)"]
        M3["Module 3: Precision Agriculture & Farmland Dynamics"]
    end

    subgraph DecisionLayer ["5. Dual-Engine GenAI Decision Layer"]
        Gemini["Live Google Gemini Multimodal API\n(Online Vision-Language Reasoning)"]
        OfflineExpert["Built-in Expert Decision Engine\n(100% Offline Tactical & Policy Synthesis)"]
    end

    subgraph UI ["6. Web Mission Control"]
        WebDashboard["Interactive Gradio Dashboard (http://127.0.0.1:7860)\n4-Panel Visual Analytics &bull; Telemetry HUD &bull; Natural Language AI Chat"]
    end

    T1 --> CDNet
    T2 --> CDNet
    CDNet --> ProbMap --> Threshold
    Threshold --> GSD --> CCA --> Radiometry
    Radiometry --> DomainSuites
    DomainSuites --> DecisionLayer
    DecisionLayer --> WebDashboard
```

---

##  Module Capabilities & Quantitative Benchmarks

### ️ Module 1: Urban Development & Infrastructure Expansion
* **Core Task**: Monitor urban sprawl, building construction, access road expansion, and environmental degradation.
* **Key Metrics**:
  * **65 New Building Footprints** detected across **15,024.75 m² (1.50 ha)**.
  * **Structural Typology Breakdown**: 11 Commercial/Industrial Warehouses ($\ge 400\text{ m}^2$), 25 Single-Family Residential Homes ($120\text{--}400\text{ m}^2$), 29 Small Outbuildings ($< 120\text{ m}^2$).
  * **Transportation**: **1.46 km of new access road corridors** (8,772 m² paved surface).
  * **Environmental Impact**: **-9.8% Tree Canopy Deficit**, driving an **Urban Heat Island (UHI) Index of 84.6/100 (High Risk)** with estimated **+1.8°C to +2.4°C local warming**.
  * **Utility Demands**: Projected **~270 new occupants**, **36,450 L/day municipal water demand**, and **+387.5 kVA electrical grid load**.

---

###  Module 2: Multi-Hazard Disaster Response Suite
Unified under `UnifiedDisasterEngine.py` with automatic optical radiometry and entropy classification:

| Hazard Domain | Primary Delineation Mechanism | Physical Impact Detected | Tactical Action Output |
| :--- | :--- | :--- | :--- |
| **️ Track A: Earthquake** | Laplacian edge entropy + structural collapse | **78 collapsed buildings**; **10,482 m² (1.05 ha)** debris field | USAR deployment to Central Cluster; Gas valve shutoff |
| ** Track B: Flood Inundation** | Water reflectance ratio + low surface entropy | **10,484 m² (1.05 ha / 0.0105 km²)** submerged; **85 marooned buildings** | Motorized boat rescue staging; North levee sandbagging |
| ** Track C: Wildfire** | Canopy chlorophyll collapse ($\Delta\text{GLI}$) + soot albedo darkening | **10,484 m² (1.05 ha)** burned; **76 active burn scars** | Mineral firebreak bulldozing; Hydrophobic mudslide alerts |
| ** Track D: Cyclone / Hurricane** | Wind-shear roof strip ratio + storm surge | **74 damaged buildings** (59 major roof shears, 5 catastrophic collapses); **1.33 km road blockage** | Chainsaw road clearance; Heavy tarpaulin distribution |

* **Model Performance (LEVIR-CD Benchmark)**:
  * **Test IoU**: **73.23%**
  * **Test F1-Score**: **84.55%**
  * **Precision**: **82.16%**
  * **Recall**: **87.09%**
  * **Inference Speed**: **< 0.8 seconds** on standard hardware

---

###  Module 3: Precision Agriculture & Farmland Dynamics
* **Core Task**: Parcel-level crop health monitoring, harvest cycle tracking, and drought vulnerability.
* **Key Metrics**:
  * **6.55 Hectares** total monitored farmland across **66 discrete parcels**.
  * **14 Harvested Plots** (0.246 ha mature crop stubble).
  * **52 Fallow / Moisture-Stressed Plots** (1.289 ha requiring irrigation).
  * **Regional Canopy Collapse**: Crop canopy coverage dropped from **11.5% to 2.9% GLI**.
  * **Yield Outlook**: Drought-stressed transition; direct crop insurance claims export.

---

##  Dual-Engine Generative AI Decision Layer

GEO-WATCH eliminates hallucination by strictly feeding **verified numerical telemetry** into the AI synthesizer:
1. **Live Multimodal Intelligence (Google Gemini API)**:
   * Users can enter their Gemini API key in the dashboard for real-time vision-language reasoning, multimodal satellite cross-examination, and dynamic queries.
2. **Built-in Strategic Decision Engine (100% Offline)**:
   * When no API key is supplied or when working in air-gapped disaster command centers, the system automatically runs the deterministic expert reasoning engine.
   * Generates formatted tactical briefs with population impact estimates, utility loads, secondary hazard warnings, and emergency priority lists.
3. **Interactive Natural Language Assistant**:
   * Users can chat directly with the satellite scene (e.g., *"Are access roads passable?"*, *"How many structures were destroyed?"*, *"What are the immediate priorities?"*).

---

##  Quickstart & How to Run

### 1. Launch the Modern Web App (Recommended)
The primary modern application runs on FastAPI, serving both the REST API and the interactive HTML5/Tailwind SaaS web client:

```bash
python api_server.py
```

Open your browser and navigate to:
```
http://127.0.0.1:8000
```

* Interactive API docs (Swagger): `http://127.0.0.1:8000/docs`
* Endpoints:
  * `GET /api/health` — System status, deep learning model state, GSD calibration
  * `GET /api/samples` — Registry of verified multi-temporal benchmark scenes
  * `POST /api/analyze` — Bitemporal inference (accepts `sample_id` or `t1_base64`/`t2_base64`, returns detected masks, heatmaps, normalized spatial metrics, and executive briefs)
  * `POST /api/chat` — Multimodal AI assistant with situational scene grounding

### 2. Modern Web App Features & Controls:
* **Landing Page**: Modern SaaS landing hero with satellite detection graphics, domain navigation cards, and quick demo launch.
* **Dashboard**: KPI metric strip (Analyses Run, Areas Monitored, Changes Detected, Reports Generated), banner with quick analysis trigger, and visual suite cards.
* **Change Detection**: Interactive before/after split slider with draggable handle, date badges, 3 thumbnail inspection modes (Change Heatmap, Binary Change Mask, Detected Objects), and quantitative summary card.
* **Custom Imagery Ingestion**: Click **Custom Upload** or **Step 1 (Upload Images)** to drag & drop your own satellite pairs for instant HR-SemiCDNet inference.
* **AI Analysis Assistant**: Conversational co-pilot grounded in verified physical metrics, structured findings cards (Key Findings + Impact & Recommendations), quick suggestion chips, and optional Google Gemini API key configuration.

---

##  Repository Structure

```
MAJOR/
├── api_server.py                            # FastAPI Server + REST API Gateway
├── llm_decision_engine.py                   # Dual-Engine GenAI Reasoning Layer
├── MajorModule1.ipynb                       # Primary HR-SemiCDNet Foundation Notebook
├── web/                                     # Modern SaaS Web Studio
│   ├── index.html                           # Pure HTML5 + Tailwind CSS (CDN) + Lucide
│   └── app.js                               # Interactive Client Controller & Router
├── samples/                                 # 512x512 Pre/Post Evaluation Imagery
│   ├── urban_pre.png / urban_post.png
│   ├── earthquake_pre.png / earthquake_post.png
│   ├── flood_pre.png / flood_post.png
│   ├── cyclone_pre.png / cyclone_post.png
│   ├── wildfire_pre.png / wildfire_post.png
│   └── agriculture_pre.png / agriculture_post.png
├── module1/                                 # Module 1: Urban Development & Infrastructure
│   ├── model/                               # Trained PyTorch Model Weights (.pth)
│   ├── urban_development/                   # Python Analysis Engine & Generators
│   │   ├── urban_development_engine.py
│   │   └── generate_urban_development_module.py
│   └── output/                              # Verified Benchmarks, Comparison Visuals & Reports
├── module2/                                 # Module 2: Multi-Hazard Disaster Response Suite
│   ├── unified_disaster_engine.py           # Unified Multi-Hazard Gateway & Classifier
│   ├── earthquake/                          # Track A: Seismic Structural Damage
│   │   ├── model/                           # best_earthquake_damage_model.pth
│   │   ├── earthquake_damage_assessment_notebook.ipynb
│   │   └── output/                          # Benchmark CSV, Overlays & JSON Report
│   ├── flood/                               # Track B: Flood Inundation & Marooned Triage
│   │   ├── model/                           # best_flood_detection_model.pth
│   │   ├── flood_inundation_assessment_notebook.ipynb
│   │   └── output/                          # Inundation Benchmarks & Overlays
│   ├── wildfire/                            # Track C: Wildfire Burn Scars & Canopy Defoliation
│   │   ├── model/                           # best_wildfire_damage_model.pth
│   │   ├── wildfire_burn_assessment_notebook.ipynb
│   │   └── output/                          # Burn Perimeters & Telemetry
│   └── cyclone/                             # Track D: Hurricane Wind Shear & Gale Damage
│       ├── model/                           # best_cyclone_damage_model.pth
│       ├── cyclone_assessment_engine.py     # Python Analysis Engine
│       └── output/                          # Gale Shear Benchmarks & Debris Reports
└── module3/                                 # Module 3: Precision Agriculture & Farmland Dynamics
    └── agriculture/
        ├── model/                           # best_agriculture_model.pth
        ├── agriculture_assessment_engine.py # Python Analysis Engine & Phenology Estimator
        └── output/                          # Crop Telemetry, Harvest Overlays & Benchmarks
```
└── module3/                                 # Precision Agriculture Suite
    └── agriculture/
        ├── agriculture_assessment_engine.py
        ├── generate_agriculture_module.py
        └── output/
```

---

##  Academic Defense & Viva Highlights
1. **Why Siamese Neural Networks?** Bitemporal optical change detection suffers from atmospheric variations, illumination deltas, and seasonal shifts. Siamese weight-sharing networks extract invariant deep geometric and spatial features while computing differential feature maps.
2. **Why Grounding in Spatial Telemetry?** Pure LLMs cannot compute sub-pixel surface areas or count discrete disconnected polygons accurately. Our architecture uses deep learning for spatial segmentation, OpenCV connected-component topology for physical metrics, and GenAI for executive synthesis.
3. **Dual-Mode Reliability**: The platform functions seamlessly offline during communication blackouts (built-in expert rule engine) and scales up to cloud multimodal LLMs when connectivity is available.
