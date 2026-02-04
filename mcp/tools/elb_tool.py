import boto3
from mcp.base_tool import BaseTool

tool = BaseTool("elb")

def get_client(creds):
    return boto3.client("elbv2",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def handle_elb_query(query: str, creds: dict):
    elb = get_client(creds)
    q = query.lower()

    lbs = []
    paginator = elb.get_paginator("describe_load_balancers")
    for page in paginator.paginate():
        lbs.extend(page["LoadBalancers"])

    names = [lb["LoadBalancerName"] for lb in lbs]

    if "how many" in q or "count" in q:
        return tool.count(names)

    if "list" in q or "show" in q:
        return tool.list_items(names)

    return tool.not_found()
