"""RFP JSON extractor (deliverables, deadlines, quantities) and simple RAG Q&A."""

import re
from typing import Any


def extract_rfp_json(text: str) -> dict[str, Any]:
    deliverables = re.findall(r"-\s*DELIVERABLE:\s*(.+)", text, flags=re.IGNORECASE)
    deadlines = re.findall(r"DEADLINE:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})", text, flags=re.IGNORECASE)
    quantities_raw = re.findall(r"QTY:\s*([A-Z0-9-]+)\s*=\s*(\d+)", text, flags=re.IGNORECASE)
    quantities = {code: int(count) for code, count in quantities_raw}
    return {
        "deliverables": [d.strip() for d in deliverables],
        "deadlines": deadlines,
        "quantities": quantities,
    }


def answer_rfp_question(text: str, question: str) -> dict[str, Any]:
    q_words = set(re.findall(r"[a-z0-9]+", question.lower()))
    best_line = ""
    best_hits = 0
    for line in text.splitlines():
        clean = line.strip()
        if not clean:
            continue
        hits = len(q_words & set(re.findall(r"[a-z0-9]+", clean.lower())))
        if hits > best_hits:
            best_hits = hits
            best_line = clean
    return {
        "answer": best_line if best_hits > 0 else "Insufficient context in RFP document.",
        "matched_terms": best_hits,
    }
