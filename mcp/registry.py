import importlib
import os
import re

TOOLS_DIR = os.path.join(os.path.dirname(__file__), "tools")

# Keywords for service detection
SERVICE_KEYWORDS = {
    "ec2": ["ec2", "instance"],
    "s3": ["s3", "bucket"],
    "glue": ["glue", "etl", "job"],
    "secrets": ["secret"],
    "elb": ["elb", "load balancer"],
    "asg": ["autoscaling", "asg"],
    "client": ["account", "who am i"]
}

# AWS ID patterns → service mapping
RESOURCE_PATTERNS = {
    "ec2": r"\bi-[a-z0-9]+\b",
    "s3": r"\bs3\b",
    "elb": r"\b(lb|arn:aws:elasticloadbalancing)\b",
    "asg": r"\basg\b",
}

TOOLS = {}

# -----------------------------
# Auto import all tools
# -----------------------------
for file in os.listdir(TOOLS_DIR):
    if file.endswith("_tool.py"):
        service = file.replace("_tool.py", "")
        module_path = f"mcp.tools.{file[:-3]}"
        try:
            TOOLS[service] = importlib.import_module(module_path)
        except Exception as e:
            print(f"⚠️ Failed to load tool {module_path}: {e}")


def get_service_from_query(query: str):
    q = query.lower()

    # 1️⃣ Detect by AWS resource ID pattern (strongest)
    for service, pattern in RESOURCE_PATTERNS.items():
        if re.search(pattern, q):
            return service

    # 2️⃣ Detect by keyword
    for service, keywords in SERVICE_KEYWORDS.items():
        for k in keywords:
            if k in q:
                return service

    return None


def get_tool_module(query: str):
    service = get_service_from_query(query)

    if not service:
        return None, None

    module = TOOLS.get(service)

    if not module:
        return service, None

    return service, module
