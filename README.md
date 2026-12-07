# GeoSatellite Intelligence

<div align="center">

**End-to-End Multi-Domain Satellite Change Detection, Deterministic Spatial Telemetry & GenAI Decision Intelligence Platform**

[![Live Demo](https://img.shields.io/badge/Live%20App-Render%20Cloud-16a34a?style=for-the-badge&logo=render)](https://geosatellite-intelligence.onrender.com)
[![Model Weights](https://img.shields.io/badge/Model%20Weights-Hugging%20Face-yellow?style=for-the-badge&logo=huggingface)](https://huggingface.co/dubevarun/hr-semicdnet-weights)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-HR--SemiCDNet-orange?style=for-the-badge&logo=pytorch)](https://pytorch.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI%20REST-009688?style=for-the-badge&logo=fastapi)](https://geosatellite-intelligence.onrender.com/docs)

**Live Application:** [https://geosatellite-intelligence.onrender.com](https://geosatellite-intelligence.onrender.com)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Live Deployment](#live-deployment)
- [Key Features](#key-features)
- [Operational Modules & Datasets](#operational-modules--datasets)
- [System Architecture & Pipeline](#system-architecture--pipeline)
- [Experimental Results & Spatial Grounding](#experimental-results--spatial-grounding)
- [Model Hosting & Cloud Memory Optimization](#model-hosting--cloud-memory-optimization)
- [REST API Endpoints](#rest-api-endpoints)
- [Repository Structure](#repository-structure)
- [Installation & Quick Start](#installation--quick-start)
- [Cloud Deployment (Render Docker)](#cloud-deployment-render-docker)
- [Author](#author)

---

## Overview

**GeoSatellite Intelligence** is an end-to-end geospatial perception and executive decision-support platform designed for automated bitemporal Earth observation. It pairs a **High-Resolution Siamese Convolutional Neural Network (`HR-SemiCDNet`, 22.27M parameters)** with deterministic physical spatial telemetry and a **Dual-Engine Generative AI reasoning layer**.

Rather than stopping at raw binary change masks, GeoSatellite Intelligence translates pre-event ($T_1$) and post-event ($T_2$) optical satellite imagery into real-world physical quantities—affected surface area in square meters and hectares, discrete structure counts, roadway blockage length, Green Leaf Index (GLI) vegetation loss, and Urban Heat Island (UHI) risk—before synthesizing grounded tactical briefings and interactive Q&A via **Google Gemini** (with Groq, OpenRouter, and deterministic offline fallback).

> **Disclaimer**: This platform is developed for academic research, technical demonstration, and geospatial decision-support prototyping. Quantitative outputs are calibrated for 0.5m/px ground sampling distance benchmarks and should be verified against local ground truth before emergency dispatch or policy action.

---

## Live Deployment

| Resource | Live Endpoint | Notes |
| :--- | :--- | :--- |
| **Web Studio UI** | [https://geosatellite-intelligence.onrender.com](https://geosatellite-intelligence.onrender.com) | Full interactive SPA with sliders, track switching, custom uploads & live Gemini chat |
| **API Health Check** | [https://geosatellite-intelligence.onrender.com/api/health](https://geosatellite-intelligence.onrender.com/api/health) | System status, checkpoint summary, GSD calibration |
| **Swagger API Docs** | [https://geosatellite-intelligence.onrender.com/docs](https://geosatellite-intelligence.onrender.com/docs) | Interactive OpenAPI schema |
| **Model Weights Hub** | [https://huggingface.co/dubevarun/hr-semicdnet-weights](https://huggingface.co/dubevarun/hr-semicdnet-weights) | 6 fine-tuned `.pth` checkpoints & 50 evaluation PNGs |

> **Note on Render Free Tier**: Hosted on Render's free container plan (512 MB RAM, US West - Oregon). Idle services spin down after 15 minutes of inactivity; the first request after sleep may take ~30–50 seconds for cold startup.

---

## Key Features

- **6 Fine-Tuned Domain Checkpoints (`HR-SemiCDNet`)**: Specialized Siamese change-detection weights for Urban Development, Earthquake, Flood Inundation, Cyclone Wind Shear, Wildfire Burn Scars, and Precision Agriculture, plus a Seasonal Foliage Invariance guard.
- **Automatic Track Identification (`TrackIdentifier`)**: Analyzes uploaded $T_1$/$T_2$ image pairs and selects the appropriate hazard or monitoring domain automatically before inference while keeping the domain selector unlocked for manual override.
- **Deterministic Physical Telemetry**: Converts neural probability maps into real-world physical metrics grounded at **0.5 m/px GSD** ($0.25\text{ m}^2/\text{px}$), connected-component contours, edge entropy, and Green Leaf Index ($\Delta\text{GLI}$).
- **Interactive Before/After Split Studio**: Draggable $T_1 \leftrightarrow T_2$ visual comparison slider with instant toggling between raw $T_2$, **Change Heatmap**, **Binary Change Mask**, and **Detected Object Overlays**.
- **Custom Dual-Image Ingestion**: Drag-and-drop custom pre-event and post-event satellite scenes from any operational page.
- **Dual-Engine GenAI & Interactive Assistant**:
  - **Live Cloud LLM**: Pre-configured with **Google Gemini** on Render Oregon (`gemini-flash-lite-latest` / `gemini-3.5-flash-lite`), plus optional client-side API key support for **Groq** (`gsk_...`), **Gemini**, or **OpenRouter** (`sk-or-...`).
  - **100% Offline Expert Engine**: Deterministic tactical report & Q&A fallback grounded strictly in verified telemetry when operating without external LLM connectivity.
- **Situation Reports & Formula Transparency**: Logs session runs automatically with expandable calculation formulas and one-click JSON export.

---

## Operational Modules & Datasets

| Track | Module & Dataset | Primary Delineation Mechanism | Key Physical Metrics | Checkpoint |
| :--- | :--- | :--- | :--- | :--- |
| **Urban Development** | Module 1 · `LEVIR-CD` | Siamese structural change & impervious surface growth | Building count, road corridors (km), canopy loss %, UHI score | `best_hr_semicd_10percent_model.pth` |
| **Earthquake** | Module 2A · `xBD / xView2` | Structural collapse & high-frequency debris entropy | Collapsed structures, debris footprint ($\text{m}^2$/ha), corridors blocked | `best_earthquake_damage_model.pth` |
| **Flood Inundation** | Module 2B · `xBD / Sen12-Floods` | Surface water ratio & low-entropy inundation mapping | Submerged area, marooned buildings, severed routes (km) | `best_flood_detection_model.pth` |
| **Cyclone / Hurricane** | Module 2C · `xBD Cyclone` | Wind-shear roof alteration & fallen debris corridors | Damaged/de-roofed structures, storm surge footprint, road blockage | `best_cyclone_damage_model.pth` |
| **Wildfire** | Module 2D · `xBD / FireBCC` | Canopy chlorophyll collapse ($\Delta\text{GLI}$) & charcoal albedo | Burn perimeter ($\text{m}^2$/ha), active burn scars, canopy defoliation % | `best_wildfire_damage_model.pth` |
| **Precision Agriculture** | Module 3 · `CLCD / Agri-Vision` | Parcel-level phenology & vegetation vigor delta | Monitored hectares, active parcels, harvested vs. fallow/stressed plots | `best_agriculture_model.pth` |
| **Seasonal Invariance** | Benchmark · `DSIFN-CD` | Small-delta noise suppression threshold ($N < 600\text{ px}$) | Confirms seasonal foliage variation suppression without false alarms | `best_hr_semicd_10percent_model.pth` |

---

## System Architecture & Pipeline

```
Bitemporal Optical Satellite Pair (T1 Pre-Event, T2 Post-Event)
                              |
                              v
          Track Auto-Identification (TrackIdentifier)
        [Perceptual Matching + Radiometric Hazard Heuristics]
                              |
                              v
         HR-SemiCDNet Siamese Encoder-Decoder Inference
    [6 Domain Checkpoints hosted on Hugging Face -> Probability Map]
                              |
                              v
       Deterministic Physical Spatial Telemetry Engines
 [0.5m/px GSD -> Connected Components -> GLI, Edge Entropy & UHI Index]
                              |
                              v
          Dual-Engine GenAI Reasoning Layer (LLMDecisionEngine)
 [Live Google Gemini / Groq / OpenRouter  <->  Offline Telemetry Fallback]
                              |
                              v
         FastAPI REST Gateway + Interactive SPA Web Studio
  [Split T1/T2 Slider | Heatmaps | Custom Upload | AI Chat | JSON Export]
```

---

## Experimental Results & Spatial Grounding

### Deep Segmentation Backbone (`LEVIR-CD` Test Benchmark)

| Metric | Score |
| :--- | :--- |
| **Test IoU** | **73.23%** |
| **Test F1-Score** | **84.55%** |
| **Precision** | **82.16%** |
| **Recall** | **87.09%** |
| **Model Parameters** | **22,267,598** |

### Deterministic Physical Telemetry Grounding
Pure language models cannot count polygonal structures or compute calibrated areas directly from raw pixels. Every metric shown in the UI and sent to Gemini is computed deterministically before text generation:
- **Ground Sampling Distance (GSD):** `Area (m²) = Changed Pixels × 0.25 m²/px` (at 0.5 m/px native scale), `Area (ha) = Area (m²) / 10,000`
- **Green Leaf Index (GLI):** `GLI = (2G - R - B) / (2G + R + B)`
- **Structural Contours:** Connected-component labeling with domain-calibrated area/aspect filters for buildings, damaged footprints, and corridors

---

## Model Hosting & Cloud Memory Optimization

All six checkpoints (`~85.1 MB` each, `~510 MB` combined) and `50` evaluation sample PNGs are stored outside Git in the Hugging Face Hub repository [`dubevarun/hr-semicdnet-weights`](https://huggingface.co/dubevarun/hr-semicdnet-weights) to keep this GitHub repository lightweight and fast to build.

To run all 6 `22.27M`-parameter PyTorch models reliably inside Render Free's **512 MB RAM** limit (`Dockerfile` + `module1/model/hr_semicd_net.py`):
- **On-Demand Streaming (`HF_MODEL_REPO`):** Checkpoints download individually into `/tmp/geosatellite_weights` via lightweight stdlib HTTP when a domain is first requested, avoiding `huggingface_hub` client memory overhead at runtime.
- **Single-Slot LRU Eviction (`MAX_CACHED_MODELS=1`):** Only the active domain checkpoint stays resident in RAM; switching tracks evicts the previous model cleanly.
- **Memory-Mapped Loading + Arena Release:** Uses `torch.load(..., weights_only=True, mmap=True)`, `torch.inference_mode()`, `MALLOC_ARENA_MAX=2`, `OMP_NUM_THREADS=1`, and Linux `libc.malloc_trim(0)` after tensor cleanup.
- **Bounded Inference Scale (`INFER_SIZE=256` on Render):** Cuts peak PyTorch forward-pass RSS from `732.3 MB` (`512x512`) down to `~404 MB` (`256x256` bilinearly upsampled back to `512x512`), keeping all tracks stable under 512 MB.

---

## REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the interactive GeoSatellite Intelligence web application |
| `GET` | `/api/health` | Returns service status, active model configuration, and GSD calibration |
| `GET` | `/api/samples` | Lists the 7 pre-calibrated bitemporal benchmark scenes |
| `POST` | `/api/identify-track` | Identifies the matching operational domain for an uploaded $T_1$/$T_2$ pair |
| `POST` | `/api/analyze` | Runs HR-SemiCDNet + domain telemetry + GenAI brief (`sample_id` or base64 pairs) |
| `POST` | `/api/chat` | Interactive scene-grounded assistant backed by Gemini / Groq / OpenRouter / Offline Engine |
| `GET` | `/api/llm-status` | Reports whether a server-side LLM provider is configured |
| `POST` | `/api/test-llm` | Verifies live connectivity for either the server key or a user-supplied key |
| `POST` | `/api/predict-mask` | Lightweight neural mask microservice endpoint |

---

## Repository Structure

```text
├── api_server.py                                  # FastAPI REST gateway & static web server
├── llm_decision_engine.py                         # Dual-engine GenAI synthesizer (Gemini/Groq/OpenRouter/Offline)
├── track_identifier.py                            # Automatic domain & hazard track classifier
├── Dockerfile                                     # Production container (pulls sample PNGs during build)
├── render.yaml                                    # Render Docker service blueprint (Oregon Free tier)
├── requirements.txt                               # Pinned CPU PyTorch + FastAPI + OpenCV dependencies
├── README.md                                      # Project documentation
├── web/
│   ├── index.html                                 # Interactive Tailwind CSS + Lucide web interface
│   └── app.js                                     # SPA router, T1/T2 split slider, charts & API client
├── module1/
│   ├── model/
│   │   └── hr_semicd_net.py                       # 22.27M-param HR-SemiCDNet architecture & LRU HF loader
│   └── urban_development/
│       └── urban_development_engine.py            # Urban infill, road corridor & UHI risk engine
├── module2/
│   ├── unified_disaster_engine.py                 # Earthquake, Flood & Wildfire spatial triage engine
│   └── cyclone/
│       └── cyclone_assessment_engine.py           # Cyclone wind-shear & coastal surge assessment engine
└── module3/
    └── agriculture/
        └── agriculture_assessment_engine.py       # Precision farmland phenology & parcel dynamics engine
```

---

## Installation & Quick Start

### Prerequisites
- Python 3.10+ (tested on 3.11 / 3.13)

### 1. Clone and Install
```bash
git clone https://github.com/Varundube99/geo-watch-satellite-intelligence.git
cd geo-watch-satellite-intelligence
pip install -r requirements.txt
```

### 2. Optional Environment Configuration
Create a `.env` file (or export environment variables) to enable live cloud LLM reasoning and Hugging Face auto-download if weights are not stored locally:
```env
GEMINI_API_KEY=your_gemini_or_groq_key
HF_MODEL_REPO=dubevarun/hr-semicdnet-weights
```

### 3. Run Locally
```bash
python api_server.py
```
Open your browser at `http://127.0.0.1:8000` (API docs at `http://127.0.0.1:8000/docs`).

---

## Cloud Deployment (Render Docker)

1. Push the repository to GitHub (model weights reside separately in Hugging Face Hub).
2. Deploy via `render.yaml` or create a **Docker Web Service** in a Gemini-supported region (e.g., `oregon`) with `plan: free`.
3. Configure environment variables on Render:
   - `RENDER=true`
   - `MAX_CACHED_MODELS=1`
   - `MALLOC_ARENA_MAX=2`
   - `OMP_NUM_THREADS=1`
   - `HF_MODEL_REPO=dubevarun/hr-semicdnet-weights`
   - `GEMINI_API_KEY=<your-api-key>` (or `GROQ_API_KEY` / `OPENROUTER_API_KEY`)

---

## Author

**Varun Dubey**  
GitHub: [@Varundube99](https://github.com/Varundube99)
