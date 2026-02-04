def plan_tools(query: str) -> list[str]:
    q = query.lower()
    tools = []

    if "bucket" in q or "s3" in q:
        tools.append("s3")

    if "ec2" in q or "instance" in q:
        tools.append("ec2")

    if "load balancer" in q or "elb" in q:
        tools.append("elb")

    if "auto scaling" in q or "asg" in q:
        tools.append("asg")

    if "secret" in q:
        tools.append("secrets")

    if "account" in q or "region" in q:
        tools.append("client")
    
    if "glue" in q or "etl" in q or "job" in q or "crawler" in q:
        tools.append("glue")

    return tools
