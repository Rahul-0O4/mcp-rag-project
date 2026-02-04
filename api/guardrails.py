DANGEROUS_KEYWORDS = [
    "delete", "remove", "destroy",
    "terminate", "stop", "shutdown",
    "create", "launch", "update",
    "modify", "attach", "detach",
    "put", "set"
]

def check_guardrails(query: str) -> dict:
    q = query.lower()

    for word in DANGEROUS_KEYWORDS:
        if word in q:
            return {
                "allowed": False,
                "reason": f"Operation '{word}' is not allowed. This system is read-only."
            }

    return {
        "allowed": True,
        "reason": "Read-only operation allowed"
    }
