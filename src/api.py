"""FastAPI endpoints for taxonomy-cached bid estimation and RFP parsing."""

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.estimator import build_taxonomy_prompt_digest, estimate_bid
from src.rfp_parser import answer_rfp_question, extract_rfp_json

app = FastAPI(title="Vision RFP Bid Estimator", version="0.1.0")


class BidRequest(BaseModel):
    detections: list[dict[str, Any]]
    margin_pct: float = Field(0.22, ge=0.0, le=1.0)
    internal_view: bool = False


class RfpRequest(BaseModel):
    rfp_text: str
    question: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/taxonomy/prompt-cache")
def taxonomy_cache() -> dict[str, str]:
    return {"cached_digest": build_taxonomy_prompt_digest()}


@app.post("/bid/estimate")
def bid_estimate(payload: BidRequest) -> dict[str, Any]:
    return estimate_bid(
        detections=payload.detections,
        margin_pct=payload.margin_pct,
        include_internal_costs=payload.internal_view,
    )


@app.post("/rfp/parse")
def parse_rfp(payload: RfpRequest) -> dict[str, Any]:
    structured = extract_rfp_json(payload.rfp_text)
    if payload.question:
        structured["qa"] = answer_rfp_question(payload.rfp_text, payload.question)
    return structured
