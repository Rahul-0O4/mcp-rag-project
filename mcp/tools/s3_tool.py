import boto3
from mcp.base_tool import BaseTool

tool = BaseTool("s3")

def get_client(creds):
    return boto3.client(
        "s3",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def handle_s3_query(query: str, creds: dict):
    s3 = get_client(creds)
    q = query.lower()

    # Buckets
    resp = s3.list_buckets()
    buckets = [b["Name"] for b in resp["Buckets"]]

    if "how many" in q and "bucket" in q:
        return tool.count(buckets)

    bucket_name = None
    for b in buckets:
        if b.lower() in q:
            bucket_name = b
            break

    if bucket_name:
        objects = []
        paginator = s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket_name):
            if "Contents" in page:
                objects.extend(page["Contents"])

        # COUNT OBJECTS
        if "how many" in q or "count" in q:
            return tool.detail({
                "Bucket": bucket_name,
                "ObjectCount": len(objects)
            })

        # LIST ALL OBJECTS (each on new line)
        if "list" in q or "show" in q or "data" in q:
            keys = [obj["Key"] for obj in objects]
            return tool.list_items(keys)

        return tool.detail({
            "Bucket": bucket_name,
            "ObjectCount": len(objects)
        })

    if "list" in q or "show" in q:
        return tool.list_items(buckets)

    return tool.not_found()
