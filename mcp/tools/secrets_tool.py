import boto3
from mcp.base_tool import BaseTool

tool = BaseTool("secrets")

def get_client(creds):
    return boto3.client(
        "secretsmanager",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def handle_secrets_query(query: str, creds: dict):
    sm = get_client(creds)
    q = query.lower()

    secrets = []
    paginator = sm.get_paginator("list_secrets")
    for page in paginator.paginate():
        secrets.extend(page["SecretList"])

    # Build metadata only (NO VALUES)
    metadata = []
    for s in secrets:
        metadata.append({
            "Name": s.get("Name"),
            "ARN": s.get("ARN"),
            "LastAccessedDate": str(s.get("LastAccessedDate")) if s.get("LastAccessedDate") else "Never",
            "CreatedDate": str(s.get("CreatedDate")) if s.get("CreatedDate") else "Unknown"
        })

    # 🟢 COUNT
    if "how many" in q or "count" in q:
        return tool.count(metadata)

    # 🔍 Specific secret detail (by name)
    for s in metadata:
        if s["Name"] and s["Name"].lower() in q:
            return tool.detail({
                "Name": s["Name"],
                "ARN": s["ARN"],
                "LastAccessedDate": s["LastAccessedDate"],
                "CreatedDate": s["CreatedDate"]
            })

    # 🔵 LIST ALL
    if "list" in q or "show" in q:
        return tool.list_items([
            f"Name: {s['Name']} | ARN: {s['ARN']} | Last Accessed: {s['LastAccessedDate']} | Created: {s['CreatedDate']}"
            for s in metadata
        ])

    return tool.not_found()
