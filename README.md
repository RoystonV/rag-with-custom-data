# Fucytech Automotive RAG Pipeline (TARA Agent)

An agentic Retrieval-Augmented Generation (RAG) pipeline customized for generating **ISO 21434** compliant Threat Analysis and Risk Assessment (TARA) JSON reports for Automotive Electronic Control Units (ECUs).

---

## Overview

This platform employs multiple LangGraph / AI agents to automatically analyse automotive system architecture, identify cybersecurity threats, and generate damage scenarios based on industry standards — outputting a precise JSON format that integrates with the **TARA X-Press** ReactFlow visualization frontend.

### Agent Workflow

1. **Architect Agent** — Discovers technical bounds and builds the logical ECU architecture (Nodes, Components, Interfaces). Maintains strict adherence to golden reference templates.
2. **Threat Analyst Agent (STRIDE)** — Performs deep technical threat discovery mapping against the generated node architecture to produce realistic system threats.
3. **Damage Analyst Agent** — Assesses derived threat scenarios to compute impact ratings (Financial, Safety, Operational, Privacy) and categorises cyber loss properties (Integrity, Confidentiality, Authenticity).

---

## Features

- **Strict Structural Formatting** — Guaranteed ID linkages between cyber loss properties in `Damage_scenarios` and target properties in `Threat_scenarios`.
- **Frontend-Ready Asset Edges** — Fallback to safe source handles preventing DOM layout crashes on the frontend.
- **UUID Remapper (`_remap`)** — Deterministic and consistent UUIDs across iterations.
- **Smart Pipeline Cache Recovery** — Individual steps cache to save redundant LLM executions.
- **Multi-Domain Knowledge Base** — Structured JSON databases covering ADAS, Autonomous Driving, and Infotainment & Connectivity ECUs.

---

## Knowledge Base

### ADAS & Autonomous Driving

Pre-built RAG knowledge databases for:
- `ADAS.json` — General ADAS system architecture and threats
- `LiDAR_ECU.json` — LiDAR sensor threat model (AUTOSAR AP)
- `Surround_View_ECU.json` — Surround view camera system
- `driver_monitoring_ecu.json` — In-cabin driver monitoring
- `radar_camera_ecu.json` — Radar + Camera sensor fusion (77 GHz, MIPI CSI-2)

### Infotainment & Connectivity *(New — June 2026)*

Five new ISO 21434 / UNECE R155 compliant ECU knowledge databases added to the RAG pipeline:

| File | ECU | Key Technologies |
|:-----|:----|:----------------|
| `v2x_communication_ecu.json` | V2X Communication ECU | C-V2X PC5, DSRC 802.11p, SCMS, IEEE 1609.2, ECDSA HSM |
| `telematics_control_unit.json` | Telematics Control Unit (TCU) | LTE/5G, eSIM/GSMA RSP, mTLS, IPsec VPN, eCall |
| `infotainment_head_unit_ecu.json` | Infotainment Head Unit (IHU) ECU | Android Automotive OS, QNX Hypervisor, VHAL, APIX2/LVDS |
| `navigation_ecu.json` | Navigation ECU | GPS/Galileo/GLONASS/BeiDou, EKF dead reckoning, NDS maps |
| `wifi_bluetooth_module_ecu.json` | Wi-Fi/Bluetooth Module ECU | Wi-Fi 6 (802.11ax), BLE 5.2, WPA3-SAE, SDIO 3.0 |

Each database contains:
- **800–860 lines** of structured JSON content
- `ecu_overview` — SAE levels, ASIL rating, core pipeline description
- `hardware` — Transceiver specs, antenna details, HSM, time sync (IEEE 802.1AS)
- `software.ara_functional_clusters` — AUTOSAR AP service clusters (ara::com, ara::crypto, ara::diag, ara::idsm, etc.)
- `assets` — 10 assets per ECU with CIA ratings and ENISA classifications
- `data_flows` — 10 data flow entries with protocol and R155 references
- `attack_surfaces` — 6 attack surfaces with step-by-step exploit examples
- `threat_catalog` — 14 threats per ECU covering STRIDE categories with impact/likelihood/R155/ENISA references
- `diagnostic_trouble_codes` — 6–9 realistic DTC entries per ECU

---

## Pipeline Changes (June 2026)

### `config.py`
- Added `INFOTAINMENT_KB_PATH` pointing to `Knowledge_base/Infotainment & Connectivity`

### `components.py`
- Exports `INFOTAINMENT_KB_PATH` alongside existing paths

### `ingest.py`
- `load_all_documents()` now calls `ingest_domain_kb(INFOTAINMENT_KB_PATH)` in addition to the ADAS domain
- All 5 Infotainment ECU databases are indexed into Weaviate on ingestion
- Software service arrays renamed to `ara_functional_clusters` for uniform ingestion compatibility

---

## Standards Referenced

| Standard | Coverage |
|:---------|:---------|
| ISO 21434:2021 | Cybersecurity engineering lifecycle |
| UNECE R155 | Vehicle cybersecurity regulations |
| ISO 26262:2018 | Functional safety (ASIL ratings) |
| SAE J3016 | Automation level definitions (L0–L4) |
| SAE J2735 / J2945 | V2X message set standards |
| IEEE 1609.2 / 802.11p | DSRC security and radio |
| 3GPP TS 36/38 | C-V2X LTE/5G specifications |
| AUTOSAR AP R25-11 | Adaptive platform service clusters |
| ENISA Smart Cars 2019 | Threat reference taxonomy |

---

## Usage

You must have your `GOOGLE_API_KEY` set in your environment.

```bash
# Generate a TARA report for any ECU
python main.py -q "V2X Communication ECU"
python main.py -q "Telematics Control Unit"
python main.py -q BMS
```

The resulting compliant JSON will be saved to `outputs/results/tara_output_<ECU>.json`.

---

## Project Structure

```
Fucytech_RAG_model-main/
├── config.py                  # All path and model configuration
├── ingest.py                  # Dataset ingestion functions
├── components.py              # Component definitions and exports
├── pipeline.py                # LangGraph multi-agent pipeline
├── prompt.py                  # Agent prompt templates
├── main.py                    # CLI entry point
├── export_report.py           # PDF/JSON report exporter
├── verify_infotainment.py     # Content verification script for KB
└── Knowledge_base/
    ├── ADAS & Autonomous driving/
    │   ├── ADAS.json
    │   ├── LiDAR_ECU.json
    │   ├── Surround_View_ECU.json
    │   ├── driver_monitoring_ecu.json
    │   └── radar_camera_ecu.json
    ├── Infotainment & Connectivity/       ← NEW
    │   ├── v2x_communication_ecu.json
    │   ├── telematics_control_unit.json
    │   ├── infotainment_head_unit_ecu.json
    │   ├── navigation_ecu.json
    │   └── wifi_bluetooth_module_ecu.json
    ├── security_KB/
    ├── reports_db/
    ├── clauses/
    └── dataecu.json
```
