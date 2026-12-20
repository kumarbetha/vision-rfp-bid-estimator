"""Hand-labeled image validation fixture and accuracy evaluator."""

import json
from pathlib import Path

from src.estimator import estimate_bid
from src.rfp_parser import extract_rfp_json

ROOT = Path(__file__).resolve().parent.parent


def run() -> int:
    # Simulated hand-labeled image validation set (including an invalid hallucinated code)
    detections = [
        {"code": "NRM3-HVAC-01", "count": 2},
        {"code": "NRM3-ELEC-04", "count": 10},
        {"code": "INVALID-CODE-99", "count": 3},
    ]
    client_out = estimate_bid(detections, margin_pct=0.20, include_internal_costs=False)
    assert "internal_breakdown" not in client_out, "Internal cost leaked into client output!"
    assert client_out["rejected_codes"] == ["INVALID-CODE-99"], "Invalid code was not rejected!"
    assert client_out["total_quoted_price_usd"] == 5640.0

    rfp_text = (ROOT / "sample_data" / "sample_rfp.txt").read_text(encoding="utf-8")
    parsed = extract_rfp_json(rfp_text)
    assert len(parsed["deliverables"]) == 2
    assert parsed["deadlines"] == ["2027-02-15"]
    assert parsed["quantities"]["NRM3-HVAC-01"] == 4

    print(json.dumps({"status": "PASSED", "client_quote": client_out, "rfp_parsed": parsed}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
