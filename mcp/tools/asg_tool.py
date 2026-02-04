import boto3
from mcp.base_tool import BaseTool

tool = BaseTool("asg")

def get_client(creds):
    return boto3.client("autoscaling",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def handle_asg_query(query: str, creds: dict):
    asg = get_client(creds)
    q = query.lower()

    groups = []
    paginator = asg.get_paginator("describe_auto_scaling_groups")
    for page in paginator.paginate():
        groups.extend(page["AutoScalingGroups"])

    names = [g["AutoScalingGroupName"] for g in groups]

    if "how many" in q or "count" in q:
        return tool.count(names)

    if "list" in q or "show" in q:
        return tool.list_items(names)

    return tool.not_found()
