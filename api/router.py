import time
import re
from api.classifier import classify_query
from api.guardrails import check_guardrails
from mcp_client.client import run_mcp
from llm.llm_client import answer_query_llm
from api.logs.audit_logger import log_event
from api.metrics.metrics import inc_request, inc_tool, inc_error


def route_query(query: str, aws_credentials: dict | None):
    start_time = time.time()
    inc_request()

    decision = classify_query(query)

    # Guardrails
    guard = check_guardrails(query)
    if not guard["allowed"]:
        log_event("blocked", {"query": query, "reason": guard["reason"]})
        return {
            "route": "blocked",
            "intent": decision["intent"],
            "decision": decision,
            "message": guard["reason"],
            "result": None
        }

    # Detect detail-by-name queries
    name_match = re.search(r"(detail|details|about)\s+([a-zA-Z0-9_\-/\.]+)", query.lower())

    # Non-AWS → LLM
    if not decision["is_aws"]:
        answer = answer_query_llm(query)
        return {
            "route": "llm",
            "intent": decision["intent"],
            "decision": decision,
            "message": answer,
            "result": None
        }

    # AWS summary → LLM
    if decision["is_aws"] and not decision["needs_live_data"] and not name_match:
        answer = answer_query_llm(query)
        return {
            "route": "llm",
            "intent": decision["intent"],
            "decision": decision,
            "message": answer,
            "result": None
        }

    # AWS + live OR detail query → MCP
    if decision["needs_live_data"] or name_match:
        if not aws_credentials:
            return {
                "route": "mcp",
                "intent": decision["intent"],
                "decision": decision,
                "message": "AWS credentials required",
                "result": None
            }

        try:
            inc_tool(decision["intent"])

            tool_result = run_mcp(
                query,
                decision["intent"],
                aws_credentials
            )

            # Tool must return: {"type": "...", "value": ...}
            structured_result = {
                decision["intent"]: tool_result
            }

        except Exception as e:
            inc_error()
            structured_result = {
                decision["intent"]: {
                    "type": "error",
                    "value": str(e)
                }
            }

        duration = time.time() - start_time
        log_event("mcp_query", {
            "query": query,
            "tool": decision["intent"],
            "duration": duration
        })

        return {
            "route": "mcp",
            "intent": decision["intent"],
            "decision": decision,
            "message": "MCP executed successfully",
            "result": structured_result
        }

    return {
        "route": "unknown",
        "intent": decision["intent"],
        "decision": decision,
        "message": "Could not route query",
        "result": None
    }
