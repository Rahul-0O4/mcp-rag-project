# api/classifier.py

from llm.llm_client import classify_query_llm
import re

def classify_query(query: str) -> dict:
    q = query.lower()

    # Detect explicit resource name queries
    detail_match = re.search(r"(detail|details|about)\s+([a-zA-Z0-9_\-/\.]+)", q)

    if detail_match:
        return {
            "is_aws": True,
            "needs_live_data": True,
            "intent": "detail"
        }

    return classify_query_llm(query)
