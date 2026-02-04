import time

METRICS = {
    "total_requests": 0,
    "tool_calls": {},
    "errors": 0
}

def inc_request():
    METRICS["total_requests"] += 1

def inc_tool(tool_name: str):
    METRICS["tool_calls"].setdefault(tool_name, 0)
    METRICS["tool_calls"][tool_name] += 1

def inc_error():
    METRICS["errors"] += 1

def get_metrics():
    return METRICS
