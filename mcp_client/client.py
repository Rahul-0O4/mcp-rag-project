from mcp.registry import TOOLS, get_tool_module
import re


def run_mcp(query: str, intent: str, aws_credentials: dict):
    """
    Generic MCP router:
    1) Try registry-detected service
    2) If not found, try ALL tools
    3) First tool that matches wins
    """

    # -----------------------------
    # 1️⃣ Try detected service first
    # -----------------------------
    service, module = get_tool_module(query)

    if module:
        handler_name = f"handle_{service}_query"
        if hasattr(module, handler_name):
            result = module.__dict__[handler_name](query, aws_credentials)
            if result and result.get("type") != "not_found":
                return result

    # ----------------------------------
    # 2️⃣ Fallback: try ALL tools
    # ----------------------------------
    for service_name, module in TOOLS.items():
        handler_name = f"handle_{service_name}_query"

        if not hasattr(module, handler_name):
            continue

        try:
            result = module.__dict__[handler_name](query, aws_credentials)

            # Tool says: not mine
            if not result or result.get("type") == "not_found":
                continue

            # Tool matched query
            return result

        except Exception:
            continue

    # ----------------------------------
    # 3️⃣ Nothing matched
    # ----------------------------------
    return {
        "type": "error",
        "value": "No matching AWS resource found"
    }
