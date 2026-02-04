import boto3
from mcp.base_tool import BaseTool

tool = BaseTool("client")

def get_client(creds):
    return boto3.client("sts",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def handle_client_query(query: str, creds: dict):
    sts = get_client(creds)
    ident = sts.get_caller_identity()

    return tool.detail({
        "Account": ident["Account"],
        "UserId": ident["UserId"],
        "ARN": ident["Arn"]
    })
