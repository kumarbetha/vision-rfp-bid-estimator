"""Cached NRM3-style equipment taxonomy loader and pricing guardrails."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


@lru_cache(maxsize=1)
def load_cached_taxonomy(taxonomy_path: str | None = None) -> dict[str, dict[str, Any]]:
    """Cache equipment code catalog once per process to avoid resending per image."""
    path = Path(taxonomy_path) if taxonomy_path else SAMPLE_DIR / "nrm3_taxonomy.json"
    items = json.loads(path.read_text(encoding="utf-8"))
    return {item["code"]: item for item in items}


def build_taxonomy_prompt_digest() -> str:
    """Compact one-time cacheable system prompt block containing valid codes only."""
    catalog = load_cached_taxonomy()
    lines = [f"{code}: {meta['name']} ({meta['unit']})" for code, meta in catalog.items()]
    return "\n".join(lines)


def estimate_bid(
    detections: list[dict[str, Any]],
    margin_pct: float = 0.22,
    include_internal_costs: bool = False,
) -> dict[str, Any]:
    """Validate detections against taxonomy and separate internal costs from client output."""
    catalog = load_cached_taxonomy()
    line_items_client: list[dict[str, Any]] = []
    line_items_internal: list[dict[str, Any]] = []
    rejected_codes: list[str] = []

    internal_total = 0.0
    client_total = 0.0

    for det in detections:
        code = str(det.get("code", "")).strip()
        qty = int(det.get("count", 0))
        if code not in catalog or qty <= 0:
            rejected_codes.append(code)
            continue
        meta = catalog[code]
        unit_cost = float(meta["unit_cost_usd"])
        line_cost = round(unit_cost * qty, 2)
        line_price = round(line_cost * (1.0 + margin_pct), 2)
        internal_total += line_cost
        client_total += line_price

        line_items_client.append({
            "code": code,
            "name": meta["name"],
            "quantity": qty,
            "unit": meta["unit"],
            "quoted_price_usd": line_price,
        })
        if include_internal_costs:
            line_items_internal.append({
                "code": code,
                "quantity": qty,
                "unit_cost_usd": unit_cost,
                "line_cost_usd": line_cost,
                "margin_pct": margin_pct,
                "line_price_usd": line_price,
            })

    response: dict[str, Any] = {
        "currency": "USD",
        "client_line_items": line_items_client,
        "total_quoted_price_usd": round(client_total, 2),
        "rejected_codes": rejected_codes,
    }
    if include_internal_costs:
        response["internal_breakdown"] = {
            "line_items": line_items_internal,
            "internal_total_cost_usd": round(internal_total, 2),
            "gross_margin_usd": round(client_total - internal_total, 2),
        }
    return response
