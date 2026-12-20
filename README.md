# Vision RFP Bid Estimator

Multimodal vision-LLM estimator for facility equipment counts and RFP parsing with cached NRM3-style taxonomy codes and strict client/internal cost isolation.

![Status](https://img.shields.io/badge/status-active-brightgreen) ![License](https://img.shields.io/badge/license-MIT-blue) ![CI](https://github.com/kumarbetha/vision-rfp-bid-estimator/actions/workflows/ci.yml/badge.svg)

## Overview

Estimating facility modernization bids from site photos and lengthy RFPs is slow and token-expensive when the full equipment taxonomy is resent on every image. This service caches the NRM3-style code catalog once, rejects hallucinated equipment codes, calculates bid pricing from unit-cost and margin tables, keeps internal costs strictly out of client-facing outputs, and extracts structured RFP JSON (`deliverables`, `deadlines`, `quantities`) with Q&A support.

## Live Demo & Screenshots

- **One-Click Cloud Deploy (FastAPI + Docker):** [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/kumarbetha/vision-rfp-bid-estimator) (uses `render.yaml` with `LLM_PROVIDER=mock`, health check `/health`, and Swagger UI at `/docs`).
- **Interactive API Docs:** `http://localhost:8002/docs`

```mermaid
flowchart LR
  Photos["Facility Photos"] --> Vision["Vision-LLM Equipment Detector"]
  Tax["Cached NRM3 Taxonomy (LRU)"] --> Vision
  Vision --> Guard["Valid-Code Guardrail"]
  Guard --> Price["Unit Cost + Margin Engine"]
  Price --> Client["Client Quote (No Internal Costs)"]
  Price --> Internal["Internal Breakdown (Cost + Margin)"]
  RFP["RFP Text"] --> Parser["RFP JSON Extractor + Q&A"]
```

## Tech Stack

- **API & Validation:** Python 3.11, FastAPI, Pydantic v2
- **Multimodal & Parsing:** Vision-LLM adapter (OpenAI / mock), cached NRM3-style JSON taxonomy, regex/RAG RFP parser
- **DevOps & Quality:** Docker, Docker Compose, GitHub Actions CI, `pytest`, `ruff`

## Key Features & Engineering Decisions

- **One-Time Taxonomy Caching:** Eliminates repeated per-image prompt token overhead via `lru_cache` (`src/estimator.py`).
- **Constrained Output Guardrails:** Rejects unknown or non-positive equipment codes into `rejected_codes` before pricing.
- **Cost-Margin Separation:** Strictly omits `unit_cost_usd` and `gross_margin_usd` from client-facing payloads unless `internal_view=True`.
- **RFP Extraction & Q&A:** Parses `deliverables`, `deadlines`, and `quantities` into strict JSON and answers grounded questions over the RFP text.

## Evaluation & Outcomes

`python -m eval.run_eval` validates equipment-code filtering, exact client pricing math (`$5,640.00` expected on the labeled fixture), zero internal-cost leakage, and RFP JSON extraction accuracy.

## Getting Started

```bash
git clone https://github.com/kumarbetha/vision-rfp-bid-estimator.git
cd vision-rfp-bid-estimator
cp .env.example .env
pip install -r requirements.txt
pytest -v
python -m eval.run_eval
uvicorn src.api:app --port 8002 --reload
```

Or run via Docker Compose: `docker compose up --build`.

## Project Structure

```text
vision-rfp-bid-estimator/
├── .github/workflows/ci.yml
├── docs/architecture.md
├── eval/run_eval.py
├── sample_data/{nrm3_taxonomy.json,sample_rfp.txt}
├── src/{api.py,estimator.py,rfp_parser.py}
├── tests/test_estimator.py
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

## What I Learned

- Caching static reference taxonomies once per process cuts recurring multimodal token cost while improving code consistency.
- Structural separation of client vs. internal DTOs prevents accidental margin exposure in downstream UI or PDF generators.
