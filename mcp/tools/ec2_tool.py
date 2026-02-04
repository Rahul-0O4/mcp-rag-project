import boto3, re
from mcp.base_tool import BaseTool

tool = BaseTool("ec2")

def get_client(creds):
    return boto3.client("ec2",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def handle_ec2_query(query: str, creds: dict):
    ec2 = get_client(creds)
    q = query.lower()

    instances = []
    paginator = ec2.get_paginator("describe_instances")
    for page in paginator.paginate():
        for r in page["Reservations"]:
            for i in r["Instances"]:
                instances.append(i)

    match = re.search(r"\bi-[a-z0-9]+\b", q)
    if match:
        iid = match.group(0)
        resp = ec2.describe_instances(InstanceIds=[iid])
        i = resp["Reservations"][0]["Instances"][0]
        return tool.detail({
            "InstanceId": i["InstanceId"],
            "State": i["State"]["Name"],
            "Type": i["InstanceType"],
            "AZ": i["Placement"]["AvailabilityZone"],
            "LaunchTime": str(i["LaunchTime"])
        })

    if "how many" in q or "count" in q:
        return tool.count(instances)

    if "list" in q or "show" in q:
        return tool.list_items([
            f"{i['InstanceId']} | {i['InstanceType']} | {i['State']['Name']}"
            for i in instances
        ])

    return tool.not_found()
